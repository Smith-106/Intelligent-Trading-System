"""W1-PR1 unit & golden tests: Clock, IdProvider, Decimal, Tracing, EventBus, deterministic replay."""

from __future__ import annotations

import asyncio
import json
import re
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from types import MappingProxyType
from typing import Any

import pytest

from quantflow.common.clock import (
    Clock,
    ClockDriftStatus,
    DeterministicIdProvider,
    FrozenClock,
    IdProvider,
    ReplayClock,
    SystemClock,
    UuidIdProvider,
    check_exchange_clock_drift,
    evaluate_clock_drift,
    make_client_order_id,
)
from quantflow.common.config import AppConfig
from quantflow.common.event_bus import (
    EVENT_BAR,
    EVENT_FILL,
    EVENT_ORDER,
    EVENT_RISK,
    EVENT_SIGNAL,
    Event,
    EventBus,
    EventType,
)
from quantflow.common.jsonable import to_jsonable
from quantflow.common.models import Bar, Direction, OrderRequest, OrderSide
from quantflow.common.numeric import (
    decimal_fee,
    decimal_notional,
    decimal_realized_pnl,
    quantize_money,
    quantize_price,
    quantize_quantity,
    safe_number,
    to_decimal,
)
from quantflow.common.tracing import (
    TracingContext,
    clear_correlation_id,
    get_correlation_id,
    get_id_factory,
    get_or_create_correlation_id,
    reset_id_factory,
    set_id_factory,
    traced,
)
from quantflow.execution.engine import ExecutionEngine
from quantflow.execution.exchange_health import ExchangeHealthMonitor
from quantflow.execution.order_manager import OrderManager
from quantflow.execution.paper_gateway import PaperGateway
from quantflow.reconciliation.audit_logger import AuditLogger
from quantflow.signal.portfolio import PortfolioManager
from quantflow.strategy.base import StrategyBase, StrategyContext
from quantflow.trading.session import TradingSession


class TestClockAndIdProviders:
    def test_system_clock_protocol(self) -> None:
        clk = SystemClock()
        assert isinstance(clk, Clock)
        assert clk.now_s() > 0
        assert clk.now_ms() > 0
        assert clk.monotonic_s() >= 0
        utc = clk.now_utc()
        assert utc.tzinfo == UTC

    def test_replay_clock_monotonic_non_decreasing(self) -> None:
        clk = ReplayClock(start_ms=1_700_000_000_000)
        assert clk.now_ms() == 1_700_000_000_000
        assert clk.now_s() == 1_700_000_000.0
        assert clk.monotonic_s() == 0.0
        assert clk.now_utc() == datetime.fromtimestamp(1_700_000_000.0, tz=UTC)

        clk.advance_to_ms(1_700_000_060_000)
        assert clk.now_ms() == 1_700_000_060_000
        assert clk.monotonic_s() == 60.0

        # Out-of-order earlier bar must NOT roll clock backwards
        clk.advance_to_ms(1_700_000_010_000)
        assert clk.now_ms() == 1_700_000_060_000
        assert clk.monotonic_s() == 60.0

    def test_frozen_clock(self) -> None:
        clk = FrozenClock(now_ms=1_000_000, monotonic_s=10.0)
        assert clk.now_ms() == 1_000_000
        assert clk.now_s() == 1000.0
        assert clk.monotonic_s() == 10.0
        assert clk.now_utc().tzinfo == UTC
        clk.advance(2.5)
        assert clk.now_ms() == 1_002_500
        assert clk.monotonic_s() == 12.5
        clk.set_ms(2_000_000)
        assert clk.now_ms() == 2_000_000

    def test_id_providers_and_client_order_id(self) -> None:
        uuid_p = UuidIdProvider()
        assert isinstance(uuid_p, IdProvider)
        assert uuid_p.next_id("local").startswith("local-")
        assert len(uuid_p.next_id()) == 12

        det_a = DeterministicIdProvider(prefix="r1", start=1)
        det_b = DeterministicIdProvider(prefix="r1", start=1)
        assert det_a.next_id() == "r1-000001"
        assert det_a.next_id("ord") == "ord-r1-000002"
        assert det_b.next_id() == "r1-000001"
        assert det_b.next_id("ord") == "ord-r1-000002"

        cid1 = make_client_order_id("sess-1", 1, "BTC/USDT", 1_700_000_000_000)
        cid2 = make_client_order_id("sess-1", 1, "BTC/USDT", 1_700_000_000_000)
        cid3 = make_client_order_id("sess-1", 2, "BTC/USDT", 1_700_000_000_000)
        assert cid1 == cid2
        assert cid1 != cid3
        assert len(cid1) <= 32
        assert re.fullmatch(r"[A-Za-z0-9]+", cid1)

    @pytest.mark.asyncio
    async def test_clock_drift_evaluation_and_exchange_check(self) -> None:
        ok = evaluate_clock_drift(1000, 1200)
        assert ok.status == ClockDriftStatus.OK
        assert ok.drift_ms == 200.0

        warn = evaluate_clock_drift(1000, 1800)
        assert warn.status == ClockDriftStatus.WARN

        severe = evaluate_clock_drift(1000, 3500)
        assert severe.status == ClockDriftStatus.CANCEL_ONLY

        clk = FrozenClock(now_ms=1_700_000_000_000)

        async def fetch_ms() -> int:
            return 1_700_000_000_100

        async def fetch_sec() -> float:
            return 1_700_000_003.0  # seconds (< 1e11) -> 3000ms drift

        res_ok = await check_exchange_clock_drift(fetch_ms, clk)
        assert res_ok.status == ClockDriftStatus.OK
        res_bad = await check_exchange_clock_drift(fetch_sec, clk)
        assert res_bad.status == ClockDriftStatus.CANCEL_ONLY
        assert res_bad.drift_ms == 3000.0


class TestDecimalNumericBoundary:
    def test_to_decimal_and_quantizers(self) -> None:
        assert to_decimal(Decimal("1.5")) == Decimal("1.5")
        assert to_decimal(42) == Decimal("42")
        assert to_decimal(0.1) == Decimal("0.1")
        assert to_decimal(" 12.34 ") == Decimal("12.34")

        with pytest.raises(ValueError, match="Boolean"):
            to_decimal(True)
        with pytest.raises(ValueError, match="Non-finite float"):
            to_decimal(float("nan"))
        with pytest.raises(ValueError, match="Invalid decimal"):
            to_decimal("not-a-number")
        with pytest.raises(ValueError, match="Non-finite Decimal"):
            to_decimal(Decimal("Infinity"))

        assert quantize_price(100.005, "0.01") == Decimal("100.01")
        with pytest.raises(ValueError, match="tick_size"):
            quantize_price(100.0, 0)

        assert quantize_quantity("1.2345679", "0.0001") == Decimal("1.2345")
        with pytest.raises(ValueError, match="lot_size"):
            quantize_quantity(1.0, -0.01)

        assert quantize_money("1.235", "0.01") == Decimal("1.24")
        with pytest.raises(ValueError, match="precision"):
            quantize_money(1.0, 0)

        assert decimal_notional("0.1", "0.2") == Decimal("0.02")
        assert decimal_fee("50000", "-0.5", "0.001") == Decimal("25.0000")
        with pytest.raises(ValueError, match="fee_rate"):
            decimal_fee(100, 1, -0.001)
        assert decimal_realized_pnl("100", "110", "2", 1) == Decimal("20")
        assert decimal_realized_pnl("100", "90", "2", -1) == Decimal("20")

        assert safe_number(Decimal("12.5")) == 12.5
        assert safe_number(Decimal("NaN")) is None


class TestTracingAndEventBus:
    @pytest.mark.asyncio
    async def test_tracing_deterministic_id_factory(self) -> None:
        clear_correlation_id()
        det = DeterministicIdProvider(prefix="tr")
        assert get_id_factory() is None
        tok = set_id_factory(det.next_id)
        try:
            assert get_id_factory() == det.next_id
            cid = get_or_create_correlation_id()
            assert cid == "corr-tr-000001"
            assert get_or_create_correlation_id() == cid

            @traced("op.test")
            async def work() -> str:
                return get_correlation_id() or ""

            assert await work() == cid
        finally:
            reset_id_factory(tok)
            clear_correlation_id()

        det2 = DeterministicIdProvider(prefix="ctx")
        async with TracingContext("ctx.test", id_factory=det2.next_id) as ctx:
            assert ctx.correlation_id == "corr-ctx-000001"
            assert get_correlation_id() == "corr-ctx-000001"
            assert get_id_factory() == det2.next_id
        assert get_correlation_id() is None
        assert get_id_factory() is None

    @pytest.mark.asyncio
    async def test_event_immutability_and_jsonable(self) -> None:
        ev = Event(EventType.BAR, {"symbol": "BTC/USDT", "price": 100.0})
        assert isinstance(ev.data, MappingProxyType)
        assert ev.data["symbol"] == "BTC/USDT"
        assert repr(ev) == "Event('bar')"
        with pytest.raises(TypeError):
            ev.data["price"] = 200.0  # type: ignore[index]
        # Already MappingProxyType stays unchanged
        ev2 = Event(EVENT_BAR, ev.data)
        assert ev2.data is ev.data
        assert to_jsonable(ev.data) == {"symbol": "BTC/USDT", "price": 100.0}
        assert json.loads(json.dumps(to_jsonable(ev.data))) == {
            "symbol": "BTC/USDT",
            "price": 100.0,
        }

    @pytest.mark.asyncio
    async def test_event_bus_async_callable_dedup_errors_backpressure_and_drain(self) -> None:
        clk = FrozenClock(now_ms=1_700_000_000_000)
        errors: list[tuple[str, str]] = []

        def on_err(ev: Event, exc: Exception) -> None:
            errors.append((ev.type, str(exc)))

        bus = EventBus(max_pending_tasks=1, on_handler_error=on_err, clock=clk)
        received: list[Event] = []

        class AsyncCallableHandler:
            async def __call__(self, event: Event) -> None:
                received.append(event)

        callable_h = AsyncCallableHandler()
        bus.subscribe(EVENT_BAR, callable_h, dedup=True)
        bus.subscribe(EVENT_BAR, callable_h, dedup=True)  # dedup suppresses duplicate
        assert bus.handler_count(EVENT_BAR) == 1

        await bus.publish_async(Event(EVENT_BAR, {"k": 1}))
        assert len(received) == 1
        assert received[0].seq_id == 1
        assert received[0].timestamp_ms == 1_700_000_000_000

        # Backpressure & drain timeout
        gate = asyncio.Event()

        async def slow_handler(event: Event) -> None:
            await gate.wait()

        bus.clear()
        bus.subscribe(EVENT_BAR, slow_handler)
        bus.publish(Event(EVENT_BAR, {"n": 1}))
        assert bus.pending_task_count == 1
        # Second publish exceeds max_pending_tasks=1 -> dropped cleanly
        bus.publish(Event(EVENT_BAR, {"n": 2}))
        assert bus.pending_task_count == 1
        drained = await bus.drain(timeout=0.02)
        assert drained == 1
        assert bus.pending_task_count == 0
        # Empty drain returns 0
        assert await bus.drain() == 0

        # Async task raising Exception & custom BaseException + clear() cancelling tasks
        class _FatalBase(BaseException):
            pass

        async def boom_exc(event: Event) -> None:
            raise ValueError("secret apiKey=my_secret_value")

        async def boom_fatal(event: Event) -> None:
            raise _FatalBase("fatal")

        bus2 = EventBus(on_handler_error=on_err, clock=clk)
        bus2.subscribe(EVENT_BAR, boom_exc)
        bus2.subscribe(EVENT_BAR, boom_fatal)
        bus2.publish(Event(EVENT_BAR, {"x": 1}))
        await bus2.drain(timeout=1.0)
        assert any(t == EVENT_BAR and "apiKey" in m for t, m in errors)

        # Handler error callback itself raising must not crash publish
        def bad_cb(ev: Event, exc: Exception) -> None:
            raise RuntimeError("cb failed")

        bus3 = EventBus(on_handler_error=bad_cb, clock=clk)
        bus3.subscribe(EVENT_BAR, lambda e: 1 / 0)
        bus3.publish(Event(EVENT_BAR))

        # clear() cancels live pending tasks and ignores already-done tasks
        bus4 = EventBus(clock=clk)
        bus4.subscribe(EVENT_BAR, slow_handler)
        bus4.publish(Event(EVENT_BAR))
        assert bus4.pending_task_count == 1
        bus4.clear()
        assert bus4.pending_task_count == 0

        # Already-done task path in clear()
        done_task = asyncio.create_task(asyncio.sleep(0))
        await done_task
        bus4._background_tasks.add(done_task)
        bus4.clear()
        assert bus4.pending_task_count == 0

        # deterministic_replay rejects sync publish() with async handlers
        replay_bus = EventBus(deterministic_replay=True, clock=clk)
        replay_bus.subscribe(EVENT_BAR, callable_h)
        with pytest.raises(RuntimeError, match="deterministic_replay"):
            replay_bus.publish(Event(EVENT_BAR))

    def test_publish_async_handler_without_running_loop_caught(self) -> None:
        errors: list[str] = []
        bus = EventBus(on_handler_error=lambda _e, ex: errors.append(str(ex)))

        async def ah(ev: Event) -> None:
            return None

        bus.subscribe(EVENT_BAR, ah)
        bus.publish(Event(EVENT_BAR))
        assert len(errors) == 1


class TestComponentClockAndDecimalWiring:
    def test_order_manager_paper_gateway_health_and_portfolio_clock(self) -> None:
        clk = FrozenClock(now_ms=1_700_000_000_000, monotonic_s=100.0)
        ids = DeterministicIdProvider(prefix="om")
        om = OrderManager(timeout=10, clock=clk, id_provider=ids)
        order = om.track(OrderRequest(symbol="BTC/USDT", side=OrderSide.BUY, quantity=1.0))
        assert order.order_id == "local-om-000001"
        assert order.created_at == 1_700_000_000.0
        assert om.check_timeouts() == []
        clk.advance(11.0)
        assert om.check_timeouts() == [("local-om-000001", "BTC/USDT")]

        gw = PaperGateway({"orderbook_fill": {"enabled": True, "bbo_max_age_sec": 5.0}}, clock=clk)
        gw.update_orderbook("BTC/USDT", 100.0, 101.0)
        assert gw._bbo_stale("BTC/USDT") is False
        clk.advance(6.0)
        assert gw._bbo_stale("BTC/USDT") is True

        eh = ExchangeHealthMonitor(clock=clk, min_samples=1, cooldown_seconds=10.0)
        eh.record_api_error()
        assert eh.circuit_open() is True
        clk.advance(10.0)
        assert eh.is_half_open is True

        pm = PortfolioManager(initial_capital=1000.0, clock=clk)
        pm.reserve("o1", "BTC/USDT", 100.0)
        assert pm._pending["o1"].reserved_at_ms == clk.now_ms()
        clk.advance(200.0)
        assert pm.sweep_stale_pending(max_age_ms=120_000) == ["o1"]

        # Decimal cash/realized PnL boundary avoids 0.1 + 0.2 float drift
        pm2 = PortfolioManager(initial_capital=100.0, clock=clk)
        pm2.update_position("BTC/USDT", 1.0, 10.1, fee=0.1)
        pm2.update_position("BTC/USDT", -1.0, 10.3, fee=0.1)
        assert pm2.realized_pnl == pytest.approx(0.2, abs=1e-12)
        assert pm2.cash == pytest.approx(100.0, abs=1e-12)

    @pytest.mark.asyncio
    async def test_audit_logger_non_mutating_verify_and_utc_query(self, tmp_path: Path) -> None:
        clk = FrozenClock(now_ms=1_700_000_000_000)
        audit = AuditLogger(secret_key="k", log_dir=tmp_path, enable_file_logging=True, clock=clk)
        entry = await audit.log_event("TEST", "INFO", {"a": 1})
        before = dict(entry)
        assert audit.verify_entry(entry) is True
        assert entry == before
        # Naive start/end timestamps compare cleanly against UTC-aware entries
        naive_start = datetime(2023, 1, 1)
        naive_end = datetime(2030, 1, 1)
        found = await audit.query_events(start_time=naive_start, end_time=naive_end)
        assert len(found) == 1

    @pytest.mark.asyncio
    async def test_session_check_clock_drift_bands(self) -> None:
        clk = FrozenClock(now_ms=1_700_000_000_000)
        session = TradingSession(AppConfig(), [], clock=clk)
        # No gateway -> None
        assert await session.check_clock_drift() is None

        class _FakeGw:
            def __init__(self, ts_ms: int) -> None:
                self.ts_ms = ts_ms

            async def fetch_time(self) -> int:
                return self.ts_ms

        gw = _FakeGw(1_700_000_000_100)
        session._execution._gateway = gw  # type: ignore[assignment]
        res_ok = await session.check_clock_drift()
        assert res_ok is not None and res_ok.status == ClockDriftStatus.OK
        assert "clock_drift" not in session._risk_pauses.reasons

        gw.ts_ms = 1_700_000_001_000  # 1000ms -> WARN
        res_warn = await session.check_clock_drift()
        assert res_warn is not None and res_warn.status == ClockDriftStatus.WARN
        assert "clock_drift" not in session._risk_pauses.reasons

        gw.ts_ms = 1_700_000_005_000  # 5000ms -> CANCEL_ONLY
        res_crit = await session.check_clock_drift()
        assert res_crit is not None and res_crit.status == ClockDriftStatus.CANCEL_ONLY
        assert "clock_drift" in session._risk_pauses.reasons

        # Gateway without public fetch_time must NOT tunnel into private _exchange
        class _InnerExchange:
            async def fetch_time(self) -> int:
                return 1_700_000_000_050

        class _WrapperGw:
            _exchange = _InnerExchange()

        session._execution._gateway = _WrapperGw()  # type: ignore[assignment]
        assert await session.check_clock_drift() is None
        assert "clock_drift" in session._risk_pauses.reasons

        # Public gateway.fetch_time recovers cleanly
        gw.ts_ms = 1_700_000_000_050
        session._execution._gateway = gw  # type: ignore[assignment]
        res_recovered = await session.check_clock_drift()
        assert res_recovered is not None and res_recovered.status == ClockDriftStatus.OK
        assert "clock_drift" not in session._risk_pauses.reasons


class _ScriptedDeterministicStrategy(StrategyBase):
    """Minimal deterministic strategy emitting LONG -> FLAT across bars."""

    name = "scripted_det"
    required_regime = None

    def __init__(self) -> None:
        super().__init__()
        self._seen = 0

    def on_bar(self, ctx: StrategyContext, bar: Bar) -> None:
        self._seen += 1
        if self._seen == 2:
            ctx.emit_signal(
                bar.symbol,
                Direction.LONG,
                strength=0.8,
                price=bar.close,
                strategy_id=self.name,
            )
        elif self._seen == 5:
            ctx.emit_signal(
                bar.symbol,
                Direction.FLAT,
                strength=1.0,
                price=bar.close,
                strategy_id=self.name,
            )

    def generate_signals(self, df: Any) -> tuple[Any, Any]:  # pragma: no cover - not used in replay
        raise NotImplementedError


async def _run_deterministic_replay(bars: list[Bar]) -> dict[str, Any]:
    cfg = AppConfig()
    cfg.execution.mode = "paper"
    cfg.risk.kill_switch_enabled = False
    cfg.risk.max_drawdown = -0.90

    clock = ReplayClock(start_ms=bars[0].timestamp)
    id_provider = DeterministicIdProvider(prefix="golden", start=1)
    strategy = _ScriptedDeterministicStrategy()
    session = TradingSession(
        cfg,
        [strategy],
        initial_capital=100_000.0,
        clock=clock,
        id_provider=id_provider,
        deterministic_replay=True,
    )
    session._execution = ExecutionEngine(
        event_bus=session.event_bus,
        gateway=PaperGateway(
            {
                "initial_capital": 100_000.0,
                "slippage": 0.001,
                "taker_fee": 0.001,
            },
            clock=clock,
        ),
        timeout=cfg.execution.order_timeout,
        clock=clock,
        id_provider=id_provider,
    )
    session._execution.set_portfolio(session.portfolio)
    session.portfolio.set_allocation({strategy.name: 1.0})
    session._contexts[(strategy.name, "")] = StrategyContext()
    session._running = True

    event_log: list[dict[str, Any]] = []

    async def async_recorder(ev: Event) -> None:
        event_log.append(
            {
                "type": ev.type,
                "seq_id": ev.seq_id,
                "timestamp_ms": ev.timestamp_ms,
                "correlation_id": ev.correlation_id,
                "data": to_jsonable(ev.data),
            }
        )

    for et in (EVENT_BAR, EVENT_SIGNAL, EVENT_ORDER, EVENT_FILL, EVENT_RISK):
        session.event_bus.subscribe(et, async_recorder)

    equity_curve: list[tuple[int, float]] = []
    for bar in bars:
        await session.on_bar(bar)
        equity_curve.append((bar.timestamp, session.portfolio.total_value))

    await session.stop()

    orders = [
        {
            "order_id": o.order_id,
            "client_order_id": o.client_order_id,
            "correlation_id": o.correlation_id,
            "side": o.side.value,
            "quantity": o.quantity,
            "filled_quantity": o.filled_quantity,
            "filled_price": o.filled_price,
            "fee": o.fee,
            "created_at": o.created_at,
        }
        for o in session.execution.order_manager.get_orders_by_strategy(strategy.name)
    ]

    return {
        "final_cash": session.portfolio.cash,
        "final_equity": session.portfolio.total_value,
        "realized_pnl": session.portfolio.realized_pnl,
        "clock_ms": session.clock.now_ms(),
        "equity_curve": equity_curve,
        "orders": orders,
        "events": event_log,
    }


@pytest.mark.asyncio
async def test_deterministic_replay_golden_bit_for_bit_identical() -> None:
    """W1-PR1 Exit Gate: two independent replays of identical bars produce bit-for-bit identical output."""
    base_ts = 1_700_000_000_000
    prices = [50_000.0, 50_500.0, 51_200.0, 51_800.0, 52_500.0, 52_100.0]
    bars = [
        Bar(
            symbol="BTC/USDT",
            timestamp=base_ts + i * 3_600_000,
            open=p - 100.0,
            high=p + 150.0,
            low=p - 150.0,
            close=p,
            volume=100.0 + i,
        )
        for i, p in enumerate(prices)
    ]

    run_a = await _run_deterministic_replay(bars)
    run_b = await _run_deterministic_replay(bars)

    blob_a = json.dumps(run_a, sort_keys=True, separators=(",", ":"))
    blob_b = json.dumps(run_b, sort_keys=True, separators=(",", ":"))

    assert blob_a == blob_b
    assert len(run_a["orders"]) == 2
    assert all(o["client_order_id"].startswith("qf") for o in run_a["orders"])
    assert all(o["correlation_id"] for o in run_a["orders"])
    assert [e["seq_id"] for e in run_a["events"]] == list(range(1, len(run_a["events"]) + 1))
    assert run_a["realized_pnl"] > 0.0
