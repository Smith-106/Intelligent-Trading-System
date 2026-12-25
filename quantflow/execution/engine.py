"""Execution engine — orchestrates order routing, timeout management, and fills."""

from __future__ import annotations

import asyncio
import logging
import math
from time import perf_counter
from typing import TYPE_CHECKING, Any

from quantflow.common.audit import DecisionAuditSink, NullDecisionAuditSink
from quantflow.common.clock import Clock, IdProvider, SystemClock, UuidIdProvider
from quantflow.common.event_bus import Event, EventBus
from quantflow.common.models import (
    Order,
    OrderRequest,
    OrderResult,
    OrderSide,
    OrderStatus,
)
from quantflow.common.monitoring_sink import MonitoringSink, NullMonitoringSink
from quantflow.common.pretrade import DegradationTier, PreTradeHardGuard
from quantflow.common.redaction import redact_secrets
from quantflow.common.validators import POSITION_EPSILON
from quantflow.execution.degradation import DegradationController
from quantflow.execution.gateway_base import GatewayBase, GatewayError
from quantflow.execution.kill_switch import KillSwitch
from quantflow.execution.okx_gateway import OKXGateway
from quantflow.execution.order_manager import OrderManager
from quantflow.execution.order_router import OrderRouter
from quantflow.execution.paper_gateway import PaperGateway
from quantflow.execution.position_manager import PositionManager
from quantflow.execution.wal import SqliteOrderWal, WalOrderState

if TYPE_CHECKING:
    from quantflow.signal.portfolio import PortfolioManager

EVENT_ORDER = "order"
EVENT_FILL = "fill"

logger = logging.getLogger(__name__)


class ExecutionEngine:
    """Route orders through the gateway, track state, and emit fill events.

    Integrates with EventBus for ORDER and FILL events.
    """

    def __init__(
        self,
        gateway: GatewayBase | None = None,
        event_bus: EventBus | None = None,
        timeout: float = 30.0,
        kill_switch: KillSwitch | None = None,
        monitoring_sink: MonitoringSink | None = None,
        portfolio: PortfolioManager | None = None,
        health_monitor: Any | None = None,
        clock: Clock | None = None,
        id_provider: IdProvider | None = None,
        wal: SqliteOrderWal | None = None,
        pretrade_guard: PreTradeHardGuard | None = None,
        audit_sink: DecisionAuditSink | None = None,
        degradation: DegradationController | None = None,
    ) -> None:
        self._gateway = gateway
        self._clock: Clock = clock or SystemClock()
        self._id_provider: IdProvider = id_provider or UuidIdProvider()
        # T-s1-04: duck-typed ExchangeHealthMonitor seam forwarded to
        # OKXGateway at start() so REST errors / 50011 / WS disconnects feed
        # the circuit breaker. None = disabled (zero behavior change).
        self._health_monitor = health_monitor
        self._wal: SqliteOrderWal | None = wal
        self._audit: DecisionAuditSink = audit_sink or NullDecisionAuditSink(
            clock=self._clock,
            id_provider=self._id_provider,
        )
        self._degradation: DegradationController | None = degradation
        self._reconnect_reconcile_pending: bool = False
        self._last_prices: dict[str, float] = {}
        # ISS-20260723-003: OrderRouter owns gateway dispatch + Order/Request
        # construction (the two order-shaping concerns submit/submit_order/
        # close_position previously inlined). arch-017 lazy binding — the
        # gateway is built by start() after the engine exists, so the router
        # starts unbound and is rebound via set_gateway on start.
        self._router = OrderRouter(
            gateway,
            pretrade_guard=pretrade_guard,
            wal=self._wal,
            audit_sink=self._audit,
            context_provider=self._build_pretrade_context,
            id_provider=self._id_provider,
        )
        self._event_bus = event_bus
        self._timeout = timeout
        # ISS-20260723-011 (OBS-M): OrderManager shares the injected sink so
        # the orders-timed-out counter lands on the same MonitoringSink as the
        # engine's order_total/filled/latency metrics.
        self._order_mgr = OrderManager(
            timeout=int(timeout),
            monitoring_sink=monitoring_sink,
            clock=self._clock,
            id_provider=self._id_provider,
        )
        # L5 PositionManager is a thin delegate over L4 (ISS-20260720-004 Wave 2).
        # When TradingSession constructs the engine before PortfolioManager
        # exists, pass None here and call set_portfolio() after; the
        # PositionManager creates a private default L4 so submit() works in
        # standalone/test usage too.
        self._position_mgr = PositionManager(portfolio=portfolio)
        self._portfolio: PortfolioManager | None = portfolio
        # L5→L6 seam (ISS-20260724-044): ExecutionEngine depends on the
        # MonitoringSink Protocol only; the concrete sink is injected by
        # TradingSession (shared with KillSwitch/RiskEngine). Default Null =
        # no-op. Removed the top-level ORDER_LATENCY/ORDERS_FILLED/ORDERS_TOTAL
        # import that coupled L5 to L6.
        self._sink: MonitoringSink = monitoring_sink or NullMonitoringSink()
        # Kill switch enforcement (odyssey-improve SEC-H4): when present, submit
        # refuses new orders while the kill switch is active. TradingSession
        # injects the same KillSwitch instance it owns so the engine-level gate
        # and the on_bar gate share one source of truth.
        self._kill_switch = kill_switch

    def set_kill_switch(self, kill_switch: KillSwitch | None) -> None:
        """Inject (or clear) the kill switch after construction.

        TradingSession builds the KillSwitch after the engine exists (it needs
        the gateway), then wires it here so submit() can enforce it.
        (odyssey-improve SEC-H4)
        """
        self._kill_switch = kill_switch

    def set_portfolio(self, portfolio: PortfolioManager) -> None:
        """Inject the shared L4 portfolio after construction (ISS-20260720-004 Wave 2).

        TradingSession constructs ExecutionEngine before PortfolioManager; this
        rebinds PositionManager to the shared L4 so submit()'s fill updates land
        on the same book _process_signal reads. Idempotent.
        """
        self._portfolio = portfolio
        self._position_mgr.bind_portfolio(portfolio)

    def set_wal(self, wal: SqliteOrderWal | None) -> None:
        """Inject or replace the SQLite WAL journal."""
        self._wal = wal
        self._router.set_wal(wal)

    def set_pretrade_guard(self, guard: PreTradeHardGuard | None) -> None:
        """Inject or replace the unbypassable L5 PreTradeHardGuard."""
        self._router.set_pretrade_guard(guard)

    def set_audit_sink(self, audit_sink: DecisionAuditSink) -> None:
        """Inject or replace the decision audit sink."""
        self._audit = audit_sink
        self._router.set_audit_sink(audit_sink)

    def set_degradation(self, degradation: DegradationController | None) -> None:
        """Inject or replace the 4-tier degradation controller."""
        self._degradation = degradation

    @property
    def reconnect_reconcile_pending(self) -> bool:
        """True after a gateway reconnect until reconciliation clears the freeze."""
        return self._reconnect_reconcile_pending

    def _on_gateway_reconnect(self) -> None:
        """Freeze new entries (TIER_2_CANCEL_ONLY) after any exchange reconnect."""
        self._reconnect_reconcile_pending = True
        if self._degradation is not None:
            self._degradation.set_condition(
                "reconnect_reconcile",
                DegradationTier.TIER_2_CANCEL_ONLY,
                "post-reconnect reconciliation pending",
            )
        logger.warning(
            "Gateway reconnected — new entries frozen (TIER_2_CANCEL_ONLY) until reconciliation"
        )

    def clear_reconnect_freeze(self) -> None:
        """Lift the post-reconnect CANCEL_ONLY gate after clean reconciliation."""
        self._reconnect_reconcile_pending = False
        if self._degradation is not None:
            self._degradation.clear_condition(
                "reconnect_reconcile",
                reason="reconciliation_verified",
            )

    def _build_pretrade_context(self, symbol: str) -> dict[str, Any]:
        """Snapshot live reference price, gross notional, daily PnL, drawdown."""
        ref_px = self._last_prices.get(symbol)
        if self._portfolio is None:
            return {"reference_price": ref_px}
        gross = self._portfolio.total_pending_exposure
        for pos in self._portfolio.positions.values():
            mark = pos.current_price if pos.current_price > 0 else pos.entry_price
            gross += abs(pos.quantity) * mark
        if ref_px is None:
            pos_sym = self._portfolio.get_position(symbol)
            if pos_sym is not None and pos_sym.current_price > 0:
                ref_px = pos_sym.current_price
        pf = self._portfolio.portfolio
        daily_pnl_pct = (
            (self._portfolio.total_value - pf.daily_baseline) / pf.daily_baseline
            if (not math.isnan(pf.daily_baseline) and pf.daily_baseline > 0)
            else 0.0
        )
        return {
            "reference_price": ref_px,
            "current_gross_notional": gross,
            "current_daily_pnl_pct": daily_pnl_pct,
            "current_drawdown_pct": self._portfolio.current_drawdown,
        }

    async def start(
        self, mode: str = "paper", gateway_config: dict[str, Any] | None = None
    ) -> None:
        """Initialize gateway based on mode."""
        if self._gateway is not None:
            if hasattr(self._gateway, "set_on_reconnect"):
                self._gateway.set_on_reconnect(self._on_gateway_reconnect)
            await self._gateway.connect(gateway_config)
            await self._maybe_start_order_stream(gateway_config)
            return

        if mode in ("live", "okx", "sandbox"):
            sandbox = (
                True
                if mode == "sandbox"
                else (gateway_config.get("sandbox", True) if gateway_config else True)
            )
            self._gateway = OKXGateway(
                sandbox=sandbox,
                # ISS-20260723-005: propagate market_type so connect() defaultType
                # and query_positions() branch agree on spot vs swap scope.
                market_type=gateway_config.get("market_type", "spot") if gateway_config else "spot",
                # ISS-20260723-011 (OBS-M): share the engine's sink so gateway
                # connectivity gauge + disconnect/reconnect counters land on the
                # same MonitoringSink as the engine's order metrics.
                monitoring_sink=self._sink,
                # T-s1-04: forward the session-level exchange health monitor so
                # REST/WS outcomes feed the circuit breaker (None = disabled).
                health_monitor=self._health_monitor,
            )
            if hasattr(self._gateway, "set_on_reconnect"):
                self._gateway.set_on_reconnect(self._on_gateway_reconnect)
        else:
            gw: GatewayBase = PaperGateway(gateway_config)
            if hasattr(gw, "set_clock"):
                gw.set_clock(self._clock)
            self._gateway = gw

        # ISS-20260723-003: bind the freshly built gateway to the router so
        # submit()'s route() calls can dispatch (arch-017 lazy binding).
        self._router.set_gateway(self._gateway)
        await self._gateway.connect(gateway_config)
        await self._maybe_start_order_stream(gateway_config)
        logger.info("Execution engine started: mode=%s", mode)

    async def _maybe_start_order_stream(self, gateway_config: dict[str, Any] | None) -> None:
        """Opt-in ws order stream (T-s1-02): subscribe when configured.

        ``gateway_config['ws_order_stream']`` defaults to False so existing
        runs keep byte-for-byte behavior. Gateways without ``subscribe``
        (e.g. PaperGateway, or ccxt.pro missing — OKXGateway.subscribe is
        then a warning no-op itself) degrade to a logged no-op, never raise.
        """
        if not gateway_config or not gateway_config.get("ws_order_stream", False):
            return
        gateway = self._gateway
        if gateway is None or getattr(gateway, "subscribe", None) is None:
            logger.warning("ws_order_stream requested but gateway has no subscribe() — no-op")
            return
        await gateway.subscribe("orders", callback=self._on_order_update)
        logger.info("ws order stream enabled (watch_orders -> _handle_fill)")

    async def _on_order_update(self, orders: list[dict[str, Any]]) -> None:
        """Handle a ccxt watch_orders push (T-s1-02 ws order stream).

        Each entry is a ccxt unified order dict. Fills reuse the cumulative
        contract of the REST path: ``filled`` is a running total and
        ``_handle_fill`` applies only the delta (filled - applied_filled_qty),
        so a REST response and a ws push describing the same fill are
        idempotent (no double-booking). Orders already in a local terminal
        state reject late callbacks (OrderManager terminal-state guard).
        """
        for raw in orders:
            try:
                await self._apply_order_update(raw)
            except Exception as e:
                # One malformed push must not kill the stream consumer.
                logger.warning("ws order update skipped: %s", redact_secrets(str(e)))

    async def _emit_event(self, event: Event) -> None:
        """Emit an event sequentially via ``publish_async`` in replay mode."""
        if not self._event_bus:
            return
        if self._event_bus.deterministic_replay:
            await self._event_bus.publish_async(event)
        else:
            self._event_bus.publish(event)

    async def _apply_order_update(self, raw: dict[str, Any]) -> None:
        oid = str(raw.get("id", "") or "")
        if not oid:
            return
        tracked = self._order_mgr.get_order(oid)
        if tracked is None:
            # Not an order this engine submitted — never book positions from
            # untracked ws orders; ReconciliationEngine flags orphans instead.
            logger.debug("ws order update for untracked order %s — ignored", oid)
            return
        if tracked.status in (
            OrderStatus.FILLED,
            OrderStatus.CANCELLED,
            OrderStatus.REJECTED,
        ):
            # Terminal-state guard: a late ws callback cannot resurrect a
            # finished order (mirrors OrderManager.update's guard).
            logger.info(
                "ws update rejected — order %s already terminal (%s)",
                oid,
                tracked.status.value,
            )
            return

        exec_id = str(
            raw.get("exec_id") or raw.get("tradeId") or (raw.get("info") or {}).get("tradeId") or ""
        )
        if self._wal is not None and exec_id:
            venue = str(raw.get("venue") or getattr(self._gateway, "_exchange_obj_label", "paper"))
            if not self._wal.record_exec_if_new(venue, exec_id, tracked.client_order_id or oid):
                logger.info(
                    "Duplicate execution callback ignored: venue=%s exec_id=%s oid=%s",
                    venue,
                    exec_id,
                    oid,
                )
                return

        ccxt_status = str(raw.get("status", "") or "").lower()
        if ccxt_status in ("canceled", "cancelled", "expired"):
            self._order_mgr.update(oid, OrderStatus.CANCELLED)
            if self._wal is not None:
                self._wal.mark_terminal(
                    tracked.client_order_id or oid,
                    WalOrderState.CANCELLED,
                    exchange_order_id=oid,
                )
            await self._emit_event(
                Event(
                    type=EVENT_ORDER,
                    data={
                        "order_id": oid,
                        "symbol": tracked.symbol,
                        "side": tracked.side.value,
                        "status": OrderStatus.CANCELLED.value,
                    },
                )
            )
            return
        if ccxt_status == "rejected":
            self._order_mgr.update(oid, OrderStatus.REJECTED)
            if self._wal is not None:
                self._wal.mark_terminal(
                    tracked.client_order_id or oid,
                    WalOrderState.REJECTED,
                    exchange_order_id=oid,
                )
            return

        filled_qty = float(raw.get("filled", 0.0) or 0.0)
        if ccxt_status == "closed":
            new_status = OrderStatus.FILLED
        elif filled_qty > POSITION_EPSILON:
            new_status = OrderStatus.PARTIAL
        else:
            return  # still open, nothing filled yet

        # Stamp cumulative ccxt values onto the tracked order, then route
        # through _handle_fill (delta application, idempotent by construction).
        # Do NOT mutate tracked.status to FILLED before _handle_fill calls
        # _order_mgr.update() — otherwise OrderManager's terminal-state guard
        # ignores the transition and leaks the order in _pending (W0-PR2).
        tracked.filled_quantity = max(tracked.filled_quantity, filled_qty)
        avg_price = float(raw.get("average", 0.0) or 0.0)
        if avg_price > 0:
            tracked.filled_price = avg_price
        fee = raw.get("fee") or {}
        if fee.get("cost") is not None:
            tracked.fee = max(tracked.fee, float(fee.get("cost") or 0.0))
        await self._handle_fill(tracked, oid, target_status=new_status)

    async def stop(self) -> None:
        """Stop the execution engine and disconnect gateway.

        ISS-20260723-012: CancelledError raised during ``gateway.disconnect()``
        (e.g. event-loop shutdown racing the await) is swallowed so a
        half-torn-down gateway does not surface a misleading traceback —
        ``stop()`` is idempotent and must not raise on cleanup paths.
        """
        if self._gateway:
            try:
                await self._gateway.disconnect()
            except asyncio.CancelledError:
                # loop-shutdown race: gateway teardown interrupted — log + continue
                logger.warning("Execution engine stop() interrupted (CancelledError)")
                raise
            except Exception as e:
                logger.warning("Execution engine stop() partial failure: %s", e)
        logger.info("Execution engine stopped")

    async def __aenter__(self) -> ExecutionEngine:
        """ISS-20260723-012: async context manager support — ``start()`` on
        enter. Callers that previously hand-managed ``start``/``stop`` in a
        ``try/finally`` can now use ``async with engine:`` for guaranteed
        teardown even on exception paths."""
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: Any,
    ) -> None:
        """ISS-20260723-012: guaranteed teardown on exit — delegates to
        ``stop()`` which is CancelledError-safe. Does not suppress the
        in-flight exception (no return True)."""
        await self.stop()

    @property
    def gateway(self) -> GatewayBase | None:
        # ISS-20260723-003: engine still owns gateway lifecycle (start/stop/
        # cancel/sync); the router holds the same reference for send_order
        # dispatch. Public API (engine.gateway) unchanged.
        return self._gateway

    @property
    def router(self) -> OrderRouter:
        # ISS-20260723-003: expose the router for tests / callers that need
        # Order construction without going through submit (e.g. dry-run sizing).
        return self._router

    @property
    def order_manager(self) -> OrderManager:
        return self._order_mgr

    @property
    def position_manager(self) -> PositionManager:
        return self._position_mgr

    async def submit(self, order: Order) -> Order:
        """Submit an Order object through the gateway.

        Args:
            order: Order object with symbol, side, type, quantity, price.

        Returns:
            Order object with updated status and fill info.
        """
        if not self._gateway:
            raise RuntimeError("Gateway not initialized — call start() first")

        started_at = perf_counter()

        # Kill switch enforcement (odyssey-improve SEC-H4): block new submissions
        # the moment the switch is active, regardless of which caller path
        # reaches submit (on_bar, web, close_position). This closes the race
        # where an in-flight signal submits after activate() begins.
        if self._kill_switch is not None and self._kill_switch.is_active:
            order.status = OrderStatus.REJECTED
            logger.warning(
                "Order rejected — kill switch active (reason=%s): symbol=%s side=%s strategy=%s",
                self._kill_switch.reason,
                order.symbol,
                order.side.value,
                order.strategy_id,
            )
            self._record_order_latency(order.symbol, started_at)
            return order

        try:
            # ISS-20260723-003: gateway dispatch moved to OrderRouter.route;
            # submit keeps the orchestration (kill-switch gate → route → track
            # → metric → event → fill) but no longer calls gateway.send_order.
            exchange_id = await self._router.route(order)
        except Exception as e:
            order.status = OrderStatus.REJECTED
            # odyssey-review RP2 (SEC, CWE-532): gateway re-raises raw CCXT
            # exceptions whose message may embed OKX apiKey/URL. Scrub before
            # logging so credentials never reach the server log.
            logger.error(
                "Order rejected by gateway: symbol=%s side=%s strategy=%s err=%s",
                order.symbol,
                order.side.value,
                order.strategy_id,
                redact_secrets(str(e)),
            )
            self._record_order_latency(order.symbol, started_at)
            # Count and publish the rejection too (odyssey-improve OBS-H1):
            # previously the REJECTED branch skipped ORDERS_TOTAL + EVENT_ORDER,
            # so rejections were invisible in dashboards and the event stream.
            self._sink.record_order_total(
                symbol=order.symbol,
                side=order.side.value,
                strategy_id=order.strategy_id,
            )
            await self._emit_event(
                Event(
                    type=EVENT_ORDER,
                    data={
                        "order_id": order.order_id,
                        "symbol": order.symbol,
                        "side": order.side.value,
                        "status": OrderStatus.REJECTED.value,
                    },
                )
            )
            return order
        order.order_id = exchange_id

        # Gateway may set status directly (FILLED/PARTIAL for paper+OKX market,
        # REJECTED for errors). ISS-20260720-004 Wave 4: PARTIAL is now a
        # terminal-enough state to drive an L4 incremental update, so preserve
        # it (previously only FILLED/REJECTED survived this branch and PARTIAL
        # was silently downgraded to SUBMITTED, dropping the partial fill).
        if order.status not in (OrderStatus.FILLED, OrderStatus.PARTIAL, OrderStatus.REJECTED):
            order.status = OrderStatus.SUBMITTED

        self._order_mgr.track(
            OrderRequest(
                symbol=order.symbol,
                side=order.side,
                order_type=order.order_type,
                quantity=order.quantity,
                price=order.price,
                strategy_id=order.strategy_id,
                client_order_id=order.client_order_id,
                correlation_id=order.correlation_id,
            ),
            OrderResult(
                order_id=exchange_id,
                status=order.status,
                symbol=order.symbol,
                side=order.side.value,
                filled_quantity=order.filled_quantity,
                average_price=order.filled_price,
                fee=order.fee,
            ),
        )

        self._sink.record_order_total(
            symbol=order.symbol,
            side=order.side.value,
            strategy_id=order.strategy_id,
        )

        await self._emit_event(
            Event(
                type=EVENT_ORDER,
                data={
                    "order_id": exchange_id,
                    "symbol": order.symbol,
                    "side": order.side.value,
                    "status": order.status.value,
                },
            )
        )

        # For paper/market orders, gateway fills immediately; OKX REST returns
        # final state for market orders. PARTIAL is reachable when a future ws
        # fill-callback (or an OKX limit that partially fills) reports a
        # cumulative filled_quantity below the requested qty.
        if order.status in (OrderStatus.FILLED, OrderStatus.PARTIAL):
            await self._handle_fill(order, exchange_id)
            # T-s1-02 / W0-PR2: mirror applied qty + fee ledgers onto the
            # OrderManager's tracked copy so the ws path computes zero delta
            # for fills and fees the REST response already booked.
            tracked = self._order_mgr.get_order(exchange_id)
            if tracked is not None and tracked is not order:
                tracked.applied_filled_qty = order.applied_filled_qty
                tracked.applied_fee = order.applied_fee

        self._record_order_latency(order.symbol, started_at)
        return order

    async def _handle_fill(
        self,
        order: Order,
        exchange_id: str,
        *,
        target_status: OrderStatus | None = None,
    ) -> None:
        """Apply a FILLED/PARTIAL result to OrderManager + L4 + emit events.

        ISS-20260723-007: extracted from ``submit`` so the fill-handling
        concern (cumulative-fill delta → L4 incremental update, FILLED-only
        event/metric emission) is a named, testable unit instead of a deeply
        nested block inside the submit flow.

        ISS-20260720-004 Wave 4 & W0-PR2: ccxt/OKX report ``filled`` and
        ``fee`` as cumulative totals; apply only incremental deltas
        (``filled_quantity - applied_filled_qty`` and
        ``max(0.0, fee - applied_fee)``) to L4 so repeated partial fills
        never double-count position quantity or fees.
        """
        effective_status = target_status or order.status
        self._order_mgr.update(
            exchange_id,
            effective_status,
            filled_quantity=order.filled_quantity,
            filled_price=order.filled_price,
            fee=order.fee,
        )
        delta_filled = order.filled_quantity - order.applied_filled_qty
        if delta_filled > POSITION_EPSILON:
            qty_signed = delta_filled if order.side == OrderSide.BUY else -delta_filled
            delta_fee = max(0.0, order.fee - order.applied_fee)
            self._position_mgr.update_position(
                order.symbol,
                qty_signed,
                order.filled_price,
                fee=delta_fee,
                strategy_id=order.strategy_id,
            )
            order.applied_filled_qty = order.filled_quantity
            order.applied_fee = max(order.applied_fee, order.fee)

        if self._wal is not None:
            wal_key = order.client_order_id or exchange_id
            if effective_status == OrderStatus.FILLED:
                self._wal.mark_terminal(
                    wal_key,
                    WalOrderState.FILLED,
                    filled_qty=order.filled_quantity,
                    filled_price=order.filled_price,
                    fee=order.fee,
                    exchange_order_id=exchange_id,
                )
            else:
                self._wal.update_partial(
                    wal_key,
                    filled_qty=order.filled_quantity,
                    filled_price=order.filled_price,
                    fee=order.fee,
                )

        # FILLED emits the fill event + records the metric; PARTIAL stays
        # non-terminal (OrderManager keeps it pending).
        if effective_status == OrderStatus.FILLED:
            self._audit.record(
                decision="ORDER_FILLED",
                reason="filled",
                symbol=order.symbol,
                strategy_id=order.strategy_id,
                correlation_id=order.correlation_id,
                payload={
                    "order_id": exchange_id,
                    "side": order.side.value,
                    "filled_quantity": order.filled_quantity,
                    "filled_price": order.filled_price,
                    "fee": order.fee,
                },
            )
            self._sink.record_order_filled(
                symbol=order.symbol,
                side=order.side.value,
                strategy_id=order.strategy_id,
            )

            await self._emit_event(
                Event(
                    type=EVENT_FILL,
                    data={
                        "order_id": exchange_id,
                        "symbol": order.symbol,
                        "side": order.side.value,
                        "quantity": order.filled_quantity,
                        "price": order.filled_price,
                    },
                )
            )

    def update_market_price(self, symbol: str, price: float) -> None:
        """Update local mark price and propagate it to gateways that need a reference price."""
        if price > 0:
            self._last_prices[symbol] = float(price)
        self._position_mgr.update_market_price(symbol, price)
        # Call the declared base method directly (odyssey-improve ARCH-M2):
        # previously getattr/callable duck-typed past the interface into
        # PaperGateway, so OKXGateway silently dropped mark updates. Now both
        # gateways honor the contract — OKX via the base no-op. Guard for the
        # not-yet-started case (no gateway) to match the old getattr fallback.
        if self._gateway is not None:
            self._gateway.update_market_price(symbol, price)

    def update_orderbook(
        self,
        symbol: str,
        bid: float,
        ask: float,
        *,
        mid_to_last: bool = True,
    ) -> None:
        """Push BBO to the gateway (W18b).

        Unlocks PaperGateway orderbook_fill when a feed (bar proxy or ticker)
        supplies bid/ask. No-op on gateways that ignore books. Does not change
        L4 marks unless the gateway's mid_to_last path also updates last price.
        """
        if self._gateway is not None:
            self._gateway.update_orderbook(symbol, bid, ask, mid_to_last=mid_to_last)

    def _record_order_latency(self, symbol: str, started_at: float) -> None:
        self._sink.record_order_latency(symbol, perf_counter() - started_at)

    async def submit_order(self, request: OrderRequest) -> Order:
        """Submit an OrderRequest through the gateway.

        Convenience method that creates an Order from OrderRequest and submits it.

        Args:
            request: OrderRequest with symbol, side, type, quantity, price.

        Returns:
            Order object with updated status and fill info.
        """
        # ISS-20260723-003: Order construction moved to OrderRouter.build_order
        # (the shaping concern submit previously inlined).
        order = self._router.build_order(request)
        return await self.submit(order)

    async def cancel(self, order_id: str, symbol: str) -> bool:
        """Cancel an order via the gateway."""
        if not self._gateway:
            return False
        success = await self._gateway.cancel_order(order_id, symbol)
        if success:
            self._order_mgr.update(order_id, OrderStatus.CANCELLED)
            if self._wal is not None:
                tracked = self._order_mgr.get_order(order_id)
                wal_key = (tracked.client_order_id or order_id) if tracked else order_id
                self._wal.mark_terminal(
                    wal_key,
                    WalOrderState.CANCELLED,
                    exchange_order_id=order_id,
                )
        return success

    async def close_position(self, symbol: str) -> Order | None:
        """Close an existing position by placing an opposing order.

        ISS-20260723-003: the close-request construction (opposing side +
        reduceOnly) moved to OrderRouter.build_close_request; submit keeps the
        orchestration. The POSITION_EPSILON closeable check is
        OrderRouter.is_closeable so the definition is owned once.
        """
        pos = self._position_mgr.get_position(symbol)
        if not self._router.is_closeable(pos):
            return None
        # is_closeable guarantees pos is not None; narrow for mypy + build_close_request.
        assert pos is not None
        request = self._router.build_close_request(pos)
        return await self.submit_order(request)

    def check_timeouts(self) -> list[tuple[str, str]]:
        """Check and return timed-out (order_id, symbol) pairs.

        Pairs (not bare ids) so callers can cancel on the exchange — cancel
        needs the symbol. (odyssey-improve REL-H4)
        """
        return self._order_mgr.check_timeouts()

    async def sync_positions(self) -> bool:
        """Sync positions from the exchange.

        Fail-closed (odyssey-improve SEC-H5): on GatewayError do NOT zero out
        the local book — a failed query previously overwrote real positions
        with an empty list. Keep last-known state and log for manual sync.

        Returns:
            True if sync succeeded (L4 overwritten with exchange truth),
            False if sync failed (L4 retains last-known state). (M4-5.10)
        """
        if not self._gateway:
            return False
        try:
            positions = await self._gateway.query_positions()
        except GatewayError as e:
            logger.error(
                "sync_positions skipped — query failed, keeping last-known: %s",
                redact_secrets(str(e)),
            )
            return False
        for pos in positions:
            # Delegate to L4 (ISS-20260720-004 Wave 2): exchange is the source
            # of truth on live sync, so overwrite the local book rather than
            # the prior private-attribute write that left L4 stale.
            self._position_mgr.set_position(pos.symbol, pos)
        logger.info("Synced %d positions from exchange", len(positions))
        return True
