"""W2-PR1 golden tests: MtM backtest, funding accrual, conservative PaperGateway, and Perold 4-component IS."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd
import pytest

from quantflow.common.config import AppConfig
from quantflow.common.models import Order, OrderSide, OrderStatus
from quantflow.common.monitoring_sink import NullMonitoringSink
from quantflow.common.tca_models import (
    ImplementationShortfallReport,
    ISDiagnosticBand,
    OrderExecutionSample,
)
from quantflow.execution.paper_gateway import PaperGateway
from quantflow.monitoring import metrics as metrics_mod
from quantflow.monitoring.sink import DefaultMonitoringSink
from quantflow.strategy.research.backtest import BacktestEngine, FillTiming
from quantflow.strategy.research.tca_is import (
    classify_is_band,
    compute_implementation_shortfall,
)
from quantflow.strategy.validation.cost_fidelity import (
    CostFidelityError,
    attach_cost_fidelity,
    extract_implementation_shortfall,
    require_implementation_shortfall,
)
from quantflow.trading.replay import aggregate, build_session


class TestPeroldImplementationShortfall:
    def test_exact_4_component_identity_buy_and_sell(self) -> None:
        """Exact Perold algebraic identity: IS = R_paper - R_realized = Explicit + Delay + Impact + Opportunity."""
        buy_sample = OrderExecutionSample(
            symbol="BTC/USDT",
            side="buy",
            decision_price=100.0,
            arrival_price=101.0,
            exec_price=102.0,
            benchmark_close_price=110.0,
            target_qty=10.0,
            filled_qty=6.0,
            explicit_fee=6.12,
        )
        sell_sample = OrderExecutionSample(
            symbol="BTC/USDT",
            side="sell",
            decision_price=100.0,
            arrival_price=99.0,
            exec_price=98.5,
            benchmark_close_price=90.0,
            target_qty=10.0,
            filled_qty=0.0,  # fully missed -> 100% opportunity cost
            explicit_fee=0.0,
        )
        sink = DefaultMonitoringSink()
        rep = compute_implementation_shortfall(
            [buy_sample, sell_sample],
            symbol="BTC/USDT",
            monitoring_sink=sink,
        )
        assert isinstance(rep, ImplementationShortfallReport)
        assert rep.n_orders == 2
        assert rep.total_target_notional == pytest.approx(2000.0)
        assert rep.fill_rate == pytest.approx(0.3)

        # Manual Perold check:
        # Buy: R_paper = +10*(110-100)=100; R_real = +6*(110-102)-6.12=41.88 -> IS=58.12
        #   explicit=6.12, delay=+6*(101-100)=6, impact=+6*(102-101)=6, opp=+4*(110-100)=40 -> sum=58.12
        # Sell: R_paper = -10*(90-100)=100; R_real = 0 -> IS=100
        #   explicit=0, delay=0, impact=0, opp=-10*(90-100)=100 -> sum=100
        scale = 10_000.0 / 2000.0
        assert rep.explicit_cost_bps == pytest.approx(6.12 * scale)
        assert rep.delay_cost_bps == pytest.approx(6.0 * scale)
        assert rep.market_impact_bps == pytest.approx(6.0 * scale)
        assert rep.opportunity_cost_bps == pytest.approx(140.0 * scale)
        assert rep.total_is_bps == pytest.approx(
            rep.explicit_cost_bps
            + rep.delay_cost_bps
            + rep.market_impact_bps
            + rep.opportunity_cost_bps
        )
        assert rep.paper_alpha_bps == pytest.approx(200.0 * scale)
        assert rep.is_share_of_alpha == pytest.approx(158.12 / 200.0)
        assert rep.diagnostic_band == ISDiagnosticBand.STOP_SIGNAL_RESEARCH
        assert rep.blocks_live_promotion is True
        assert rep.to_dict()["diagnostic_band"] == "stop_signal_research"

        # Prometheus gauge updated via DefaultMonitoringSink.record_is_bps
        assert metrics_mod.IMPLEMENTATION_SHORTFALL_BPS.labels(
            symbol="BTC/USDT", component="total"
        )._value.get() == pytest.approx(rep.total_is_bps)

    def test_diagnostic_bands_and_empty_and_zero_alpha(self) -> None:
        assert classify_is_band(0.10) == ISDiagnosticBand.EXCELLENT
        assert classify_is_band(0.25) == ISDiagnosticBand.TUNE_EXECUTION
        assert classify_is_band(0.50) == ISDiagnosticBand.TUNE_EXECUTION
        assert classify_is_band(0.51) == ISDiagnosticBand.STOP_SIGNAL_RESEARCH

        null_sink = NullMonitoringSink()
        empty = compute_implementation_shortfall([], symbol="ETH/USDT", monitoring_sink=null_sink)
        assert empty.n_orders == 0
        assert empty.diagnostic_band == ISDiagnosticBand.INSUFFICIENT_SAMPLE
        assert empty.blocks_live_promotion is True

        # Non-positive alpha with positive IS -> share=1.0 -> STOP_SIGNAL_RESEARCH
        losing = OrderExecutionSample(
            symbol="ETH/USDT",
            side="long",
            decision_price=100.0,
            arrival_price=100.0,
            exec_price=100.5,
            benchmark_close_price=99.0,
            target_qty=1.0,
            filled_qty=1.0,
            explicit_fee=0.1,
        )
        rep_neg = compute_implementation_shortfall([losing], symbol="ETH/USDT")
        assert rep_neg.is_share_of_alpha == 1.0
        assert rep_neg.blocks_live_promotion is True

        # Non-positive alpha with non-positive IS (price improvement) -> share=0.0
        improved = OrderExecutionSample(
            symbol="ETH/USDT",
            side="short",
            decision_price=100.0,
            arrival_price=100.0,
            exec_price=101.0,
            benchmark_close_price=101.0,
            target_qty=1.0,
            filled_qty=1.0,
            explicit_fee=0.0,
        )
        rep_imp = compute_implementation_shortfall([improved], symbol="ETH/USDT")
        assert rep_imp.is_share_of_alpha == 0.0
        assert rep_imp.diagnostic_band == ISDiagnosticBand.EXCELLENT

    def test_validation_rejects_bad_samples(self) -> None:
        base: dict[str, Any] = dict(
            symbol="BTC/USDT",
            side="buy",
            decision_price=100.0,
            arrival_price=100.0,
            exec_price=100.0,
            benchmark_close_price=100.0,
            target_qty=1.0,
            filled_qty=1.0,
            explicit_fee=0.0,
        )
        with pytest.raises(ValueError, match="Unsupported side"):
            compute_implementation_shortfall([OrderExecutionSample(**{**base, "side": "flat"})])
        with pytest.raises(ValueError, match="decision_price"):
            compute_implementation_shortfall(
                [OrderExecutionSample(**{**base, "decision_price": 0.0})]
            )
        with pytest.raises(ValueError, match="target_qty"):
            compute_implementation_shortfall([OrderExecutionSample(**{**base, "target_qty": -1.0})])
        with pytest.raises(ValueError, match="filled_qty must be finite"):
            compute_implementation_shortfall([OrderExecutionSample(**{**base, "filled_qty": -0.1})])
        with pytest.raises(ValueError, match="cannot exceed target_qty"):
            compute_implementation_shortfall([OrderExecutionSample(**{**base, "filled_qty": 2.0})])
        with pytest.raises(ValueError, match="exec_price"):
            compute_implementation_shortfall([OrderExecutionSample(**{**base, "exec_price": 0.0})])
        with pytest.raises(ValueError, match="explicit_fee"):
            compute_implementation_shortfall(
                [OrderExecutionSample(**{**base, "explicit_fee": math.nan})]
            )


class TestBacktestEngineW2PR1Fidelity:
    def test_bar_by_bar_mtm_and_next_open_and_funding_accrual(self) -> None:
        dates = pd.date_range("2024-01-01", periods=6, freq="D")
        open_p = pd.Series([100.0, 100.5, 102.0, 105.0, 104.0, 103.0], index=dates)
        close_p = pd.Series([100.0, 102.0, 106.0, 103.0, 103.0, 102.0], index=dates)
        entries = pd.Series([True, False, False, False, False, False], index=dates)
        exits = pd.Series([False, False, False, False, True, False], index=dates)
        funding = pd.Series([0.0, 0.0, 0.01, 0.01, 0.0, 0.0], index=dates)

        engine = BacktestEngine()
        res_no_fund = engine.run_backtest(
            close_p,
            entries,
            exits,
            initial_capital=10_000.0,
            fee=0.0,
            open_prices=open_p,
            fill_timing=FillTiming.NEXT_OPEN,
            compute_is=True,
        )
        # Bar 1 enters at open[1]=100.5 and marks to close[1]=102.0 -> > 10,000 immediately!
        assert res_no_fund.equity_curve.iloc[1] == pytest.approx(10_000.0 * (102.0 / 100.5))
        # Bar 2 marks to close[2]=106.0 -> peak; Bar 3 marks to 103.0 -> intraday MtM drawdown!
        assert res_no_fund.equity_curve.iloc[2] > res_no_fund.equity_curve.iloc[3]
        assert res_no_fund.max_drawdown < 0.0
        assert res_no_fund.is_report is not None
        assert res_no_fund.is_report.n_orders == 2

        # With positive funding, LONG pays funding so final capital is strictly lower
        res_fund = engine.run_backtest(
            close_p,
            entries,
            exits,
            initial_capital=10_000.0,
            fee=0.0,
            open_prices=open_p,
            funding_rates=funding,
        )
        assert res_fund.total_funding_pnl < 0.0
        assert res_fund.final_capital < res_no_fund.final_capital

        # SHORT receives positive funding
        res_short_fund = engine.run_backtest(
            close_p,
            entries,
            exits,
            initial_capital=10_000.0,
            fee=0.0,
            direction=-1,
            funding_rates=funding,
            compute_is=True,
        )
        assert res_short_fund.total_funding_pnl > 0.0

    def test_short_liquidation_floor_at_zero_and_sign_preserving_calmar(self) -> None:
        dates = pd.date_range("2024-01-01", periods=5, freq="D")
        # Price triples after short entry at bar 1 (100 -> 300): SHORT liquidates at 0.0!
        close = pd.Series([100.0, 100.0, 250.0, 300.0, 300.0], index=dates)
        entries = pd.Series([True, False, False, False, False], index=dates)
        exits = pd.Series([False, False, False, True, False], index=dates)

        engine = BacktestEngine()
        res = engine.run_backtest(close, entries, exits, direction=-1, fee=0.0)
        assert (res.equity_curve >= 0.0).all()
        assert res.final_capital == 0.0
        assert res.total_return == pytest.approx(-1.0)
        assert res.calmar_ratio < 0.0
        assert res.trade_returns == [-1.0]

    def test_direction_zero_and_negative_numeric_entries_produce_no_trade(self) -> None:
        dates = pd.date_range("2024-01-01", periods=5, freq="D")
        close = pd.Series([100.0, 105.0, 110.0, 115.0, 120.0], index=dates)
        # Numeric entries with -1 must NOT coerce to True / open LONG!
        neg_entries = pd.Series([-1, -1, 0, 0, 0], index=dates)
        exits = pd.Series([0, 0, 0, 1, 0], index=dates)

        engine = BacktestEngine()
        res_neg = engine.run_backtest(close, neg_entries, exits)
        assert res_neg.num_trades == 0

        # Neutral direction=0 produces no trades even with True entries
        pos_entries = pd.Series([True, False, False, False, False], index=dates)
        res_zero = engine.run_backtest(close, pos_entries, exits, direction=0)
        assert res_zero.num_trades == 0

        # Empty input with compute_is=True
        empty_res = engine.run_backtest(
            pd.Series(dtype=float), pd.Series(dtype=bool), pd.Series(dtype=bool), compute_is=True
        )
        assert empty_res.is_report is not None and empty_res.is_report.n_orders == 0

    def test_same_close_timing_participation_cap_and_sha256_sweep(self) -> None:
        dates = pd.date_range("2024-01-01", periods=5, freq="D")
        close = pd.Series([100.0, 110.0, 120.0, 130.0, 140.0], index=dates)
        entries = pd.Series([True, False, False, False, False], index=dates)
        exits = pd.Series([False, False, True, False, False], index=dates)
        # Bar 0 has 0 volume (skipped); bar 1 has tiny volume (capped by participation rate)
        vols = pd.Series([0.0, 10.0, 1000.0, 1000.0, 1000.0], index=dates)

        engine = BacktestEngine()
        with pytest.raises(ValueError, match="max_participation_rate"):
            engine.run_backtest(close, entries, exits, max_participation_rate=0.0)

        # SAME_CLOSE with 0 volume on bar 0 -> participation cap 0 -> skipped!
        res_zero_vol = engine.run_backtest(
            close,
            entries,
            exits,
            fill_timing=FillTiming.SAME_CLOSE,
            volumes=vols,
            max_participation_rate=0.10,
        )
        assert res_zero_vol.num_trades == 0

        # NEXT_OPEN enters at bar 1 where volume=10 * 110 * 0.10 = 110 notional (vs 10,000 cash)
        res_capped = engine.run_backtest(
            close,
            entries,
            exits,
            initial_capital=10_000.0,
            fee=0.0,
            slippage=0.001,
            volumes=vols,
            max_participation_rate=0.10,
            compute_is=True,
        )
        assert res_capped.num_trades == 1
        assert res_capped.is_report is not None
        assert res_capped.is_report.fill_rate < 0.05

        # SHA-256 sweep keys are deterministic and handle non-hashable param values (lists/dicts)
        combos = [{"levels": [1, 2], "tag": "a"}, {"levels": [3, 4], "tag": "b"}]
        r1 = engine.parameter_sweep(close, combos, lambda c, **kw: (entries, exits))
        r2 = engine.parameter_sweep(close, combos, lambda c, **kw: (entries, exits))
        assert [r.strategy_id for r in r1] == [r.strategy_id for r in r2]
        assert all(r.strategy_id.startswith("sweep_") and len(r.strategy_id) == 18 for r in r1)

        # Target-downside deviation Sortino
        mixed = pd.Series([0.02, -0.01, 0.03, -0.02, 0.01])
        sortino = BacktestEngine._calc_sortino(mixed, periods_per_year=365.0)
        expected_dd = math.sqrt(np.mean(np.minimum(mixed.to_numpy(), 0.0) ** 2))
        assert sortino == pytest.approx(mixed.mean() / expected_dd * math.sqrt(365.0))


class TestConservativePaperGatewayW2PR1:
    @pytest.mark.asyncio
    async def test_reduce_only_rejects_same_direction_long_and_short(self) -> None:
        gw = PaperGateway({"slippage": 0.0})
        await gw.connect()
        await gw.send_order(Order("1", "BTC/USDT", OrderSide.BUY, "market", 1.0, price=100.0))
        same_long = Order(
            "2", "BTC/USDT", OrderSide.BUY, "market", 0.5, price=100.0, params={"reduceOnly": True}
        )
        await gw.send_order(same_long)
        assert same_long.status == OrderStatus.REJECTED

        # Flip to short, then try reduceOnly SELL -> REJECTED
        await gw.send_order(Order("3", "BTC/USDT", OrderSide.SELL, "market", 2.0, price=100.0))
        same_short = Order(
            "4", "BTC/USDT", OrderSide.SELL, "market", 0.5, price=100.0, params={"reduceOnly": True}
        )
        await gw.send_order(same_short)
        assert same_short.status == OrderStatus.REJECTED

    @pytest.mark.asyncio
    async def test_limit_order_resting_trigger_maker_fee_partial_and_cancel(self) -> None:
        gw = PaperGateway({"slippage": 0.0, "maker_fee": 0.0005, "taker_fee": 0.002})
        await gw.connect()
        gw.update_market_price("BTC/USDT", 100.0)

        # BUY limit below market (95 < 100) rests ACCEPTED, not filled!
        buy_rest = Order("", "BTC/USDT", OrderSide.BUY, "limit", 2.0, price=95.0)
        oid1 = await gw.send_order(buy_rest)
        assert buy_rest.status == OrderStatus.ACCEPTED
        assert buy_rest.filled_quantity == 0.0
        assert await gw.query_positions() == []
        open_orders = await gw.query_open_orders("BTC/USDT")
        assert len(open_orders) == 1 and open_orders[0].id == oid1
        assert await gw.query_open_orders("ETH/USDT") == []
        assert len(await gw.query_open_orders("")) == 1

        # SELL limit above market (105 > 100) also rests ACCEPTED
        sell_rest = Order("", "BTC/USDT", OrderSide.SELL, "limit", 1.0, price=105.0)
        oid2 = await gw.send_order(sell_rest)
        assert sell_rest.status == OrderStatus.ACCEPTED
        assert len(await gw.query_open_orders("BTC/USDT")) == 2

        # Price drops to 94 -> buy_rest matches at 94.0 with maker_fee; sell_rest stays open
        matched = gw.match_open_orders("BTC/USDT", 94.0)
        assert len(matched) == 1 and matched[0].order_id == oid1
        assert buy_rest.status == OrderStatus.FILLED
        assert buy_rest.filled_price == pytest.approx(94.0)
        assert buy_rest.fee == pytest.approx(2.0 * 94.0 * 0.0005)
        assert gw._positions["BTC/USDT"].quantity == pytest.approx(2.0)

        # Unrelated symbol / non-matching price
        assert gw.match_open_orders("ETH/USDT", 90.0) == []

        # Cancel resting sell_rest
        await gw.cancel_order(oid2, "BTC/USDT")
        assert sell_rest.status == OrderStatus.CANCELLED
        assert await gw.query_open_orders("BTC/USDT") == []

        # Limit order without explicit price uses market reference (and rejects if none)
        lim_no_px = Order("", "BTC/USDT", OrderSide.SELL, "limit", 1.0, price=None)
        await gw.send_order(lim_no_px)
        assert lim_no_px.status == OrderStatus.FILLED
        assert lim_no_px.fee == pytest.approx(1.0 * 94.0 * 0.0005)

        lim_no_mkt = Order("", "SOL/USDT", OrderSide.BUY, "limit", 1.0, price=None)
        await gw.send_order(lim_no_mkt)
        assert lim_no_mkt.status == OrderStatus.REJECTED

        # Marketable limit with BBO fills at touch (maker_fee)
        gw_bbo = PaperGateway(
            {"orderbook_fill_enabled": True, "maker_fee": 0.0005, "partial_fill_ratio": 0.5}
        )
        gw_bbo.update_orderbook("BTC/USDT", 99.0, 101.0)
        lim_mkt = Order("", "BTC/USDT", OrderSide.BUY, "limit", 4.0, price=102.0)
        await gw_bbo.send_order(lim_mkt)
        assert lim_mkt.status == OrderStatus.PARTIAL
        assert lim_mkt.filled_quantity == pytest.approx(2.0)
        # Position reflects ONLY partial fill quantity (2.0), NOT full 4.0!
        assert gw_bbo._positions["BTC/USDT"].quantity == pytest.approx(2.0)
        assert len(await gw_bbo.query_open_orders("BTC/USDT")) == 1
        # Match residual of PARTIAL order (prev_qty > 0 VWAP branch)
        res_filled = gw_bbo.match_open_orders("BTC/USDT", 100.0)
        assert len(res_filled) == 1
        assert lim_mkt.filled_quantity == pytest.approx(4.0)
        assert lim_mkt.status == OrderStatus.FILLED

        # Resting order + cancel_all_orders filtering
        gw_bbo.update_orderbook("BTC/USDT", 100.0, 101.0)
        r1 = Order("", "BTC/USDT", OrderSide.BUY, "limit", 1.0, price=90.0)
        r2 = Order("", "ETH/USDT", OrderSide.BUY, "limit", 1.0, price=10.0)
        gw_bbo.update_market_price("ETH/USDT", 20.0)
        await gw_bbo.send_order(r1)
        await gw_bbo.send_order(r2)
        cancelled_btc = await gw_bbo.cancel_all_orders("BTC/USDT")
        assert cancelled_btc == [True]
        assert len(await gw_bbo.query_open_orders("ETH/USDT")) == 1
        cancelled_all = await gw_bbo.cancel_all_orders()
        assert cancelled_all == [True]


def test_cost_fidelity_and_replay_is_wiring() -> None:
    rep_ok = compute_implementation_shortfall(
        [
            OrderExecutionSample(
                symbol="BTC/USDT",
                side="buy",
                decision_price=100.0,
                arrival_price=100.0,
                exec_price=100.05,
                benchmark_close_price=105.0,
                target_qty=1.0,
                filled_qty=1.0,
                explicit_fee=0.05,
            )
        ],
        symbol="BTC/USDT",
    )
    assert extract_implementation_shortfall(None) is None
    assert extract_implementation_shortfall({}) is None
    assert extract_implementation_shortfall({"cost_fidelity": {}}) is None
    assert extract_implementation_shortfall({"checks": {}}) is None
    assert extract_implementation_shortfall({"checks": {"cost_fidelity": {}}}) is None
    assert extract_implementation_shortfall(
        {"cost_fidelity": {"implementation_shortfall": rep_ok.to_dict()}}
    )
    from quantflow.common.monitoring_sink import NullMonitoringSink

    NullMonitoringSink().record_is_bps(
        symbol="BTC/USDT",
        total_is_bps=0.0,
        explicit_bps=0.0,
        delay_bps=0.0,
        impact_bps=0.0,
        opportunity_bps=0.0,
    )
    attached = attach_cost_fidelity(
        {"decision": "GO"},
        fee_slip_grid=[{"fee": 0.0, "slip": 0.0}],
        implementation_shortfall=rep_ok.to_dict(),
    )
    assert require_implementation_shortfall(attached)["diagnostic_band"] == "excellent"
    assert extract_implementation_shortfall({"checks": attached["checks"]}) is not None

    with pytest.raises(CostFidelityError, match="missing"):
        require_implementation_shortfall({"decision": "GO"})
    with pytest.raises(CostFidelityError, match="blocks promotion"):
        require_implementation_shortfall(
            {"implementation_shortfall": {"blocks_live_promotion": True}}
        )
    with pytest.raises(CostFidelityError, match="exceeds limit"):
        require_implementation_shortfall(
            {
                "implementation_shortfall": {
                    "blocks_live_promotion": False,
                    "is_share_of_alpha": 0.65,
                }
            }
        )

    # replay.build_session forwards partial_fill_ratio + aggregate attaches IS
    cfg = AppConfig()
    cfg.execution.partial_fill_ratio = 0.4
    sess = build_session("trend_following", config=cfg)
    assert sess._execution._gateway._partial_fill_ratio == pytest.approx(0.4)  # type: ignore[attr-defined]
    agg = aggregate([], [], [], [], 10_000.0, implementation_shortfall=rep_ok)
    assert agg["implementation_shortfall"]["diagnostic_band"] == "excellent"  # type: ignore[index]
    agg_dict = aggregate([], [], [], [], 10_000.0, implementation_shortfall=rep_ok.to_dict())
    assert agg_dict["implementation_shortfall"]["n_orders"] == 1  # type: ignore[index]
