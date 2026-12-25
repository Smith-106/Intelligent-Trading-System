"""Order router — gateway dispatch + Order construction (ISS-20260723-003).

Extracted from ExecutionEngine to retire its god-object shape. ExecutionEngine
previously owned 7 responsibilities (routing / order state / event publish /
metric / Order construction / close_position / sync); ISS-003 moves the two
purely-order-construction concerns into OrderRouter so ExecutionEngine keeps
only the submit *orchestration* (kill-switch gate → route → track → metric →
event → fill handling) and degrades to a thin facade.

OrderRouter owns:
- ``route(order)`` — gateway ``send_order`` dispatch (the routing concern)
- ``build_order(request)`` — OrderRequest → Order construction
- ``build_close_request(position)`` — close-position OrderRequest (reduceOnly)

Lifecycle (arch-017 lazy binding, same pattern as set_portfolio): the gateway
is created by ExecutionEngine.start() AFTER the engine (and thus the router)
exists, so the router accepts ``gateway=None`` at construction and is rebound
via ``set_gateway`` once ExecutionEngine.start builds it. Before that, route()
raises the same "not initialized" error the prior inline gateway.send_order
call would have surfaced.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

from quantflow.common.audit import DecisionAuditSink, NullDecisionAuditSink
from quantflow.common.clock import IdProvider, UuidIdProvider
from quantflow.common.models import Order, OrderRequest, OrderSide, Position
from quantflow.common.pretrade import PreTradeCheckRequest, PreTradeHardGuard
from quantflow.common.validators import POSITION_EPSILON
from quantflow.execution.gateway_base import GatewayBase
from quantflow.execution.pretrade_guard import PreTradeRejectedError
from quantflow.execution.wal import SqliteOrderWal

logger = logging.getLogger(__name__)


class OrderRouter:
    """Gateway dispatch + Order/Request construction (ISS-20260723-003).

    A thin helper that owns the three order-shaping concerns ExecutionEngine
    previously inlined. It holds no state beyond the gateway reference (lazily
    bound) and performs no metric/event bookkeeping — that stays in
    ExecutionEngine.submit's orchestration so the hot path's control flow is
    unchanged.
    """

    def __init__(
        self,
        gateway: GatewayBase | None = None,
        *,
        pretrade_guard: PreTradeHardGuard | None = None,
        wal: SqliteOrderWal | None = None,
        audit_sink: DecisionAuditSink | None = None,
        context_provider: Callable[[str], dict[str, Any]] | None = None,
        id_provider: IdProvider | None = None,
    ) -> None:
        # arch-017 lazy binding: ExecutionEngine is constructed before its
        # gateway exists (start() builds it), so accept None and rebind via
        # set_gateway — mirroring ExecutionEngine.set_portfolio's pattern.
        self._gateway: GatewayBase | None = gateway
        self._pretrade_guard: PreTradeHardGuard | None = pretrade_guard
        self._wal: SqliteOrderWal | None = wal
        self._audit: DecisionAuditSink = audit_sink or NullDecisionAuditSink()
        self._context_provider = context_provider
        self._id_provider: IdProvider = id_provider or UuidIdProvider()

    def set_gateway(self, gateway: GatewayBase) -> None:
        """Rebind the gateway after ExecutionEngine.start builds it (arch-017).

        Idempotent — called once per start(). The router never owns gateway
        lifecycle (connect/disconnect stay in ExecutionEngine); it only
        references the gateway for send_order dispatch.
        """
        self._gateway = gateway

    def set_pretrade_guard(self, guard: PreTradeHardGuard | None) -> None:
        """Attach or replace the unbypassable L5 PreTradeHardGuard."""
        self._pretrade_guard = guard

    def set_wal(self, wal: SqliteOrderWal | None) -> None:
        """Attach or replace the crash-safe SQLite WAL journal."""
        self._wal = wal

    def set_audit_sink(self, audit_sink: DecisionAuditSink) -> None:
        """Attach or replace the 9-field hash-chained decision audit sink."""
        self._audit = audit_sink

    def set_context_provider(self, provider: Callable[[str], dict[str, Any]] | None) -> None:
        """Attach portfolio/mark-price snapshot provider for pre-trade checks."""
        self._context_provider = provider

    @property
    def gateway(self) -> GatewayBase | None:
        return self._gateway

    async def route(self, order: Order) -> str:
        """Enforce L5 PreTradeHardGuard, persist WAL intent, then dispatch.

        Raises RuntimeError if no gateway is bound, or PreTradeRejectedError
        BEFORE any WAL write / gateway send_order when hard guard rejects.
        """
        if self._gateway is None:
            raise RuntimeError("Gateway not initialized — call start() first")

        if self._wal is not None and not (order.client_order_id or order.order_id):
            generated = self._id_provider.next_id("ORD")
            order.client_order_id = generated
            order.params.setdefault("clientOrderId", generated)

        if self._pretrade_guard is not None:
            ctx = self._context_provider(order.symbol) if self._context_provider is not None else {}
            req = PreTradeCheckRequest(
                symbol=order.symbol,
                side=order.side.value,
                quantity=float(order.quantity),
                price=float(order.price or 0.0),
                reference_price=ctx.get("reference_price"),
                reduce_only=bool(order.params.get("reduceOnly", False)),
                strategy_id=order.strategy_id,
                client_order_id=order.client_order_id or order.order_id,
                correlation_id=order.correlation_id,
                current_gross_notional=float(ctx.get("current_gross_notional", 0.0)),
                current_daily_pnl_pct=float(ctx.get("current_daily_pnl_pct", 0.0)),
                current_drawdown_pct=float(ctx.get("current_drawdown_pct", 0.0)),
            )
            decision = self._pretrade_guard.check(req)
            if not decision.allowed:
                raise PreTradeRejectedError(decision)

        if self._wal is not None:
            self._wal.log_intent(order)
            self._audit.record(
                decision="ORDER_INTENT",
                reason="wal_intent_logged",
                symbol=order.symbol,
                strategy_id=order.strategy_id,
                correlation_id=order.correlation_id,
                payload={
                    "client_order_id": order.client_order_id or order.order_id,
                    "side": order.side.value,
                    "quantity": order.quantity,
                    "price": order.price,
                },
            )

        exchange_id = await self._gateway.send_order(order)
        if self._wal is not None:
            self._wal.mark_dispatched(order.client_order_id or order.order_id, exchange_id)
        return exchange_id

    def build_order(self, request: OrderRequest) -> Order:
        """Construct an Order from an OrderRequest (the shaping concern).

        Pure transformation — no side effects. ``params`` is copied so the
        caller's request is not mutated by downstream order.params writes.
        Propagates ``client_order_id`` (and mirrors to ``params['clientOrderId']``
        when present) plus ``correlation_id`` (W0-PR2).
        """
        params = dict(request.params)
        client_order_id = request.client_order_id or str(params.get("clientOrderId", "") or "")
        if client_order_id and "clientOrderId" not in params:
            params["clientOrderId"] = client_order_id
        return Order(
            order_id="",
            symbol=request.symbol,
            side=request.side,
            order_type=request.order_type,
            quantity=request.quantity,
            price=request.price,
            strategy_id=request.strategy_id,
            params=params,
            client_order_id=client_order_id,
            correlation_id=request.correlation_id,
        )

    def build_close_request(self, position: Position) -> OrderRequest:
        """Construct the opposing close-position OrderRequest (SEC-H2 reduceOnly).

        Builds a market order for the held quantity on the opposite side with
        ``reduceOnly=True`` so a flatten cannot flip into a new opposite-side
        position if the held quantity decreased between sizing and submit.
        """
        side = OrderSide.SELL if position.quantity > 0 else OrderSide.BUY
        return OrderRequest(
            symbol=position.symbol,
            side=side,
            order_type="market",
            quantity=abs(position.quantity),
            strategy_id="close_position",
            params={"reduceOnly": True},
        )

    @staticmethod
    def is_closeable(position: Position | None) -> bool:
        """A position is closeable when it exists and has non-trivial size.

        Extracted so ExecutionEngine.close_position and any future caller share
        one definition of "closeable" (POSITION_EPSILON guard, same as before).
        """
        return position is not None and abs(position.quantity) >= POSITION_EPSILON
