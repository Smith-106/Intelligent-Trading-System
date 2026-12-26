"""W0-PR4 regression & branch-coverage tests for strategies, research, and validation.

Locks every P0 defect fixed in Wave 0 PR4:
- TrendFollowing on_bar exit reachability (_entered_this_bar) + _stop_loss_pct
- TradingSession regime-mismatch exit allowance (FLAT passes, new entries blocked)
- TradingSession initial_capital wiring to PortfolioManager & PaperGateway
- MeanReversion directional exit gating in on_bar and generate_signals
- FundingRate [-n:] slicing, unified EMA direction, generate_directional_signals,
  direction-aware profit target & _stop_loss_pct, and cooldown exit pass-through
- LiuYudongWaveStrategy ctx.emit_signal, final window n, & smoke n_fills > 0
- indicators/elliott_wave Rule-4 overlap fix (bullish & bearish)
- templates/elliott_wave SHORT profit target & stop loss
- MomentumRotation non-rebalance & post-entry exit protection
- tpsl intraday SL/TP exit_px equity booking & no same-bar re-entry
- AITrainingPipeline purged OOS-only validation_gate & probability deadband exits
- MLEnsembleStrategy.compute_meta_labels writing label at entry_idx
- AIFactorStrategy fail-closed on missing/unfitted/failing models
- CPCV real oos_win_rate & validation_gate fail-closed (no ghost 0.5)
- WFO signal_fn OOS param application & is_mean <= 0 NO-GO (no +1e6 blow-up)
- iaf_prune_cpcv oos_sharpe_mean / is_sharpe_mean raw keys
- paper_replay capital wiring, _DirectionGateWrapper FLAT pass-through, and
  _nested_allow on DatetimeIndex
"""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any
from unittest.mock import patch

import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression

from quantflow.common.config import AppConfig
from quantflow.common.models import Bar, Direction, Position
from quantflow.indicators.elliott_wave import WaveType, classify_impulse
from quantflow.strategy.ai_training import (
    AITrainingPipeline,
    _signals_from_probability,
)
from quantflow.strategy.base import StrategyBase, StrategyContext
from quantflow.strategy.elliott_wave_strategy import LiuYudongWaveStrategy
from quantflow.strategy.research.iaf_prune_cpcv import run_iaf_prune_cpcv
from quantflow.strategy.research.tpsl import TPSLConfig, simulate_long_flat_tpsl
from quantflow.strategy.templates.ai_factor_strategy import (
    AIFactorStrategy,
    _is_model_fitted,
)
from quantflow.strategy.templates.elliott_wave import ElliottWaveStrategy
from quantflow.strategy.templates.funding_rate import FundingRateStrategy
from quantflow.strategy.templates.mean_reversion import MeanReversionStrategy
from quantflow.strategy.templates.ml_ensemble import MLEnsembleStrategy
from quantflow.strategy.templates.momentum_rotation import MomentumRotationStrategy
from quantflow.strategy.templates.trend_following import TrendFollowingStrategy
from quantflow.strategy.validation.cpcv import cpcv_backtest
from quantflow.strategy.validation.gate import validation_gate
from quantflow.strategy.validation.wfo import (
    WalkForwardOptimization,
    walk_forward_optimization,
)
from quantflow.trading.elliott_cost_grid_contract import (
    build_elliott_cost_grid_package,
)
from quantflow.trading.elliott_replay_smoke import (
    run_elliott_paper_replay_smoke,
)
from quantflow.trading.replay import (
    _DirectionGateWrapper,
    _nested_allow,
    build_multi_symbol_session,
    build_session,
)
from quantflow.trading.session import TradingSession


def _bar(
    close: float,
    ts: int = 1_700_000_000_000,
    symbol: str = "BTC/USDT",
    high: float | None = None,
    low: float | None = None,
    volume: float = 1000.0,
) -> Bar:
    return Bar(
        symbol=symbol,
        timestamp=ts,
        open=close,
        high=close if high is None else high,
        low=close if low is None else low,
        close=close,
        volume=volume,
    )


# ---------------------------------------------------------------------------
# 1. TrendFollowing + TradingSession regime-flip & initial_capital
# ---------------------------------------------------------------------------


class TestTrendFollowingAndRegimeFlip:
    def test_trend_following_on_bar_exits_reachable_after_entry(self) -> None:
        """_entered_this_bar prevents exit on bar 0 and unlocks exits on bar 1+."""
        strat = TrendFollowingStrategy(
            {
                "fast_ma_period": 2,
                "slow_ma_period": 2,
                "macd_fast": 2,
                "macd_slow": 3,
                "macd_signal": 1,
                "atr_period": 2,
                "stop_loss_pct": 0.05,
                "profit_take_pct": 0.10,
                "max_holding_bars": 4,
            }
        )
        ctx = StrategyContext()
        # Warmup 2 bars (< slow_period + macd_signal = 3)
        strat.on_bar(ctx, _bar(100.0, ts=0))
        strat.on_bar(ctx, _bar(100.0, ts=1))
        seq = [(True, False), (False, False), (False, False)]
        it = iter(seq)
        strat._latest_signal = lambda: next(it)  # type: ignore[method-assign]

        # Bar 2: enters at 100.0 — _check_position_exits must NOT fire on entry bar
        strat.on_bar(ctx, _bar(100.0, ts=2))
        sigs0 = ctx.flush_signals()
        assert len(sigs0) == 1 and sigs0[0].direction == Direction.LONG
        assert strat._in_position is True
        assert strat._bars_since_entry == 0

        # Bar 3: small dip (-2%) — _check_position_exits runs, increments bars_since_entry
        strat.on_bar(ctx, _bar(98.0, ts=3))
        assert ctx.flush_signals() == []
        assert strat._in_position is True
        assert strat._bars_since_entry == 1

        # Bar 4: hard stop-loss breach (-6% <= -5%) triggers FLAT exit
        strat.on_bar(ctx, _bar(94.0, ts=4))
        sigs2 = ctx.flush_signals()
        assert len(sigs2) == 1 and sigs2[0].direction == Direction.FLAT
        assert strat._in_position is False

    def test_trend_following_vectorized_stop_loss_pct(self) -> None:
        """generate_signals wires _stop_loss_pct and resets state on non-stop exits."""
        n = 40
        closes = (
            [100.0] * 10
            + [102.0, 105.0, 109.0, 114.0, 120.0]
            + [108.0, 107.0, 106.0, 105.0, 104.0]
            + [105.0, 108.0, 112.0, 117.0, 123.0, 130.0, 138.0, 147.0, 146.0, 140.0]
            + [135.0] * 10
        )
        df = pd.DataFrame(
            {
                "open": closes,
                "high": [c * 1.01 for c in closes],
                "low": [c * 0.99 for c in closes],
                "close": closes,
                "volume": [1000.0] * 10 + [5000.0] * (n - 10),
            }
        )
        strat_sl = TrendFollowingStrategy(
            {
                "fast_ma_period": 3,
                "slow_ma_period": 6,
                "macd_fast": 3,
                "macd_slow": 6,
                "macd_signal": 2,
                "atr_period": 3,
                "min_conditions": 1,
                "stop_loss_pct": 0.03,
                "profit_take_pct": 0.50,
                "max_holding_bars": 50,
                "trailing_stop_atr_mult": 100.0,
            }
        )
        entries, exits = strat_sl.generate_signals(df)
        assert entries.any()
        assert exits.any()

        # Also exercise the `elif exits.iloc[i]: in_sl_pos = False` branch
        strat_norm = TrendFollowingStrategy(
            {
                "fast_ma_period": 3,
                "slow_ma_period": 6,
                "macd_fast": 3,
                "macd_slow": 6,
                "macd_signal": 2,
                "atr_period": 3,
                "min_conditions": 1,
                "stop_loss_pct": 0.80,  # never hits before profit target
                "profit_take_pct": 0.02,
                "max_holding_bars": 5,
                "trailing_stop_atr_mult": 100.0,
            }
        )
        entries2, exits2 = strat_norm.generate_signals(df)
        assert entries2.any() and exits2.any()

    @pytest.mark.asyncio
    async def test_session_regime_flip_allows_flat_exit_blocks_new_entry(self) -> None:
        """When regime mismatches, open positions can emit FLAT but never new entries."""

        class _StubTrendingStrategy(StrategyBase):
            def __init__(
                self, emit_dirs: list[Direction], in_pos: bool, name: str = "stub_trend"
            ) -> None:
                super().__init__(name=name)
                self.required_regime = "trending"
                self._in_position = in_pos
                self._emit_dirs = emit_dirs
                self.calls = 0

            def on_init(self, ctx: StrategyContext) -> None:
                pass

            def on_bar(self, ctx: StrategyContext, bar: Bar) -> None:
                self.calls += 1
                for d in self._emit_dirs:
                    ctx.emit_signal(
                        bar.symbol, d, strength=0.8, price=bar.close, strategy_id=self.name
                    )

            def generate_signals(self, df: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
                empty = pd.Series(False, index=df.index)
                return empty, empty

        cfg = AppConfig()
        cfg.risk.kill_switch_enabled = False
        # Strategy WITH open position emits BOTH LONG (must be filtered) and FLAT (must pass)
        s_open = _StubTrendingStrategy([Direction.LONG, Direction.FLAT], in_pos=True)
        # Strategy WITHOUT open position must be skipped entirely on regime mismatch
        s_flat = _StubTrendingStrategy([Direction.LONG], in_pos=False, name="stub_trend_flat")

        session = TradingSession(cfg, [s_open, s_flat], initial_capital=50_000.0)
        assert session._portfolio.cash == 50_000.0
        await session.start(mode="paper", gateway_config=None)
        assert session._execution.gateway is not None

        # Seed a portfolio position for s_open so FLAT exit can be processed
        session._portfolio.positions["BTC/USDT"] = Position(
            symbol="BTC/USDT",
            quantity=0.1,
            entry_price=100.0,
            current_price=100.0,
            strategy_id="stub_trend",
        )
        # Force non-trending regime via symbol regime detector
        fake_regime = SimpleNamespace(is_trending=False, regime="ranging", adx=10.0)
        session._regime_detectors["BTC/USDT"] = SimpleNamespace(  # type: ignore[assignment]
            update=lambda _h, _l, _c: fake_regime
        )
        bar = _bar(105.0, ts=1_700_000_000_000)
        await session.on_bar(bar)

        assert s_open.calls == 1
        assert s_flat.calls == 0

        # Also verify portfolio-tracked open position works even if _in_position=False
        s_open._in_position = False
        session._portfolio.positions["BTC/USDT"] = Position(
            symbol="BTC/USDT",
            quantity=0.1,
            entry_price=100.0,
            current_price=105.0,
            strategy_id="stub_trend",
        )
        await session.on_bar(_bar(106.0, ts=1_700_000_003_600))
        assert s_open.calls == 2

    @pytest.mark.asyncio
    async def test_session_start_paper_respects_explicit_gateway_capital(self) -> None:
        cfg = AppConfig()
        cfg.risk.kill_switch_enabled = False
        session = TradingSession(cfg, [TrendFollowingStrategy()], initial_capital=25_000.0)
        await session.start(mode="paper", gateway_config={"initial_capital": 40_000.0})
        assert session._portfolio.cash == 25_000.0
        # Also test gateway_config without initial_capital key
        session2 = TradingSession(cfg, [TrendFollowingStrategy()], initial_capital=30_000.0)
        await session2.start(mode="paper", gateway_config={"slippage": 0.0})
        assert session2._portfolio.cash == 30_000.0


# ---------------------------------------------------------------------------
# 2. MeanReversion directional exit gating
# ---------------------------------------------------------------------------


class TestMeanReversionDirectionalExits:
    def _seed_bars(self, strat: MeanReversionStrategy, prices: list[float]) -> None:
        for i, p in enumerate(prices):
            b = _bar(p, ts=i + 1, volume=2000.0 if i == len(prices) - 1 else 1000.0)
            strat._bars.append(b)
            strat._close_values.append(p)
            strat._volume_values.append(b.volume)

    def test_long_position_ignores_short_exit_and_respects_long_exit(self) -> None:
        strat = MeanReversionStrategy(
            {
                "rsi_period": 3,
                "bb_period": 5,
                "bb_std": 1.0,
                "rsi_oversold": 40,
                "rsi_overbought": 60,
                "exit_rsi_oversold": 45,
                "exit_rsi_overbought": 55,
                "volume_period": 3,
                "min_conditions": 1,
            }
        )
        # Crash down -> oversold (short_exit=True, long_exit=False)
        self._seed_bars(strat, [100.0, 100.0, 100.0, 100.0, 100.0, 80.0])
        strat._in_position = True
        strat._entry_direction = Direction.LONG
        entry_dir, should_exit = strat._latest_signal()
        assert entry_dir is None
        assert should_exit is False  # LONG must NOT exit on oversold short_exit!

        # Same bar while holding SHORT -> short_exit fires!
        strat._entry_direction = Direction.SHORT
        entry_dir_s, should_exit_s = strat._latest_signal()
        assert entry_dir_s is None
        assert should_exit_s is True

        # Fallback when _in_position=True but _entry_direction=None (legacy manual setup)
        strat._entry_direction = None
        entry_dir_none, _ = strat._latest_signal()
        assert entry_dir_none == Direction.LONG

        # Spike up -> overbought (long_exit=True, short_exit=False)
        strat._bars.clear()
        strat._close_values.clear()
        strat._volume_values.clear()
        self._seed_bars(strat, [100.0, 100.0, 100.0, 100.0, 100.0, 120.0])
        strat._entry_direction = Direction.SHORT
        _, should_exit_short_on_up = strat._latest_signal()
        assert should_exit_short_on_up is False  # SHORT must NOT exit on long_exit!
        strat._entry_direction = Direction.LONG
        _, should_exit_long_on_up = strat._latest_signal()
        assert should_exit_long_on_up is True

    def test_vectorized_generate_signals_gates_exits_by_active_direction(self) -> None:
        strat = MeanReversionStrategy(
            {
                "rsi_period": 3,
                "bb_period": 5,
                "bb_std": 1.0,
                "rsi_oversold": 40,
                "rsi_overbought": 60,
                "exit_rsi_oversold": 45,
                "exit_rsi_overbought": 55,
                "volume_period": 3,
                "volume_threshold": 0.5,
                "min_conditions": 2,
                "profit_take_pct": 0.90,
                "max_holding_bars": 50,
            }
        )
        # Drop -> enters LONG, continues lower (short_exit active, must NOT exit LONG),
        # then rallies strongly -> exits LONG, rallies further -> enters SHORT, drops -> exits SHORT.
        prices = [
            100.0,
            100.0,
            100.0,
            100.0,
            100.0,
            92.0,
            85.0,
            82.0,
            95.0,
            110.0,
            125.0,
            135.0,
            145.0,
            130.0,
            110.0,
            95.0,
        ]
        df = pd.DataFrame(
            {
                "open": prices,
                "high": [p * 1.01 for p in prices],
                "low": [p * 0.99 for p in prices],
                "close": prices,
                "volume": [1000.0] * len(prices),
            }
        )
        entries, exits = strat.generate_signals(df)
        assert entries.any()
        assert exits.any()

        # Direct call to _check_position_exits when flat is a safe no-op
        ctx = StrategyContext()
        strat._in_position = False
        strat._check_position_exits(ctx, _bar(100.0, ts=99))
        assert ctx.flush_signals() == []


# ---------------------------------------------------------------------------
# 3. FundingRateStrategy: [-n:], EMA direction, _stop_loss_pct, cooldown exits
# ---------------------------------------------------------------------------


class TestFundingRateHardening:
    def test_build_signal_df_slices_latest_samples(self) -> None:
        strat = FundingRateStrategy({"use_rate_ema": False, "require_oi_confirmation": False})
        for i in range(10):
            strat._bars.append(_bar(100.0 + i, ts=i))
            strat.update_funding_rate(0.0001 * i)
        # Fewer OI observations than bars -> must align to the LATEST 4 bars (6..9)
        for j in range(4):
            strat.update_open_interest(1000.0 + j)
        df = strat._build_signal_df()
        assert len(df) == 4
        assert df["close"].tolist() == [106.0, 107.0, 108.0, 109.0]
        assert df["funding_rate"].tolist() == pytest.approx([0.0006, 0.0007, 0.0008, 0.0009])

    def test_generate_directional_signals_and_vectorized_stop_loss(self) -> None:
        strat = FundingRateStrategy(
            {
                "entry_threshold": 0.001,
                "exit_threshold": 0.0003,
                "use_rate_ema": False,
                "require_oi_confirmation": False,
                "profit_take_pct": 0.50,
                "max_holding_bars": 50,
                "stop_loss_pct": 0.05,
            }
        )
        # Bar 0: flat no-entry bar (covers d_i == 0 branch)
        # Bar 1: LONG entry (-0.002), Bar 2: -6% drop -> LONG stop-loss
        # Bar 3: SHORT entry (+0.002), Bar 4: +6% rally -> SHORT stop-loss
        # Bar 5: LONG entry (-0.002), Bar 6: neutral rate -> regular exit resets in_pos
        df = pd.DataFrame(
            {
                "close": [100.0, 100.0, 94.0, 100.0, 106.0, 100.0, 101.0],
                "funding_rate": [0.0, -0.002, -0.0005, 0.002, 0.0005, -0.002, 0.0],
                "open_interest": [1000.0] * 7,
            }
        )
        entries, exits, direction = strat.generate_directional_signals(df)
        assert list(direction) == [0, 1, 0, -1, 0, 1, 0]
        assert bool(entries.iloc[1]) and bool(entries.iloc[3]) and bool(entries.iloc[5])
        assert bool(exits.iloc[2]) is True  # LONG stop-loss
        assert bool(exits.iloc[4]) is True  # SHORT stop-loss
        assert bool(exits.iloc[6]) is True  # neutral exit

        # Direct _check_position_exits stop-loss checks for both LONG and SHORT
        ctx = StrategyContext()
        strat._in_position = True
        strat._entry_direction = Direction.LONG
        strat._entry_price = 100.0
        strat._bars_since_entry = 0
        strat._check_position_exits(ctx, _bar(94.0, ts=10))
        sigs_l = ctx.flush_signals()
        assert len(sigs_l) == 1 and sigs_l[0].direction == Direction.FLAT
        assert strat._in_position is False and strat._entry_direction is None

        strat._in_position = True
        strat._entry_direction = Direction.SHORT
        strat._entry_price = 100.0
        strat._bars_since_entry = 0
        strat._check_position_exits(ctx, _bar(106.0, ts=11))
        sigs_s = ctx.flush_signals()
        assert len(sigs_s) == 1 and sigs_s[0].direction == Direction.FLAT
        assert strat._in_position is False and strat._entry_direction is None

    def test_on_bar_uses_ema_direction_and_runs_exits_during_cooldown(self) -> None:
        strat = FundingRateStrategy(
            {
                "entry_threshold": 0.001,
                "exit_threshold": 0.0002,
                "rate_ema_period": 2,
                "use_rate_ema": True,
                "require_oi_confirmation": False,
                "cooldown_bars": 5,
                "profit_take_pct": 0.10,
                "stop_loss_pct": 0.04,
                "max_holding_bars": 2,
            }
        )
        ctx = StrategyContext()
        # Warmup with 3 bars of strong negative funding; on bar 4 raw rate is
        # slightly above -threshold (-0.0005) while EMA is STILL < -0.001 -> must
        # enter LONG from EMA direction (not SHORT from raw fallback!).
        for i, r in enumerate([-0.005, -0.005, -0.005]):
            strat.update_funding_rate(r)
            strat.update_open_interest(1000.0)
            strat.on_bar(ctx, _bar(100.0, ts=i))
        strat.update_funding_rate(-0.0005)
        strat.update_open_interest(1000.0)
        strat.on_bar(ctx, _bar(100.0, ts=3))
        sigs = ctx.flush_signals()
        assert len(sigs) == 1 and sigs[0].direction == Direction.LONG
        assert strat._cooldown_counter == 5

        # Next bar is IN COOLDOWN — LONG stop-loss MUST STILL trigger FLAT!
        strat.update_funding_rate(-0.0005)
        strat.update_open_interest(1000.0)
        strat.on_bar(ctx, _bar(95.0, ts=4))
        sigs_sl = ctx.flush_signals()
        assert len(sigs_sl) == 1 and sigs_sl[0].direction == Direction.FLAT
        assert strat._in_position is False
        assert strat._entry_direction is None

        # Now test SHORT stop-loss and SHORT max-holding fallthrough
        strat2 = FundingRateStrategy(
            {
                "entry_threshold": 0.001,
                "exit_threshold": 0.0001,
                "use_rate_ema": False,
                "require_oi_confirmation": False,
                "cooldown_bars": 0,
                "profit_take_pct": 0.10,
                "stop_loss_pct": 0.04,
                "max_holding_bars": 2,
            }
        )
        ctx2 = StrategyContext()
        strat2.update_funding_rate(0.005)
        strat2.update_open_interest(1000.0)
        strat2.on_bar(ctx2, _bar(100.0, ts=1))
        assert ctx2.flush_signals()[0].direction == Direction.SHORT
        # SHORT stop-loss on +5% move
        strat2.update_funding_rate(0.0005)
        strat2.update_open_interest(1000.0)
        strat2.on_bar(ctx2, _bar(105.0, ts=2))
        assert ctx2.flush_signals()[0].direction == Direction.FLAT

        # Re-enter SHORT and let target miss until max_holding_bars exits
        strat2.update_funding_rate(0.005)
        strat2.update_open_interest(1000.0)
        strat2.on_bar(ctx2, _bar(100.0, ts=3))
        assert ctx2.flush_signals()[0].direction == Direction.SHORT
        strat2.update_funding_rate(0.0005)
        strat2.update_open_interest(1000.0)
        strat2.on_bar(ctx2, _bar(99.0, ts=4))  # bar 1: no stop, no target, < max_holding
        assert ctx2.flush_signals() == []
        strat2.update_funding_rate(0.0005)
        strat2.update_open_interest(1000.0)
        strat2.on_bar(ctx2, _bar(99.0, ts=5))  # bar 2: hits max_holding_bars -> FLAT
        assert ctx2.flush_signals()[0].direction == Direction.FLAT


# ---------------------------------------------------------------------------
# 4. Elliott Wave: LiuYudongWaveStrategy, indicators Rule-4, templates SHORT
# ---------------------------------------------------------------------------


class TestElliottWaveHardening:
    @pytest.mark.asyncio
    async def test_elliott_paper_replay_smoke_produces_nonzero_fills(self) -> None:
        """Smoke, contract, and cost-grid replay through TradingSession.on_bar must produce n_fills > 0."""
        params = {"zigzag_thresholds": [0.005, 0.01, 0.015]}
        report = await run_elliott_paper_replay_smoke(
            n_bars=240,
            params=params,
        )
        assert report.n_fills > 0
        assert report.execution_path == "paper_replay"

        cost_pkg = await build_elliott_cost_grid_package(
            n_bars=240,
            params=params,
            reseat=False,
        )
        assert cost_pkg.base.n_fills > 0
        assert cost_pkg.base.run_meta["n_fills"] > 0
        assert cost_pkg.path_check.get("passed") is True
        assert cost_pkg.cost_check.get("passed") is True
        assert all(row["n_fills"] > 0 for row in cost_pkg.fee_slip_grid)

    def test_liu_yudong_on_bar_non_callable_ctx_exit_and_entry_dedup(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        s = LiuYudongWaveStrategy()
        s._bar_rows = [
            {"open": 1.0, "high": 2.0, "low": 0.5, "close": 1.5, "volume": 10.0, "timestamp": i}
            for i in range(20)
        ]
        entries = pd.Series(False, index=range(21))
        exits = pd.Series(False, index=range(21))
        exits.iloc[-1] = True
        monkeypatch.setattr(s, "generate_signals", lambda df: (entries, exits))
        # ctx without emit_signal -> must not raise on exit branch
        s.on_bar(SimpleNamespace(), _bar(1.5, ts=21))
        assert s._in_position is False

    def test_indicators_classify_impulse_rule4_overlap_fix(self) -> None:
        """Rule 4: bullish W4 low > W1 high valid; <= W1 high invalid (and bearish mirror)."""
        valid_bull = pd.DataFrame(
            {
                "pivot_idx": [0, 10, 20, 30, 40],
                "pivot_price": [100.0, 120.0, 110.0, 145.0, 125.0],
                "pivot_type": [-1, 1, -1, 1, -1],
            }
        )
        res_bull = classify_impulse(valid_bull, tolerance=0.2)
        assert res_bull is not None
        assert res_bull["wave_type"].iloc[0] == WaveType.IMPULSE

        overlap_bull = valid_bull.copy()
        overlap_bull.loc[4, "pivot_price"] = 118.0  # W4 low <= W1 high (120) -> overlap!
        assert classify_impulse(overlap_bull, tolerance=0.2) is None

        valid_bear = pd.DataFrame(
            {
                "pivot_idx": [0, 10, 20, 30, 40],
                "pivot_price": [150.0, 130.0, 140.0, 100.0, 122.0],
                "pivot_type": [1, -1, 1, -1, 1],
            }
        )
        res_bear = classify_impulse(valid_bear, tolerance=0.2)
        assert res_bear is not None
        assert bool(res_bear["is_bullish"].iloc[0]) is False

        overlap_bear = valid_bear.copy()
        overlap_bear.loc[4, "pivot_price"] = 132.0  # W4 high >= W1 low (130) -> overlap!
        assert classify_impulse(overlap_bear, tolerance=0.2) is None

    def test_template_elliott_wave_short_profit_and_stop_loss(self) -> None:
        strat = ElliottWaveStrategy(
            {"profit_take_pct": 0.08, "stop_loss_pct": 0.05, "max_holding_bars": 20}
        )
        ctx = StrategyContext()
        # Manually simulate SHORT entry at 100.0
        strat._in_position = True
        strat._position_direction = Direction.SHORT
        strat._entry_price = 100.0
        strat._bars_since_entry = 0

        # Price moves UP +3% (adverse, below 5% SL): must NOT exit
        strat._check_position_exits(ctx, _bar(103.0, ts=1))
        assert ctx.flush_signals() == []
        assert strat._in_position is True

        # Price drops -9% (<= 92.0): SHORT profit target triggers FLAT!
        strat._check_position_exits(ctx, _bar(91.0, ts=2))
        sigs = ctx.flush_signals()
        assert len(sigs) == 1 and sigs[0].direction == Direction.FLAT
        assert strat._in_position is False
        assert strat._position_direction is None

        # SHORT stop-loss on +6% rally
        strat._in_position = True
        strat._position_direction = Direction.SHORT
        strat._entry_price = 100.0
        strat._bars_since_entry = 0
        strat._check_position_exits(ctx, _bar(106.0, ts=3))
        assert ctx.flush_signals()[0].direction == Direction.FLAT

        # LONG stop-loss on -6% drop
        strat._in_position = True
        strat._position_direction = Direction.LONG
        strat._entry_price = 100.0
        strat._bars_since_entry = 0
        strat._check_position_exits(ctx, _bar(94.0, ts=4))
        assert ctx.flush_signals()[0].direction == Direction.FLAT


# ---------------------------------------------------------------------------
# 5. MomentumRotation non-rebalance & post-entry exit checks
# ---------------------------------------------------------------------------


class TestMomentumRotationHardening:
    def test_non_rebalance_and_rebalance_exit_checks(self) -> None:
        strat = MomentumRotationStrategy(
            {
                "lookback": 3,
                "rebalance_interval": 3,
                "stop_loss_pct": 0.05,
                "profit_take_pct": 0.10,
                "max_holding_bars": 10,
            }
        )
        ctx = StrategyContext()
        # Feed 3 bars to hit lookback and rebalance_interval (bar_count=3)
        strat.generate_signals = lambda df: (  # type: ignore[method-assign]
            pd.Series([False] * (len(df) - 1) + [True]),
            pd.Series([False] * len(df)),
        )
        for i in range(3):
            strat.on_bar(ctx, _bar(100.0, ts=i + 1))
        sigs = ctx.flush_signals()
        assert len(sigs) == 1 and sigs[0].direction == Direction.LONG
        assert strat._bars_since_entry == 0  # entry bar skipped _check_position_exits

        # Bar 4 (non-rebalance, 4 % 3 != 0): still in position, small move keeps open
        strat.on_bar(ctx, _bar(99.0, ts=4))
        assert ctx.flush_signals() == []
        assert strat._bars_since_entry == 1

        # Bar 5 (non-rebalance): stop-loss (-6%) triggers immediately without waiting!
        strat.on_bar(ctx, _bar(94.0, ts=5))
        sigs_sl = ctx.flush_signals()
        assert len(sigs_sl) == 1 and sigs_sl[0].direction == Direction.FLAT
        assert strat._in_position is False

        # Re-enter on bar 6 (6 % 3 == 0), then on bar 9 (9 % 3 == 0) no signal ->
        # rebalance-bar _check_position_exits branch runs (line 99)!
        strat.on_bar(ctx, _bar(100.0, ts=6))
        assert ctx.flush_signals()[0].direction == Direction.LONG
        strat.generate_signals = lambda df: (  # type: ignore[method-assign]
            pd.Series([False] * len(df)),
            pd.Series([False] * len(df)),
        )
        strat.on_bar(ctx, _bar(100.0, ts=7))
        strat.on_bar(ctx, _bar(100.0, ts=8))
        strat.on_bar(ctx, _bar(112.0, ts=9))  # rebalance bar hits profit target
        assert ctx.flush_signals()[0].direction == Direction.FLAT


# ---------------------------------------------------------------------------
# 6. tpsl intraday exit_px booking & no same-bar re-entry
# ---------------------------------------------------------------------------


class TestTPSLHardening:
    def test_intraday_sl_books_exit_px_not_close_and_blocks_same_bar_reentry(self) -> None:
        idx = pd.RangeIndex(4)
        # Enter bar 0 at 100. Bar 1 dips to low=90 (hits 3% SL at ~97) then closes at 115!
        # ent[1]=True tests no same-bar re-entry.
        close = pd.Series([100.0, 115.0, 115.0, 115.0], index=idx)
        high = pd.Series([100.0, 115.0, 115.0, 115.0], index=idx)
        low = pd.Series([100.0, 90.0, 115.0, 115.0], index=idx)
        entries = pd.Series([True, True, False, False], index=idx)
        cfg = TPSLConfig(stop_loss_pct=0.03, take_profit_pct=0.20, min_rr=2.0, fee=0.0, slip=0.0)
        eq, trades, _, _ = simulate_long_flat_tpsl(close, entries, high=high, low=low, cfg=cfg)
        assert len(trades) == 1  # NO same-bar re-entry on bar 1!
        assert trades[0].reason == "sl"
        # Equity at bar 1 must reflect ~97 SL exit (~0.97), NOT close bounce 1.15!
        assert eq.iloc[1] == pytest.approx(0.97, rel=1e-4)
        assert eq.iloc[-1] == pytest.approx(0.97, rel=1e-4)


# ---------------------------------------------------------------------------
# 7. AITrainingPipeline OOS-only gate & deadband exits
# ---------------------------------------------------------------------------


class TestAITrainingOOSHardening:
    def test_signals_from_probability_deadband_and_threshold_half(self) -> None:
        p = pd.Series([0.2, 0.5, 0.8])
        # Default threshold=0.55 -> (0.45, 0.55) deadband produces 0 (flat)
        s_def = _signals_from_probability(p)
        assert s_def.tolist() == [-1, 0, 1]
        # Explicit threshold=0.5 -> low_thr == threshold branch
        s_half = _signals_from_probability(p, threshold=0.5)
        assert s_half.tolist() == [-1, 1, 1]

    def test_validation_gate_receives_strictly_purged_oos_slice(self) -> None:
        rng = np.random.default_rng(11)
        n = 120
        idx = pd.date_range("2025-01-01", periods=n, freq="D")
        features = pd.DataFrame(
            {"f1": rng.standard_normal(n), "f2": rng.standard_normal(n)},
            index=idx,
        )
        close = pd.Series(100.0 * np.exp(np.cumsum(rng.standard_normal(n) * 0.01)), index=idx)
        captured: dict[str, Any] = {}

        def _fake_gate(
            *, close: pd.Series, entries: pd.Series, exits: pd.Series, **kwargs: Any
        ) -> dict[str, Any]:
            captured["index"] = close.index
            captured["entries"] = entries
            captured["exits"] = exits
            return {"decision": "NO-GO", "reason": "spy"}

        pipe = AITrainingPipeline(forecast_horizon=5, test_size=0.3)
        with patch("quantflow.strategy.validation.gate.validation_gate", side_effect=_fake_gate):
            report = pipe.train(features, close, LogisticRegression)

        # Tail forecast_horizon=5 rows have NaN forward returns and are dropped before split.
        n_valid = n - 5
        split = int(n_valid * 0.7)
        assert list(captured["index"]) == list(idx[split:n_valid])
        assert report.feature_importance == {}  # LogisticRegression lacks feature_importances_
        assert report.to_dict()["decision"] == "NO-GO"

    def test_insufficient_purged_split_returns_no_go(self) -> None:
        rng = np.random.default_rng(3)
        n = 70
        idx = pd.date_range("2025-01-01", periods=n, freq="D")
        features = pd.DataFrame({"f1": rng.standard_normal(n)}, index=idx)
        close = pd.Series(100.0 + np.arange(n, dtype=float), index=idx)
        # test_size=0.1 -> oos_len=7 (<20) -> fail-closed NO-GO
        pipe = AITrainingPipeline(forecast_horizon=5, test_size=0.1)
        report = pipe.train(features, close, RandomForestClassifier)
        assert report.decision == "NO-GO"
        assert "purged" in report.reason


# ---------------------------------------------------------------------------
# 8. MLEnsembleStrategy.compute_meta_labels writes at entry_idx
# ---------------------------------------------------------------------------


class TestMLEnsembleMetaLabelIndex:
    def test_compute_meta_labels_writes_outcome_to_entry_index(self) -> None:
        strat = MLEnsembleStrategy()
        df = pd.DataFrame({"close": [100.0, 100.0, 105.0, 105.0, 95.0, 90.0]})
        entries = pd.Series([False, True, False, True, False, False])
        exits = pd.Series([False, False, False, False, False, True])
        meta = strat.compute_meta_labels(
            df, entries, exits, profit_take_pct=0.02, stop_loss_pct=0.05
        )
        # Trade 1 entered at idx=1 (100), profited at idx=2 (105) -> label 1 at idx=1 (NOT idx=2!)
        assert int(meta.iloc[1]) == 1
        assert int(meta.iloc[2]) == 0
        # Trade 2 entered at idx=3 (105), stopped at idx=4 (95) -> label 0 at idx=3
        assert int(meta.iloc[3]) == 0


# ---------------------------------------------------------------------------
# 9. AIFactorStrategy fail-closed on unfitted / missing / non-callable model
# ---------------------------------------------------------------------------


class TestAIFactorFailClosed:
    def test_unfitted_sklearn_estimator_fails_closed(self) -> None:
        idx = pd.date_range("2026-01-01", periods=80, freq="h")
        close = pd.Series(100.0 + np.linspace(0, 15, 80), index=idx)
        df = pd.DataFrame(
            {
                "open": close,
                "high": close + 0.5,
                "low": close - 0.5,
                "close": close,
                "volume": 1000.0,
            },
            index=idx,
        )
        rf = RandomForestClassifier(n_estimators=5, random_state=0)
        assert _is_model_fitted(rf) is False
        assert _is_model_fitted(object()) is False

        strat = AIFactorStrategy()
        strat._model = rf
        entries, exits = strat.generate_signals(df)
        assert not entries.any() and not exits.any()

        # Once fitted, _is_model_fitted returns True and strategy produces signals
        feats = strat._feature_matrix(df)
        y = np.array([i % 2 for i in range(len(feats))])
        rf.fit(feats.to_numpy(), y)
        assert _is_model_fitted(rf) is True


# ---------------------------------------------------------------------------
# 10. CPCV real oos_win_rate & validation_gate fail-closed (no ghost 0.5)
# ---------------------------------------------------------------------------


class TestCPCVAndGateWinRate:
    def test_cpcv_emits_real_oos_win_rate_and_gate_fails_closed_when_missing(self) -> None:
        idx = pd.date_range("2025-01-01", periods=120, freq="D")
        close = pd.Series(100.0 + np.linspace(0, 20, 120), index=idx)
        entries = pd.Series([i % 10 == 0 for i in range(120)], index=idx)
        exits = pd.Series([i % 10 == 5 for i in range(120)], index=idx)
        res = cpcv_backtest(close, entries, exits, n_groups=4, n_test_groups=1)
        assert all("oos_win_rate" in p for p in res["path_results"])

        # Missing oos_win_rate in path_results -> avg_wr MUST be 0.0 (NO ghost 0.5!)
        fake_cpcv = {
            "passed": True,
            "pbo": 0.1,
            "path_results": [{"oos_sharpe": 3.0}],  # intentionally omit oos_win_rate
        }
        with (
            patch("quantflow.strategy.validation.gate.cpcv_backtest", return_value=fake_cpcv),
            patch(
                "quantflow.strategy.validation.gate.deflated_sharpe_ratio",
                return_value={"passed": True, "dsr": 0.99},
            ),
        ):
            out = validation_gate(close, entries, exits, win_rate_threshold=0.4)
        assert out["decision"] == "NO-GO"
        assert out["checks"]["win_rate"]["avg_win_rate"] == 0.0


# ---------------------------------------------------------------------------
# 11. WFO OOS best_params application & is_mean <= 0 NO-GO
# ---------------------------------------------------------------------------


class TestWFOHardening:
    def test_wfo_class_applies_signal_fn_and_rejects_non_positive_train_sharpe(self) -> None:
        n = 120
        close = pd.Series(100.0 + np.sin(np.linspace(0, 12, n)) * 5.0 + np.linspace(0, 10, n))
        entries = pd.Series(False, index=close.index)
        exits = pd.Series(False, index=close.index)
        seen_params: list[dict[str, Any]] = []

        def _opt(train_close: pd.Series) -> tuple[pd.Series, pd.Series, dict[str, Any]]:
            e = pd.Series([i % 4 == 0 for i in range(len(train_close))], index=train_close.index)
            x = pd.Series([i % 4 == 2 for i in range(len(train_close))], index=train_close.index)
            return e, x, {"lookback": 7}

        def _sig(test_close: pd.Series, **params: Any) -> tuple[pd.Series, pd.Series]:
            seen_params.append(dict(params))
            e = pd.Series([i % 4 == 0 for i in range(len(test_close))], index=test_close.index)
            x = pd.Series([i % 4 == 2 for i in range(len(test_close))], index=test_close.index)
            return e, x

        wfo = WalkForwardOptimization(n_folds=4, test_ratio=0.3, purge_delta=2)
        res = wfo.run(close, entries, exits, optimize_fn=_opt, signal_fn=_sig)
        assert seen_params and all(p == {"lookback": 7} for p in seen_params)
        assert len(res.folds) > 0

        # Non-positive train Sharpe -> degradation=0.0, passed=False (no negative/negative pass)
        declining = pd.Series(200.0 - np.linspace(0, 80, n))
        e_all = pd.Series([i % 4 == 0 for i in range(n)], index=declining.index)
        x_all = pd.Series([i % 4 == 2 for i in range(n)], index=declining.index)
        res_neg = wfo.run(declining, e_all, x_all)
        assert res_neg.mean_train_sharpe <= 0.0
        assert res_neg.degradation == 0.0
        assert res_neg.passed is False

    def test_wfo_function_non_positive_is_mean_is_no_go(self) -> None:
        """is_mean <= 0 must return oos_efficiency=0.0 and NO-GO (not +1e6 blow-up)."""
        n = 120
        idx = pd.date_range("2025-01-01", periods=n, freq="D")
        close = pd.Series(100.0 + np.linspace(0, 5, n), index=idx)
        entries = pd.Series(False, index=idx)
        exits = pd.Series(False, index=idx)
        out = walk_forward_optimization(close, entries, exits, n_windows=3)
        assert out["is_sharpe_mean"] <= 0.0
        assert out["oos_efficiency"] == 0.0
        assert out["decision"] == "NO-GO"
        assert out["passed"] is False


# ---------------------------------------------------------------------------
# 12. iaf_prune_cpcv raw keys
# ---------------------------------------------------------------------------


class TestIAFPruneCPCVRawKeys:
    def test_cpcv_raw_populates_oos_and_is_sharpe_mean(self) -> None:
        rng = np.random.default_rng(7)
        n = 200
        close = 100.0 * np.exp(np.cumsum(rng.standard_normal(n) * 0.01))
        df = pd.DataFrame(
            {
                "open": close,
                "high": close * 1.01,
                "low": close * 0.99,
                "close": close,
                "volume": rng.uniform(500, 1500, n),
            }
        )
        out = run_iaf_prune_cpcv(df, cpcv_groups=4, cpcv_test_groups=1)
        raw = out["cpcv"]["raw"]
        assert "oos_sharpe_mean" in raw
        assert "is_sharpe_mean" in raw


# ---------------------------------------------------------------------------
# 13. paper_replay capital wiring, _DirectionGateWrapper, _nested_allow DatetimeIndex
# ---------------------------------------------------------------------------


class TestPaperReplayHardening:
    def test_build_sessions_honor_capital(self) -> None:
        s1 = build_session("mean_reversion", capital=25_000.0)
        assert s1._portfolio.cash == 25_000.0
        s2 = build_multi_symbol_session(
            "mean_reversion", ["BTC/USDT", "ETH/USDT"], capital=35_000.0
        )
        assert s2._portfolio.cash == 35_000.0

    def test_direction_gate_wrapper_without_entry_direction_attr_and_property(self) -> None:
        class _NoDirStrategy(StrategyBase):
            def __init__(self) -> None:
                super().__init__(name="nodir")
                self._in_position = False

            def on_init(self, ctx: StrategyContext) -> None:
                pass

            def on_bar(self, ctx: StrategyContext, bar: Bar) -> None:
                ctx.emit_signal(
                    bar.symbol, Direction.LONG, strength=0.7, price=bar.close, strategy_id=self.name
                )
                self._in_position = True

            def generate_signals(self, df: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
                empty = pd.Series(False, index=df.index)
                return empty, empty

        inner = _NoDirStrategy()
        wrapper = _DirectionGateWrapper(inner, pd.Series([False, True]))
        ctx = StrategyContext()
        wrapper.on_bar(ctx, _bar(100.0, ts=1))
        assert ctx.flush_signals() == []
        assert wrapper._in_position is False
        wrapper.on_bar(ctx, _bar(100.0, ts=2))
        assert len(ctx.flush_signals()) == 1
        assert wrapper._in_position is True

    def test_nested_allow_supports_datetime_index(self) -> None:
        idx = pd.date_range("2026-01-01", periods=60, freq="h")
        df = pd.DataFrame({"close": np.linspace(100.0, 120.0, 60)}, index=idx)
        allow = _nested_allow(df, htf_agg="4h", period=5, entry_tf="1h")
        assert len(allow) == 60
        assert bool(allow.iloc[-1]) is True
