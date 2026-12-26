"""W1-PR3 unit + chaos tests: SQLite WAL, L5 PreTradeHardGuard, 9-field hash-chain audit, 4-tier degradation, reconnect freeze, StateStore v2."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, MagicMock

import pytest

from quantflow.common.audit import (
    GENESIS_HASH,
    DecisionAuditRecord,
    HashChainedAuditSink,
    NullDecisionAuditSink,
    compute_payload_hash,
)
from quantflow.common.clock import DeterministicIdProvider, FrozenClock
from quantflow.common.config import AppConfig
from quantflow.common.event_bus import EVENT_RISK, EventBus
from quantflow.common.models import Order, OrderRequest, OrderSide, OrderStatus, Position
from quantflow.common.pretrade import (
    DegradationTier,
    HardRiskLimits,
    PreTradeCheckRequest,
)
from quantflow.execution.degradation import DegradationController
from quantflow.execution.engine import ExecutionEngine
from quantflow.execution.gateway_base import GatewayError
from quantflow.execution.kill_switch import KillSwitch, KillSwitchState
from quantflow.execution.okx_gateway import OKXGateway
from quantflow.execution.order_router import OrderRouter
from quantflow.execution.paper_gateway import PaperGateway
from quantflow.execution.pretrade_guard import GatewayPreTradeGuard, PreTradeRejectedError
from quantflow.execution.state_store import (
    CURRENT_SCHEMA_VERSION,
    SessionSnapshot,
    StateStore,
)
from quantflow.execution.wal import SqliteOrderWal, WalOrderState
from quantflow.reconciliation.audit_logger import AuditLogger
from quantflow.reconciliation.engine import ReconciliationEngine
from quantflow.signal.portfolio import PortfolioManager
from quantflow.trading.session import TradingSession

# =====================================================================
# 1. SQLite WAL Crash / Power-Loss & Idempotency Chaos Tests
# =====================================================================


def test_wal_power_loss_recovery_and_full_lifecycle(tmp_path: Path) -> None:
    """Crash mid-dispatch recovers exact INTENT_LOGGED row after fresh reopen."""
    db_path = tmp_path / "oms" / "wal.sqlite"
    clock = FrozenClock(1_700_000_000_000)
    wal = SqliteOrderWal(db_path, clock=clock)

    order1 = Order(
        order_id="",
        symbol="BTC/USDT",
        side=OrderSide.BUY,
        order_type="limit",
        quantity=0.5,
        price=50_000.0,
        strategy_id="trend",
        client_order_id="qf-coid-1",
        correlation_id="corr-1",
    )
    rec = wal.log_intent(order1)
    assert rec.state == WalOrderState.INTENT_LOGGED
    assert rec.client_order_id == "qf-coid-1"
    assert rec.price == 50_000.0

    # Idempotent re-log returns existing record without duplicating or crashing.
    rec_dup = wal.log_intent(order1)
    assert rec_dup.client_order_id == "qf-coid-1"

    # Missing both client_order_id and order_id must fail fast.
    with pytest.raises(ValueError, match="client_order_id"):
        wal.log_intent(
            Order(
                order_id="",
                symbol="BTC/USDT",
                side=OrderSide.BUY,
                order_type="market",
                quantity=0.1,
            )
        )

    # Simulate power-loss before mark_dispatched: close & reopen on fresh instance.
    wal.close()
    wal2 = SqliteOrderWal(db_path, clock=clock)
    inflight = wal2.list_inflight()
    assert len(inflight) == 1
    assert inflight[0].client_order_id == "qf-coid-1"
    assert inflight[0].state == WalOrderState.INTENT_LOGGED
    assert wal2.get_order("missing") is None
    assert wal2.get_by_exchange_id("ex-missing") is None

    # Dispatched -> Partial (both price > 0 and price == 0) -> Filled.
    clock.advance(1.0)
    wal2.mark_dispatched("qf-coid-1", "ex-1001")
    by_ex = wal2.get_by_exchange_id("ex-1001")
    assert by_ex is not None
    assert by_ex.state == WalOrderState.DISPATCHED

    wal2.update_partial("qf-coid-1", filled_qty=0.2, filled_price=50_100.0, fee=1.5)
    wal2.update_partial("qf-coid-1", filled_qty=0.3, filled_price=0.0, fee=2.0)
    part = wal2.get_order("qf-coid-1")
    assert part is not None
    assert part.state == WalOrderState.PARTIAL
    assert part.filled_qty == pytest.approx(0.3)
    assert part.filled_price == pytest.approx(50_100.0)
    assert part.fee == pytest.approx(2.0)

    # Non-terminal state passed to mark_terminal raises ValueError.
    with pytest.raises(ValueError, match="terminal"):
        wal2.mark_terminal("qf-coid-1", WalOrderState.DISPATCHED)

    wal2.mark_terminal(
        "qf-coid-1",
        WalOrderState.FILLED,
        filled_qty=0.5,
        filled_price=50_050.0,
        fee=3.0,
        exchange_order_id="ex-1001",
    )
    # Late partial or dispatch must NOT downgrade a terminal state.
    wal2.update_partial("qf-coid-1", filled_qty=0.5, filled_price=50_050.0)
    wal2.mark_dispatched("qf-coid-1", "ex-1001")
    done = wal2.get_order("qf-coid-1")
    assert done is not None
    assert done.state == WalOrderState.FILLED
    assert wal2.list_inflight() == []

    # Execution dedup across restart.
    assert wal2.record_exec_if_new("OKX", "trade-99", "qf-coid-1") is True
    assert wal2.record_exec_if_new("okx", "trade-99", "qf-coid-1") is False
    with pytest.raises(ValueError, match="non-empty"):
        wal2.record_exec_if_new("", "trade-1")
    with pytest.raises(ValueError, match="non-empty"):
        wal2.record_exec_if_new("okx", "")

    # KillSwitch persistence across restart.
    assert wal2.load_kill_switch_state() is None
    wal2.save_kill_switch_state(active=True, state="active_complete", reason="dd_breach")
    wal2.close()

    wal3 = SqliteOrderWal(db_path, clock=clock)
    assert wal3.record_exec_if_new("okx", "trade-99", "qf-coid-1") is False
    ks_state = wal3.load_kill_switch_state()
    assert ks_state is not None
    assert ks_state["active"] is True
    assert ks_state["state"] == "active_complete"
    assert ks_state["reason"] == "dd_breach"
    wal3.save_kill_switch_state(active=False, state="idle", reason=None)
    ks_off = wal3.load_kill_switch_state()
    assert ks_off is not None and ks_off["active"] is False
    wal3.close()


def test_wal_rollback_branches_on_db_error() -> None:
    """Force sqlite errors inside each mutating WAL method to verify ROLLBACK."""
    wal = SqliteOrderWal(":memory:")

    class _FailingConn:
        def __init__(self, fail_on_call: int = 2) -> None:
            self.calls = 0
            self.fail_on = fail_on_call
            self.rolled_back = False

        def execute(self, sql: str, params: Any = ()) -> Any:
            if sql == "ROLLBACK":
                self.rolled_back = True
                return None
            self.calls += 1
            if self.calls == self.fail_on:
                raise sqlite3.OperationalError("simulated disk full")
            return MagicMock()

    order = Order(
        order_id="o1",
        symbol="BTC/USDT",
        side=OrderSide.BUY,
        order_type="market",
        quantity=1.0,
        client_order_id="c1",
    )
    for fn in (
        lambda: wal.log_intent(order),
        lambda: wal.mark_dispatched("c1", "e1"),
        lambda: wal.update_partial("c1", filled_qty=0.5, filled_price=100.0),
        lambda: wal.mark_terminal("c1", WalOrderState.CANCELLED),
        lambda: wal.record_exec_if_new("okx", "t1", "c1"),
        lambda: wal.save_kill_switch_state(active=True, state="activating", reason="r"),
    ):
        fake = _FailingConn(fail_on_call=2)
        orig = wal._conn
        wal._conn = fake  # type: ignore[assignment]
        try:
            with pytest.raises(sqlite3.OperationalError, match="simulated disk full"):
                fn()
            assert fake.rolled_back is True
        finally:
            wal._conn = orig
    wal.close()


# =====================================================================
# 2. 9-Field SHA-256 Hash-Chain Audit Sink + Tamper Detection Tests
# =====================================================================


def test_hash_chained_audit_9_fields_resume_and_tamper_detection(tmp_path: Path) -> None:
    """Every tamper vector (edit, delete, reorder, corrupt JSON, bad HMAC) fails verify_chain."""
    clock = FrozenClock(1_700_000_000_000)
    ids = DeterministicIdProvider()

    # Null sink basics.
    null_sink = NullDecisionAuditSink(clock=clock, id_provider=ids)
    nrec = null_sink.record(decision="TEST", reason="ok", symbol="BTC/USDT")
    assert nrec.prev_hash == GENESIS_HASH
    assert nrec.entry_hash == nrec.compute_entry_hash()
    assert null_sink.verify_chain() is True
    assert compute_payload_hash({"b": 2, "a": 1}) == compute_payload_hash({"a": 1, "b": 2})

    # In-memory sink without HMAC.
    mem_sink = HashChainedAuditSink(None, hmac_secret="", clock=clock, id_provider=ids)
    r1 = mem_sink.record(decision="ORDER_INTENT", reason="i1", symbol="BTC/USDT", strategy_id="s1")
    r2 = mem_sink.record(decision="ORDER_FILLED", reason="f1", symbol="BTC/USDT", strategy_id="s1")
    assert r1.prev_hash == GENESIS_HASH
    assert r2.prev_hash == r1.entry_hash
    assert mem_sink.last_hash == r2.entry_hash
    assert len(mem_sink.records) == 2
    assert set(r1.core_dict().keys()) == {
        "record_id",
        "timestamp_ms",
        "correlation_id",
        "strategy_id",
        "symbol",
        "decision",
        "reason",
        "payload_hash",
        "prev_hash",
    }
    assert "hmac_signature" not in r1.to_dict()
    assert mem_sink.verify_chain() is True

    # File-backed sink with HMAC + resume across restart.
    audit_file = tmp_path / "audit" / "decisions.jsonl"
    sink = HashChainedAuditSink(
        audit_file, hmac_secret="top-secret-key", clock=clock, id_provider=ids
    )
    # Non-existent file verifies clean.
    assert sink.verify_chain() is True

    a1 = sink.record(
        decision="PRETRADE_ALLOW",
        reason="ok",
        symbol="ETH/USDT",
        strategy_id="trend",
        correlation_id="cid-1",
        payload={"qty": 1.0},
    )
    clock.advance(5.0)
    a2 = sink.record(
        decision="ORDER_INTENT",
        reason="wal_intent",
        symbol="ETH/USDT",
        strategy_id="trend",
        correlation_id="cid-1",
        payload={"qty": 1.0},
    )
    assert a1.hmac_signature != ""
    assert a2.prev_hash == a1.entry_hash
    assert sink.verify_chain() is True

    # Insert a blank line to cover empty-line skip on resume + verify.
    with open(audit_file, "a", encoding="utf-8") as fh:
        fh.write("\n")

    # Resume on brand-new sink instance and append 3rd entry.
    resumed = HashChainedAuditSink(
        audit_file, hmac_secret="top-secret-key", clock=clock, id_provider=ids
    )
    assert resumed.last_hash == a2.entry_hash
    a3 = resumed.record(decision="ORDER_FILLED", reason="filled", symbol="ETH/USDT")
    assert a3.prev_hash == a2.entry_hash
    assert resumed.verify_chain() is True

    # Wrong HMAC secret fails closed on resume (QI-W0 W0-07).
    with pytest.raises(ValueError, match="Audit log chain verification failed"):
        HashChainedAuditSink(audit_file, hmac_secret="wrong-key", clock=clock)

    # Backup valid lines for tamper vectors.
    valid_lines = [ln for ln in audit_file.read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert len(valid_lines) == 3

    # Vector 1: 1-byte mutation in reason (entry_hash mismatch).
    d1 = json.loads(valid_lines[1])
    d1["reason"] = "wal_intenT"
    audit_file.write_text(
        "\n".join([valid_lines[0], json.dumps(d1), valid_lines[2]]) + "\n", encoding="utf-8"
    )
    assert resumed.verify_chain() is False

    # Vector 2: delete middle record (prev_hash chain broken).
    audit_file.write_text("\n".join([valid_lines[0], valid_lines[2]]) + "\n", encoding="utf-8")
    assert resumed.verify_chain() is False

    # Vector 3: reorder records.
    audit_file.write_text(
        "\n".join([valid_lines[1], valid_lines[0], valid_lines[2]]) + "\n", encoding="utf-8"
    )
    assert resumed.verify_chain() is False

    # Vector 4: corrupt JSON.
    audit_file.write_text("{corrupt\n", encoding="utf-8")
    assert resumed.verify_chain() is False

    # Roundtrip DecisionAuditRecord.from_dict.
    rec_rt = DecisionAuditRecord.from_dict(a1.to_dict())
    assert rec_rt == a1


# =====================================================================
# 3. 4-Tier DegradationController Tests
# =====================================================================


def test_degradation_controller_4_tier_stacking_and_events() -> None:
    """Multi-source degradation always evaluates max(active_tiers) and never unmasks higher faults."""
    clock = FrozenClock(1_700_000_000_000)
    bus = EventBus()
    audit = HashChainedAuditSink(None, hmac_secret="", clock=clock)
    events: list[dict[str, Any]] = []
    bus.subscribe(EVENT_RISK, lambda ev: events.append(ev.data))

    ctrl = DegradationController(clock=clock, audit_sink=audit, event_bus=bus)
    assert ctrl.tier == DegradationTier.TIER_0_NORMAL
    assert ctrl.allows_aux_features is True
    assert ctrl.allows_new_entries is True
    assert ctrl.allows_reduce_only is True
    assert ctrl.is_hard_stopped is False

    # Clearing nonexistent source is a safe no-op.
    assert ctrl.clear_condition("ghost") == DegradationTier.TIER_0_NORMAL

    # TIER_1_SHED_AUX
    ctrl.set_condition("ai_overload", DegradationTier.TIER_1_SHED_AUX, "high CPU")
    assert ctrl.tier == DegradationTier.TIER_1_SHED_AUX
    assert ctrl.allows_aux_features is False
    assert ctrl.allows_new_entries is True
    assert ctrl.allows_reduce_only is True
    assert "ai_overload" in ctrl.active_conditions

    # Updating same source at same tier does NOT emit duplicate transition.
    before_ev = len(events)
    ctrl.set_condition("ai_overload", DegradationTier.TIER_1_SHED_AUX, "still high CPU")
    assert len(events) == before_ev

    # Stack TIER_2_CANCEL_ONLY on top.
    ctrl.set_condition("reconnect", DegradationTier.TIER_2_CANCEL_ONLY, "reconciling")
    assert ctrl.tier == DegradationTier.TIER_2_CANCEL_ONLY
    assert ctrl.allows_new_entries is False
    assert ctrl.allows_reduce_only is True

    # Stack TIER_3_HARD_STOP on top.
    ctrl.set_condition("kill_switch", DegradationTier.TIER_3_HARD_STOP, "manual stop")
    assert ctrl.tier == DegradationTier.TIER_3_HARD_STOP
    assert ctrl.allows_reduce_only is False
    assert ctrl.is_hard_stopped is True

    # Clearing TIER_1 does NOT lower TIER_3.
    ctrl.clear_condition("ai_overload")
    assert ctrl.tier == DegradationTier.TIER_3_HARD_STOP

    # Setting TIER_0 delegates to clear_condition.
    ctrl.set_condition("kill_switch", DegradationTier.TIER_0_NORMAL, "reset")
    assert ctrl.tier == DegradationTier.TIER_2_CANCEL_ONLY

    snap = ctrl.snapshot()
    assert snap["tier"] == "TIER_2_CANCEL_ONLY"
    assert snap["tier_level"] == 2
    assert "reconnect" in snap["conditions"]

    # Clearing final fault restores TIER_0_NORMAL.
    ctrl.clear_condition("reconnect")
    assert ctrl.tier == DegradationTier.TIER_0_NORMAL
    assert ctrl.allows_aux_features is True
    assert audit.verify_chain() is True
    assert len(events) == 5


# =====================================================================
# 4. Unbypassable L5 PreTradeHardGuard & OrderRouter Tests
# =====================================================================


def test_pretrade_hard_guard_all_12_checks() -> None:
    """Exercise every check branch in GatewayPreTradeGuard deterministically."""
    clock = FrozenClock(1_700_000_000_000)
    deg = DegradationController(clock=clock)
    ks_active = {"v": False}
    audit = HashChainedAuditSink(None, hmac_secret="", clock=clock)

    # Disabled guard passes immediately.
    disabled = GatewayPreTradeGuard(HardRiskLimits(enabled=False), clock=clock, audit_sink=audit)
    assert disabled.limits.enabled is False
    assert (
        disabled.check(
            PreTradeCheckRequest(symbol="BTC/USDT", side="buy", quantity=-1.0, price=0.0)
        ).code
        == "disabled"
    )

    guard = GatewayPreTradeGuard(
        HardRiskLimits(
            enabled=True,
            max_order_notional=10_000.0,
            max_gross_notional=25_000.0,
            price_collar_pct=0.05,
            daily_loss_limit=-0.05,
            max_drawdown=-0.10,
            max_orders_per_minute=2,
        ),
        clock=clock,
        degradation=deg,
        kill_switch_active_fn=lambda: ks_active["v"],
        audit_sink=audit,
    )

    base: dict[str, Any] = dict(
        symbol="BTC/USDT", side="buy", quantity=0.1, price=50_000.0, reference_price=50_000.0
    )

    # 1. TIER_3_HARD_STOP blocks even reduce_only.
    deg.set_condition("emerg", DegradationTier.TIER_3_HARD_STOP, "stop")
    assert guard.check(PreTradeCheckRequest(**base, reduce_only=True)).code == "hard_stop_active"
    deg.clear_condition("emerg")

    # 2. Invalid quantity (<= 0, NaN, inf).
    assert guard.check(PreTradeCheckRequest(**{**base, "quantity": 0.0})).code == "invalid_quantity"
    assert (
        guard.check(PreTradeCheckRequest(**{**base, "quantity": float("nan")})).code
        == "invalid_quantity"
    )

    # 3. KillSwitch active blocks all orders.
    ks_active["v"] = True
    assert guard.check(PreTradeCheckRequest(**base)).code == "kill_switch_active"
    ks_active["v"] = False

    # 4 & 5. TIER_2_CANCEL_ONLY blocks new entry but allows reduce_only.
    deg.set_condition("recon", DegradationTier.TIER_2_CANCEL_ONLY, "recon")
    assert guard.check(PreTradeCheckRequest(**base, reduce_only=False)).code == "cancel_only_mode"
    assert (
        guard.check(
            PreTradeCheckRequest(
                **base,
                reduce_only=True,
                current_gross_notional=999_999.0,
                current_daily_pnl_pct=-0.5,
                current_drawdown_pct=-0.5,
            )
        ).code
        == "ok_reduce_only"
    )
    deg.clear_condition("recon")

    # 6. Missing / non-positive / non-finite price.
    assert (
        guard.check(
            PreTradeCheckRequest(symbol="BTC/USDT", side="buy", quantity=0.1, price=0.0)
        ).code
        == "invalid_price"
    )
    assert (
        guard.check(
            PreTradeCheckRequest(
                symbol="BTC/USDT",
                side="buy",
                quantity=0.1,
                price=float("inf"),
                reference_price=50_000.0,
            )
        ).code
        == "invalid_price"
    )

    # 7. Price collar breach.
    assert (
        guard.check(
            PreTradeCheckRequest(**{**base, "price": 55_000.0, "reference_price": 50_000.0})
        ).code
        == "price_collar_breach"
    )

    # 8. Single-order notional cap (0.5 * 50000 = 25000 > 10000).
    assert (
        guard.check(PreTradeCheckRequest(**{**base, "quantity": 0.5})).code == "max_order_notional"
    )

    # 9. Cross-symbol gross notional cap (22000 + 5000 = 27000 > 25000) & negative gross.
    assert (
        guard.check(PreTradeCheckRequest(**base, current_gross_notional=22_000.0)).code
        == "max_gross_notional"
    )
    assert (
        guard.check(PreTradeCheckRequest(**base, current_gross_notional=-1.0)).code
        == "max_gross_notional"
    )

    # 10. Hard daily loss limit.
    assert (
        guard.check(PreTradeCheckRequest(**base, current_daily_pnl_pct=-0.05)).code
        == "daily_loss_hard_limit"
    )

    # 11. Hard drawdown limit.
    assert (
        guard.check(PreTradeCheckRequest(**base, current_drawdown_pct=-0.10)).code
        == "max_drawdown_hard_limit"
    )

    # 12. Sliding 60s rate limit via FrozenClock (limit=2/min).
    assert guard.check(PreTradeCheckRequest(**base)).allowed is True
    # Market order (price=0) uses reference_price.
    assert guard.check(PreTradeCheckRequest(**{**base, "price": 0.0})).allowed is True
    assert guard.check(PreTradeCheckRequest(**base)).code == "rate_limit_exceeded"
    clock.advance(61.0)
    assert guard.check(PreTradeCheckRequest(**base)).allowed is True
    assert audit.verify_chain() is True


@pytest.mark.asyncio
async def test_order_router_blocks_before_wal_and_gateway_and_auto_generates_coid(
    tmp_path: Path,
) -> None:
    """PreTradeHardGuard rejection fires BEFORE WAL intent and BEFORE gateway.send_order."""
    clock = FrozenClock(1_700_000_000_000)
    ids = DeterministicIdProvider()
    wal = SqliteOrderWal(tmp_path / "router_wal.sqlite", clock=clock)
    audit = HashChainedAuditSink(None, hmac_secret="", clock=clock, id_provider=ids)
    gw = MagicMock()
    gw.send_order = AsyncMock(return_value="ex-99")

    guard = GatewayPreTradeGuard(
        HardRiskLimits(enabled=True, max_order_notional=1_000.0),
        clock=clock,
        audit_sink=audit,
    )
    router = OrderRouter(gw, id_provider=ids)
    router.set_pretrade_guard(guard)
    router.set_wal(wal)
    router.set_audit_sink(audit)
    router.set_context_provider(lambda sym: {"reference_price": 50_000.0})

    # Oversized order must raise PreTradeRejectedError with ZERO WAL writes & ZERO gateway calls.
    big = Order(
        order_id="",
        symbol="BTC/USDT",
        side=OrderSide.BUY,
        order_type="market",
        quantity=1.0,
    )
    with pytest.raises(PreTradeRejectedError) as exc_info:
        await router.route(big)
    assert exc_info.value.decision.code == "max_order_notional"
    gw.send_order.assert_not_called()
    assert wal.list_inflight() == []

    # Small order succeeds, auto-generates client_order_id, writes WAL intent -> dispatched.
    small = Order(
        order_id="",
        symbol="BTC/USDT",
        side=OrderSide.BUY,
        order_type="market",
        quantity=0.01,
    )
    ex_id = await router.route(small)
    assert ex_id == "ex-99"
    assert small.client_order_id != ""
    rec = wal.get_order(small.client_order_id)
    assert rec is not None
    assert rec.state == WalOrderState.DISPATCHED
    assert rec.exchange_order_id == "ex-99"

    # Without context_provider, explicit limit price still works.
    router.set_context_provider(None)
    small2 = Order(
        order_id="",
        symbol="BTC/USDT",
        side=OrderSide.BUY,
        order_type="limit",
        quantity=0.01,
        price=50_000.0,
        client_order_id="manual-coid",
    )
    assert await router.route(small2) == "ex-99"
    wal.close()


# =====================================================================
# 5. Duplicate Callback Chaos + ExecutionEngine WAL / Context Tests
# =====================================================================


@pytest.mark.asyncio
async def test_duplicate_ws_callback_idempotency_and_wal_sync(tmp_path: Path) -> None:
    """Delivering the same (venue, exec_id) callback 3x books position & fee exactly once."""
    clock = FrozenClock(1_700_000_000_000)
    wal = SqliteOrderWal(tmp_path / "exec_wal.sqlite", clock=clock)
    audit = HashChainedAuditSink(None, hmac_secret="", clock=clock)
    deg = DegradationController(clock=clock, audit_sink=audit)
    portfolio = PortfolioManager(initial_capital=100_000.0, clock=clock)
    portfolio.set_daily_baseline(100_000.0)

    # Mock async gateway that leaves order SUBMITTED so WS pushes drive fills.
    gw = MagicMock()
    gw.connect = AsyncMock()
    gw.disconnect = AsyncMock()
    gw.send_order = AsyncMock(side_effect=["ex-1", "ex-2", "ex-3", "ex-4"])
    gw.cancel_order = AsyncMock(return_value=True)
    gw.update_market_price = MagicMock()
    gw._exchange_obj_label = "okx"

    engine = ExecutionEngine(gateway=gw, portfolio=portfolio, clock=clock)
    engine.set_wal(wal)
    engine.set_audit_sink(audit)
    engine.set_degradation(deg)
    engine.set_pretrade_guard(None)

    # Verify _build_pretrade_context with and without last_prices / portfolio.
    engine.update_market_price("BTC/USDT", 50_000.0)
    ctx = engine._build_pretrade_context("BTC/USDT")
    assert ctx["reference_price"] == 50_000.0
    assert ctx["current_daily_pnl_pct"] == pytest.approx(0.0)

    # Fallback reference_price from position when _last_prices lacks symbol.
    portfolio.update_position("ETH/USDT", 1.0, 3_000.0)
    ctx_eth = engine._build_pretrade_context("ETH/USDT")
    assert ctx_eth["reference_price"] == 3_000.0
    assert ctx_eth["current_gross_notional"] == pytest.approx(3_000.0)
    # Unknown symbol returns reference_price=None.
    assert engine._build_pretrade_context("SOL/USDT")["reference_price"] is None

    # No-portfolio branch.
    bare_engine = ExecutionEngine(gateway=gw, clock=clock)
    assert bare_engine._build_pretrade_context("BTC/USDT") == {"reference_price": None}

    # Submit order 1 -> partial fill pushed 3x with SAME exec_id -> booked ONCE.
    o1 = await engine.submit_order(
        OrderRequest(
            symbol="BTC/USDT",
            side=OrderSide.BUY,
            order_type="limit",
            quantity=1.0,
            price=50_000.0,
            strategy_id="s1",
            client_order_id="coid-1",
        )
    )
    assert o1.status == OrderStatus.SUBMITTED
    dup_payload = {
        "id": "ex-1",
        "status": "open",
        "filled": 0.4,
        "average": 50_000.0,
        "fee": {"cost": 5.0},
        "exec_id": "exec-dup-1",
    }
    await engine._on_order_update([dup_payload, dup_payload, dup_payload])
    pos = portfolio.get_position("BTC/USDT")
    assert pos is not None
    assert pos.quantity == pytest.approx(0.4)
    rec1 = wal.get_order("coid-1")
    assert rec1 is not None and rec1.state == WalOrderState.PARTIAL

    # Final fill with new exec_id completes order -> WAL FILLED.
    await engine._on_order_update(
        [
            {
                "id": "ex-1",
                "status": "closed",
                "filled": 1.0,
                "average": 50_000.0,
                "fee": {"cost": 12.5},
                "info": {"tradeId": "exec-final-2"},
            }
        ]
    )
    pos_done = portfolio.get_position("BTC/USDT")
    assert pos_done is not None and pos_done.quantity == pytest.approx(1.0)
    rec1_done = wal.get_order("coid-1")
    assert rec1_done is not None and rec1_done.state == WalOrderState.FILLED

    # Order 2: WS cancel updates WAL CANCELLED.
    await engine.submit_order(
        OrderRequest(
            symbol="BTC/USDT",
            side=OrderSide.BUY,
            order_type="limit",
            quantity=0.5,
            price=49_000.0,
            client_order_id="coid-2",
        )
    )
    await engine._on_order_update([{"id": "ex-2", "status": "canceled"}])
    rec2 = wal.get_order("coid-2")
    assert rec2 is not None and rec2.state == WalOrderState.CANCELLED

    # Order 3: WS rejected updates WAL REJECTED.
    await engine.submit_order(
        OrderRequest(
            symbol="BTC/USDT",
            side=OrderSide.BUY,
            order_type="limit",
            quantity=0.5,
            price=49_000.0,
            client_order_id="coid-3",
        )
    )
    await engine._on_order_update([{"id": "ex-3", "status": "rejected"}])
    rec3 = wal.get_order("coid-3")
    assert rec3 is not None and rec3.state == WalOrderState.REJECTED

    # Order 4: explicit engine.cancel() updates WAL CANCELLED.
    await engine.submit_order(
        OrderRequest(
            symbol="BTC/USDT",
            side=OrderSide.BUY,
            order_type="limit",
            quantity=0.5,
            price=49_000.0,
            client_order_id="coid-4",
        )
    )
    assert await engine.cancel("ex-4", "BTC/USDT") is True
    rec4 = wal.get_order("coid-4")
    assert rec4 is not None and rec4.state == WalOrderState.CANCELLED
    assert audit.verify_chain() is True
    wal.close()


# =====================================================================
# 6. KillSwitch Persistence Across Restarts & Degradation Sync
# =====================================================================


@pytest.mark.asyncio
async def test_kill_switch_wal_persistence_and_crash_restore(tmp_path: Path) -> None:
    """Active KillSwitch survives process restart via SQLite WAL and enforces TIER_3_HARD_STOP."""
    clock = FrozenClock(1_700_000_000_000)
    wal = SqliteOrderWal(tmp_path / "ks_wal.sqlite", clock=clock)
    audit = HashChainedAuditSink(None, hmac_secret="", clock=clock)
    deg1 = DegradationController(clock=clock, audit_sink=audit)

    gw = MagicMock()
    gw.cancel_all_orders = AsyncMock(return_value=[True])
    gw.query_positions = AsyncMock(return_value=[])

    ks1 = KillSwitch(gw, wal=wal, audit_sink=audit, degradation=deg1)
    res = await ks1.activate("drawdown_breach")
    assert res["state"] == KillSwitchState.ACTIVE_COMPLETE.value
    assert deg1.tier == DegradationTier.TIER_3_HARD_STOP

    # Simulate process crash & restart: fresh KillSwitch loads active state from WAL.
    deg2 = DegradationController(clock=clock, audit_sink=audit)
    ks2 = KillSwitch(gw, wal=wal, audit_sink=audit, degradation=deg2)
    assert ks2.is_active is True
    assert ks2.state == KillSwitchState.ACTIVE_COMPLETE
    assert ks2.reason == "drawdown_breach"
    assert "drawdown_breach" in ks2.pause_reasons.reasons
    assert deg2.tier == DegradationTier.TIER_3_HARD_STOP

    # Deactivate persists IDLE and lifts TIER_3_HARD_STOP.
    ks2.deactivate()
    assert ks2.is_active is False
    assert deg2.tier == DegradationTier.TIER_0_NORMAL

    # Restart after deactivation remains IDLE.
    ks3 = KillSwitch(gw, wal=wal, audit_sink=audit, degradation=deg2)
    assert ks3.is_active is False
    # Restore with active=False / reason=None and active=True / reason=None.
    ks3.restore_state(active=True, state="active_complete", reason=None)
    assert ks3.is_active is True
    ks3.restore_state(active=False, state="idle", reason=None)
    assert ks3.is_active is False

    # query_positions failure persists ACTIVE_FAILED.
    gw_fail = MagicMock()
    gw_fail.cancel_all_orders = AsyncMock(return_value=[])
    gw_fail.query_positions = AsyncMock(side_effect=GatewayError("down"))
    ks_fail = KillSwitch(gw_fail, wal=wal, audit_sink=audit, degradation=deg2)
    fail_res = await ks_fail.activate("net_err")
    assert fail_res["state"] == KillSwitchState.ACTIVE_FAILED.value
    persisted = wal.load_kill_switch_state()
    assert persisted is not None and persisted["state"] == "active_failed"
    assert audit.verify_chain() is True
    wal.close()


# =====================================================================
# 7. Post-Reconnect Reconciliation Freeze (OKXGateway + Engine + Session)
# =====================================================================


@pytest.mark.asyncio
async def test_okx_reconnect_triggers_cancel_only_until_clean_reconciliation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Reconnect invokes on_reconnect -> TIER_2_CANCEL_ONLY -> lifted only by clean reconciliation."""
    # 7a. OKXGateway on_reconnect callback + error isolation.
    called = {"n": 0}
    okx = OKXGateway(sandbox=True, on_reconnect=lambda: called.__setitem__("n", called["n"] + 1))

    async def _fake_connect(cfg: Any = None) -> None:
        okx._connected = True
        okx._exchange = MagicMock()

    okx.connect = _fake_connect  # type: ignore[method-assign]
    await okx.ensure_connected()
    assert called["n"] == 1

    # Callback exception must be logged and swallowed, never breaking reconnect.
    okx._connected = False
    okx.set_on_reconnect(lambda: (_ for _ in ()).throw(RuntimeError("cb boom")))
    await okx.ensure_connected()
    assert okx._connected is True

    # 7b. ExecutionEngine attaches _on_gateway_reconnect for both newly created & pre-built OKXGateway.
    monkeypatch.setattr(OKXGateway, "connect", AsyncMock())
    eng_auto = ExecutionEngine()
    await eng_auto.start(mode="sandbox")
    assert isinstance(eng_auto.gateway, OKXGateway)
    assert eng_auto.gateway._on_reconnect is not None

    okx2 = OKXGateway(sandbox=True)
    okx2.connect = _fake_connect  # type: ignore[method-assign]
    deg = DegradationController()
    eng = ExecutionEngine(gateway=okx2, degradation=deg)
    await eng.start(mode="live")
    okx2._connected = False
    await okx2.ensure_connected()
    assert eng.reconnect_reconcile_pending is True
    assert deg.tier == DegradationTier.TIER_2_CANCEL_ONLY
    eng.clear_reconnect_freeze()
    assert eng.reconnect_reconcile_pending is False
    assert deg.tier == DegradationTier.TIER_0_NORMAL

    # Engine without degradation clears cleanly too.
    eng_no_deg = ExecutionEngine(gateway=PaperGateway())
    eng_no_deg._on_gateway_reconnect()
    assert eng_no_deg.reconnect_reconcile_pending is True
    eng_no_deg.clear_reconnect_freeze()
    assert eng_no_deg.reconnect_reconcile_pending is False

    # 7c. TradingSession end-to-end reconnect freeze + reconcile_after_reconnect + hard_limits config.
    cfg = AppConfig()
    cfg.risk.hard_limits.enabled = True
    cfg.risk.hard_limits.max_order_notional = 5_000.0
    clock = FrozenClock(1_700_000_000_000)
    wal = SqliteOrderWal(tmp_path / "sess_wal.sqlite", clock=clock)
    audit = HashChainedAuditSink(tmp_path / "sess_audit.jsonl", clock=clock)
    session = TradingSession(cfg, [], clock=clock, wal=wal, audit_sink=audit)

    # Before start() there is no gateway -> reconcile_after_reconnect returns False.
    assert await session.reconcile_after_reconnect() is False

    await session.start(mode="paper")
    assert session.wal is wal
    assert session.audit_sink is audit
    assert "degradation" in session.snapshot_state()

    # Trigger reconnect freeze -> new entry blocked by L5 guard, reduce_only allowed.
    session.execution._on_gateway_reconnect()
    assert session.degradation.tier == DegradationTier.TIER_2_CANCEL_ONLY
    session.execution.update_market_price("BTC/USDT", 50_000.0)
    blocked = await session.execution.submit_order(
        OrderRequest(symbol="BTC/USDT", side=OrderSide.BUY, order_type="market", quantity=0.05)
    )
    assert blocked.status == OrderStatus.REJECTED

    # Drift present -> reconcile_after_reconnect stays frozen (returns False).
    session.portfolio.set_position(
        "BTC/USDT",
        Position(symbol="BTC/USDT", quantity=0.1, entry_price=50_000.0, current_price=50_000.0),
    )
    assert await session.reconcile_after_reconnect() is False
    assert session.degradation.tier == DegradationTier.TIER_2_CANCEL_ONLY

    # Once books match, _periodic_maintenance calls reconcile_after_reconnect -> unfreezes!
    session.portfolio.positions.clear()
    await session._periodic_maintenance()
    assert session.execution.reconnect_reconcile_pending is False
    assert session.degradation.tier == DegradationTier.TIER_0_NORMAL

    # Clock drift sets/clears degradation TIER_2_CANCEL_ONLY.
    gw = session.execution.gateway
    assert gw is not None
    gw.fetch_time = AsyncMock(return_value=clock.now_ms() + 3_500)  # type: ignore[attr-defined]
    await session.check_clock_drift()
    assert session.degradation.tier == DegradationTier.TIER_2_CANCEL_ONLY
    gw.fetch_time = AsyncMock(return_value=clock.now_ms() + 800)  # type: ignore[attr-defined]
    await session.check_clock_drift()
    assert session.degradation.tier == DegradationTier.TIER_0_NORMAL
    gw.fetch_time = AsyncMock(return_value=clock.now_ms() + 10)  # type: ignore[attr-defined]
    await session.check_clock_drift()
    assert session.degradation.tier == DegradationTier.TIER_0_NORMAL

    await session.stop()
    assert audit.verify_chain() is True
    wal.close()


# =====================================================================
# 8. Reconciliation WAL In-Flight Classification & AuditLogger fsync
# =====================================================================


@pytest.mark.asyncio
async def test_reconciliation_wal_inflight_and_audit_logger_fsync(tmp_path: Path) -> None:
    """reconcile_wal_inflight separates unresolved intents, confirmed open, and missing orders."""
    clock = FrozenClock(1_700_000_000_000)
    wal = SqliteOrderWal(tmp_path / "recon_wal.sqlite", clock=clock)
    decision_audit = HashChainedAuditSink(None, hmac_secret="", clock=clock)

    for coid, ex_id in (("c-intent", ""), ("c-open", "ex-open"), ("c-missing", "ex-gone")):
        wal.log_intent(
            Order(
                order_id="",
                symbol="BTC/USDT",
                side=OrderSide.BUY,
                order_type="limit",
                quantity=0.1,
                price=50_000.0,
                client_order_id=coid,
            )
        )
        if ex_id:
            wal.mark_dispatched(coid, ex_id)

    gw = MagicMock()
    gw.query_positions = AsyncMock(return_value=[])
    gw.query_open_orders = AsyncMock(return_value=[])
    pf = PortfolioManager(initial_capital=10_000.0, clock=clock)
    audit_logger = AuditLogger(secret_key="k", log_dir=tmp_path / "recon_audit", clock=clock)

    recon = ReconciliationEngine(
        portfolio_manager=pf,
        gateway=gw,
        audit_logger=audit_logger,
        clock=clock,
        wal=wal,
        decision_audit_sink=decision_audit,
    )
    report = await recon.run_daily_reconciliation()
    assert report.status == "completed"
    assert len(decision_audit.records) == 1
    assert decision_audit.records[0].decision == "RECONCILIATION"

    classified = recon.reconcile_wal_inflight({"ex-open"})
    assert classified == {
        "unresolved_intents": ["c-intent"],
        "confirmed_open": ["c-open"],
        "missing_on_exchange": ["c-missing"],
    }

    # wal=None branch returns empty buckets.
    recon_no_wal = ReconciliationEngine(portfolio_manager=pf, gateway=gw, clock=clock)
    assert recon_no_wal.reconcile_wal_inflight(set()) == {
        "unresolved_intents": [],
        "confirmed_open": [],
        "missing_on_exchange": [],
    }
    wal.close()


# =====================================================================
# 9. StateStore v2 fsync, v1 Compatibility, & Restart Amnesia Prevention
# =====================================================================


@pytest.mark.asyncio
async def test_state_store_v2_restart_amnesia_and_v1_compat(tmp_path: Path) -> None:
    """StateStore v2 persists peak_equity, daily_baseline, and KillSwitch across restart."""
    store = StateStore(str(tmp_path / "ckpt"))
    snap_v2 = SessionSnapshot(
        saved_at_ms=1_700_000_000_000,
        mode="paper",
        cash=90_000.0,
        positions=[],
        open_orders=[],
        equity=90_000.0,
        peak_equity=120_000.0,
        daily_baseline=100_000.0,
        daily_baseline_day=19675,
        kill_switch_active=True,
        kill_switch_state=KillSwitchState.ACTIVE_COMPLETE.value,
        kill_switch_reason="persisted_dd",
        cooldown_until_ms=1_700_000_300_000,
    )
    assert snap_v2.schema_version == CURRENT_SCHEMA_VERSION == 2
    store.save_checkpoint(snap_v2)

    loaded = store.load_checkpoint()
    assert loaded is not None
    assert loaded.peak_equity == 120_000.0
    assert loaded.daily_baseline == 100_000.0
    assert loaded.daily_baseline_day == 19675
    assert loaded.kill_switch_active is True
    assert loaded.kill_switch_reason == "persisted_dd"

    # Restore into a fresh TradingSession: drawdown (-25%), daily_baseline, and KillSwitch survive!
    cfg = AppConfig()
    cfg.state.enabled = True
    cfg.state.checkpoint_dir = str(tmp_path / "ckpt")
    session = TradingSession(cfg, [], initial_capital=100_000.0)
    await session.start(mode="paper")
    assert session.portfolio.peak_equity == pytest.approx(120_000.0)
    assert session.portfolio.current_drawdown == pytest.approx(-0.25)
    assert session.portfolio.portfolio.daily_baseline == pytest.approx(100_000.0)
    assert session.kill_switch is not None
    assert session.kill_switch.is_active is True
    assert session.kill_switch.reason == "persisted_dd"
    assert session.degradation.tier == DegradationTier.TIER_3_HARD_STOP
    built = session._build_snapshot()
    assert built.peak_equity == pytest.approx(120_000.0)
    assert built.kill_switch_active is True
    await session.stop()

    # PortfolioManager.restore_peak_equity ignores non-positive values.
    pf = PortfolioManager(initial_capital=100_000.0)
    pf.restore_peak_equity(0.0)
    assert pf.peak_equity == 100_000.0

    # Backward-compatible v1 checkpoint loads cleanly.
    v1_path = tmp_path / "ckpt" / "session_checkpoint.json"
    v1_path.write_text(
        json.dumps(
            {
                "saved_at_ms": 1,
                "mode": "paper",
                "cash": 50_000.0,
                "positions": [],
                "open_orders": [],
                "equity": 50_000.0,
                "schema_version": 1,
            }
        ),
        encoding="utf-8",
    )
    loaded_v1 = store.load_checkpoint()
    assert loaded_v1 is not None
    assert loaded_v1.cash == 50_000.0
    assert loaded_v1.peak_equity == 0.0

    # Unknown v99 fails closed.
    v1_path.write_text(json.dumps({"schema_version": 99}), encoding="utf-8")
    assert store.load_checkpoint() is None
    assert store.last_error is not None and "schema version mismatch" in store.last_error
