"""W0-PR3 regression & branch-coverage tests for L4 risk, portfolio, exchange health, and engine."""

from __future__ import annotations

import math
from unittest.mock import AsyncMock, MagicMock, patch

import numpy as np
import pandas as pd
import pytest

from quantflow.common.config import AppConfig, DynamicBudgetConfig, RiskConfig
from quantflow.common.event_bus import EVENT_RISK, Event
from quantflow.common.models import (
    Bar,
    Direction,
    Order,
    OrderSide,
    OrderStatus,
    Portfolio,
    Position,
    Signal,
)
from quantflow.common.portfolio_governance import SleevePolicy, SleeveRegistry
from quantflow.execution.exchange_health import (
    DEFAULT_MIN_SAMPLES,
    RECOVERY_SUCCESS_STREAK,
    CircuitMode,
    ExchangeHealthMonitor,
)
from quantflow.signal.book_risk_budget import BookRiskBudget
from quantflow.signal.funding_risk_gate import REASON, evaluate_funding_risk
from quantflow.signal.optimizer import MeanVarianceOptimizer, RiskParityOptimizer
from quantflow.signal.portfolio import PendingEntry, PendingView, PortfolioManager
from quantflow.signal.position_sizer import PositionSizer
from quantflow.signal.risk_engine import RiskEngine
from quantflow.signal.risk_metrics import (
    bootstrap_cvar,
    conditional_var,
    sortino_ratio,
    value_at_risk,
)
from quantflow.strategy.base import StrategyBase, StrategyContext
from quantflow.trading.session import TradingSession


class _Clock:
    def __init__(self, t: float = 1000.0) -> None:
        self.t = t

    def __call__(self) -> float:
        return self.t

    def advance(self, dt: float) -> None:
        self.t += dt


class _FixedTotalPortfolio(Portfolio):
    """Portfolio with a fixed finite total_value to exercise per-position NaN/inf guards."""

    @property
    def total_value(self) -> float:
        return self.cash


# --------------------------------------------------------------------------- #
# 1. BookRiskBudget & FundingRiskGate non-finite fail-closed
# --------------------------------------------------------------------------- #


class TestW0PR3BookAndFundingFailClosed:
    @pytest.mark.parametrize(
        "field,bad",
        [
            ("equity", float("nan")),
            ("current_gross", float("inf")),
            ("current_net", float("-inf")),
            ("proposed_notional_delta", float("nan")),
            ("strategy_current_notional", float("inf")),
            ("sleeve_current_notional", float("nan")),
            ("current_drawdown", float("nan")),
        ],
    )
    def test_book_risk_budget_rejects_non_finite_inputs(self, field: str, bad: float) -> None:
        budget = BookRiskBudget()
        kwargs: dict[str, float] = {
            "equity": 100_000.0,
            "current_gross": 10_000.0,
            "current_net": 10_000.0,
            "proposed_notional_delta": 5_000.0,
            "strategy_current_notional": 10_000.0,
            "sleeve_current_notional": 10_000.0,
            "current_drawdown": -0.02,
        }
        kwargs[field] = bad
        res = budget.check(**kwargs)
        assert res["allowed"] is False
        assert res["reason"] == "non_finite_input"

    def test_funding_risk_gate_non_finite_rate_and_threshold(self) -> None:
        d_nan = evaluate_funding_risk(float("nan"), enabled=True, max_abs=0.001, symbol="BTC/USDT")
        assert d_nan.blocked is True
        assert d_nan.reason == f"{REASON}:non_finite_rate"

        d_inf_rate = evaluate_funding_risk(float("inf"), enabled=True, max_abs=0.001)
        assert d_inf_rate.blocked is True
        assert d_inf_rate.reason == f"{REASON}:non_finite_rate"

        d_inf_thr = evaluate_funding_risk(0.0001, enabled=True, max_abs=float("inf"))
        assert d_inf_thr.blocked is True
        assert d_inf_thr.reason == f"{REASON}:non_finite_rate"


# --------------------------------------------------------------------------- #
# 2. RiskEngine: SHORT gating, NaN/inf fail-closed, book/strategy pending, check order
# --------------------------------------------------------------------------- #


class TestW0PR3RiskEngine:
    def test_typed_sleeve_registry_mapping(self) -> None:
        registry = SleeveRegistry(
            {
                "overlay": SleevePolicy("overlay", 0.35, 0.35, 0.05),
                "beta": SleevePolicy("beta", 0.80, 0.80, 0.08),
            }
        )
        registry.bind("btc_overlay_alpha", "overlay")
        registry.bind("btc_beta_core", "beta")
        registry.bind("spot_hodl", "beta")
        engine = RiskEngine(RiskConfig(), sleeve_registry=registry)
        assert engine.resolve_sleeve("") is None
        assert engine.resolve_sleeve("btc_overlay_alpha") == "overlay"
        assert engine.resolve_sleeve("btc_beta_core") == "beta"
        assert engine.resolve_sleeve("spot_hodl") == "beta"
        assert engine.resolve_sleeve("trend_following") is None

    def test_non_finite_signal_rejected(self) -> None:
        engine = RiskEngine(RiskConfig())
        pf = Portfolio(cash=100_000.0)
        d1 = engine.check(Signal("BTC/USDT", Direction.LONG, 0.8, float("nan")), pf)
        assert not d1.passed and d1.reason == "non_finite_signal"
        d2 = engine.check(Signal("BTC/USDT", Direction.SHORT, float("inf"), 50_000.0), pf)
        assert not d2.passed and d2.reason == "non_finite_signal"

    def test_exchange_exposure_blocks_short_and_non_finite(self) -> None:
        engine = RiskEngine(RiskConfig(), exchange_exposure_limit_pct=0.10)
        pf = Portfolio(cash=100_000.0)
        pf.positions["BTC/USDT"] = Position(
            symbol="BTC/USDT",
            quantity=0.25,
            entry_price=50_000.0,
            current_price=50_000.0,
            strategy_id="trend_following",
        )
        # SHORT entry must also be blocked when exposure exceeds cap; FLAT passes.
        d_short = engine.check(Signal("ETH/USDT", Direction.SHORT, 0.8, 3_000.0), pf)
        assert not d_short.passed and d_short.reason == "exchange_exposure_exceeded"
        assert engine.check(Signal("BTC/USDT", Direction.FLAT, 0.5, 50_000.0), pf).passed

        # Non-finite portfolio total_value
        pf_nan = Portfolio(cash=float("nan"))
        d_pf = engine._check_exchange_exposure(
            Signal("BTC/USDT", Direction.LONG, 0.5, 100.0), pf_nan
        )
        assert not d_pf.passed and d_pf.reason == "non_finite_portfolio"

        # Non-finite position (real Portfolio triggers total_value=nan; fixed-total hits pos guard)
        pf_bad_pos = _FixedTotalPortfolio(cash=100_000.0)
        pf_bad_pos.positions["BTC/USDT"] = Position(
            symbol="BTC/USDT", quantity=float("nan"), entry_price=100.0, current_price=100.0
        )
        d_pos = engine._check_exchange_exposure(
            Signal("ETH/USDT", Direction.LONG, 0.5, 100.0), pf_bad_pos
        )
        assert not d_pos.passed and d_pos.reason == "non_finite_position"

        # Non-finite pending
        d_pend = engine._check_exchange_exposure(
            Signal("ETH/USDT", Direction.LONG, 0.5, 100.0),
            Portfolio(cash=100_000.0),
            PendingView(total=float("inf"), by_symbol={"ETH/USDT": float("inf")}, by_strategy={}),
        )
        assert not d_pend.passed and d_pend.reason == "non_finite_pending"

    def test_book_risk_budget_gates_short_aggregates_real_positions_and_pending(self) -> None:
        budget = BookRiskBudget(
            book_gross_limit=1.0,
            book_net_limit=1.0,
            strategy_limits={"btc_overlay": 0.25},
            factor_sleeve_limits={"overlay": 0.35, "beta": 0.80},
            kill_drawdown=0.20,
        )
        registry = SleeveRegistry(
            {
                "overlay": SleevePolicy("overlay", 0.35, 0.35, 0.05),
                "beta": SleevePolicy("beta", 0.80, 0.80, 0.08),
            }
        )
        registry.bind("btc_overlay", "overlay")
        registry.bind("btc_beta", "beta")
        engine = RiskEngine(RiskConfig(), book_risk_budget=budget, sleeve_registry=registry)

        # Held position + pending for same strategy/sleeve -> blocks SHORT entry on strategy share.
        pf = Portfolio(cash=100_000.0)
        pf.positions["BTC/USDT"] = Position(
            symbol="BTC/USDT",
            quantity=-0.3,
            entry_price=50_000.0,
            current_price=50_000.0,
            strategy_id="btc_overlay",
        )
        # Zero-price position skipped, plus another sleeve & empty strategy_id to cover false branches.
        pf.positions["ZERO/USDT"] = Position(
            symbol="ZERO/USDT",
            quantity=1.0,
            entry_price=10.0,
            current_price=0.0,
            strategy_id="btc_beta",
        )
        pf.positions["SOL/USDT"] = Position(
            symbol="SOL/USDT",
            quantity=10.0,
            entry_price=100.0,
            current_price=100.0,
            strategy_id="",
        )
        pending = PendingView(
            total=20_000.0,
            by_symbol={"ETH/USDT": 20_000.0},
            by_strategy={"btc_overlay": 15_000.0, "zero_strat": 0.0, "btc_beta": 5_000.0},
        )
        sig_short = Signal("ETH/USDT", Direction.SHORT, 0.1, 3_000.0, strategy_id="btc_overlay")
        d = engine._check_book_risk_budget(sig_short, pf, pending)
        assert not d.passed
        assert d.reason.startswith("book_risk_budget:")

        # FLAT bypasses book_risk_budget
        assert engine._check_book_risk_budget(
            Signal("BTC/USDT", Direction.FLAT, 1.0, 50_000.0, strategy_id="btc_overlay"),
            pf,
            pending,
        ).passed

        # Empty strategy_id & unknown sleeve pass when within limits (with both pos and pending)
        pf_small = Portfolio(cash=100_000.0)
        pf_small.positions["SOL/USDT"] = Position(
            symbol="SOL/USDT",
            quantity=1.0,
            entry_price=100.0,
            current_price=100.0,
            strategy_id="custom",
        )
        sig_custom = Signal("XRP/USDT", Direction.LONG, 0.05, 1.0, strategy_id="")
        assert engine._check_book_risk_budget(
            sig_custom,
            pf_small,
            PendingView(total=100.0, by_symbol={"XRP/USDT": 100.0}, by_strategy={"other": 100.0}),
        ).passed

        # Non-finite drawdown / equity
        pf_dd_nan = Portfolio(cash=100_000.0, current_drawdown=float("nan"))
        d_dd = engine._check_book_risk_budget(sig_short, pf_dd_nan)
        assert not d_dd.passed and d_dd.reason == "book_risk_budget:non_finite"

        # Non-finite position (fixed-total portfolio reaches per-position check)
        pf_pos_nan = _FixedTotalPortfolio(cash=100_000.0)
        pf_pos_nan.positions["BTC/USDT"] = Position(
            symbol="BTC/USDT", quantity=float("inf"), entry_price=1.0, current_price=1.0
        )
        d_pos = engine._check_book_risk_budget(sig_short, pf_pos_nan)
        assert not d_pos.passed and d_pos.reason == "book_risk_budget:non_finite"

        # Non-finite pending by_symbol and by_strategy
        d_psym = engine._check_book_risk_budget(
            sig_short,
            Portfolio(cash=100_000.0),
            PendingView(total=1.0, by_symbol={"ETH/USDT": float("nan")}, by_strategy={}),
        )
        assert not d_psym.passed and d_psym.reason == "book_risk_budget:non_finite"
        d_pstrat = engine._check_book_risk_budget(
            sig_short,
            Portfolio(cash=100_000.0),
            PendingView(total=1.0, by_symbol={"ETH/USDT": 1.0}, by_strategy={"t": float("inf")}),
        )
        assert not d_pstrat.passed and d_pstrat.reason == "book_risk_budget:non_finite"

    def test_position_limit_non_finite_guards(self) -> None:
        engine = RiskEngine(RiskConfig())
        sig = Signal("BTC/USDT", Direction.LONG, 0.8, 50_000.0)

        # Non-finite total_value
        d_tot = engine._check_position_limit(sig, Portfolio(cash=float("nan")))
        assert not d_tot.passed and d_tot.reason == "non_finite_portfolio"

        # Non-finite held position
        pf_bad = _FixedTotalPortfolio(cash=100_000.0)
        pf_bad.positions["BTC/USDT"] = Position(
            symbol="BTC/USDT", quantity=float("nan"), entry_price=1.0, current_price=1.0
        )
        d_pos = engine._check_position_limit(sig, pf_bad)
        assert not d_pos.passed and d_pos.reason == "non_finite_position"

        # Non-finite pending with existing position
        pf_ok = Portfolio(cash=100_000.0)
        pf_ok.positions["BTC/USDT"] = Position(
            symbol="BTC/USDT", quantity=0.1, entry_price=50_000.0, current_price=50_000.0
        )
        d_p1 = engine._check_position_limit(
            sig,
            pf_ok,
            PendingView(total=float("nan"), by_symbol={"BTC/USDT": float("nan")}, by_strategy={}),
        )
        assert not d_p1.passed and d_p1.reason == "non_finite_pending"

        # Non-finite pending without existing position
        d_p2 = engine._check_position_limit(
            sig,
            Portfolio(cash=100_000.0),
            PendingView(total=float("inf"), by_symbol={"BTC/USDT": float("inf")}, by_strategy={}),
        )
        assert not d_p2.passed and d_p2.reason == "non_finite_pending"

    def test_strategy_budget_includes_pending_and_non_finite_guards(self) -> None:
        engine = RiskEngine(
            RiskConfig(),
            strategy_risk_budgets={"trend": 0.20, "mean": 0.20},
        )
        sig = Signal("BTC/USDT", Direction.LONG, 0.8, 50_000.0, strategy_id="trend")

        # Pending exposure alone breaches 20% budget (25k / 100k >= 20%)
        pending = PendingView(
            total=25_000.0,
            by_symbol={"ETH/USDT": 25_000.0},
            by_strategy={
                "trend,other": 25_000.0,
                "zero_s": 0.0,
                "unrelated": 5_000.0,
            },
        )
        d = engine._check_strategy_budget(sig, Portfolio(cash=100_000.0), pending)
        assert not d.passed and d.reason == "strategy_budget"

        # Non-finite total_value
        d_tot = engine._check_strategy_budget(sig, Portfolio(cash=float("inf")))
        assert not d_tot.passed and d_tot.reason == "non_finite_portfolio"

        # Non-finite position
        pf_bad = _FixedTotalPortfolio(cash=100_000.0)
        pf_bad.positions["ETH/USDT"] = Position(
            symbol="ETH/USDT",
            quantity=float("nan"),
            entry_price=100.0,
            current_price=100.0,
            strategy_id="trend",
        )
        d_pos = engine._check_strategy_budget(sig, pf_bad)
        assert not d_pos.passed and d_pos.reason == "non_finite_position"

        # Non-finite pending
        d_pend = engine._check_strategy_budget(
            sig,
            Portfolio(cash=100_000.0),
            PendingView(total=1.0, by_symbol={}, by_strategy={"trend": float("nan")}),
        )
        assert not d_pend.passed and d_pend.reason == "non_finite_pending"

    def test_var_check_runs_before_strategy_budget_for_first_check_cvar_scaling(self) -> None:
        """W0-PR3: _check_var populates _var_cache_cvar before _check_strategy_budget runs."""
        cfg = RiskConfig(cvar_limit=-0.10)  # loose enough not to trip var_breach directly
        dyn = DynamicBudgetConfig(
            enabled=True,
            min_samples=10,
            target_vol_pct=10.0,  # high target so vol scale = 1.0
            var_scaling=True,
            max_scale=4.0,
        )
        engine = RiskEngine(
            cfg,
            strategy_risk_budgets={"trend": 0.30},
            dynamic_budget=dyn,
        )
        for i in range(30):
            engine.add_return(-0.08 if i < 2 else 0.005)
        assert engine._var_cache_len == -1
        pf = Portfolio(cash=100_000.0)
        res = engine.check(
            Signal("BTC/USDT", Direction.LONG, 0.5, 50_000.0, strategy_id="trend"), pf
        )
        assert res.passed is True
        assert engine._var_cache_len == 30

    def test_scale_budget_pct_non_finite_returns_fail_closed(self) -> None:
        dyn = DynamicBudgetConfig(enabled=True, min_samples=5, max_scale=4.0)
        engine = RiskEngine(RiskConfig(), dynamic_budget=dyn)
        for v in [0.01, -0.01, float("nan"), 0.02, -0.02]:
            engine.add_return(v)
        assert engine._scale_budget_pct("trend", 0.40) == pytest.approx(0.10)

    def test_daily_weekly_drawdown_var_non_finite_fail_closed(self) -> None:
        engine = RiskEngine(RiskConfig())
        sig = Signal("BTC/USDT", Direction.LONG, 0.5, 50_000.0)

        # daily_loss: total=nan -> fail-closed; baseline=nan -> pass; baseline=inf -> fail-closed
        d_tot = engine._check_daily_loss(
            sig, Portfolio(cash=float("nan"), daily_baseline=100_000.0)
        )
        assert not d_tot.passed and d_tot.reason == "daily_loss_non_finite"
        assert engine._check_daily_loss(
            sig, Portfolio(cash=100_000.0, daily_baseline=float("nan"))
        ).passed
        d_base = engine._check_daily_loss(
            sig, Portfolio(cash=100_000.0, daily_baseline=float("inf"))
        )
        assert not d_base.passed and d_base.reason == "daily_loss_non_finite"

        # weekly_loss: nan -> fail-closed
        engine.set_weekly_pnl(float("nan"))
        d_wk = engine._check_weekly_loss(sig, Portfolio(cash=100_000.0))
        assert not d_wk.passed and d_wk.reason == "weekly_loss_non_finite"

        # drawdown: nan -> fail-closed
        d_dd = engine._check_drawdown(sig, Portfolio(cash=100_000.0, current_drawdown=float("nan")))
        assert not d_dd.passed and d_dd.reason == "drawdown_non_finite"

        # var: 30 returns with NaN -> fail-closed
        for _ in range(29):
            engine.add_return(0.001)
        engine.add_return(float("nan"))
        d_var = engine._check_var(sig, Portfolio(cash=100_000.0))
        assert not d_var.passed and d_var.reason == "var_non_finite"


# --------------------------------------------------------------------------- #
# 3. PortfolioManager, PositionSizer, Optimizer, RiskMetrics
# --------------------------------------------------------------------------- #


class TestW0PR3PortfolioSizerOptimizerMetrics:
    def test_portfolio_rekey_pending_all_branches_and_mtm_drawdown(self) -> None:
        pm = PortfolioManager(initial_capital=100_000.0)
        pm.reserve("local-1", "BTC/USDT", 10_000.0, strategy_id="trend")
        # Empty new_id & same id are no-ops
        pm.rekey_pending("local-1", "")
        pm.rekey_pending("local-1", "local-1")
        assert "local-1" in pm._pending
        # Missing old_id is a no-op
        pm.rekey_pending("missing", "ex-99")
        assert "ex-99" not in pm._pending
        # Valid rekey moves reservation
        pm.rekey_pending("local-1", "ex-1")
        assert "local-1" not in pm._pending
        assert pm._pending["ex-1"].notional == pytest.approx(10_000.0)

        # Legacy PendingEntry without original_notional falls back to entry.notional
        pm._pending["legacy"] = PendingEntry(
            symbol="ETH/USDT", notional=200.0, strategy_id="trend", reserved_at_ms=0
        )
        pm.partial_confirm("legacy", 50.0)
        assert pm._pending["legacy"].notional == pytest.approx(150.0)

        # update_market_prices refreshes drawdown & total_unrealized_pnl / symbol_allocation
        pm.update_position("BTC/USDT", 1.0, 50_000.0)
        pm.update_market_prices({"BTC/USDT": 40_000.0})
        assert pm.current_drawdown == pytest.approx(-0.10)
        assert pm.total_unrealized_pnl() == pytest.approx(-10_000.0)
        pm.set_allocation({"trend": 0.5})
        pm.set_symbol_allocation({"BTC/USDT": 0.8})
        assert pm.symbol_allocation == {"BTC/USDT": 0.8}
        assert pm.get_allocation_for_signal("trend", "BTC/USDT") == pytest.approx(0.4)

    def test_position_sizer_non_finite_guards(self) -> None:
        sizer = PositionSizer()
        pf = Portfolio(cash=100_000.0)
        sig = Signal("BTC/USDT", Direction.LONG, 0.8, 50_000.0)
        assert sizer.size(sig, Portfolio(cash=float("nan"))) == 0.0
        assert sizer.size(Signal("BTC/USDT", Direction.LONG, float("nan"), 50_000.0), pf) == 0.0
        assert sizer.size(sig, pf, allocation=float("inf")) == 0.0
        assert sizer.size(sig, pf, reference_multiplier=float("nan")) == 0.0
        assert sizer.size(sig, pf, win_rate=float("nan")) == 0.0
        assert sizer.size(sig, pf, win_loss_ratio=float("inf")) == 0.0

        pf_bad_pos = _FixedTotalPortfolio(cash=100_000.0)
        pf_bad_pos.positions["BTC/USDT"] = Position(
            symbol="BTC/USDT", quantity=float("nan"), entry_price=50_000.0, current_price=50_000.0
        )
        assert sizer.size(sig, pf_bad_pos) == 0.0

        # _realized_vol filters +/-inf cleanly
        vol_sizer = PositionSizer(vol_target_pct=0.20, vol_window=5)
        for v in [0.01, -0.02, float("inf"), 0.015, -0.01, 0.02]:
            vol_sizer.add_return(v)
        vol = vol_sizer._realized_vol()
        assert vol is not None and math.isfinite(vol) and vol > 0

    def test_optimizers_filter_inf_and_align_tail(self) -> None:
        rng = np.random.default_rng(7)
        a = [float(x) for x in rng.normal(0.0, 0.01, 40)] + [float("inf"), float("-inf")]
        b = [float(x) for x in rng.normal(0.0, 0.02, 35)]

        rp = RiskParityOptimizer(min_samples=30).compute({"a": a, "b": b})
        assert math.isclose(sum(rp.values()), 1.0)
        assert rp["a"] > rp["b"]

        mv = MeanVarianceOptimizer(min_samples=30).compute({"a": a, "b": b})
        assert math.isclose(sum(mv.values()), 1.0)
        assert all(math.isfinite(w) for w in mv.values())

    def test_risk_metrics_unified_cvar_sign_and_sortino_target_downside(self) -> None:
        rng = np.random.default_rng(99)
        r = pd.Series(rng.normal(0.001, 0.02, 500))
        var = value_at_risk(r)
        cvar = conditional_var(r)
        boot = bootstrap_cvar(r, n_bootstrap=100, seed=5)
        assert cvar <= var < 0
        assert boot["point"] == pytest.approx(cvar)
        assert boot["ci_low"] <= boot["ci_high"] < 0

        # True target downside deviation for constant negative returns & single downside point
        s_const = sortino_ratio(pd.Series([-0.01, -0.01, -0.01]), periods_per_year=365)
        assert s_const == pytest.approx(-math.sqrt(365))
        s_single_neg = sortino_ratio(
            pd.Series([0.02, 0.02, -0.01, float("inf")]), periods_per_year=365
        )
        assert math.isfinite(s_single_neg) and s_single_neg > 0


# --------------------------------------------------------------------------- #
# 4. ExchangeHealthMonitor: min_samples, cancel-only mode, probe_half_open, no KillSwitch
# --------------------------------------------------------------------------- #


class TestW0PR3ExchangeHealthAndSession:
    def test_min_samples_prevents_isolated_error_false_trip(self) -> None:
        clock = _Clock()
        mon = ExchangeHealthMonitor(clock=clock)
        assert DEFAULT_MIN_SAMPLES == 5
        for _ in range(DEFAULT_MIN_SAMPLES - 1):
            mon.record_api_error("500")
            clock.advance(1)
        assert mon.circuit_open() is False
        assert mon.mode == CircuitMode.NORMAL
        # 5th error meets min_samples and trips into cancel_only
        mon.record_api_error("500")
        assert mon.circuit_open() is True
        assert mon.mode == CircuitMode.CANCEL_ONLY
        assert mon.snapshot()["mode"] == "cancel_only"
        assert mon.snapshot()["min_samples"] == DEFAULT_MIN_SAMPLES

    @pytest.mark.asyncio
    async def test_probe_half_open_lifecycle(self) -> None:
        clock = _Clock()
        mon = ExchangeHealthMonitor(cooldown_seconds=60.0, clock=clock)
        # Already healthy -> returns True immediately
        assert await mon.probe_half_open() is True

        for _ in range(5):
            mon.record_api_error("500")
        assert mon.mode == CircuitMode.CANCEL_ONLY
        # Still inside cooldown -> returns False
        assert await mon.probe_half_open() is False

        # Past cooldown -> half_open
        clock.advance(61.0)
        assert mon.is_half_open is True
        assert mon.mode == CircuitMode.HALF_OPEN
        # No probe_fn configured -> returns False
        assert await mon.probe_half_open() is False

        # Failing probe re-anchors cooldown and returns False
        async def _bad_probe() -> None:
            raise RuntimeError("api_key=supersecret timeout")

        assert await mon.probe_half_open(_bad_probe) is False
        assert mon.is_half_open is False
        assert mon.mode == CircuitMode.CANCEL_ONLY

        # Advance past re-anchored cooldown and run 3 successful probes -> closes breaker
        clock.advance(61.0)
        ok_probe = AsyncMock(return_value=1234567890)
        for _ in range(RECOVERY_SUCCESS_STREAK):
            assert await mon.probe_half_open(ok_probe) is True
        assert mon.circuit_open() is False
        assert mon.mode == CircuitMode.NORMAL
        assert ok_probe.await_count == RECOVERY_SUCCESS_STREAK

    def test_exchange_circuit_open_does_not_trigger_kill_switch(self) -> None:
        cfg = AppConfig()
        session = TradingSession(cfg, [])
        kill = MagicMock()
        kill.is_active = False
        kill.activate = AsyncMock()
        session._kill_switch = kill

        # Emit the exact EVENT_RISK payload produced by ExchangeHealthMonitor._trip()
        session._on_risk_event(
            Event(
                type=EVENT_RISK,
                data={
                    "type": "exchange_circuit_open",
                    "severity": "critical",
                    "mode": "cancel_only",
                    "reason": "error_rate",
                },
            )
        )
        kill.activate.assert_not_called()

    @pytest.mark.asyncio
    async def test_session_on_bar_isolates_failing_strategy(self) -> None:
        class _BoomStrategy(StrategyBase):
            def on_bar(self, ctx: StrategyContext, bar: Bar) -> None:
                ctx.emit_signal(bar.symbol, Direction.LONG, 0.5, bar.close, strategy_id=self.name)
                raise RuntimeError("boom api_key=sk_live_abcdefgh12345678")

            def generate_signals(self, df: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
                empty = pd.Series(False, index=df.index)
                return empty, empty

        class _HealthyStrategy(StrategyBase):
            def on_bar(self, ctx: StrategyContext, bar: Bar) -> None:
                ctx.emit_signal(bar.symbol, Direction.LONG, 0.8, bar.close, strategy_id=self.name)

            def generate_signals(self, df: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
                empty = pd.Series(False, index=df.index)
                return empty, empty

        session = TradingSession(
            AppConfig(), [_BoomStrategy(name="boom_strat"), _HealthyStrategy(name="healthy_strat")]
        )
        with (
            patch.object(session._execution, "start", new_callable=AsyncMock),
        ):
            await session.start(mode="paper")
        processed: list[Signal] = []

        async def _capture(sig: Signal) -> None:
            processed.append(sig)

        session._process_signal = _capture  # type: ignore[method-assign]
        bar = Bar(
            symbol="BTC/USDT",
            timestamp=1_700_000_000_000,
            open=100.0,
            high=101.0,
            low=99.0,
            close=100.0,
            volume=10.0,
        )
        await session.on_bar(bar)
        session._running = False
        # Failing strategy's partial signal was flushed/dropped; sibling still ran.
        assert len(processed) == 1
        assert processed[0].strategy_id == "healthy_strat"

    @pytest.mark.asyncio
    async def test_process_signal_rekeys_pending_to_exchange_order_id(self) -> None:
        session = TradingSession(AppConfig(), [])
        session._portfolio.set_allocation({"trend": 1.0})

        submitted_reqs: list[object] = []

        async def _submit(req: object) -> Order:
            submitted_reqs.append(req)
            return Order(
                order_id="exch-777",
                symbol="BTC/USDT",
                side=OrderSide.BUY,
                order_type="limit",
                quantity=0.1,
                price=50_000.0,
                status=OrderStatus.SUBMITTED,
                strategy_id="trend",
            )

        session._execution.submit_order = _submit  # type: ignore[method-assign]
        sig = Signal("BTC/USDT", Direction.LONG, 0.8, 50_000.0, strategy_id="trend")
        await session._process_signal(sig)

        # client_order_id was forwarded & pending ledger was rekeyed to exchange order_id
        assert len(submitted_reqs) == 1
        req = submitted_reqs[0]
        assert getattr(req, "client_order_id", "") != ""
        assert "exch-777" in session._portfolio._pending
        # Timeout handler releasing by exchange_id clears pending cleanly (0 leak)
        session._portfolio.release("exch-777")
        assert session._portfolio.total_pending_exposure == 0.0

        # When gateway echoes client_order_id unchanged, no rekey is needed
        async def _submit_same_id(req: object) -> Order:
            cid = str(getattr(req, "client_order_id", ""))
            return Order(
                order_id=cid,
                symbol="BTC/USDT",
                side=OrderSide.BUY,
                order_type="limit",
                quantity=0.1,
                price=50_000.0,
                status=OrderStatus.SUBMITTED,
                strategy_id="trend",
            )

        session._execution.submit_order = _submit_same_id  # type: ignore[method-assign]
        await session._process_signal(sig)
        assert len(session._portfolio._pending) == 1
        only_key = next(iter(session._portfolio._pending))
        session._portfolio.release(only_key)
        assert session._portfolio.total_pending_exposure == 0.0
