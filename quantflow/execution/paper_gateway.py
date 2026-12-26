"""Paper Gateway — conservative local simulated exchange for paper trading (W2-PR1)."""

from __future__ import annotations

import asyncio
import contextlib
import inspect
import logging
from typing import Any

from quantflow.common.clock import Clock, SystemClock
from quantflow.common.models import Order, OrderStatus, Position
from quantflow.common.validators import POSITION_EPSILON, validate_quantity, validate_symbol
from quantflow.execution.gateway_base import GatewayBase, OpenOrder

logger = logging.getLogger(__name__)


class PaperGateway(GatewayBase):
    """Conservative simulated gateway for paper trading with slippage, fees, and limit book.

    W2-PR1 fidelity upgrades:
    - ``reduceOnly`` rejects both flat accounts and same-direction position increases.
    - ``partial_fill_ratio`` is applied *before* updating local ``_positions`` so the
      gateway view never overstates filled quantity.
    - Limit orders check price crossing against known market price/BBO, rest in
      ``_open_orders`` (``OrderStatus.ACCEPTED``) when not triggered, and charge
      ``_maker_fee`` instead of ``_taker_fee``.
    - ``query_open_orders`` returns resting/partially-filled orders; ``cancel_order``
      and ``cancel_all_orders`` remove them cleanly.
    """

    def __init__(
        self,
        config: dict[str, Any] | None = None,
        *,
        clock: Clock | None = None,
    ) -> None:
        cfg = config or {}
        self._clock: Clock = clock or SystemClock()
        self._slippage = max(0.0, min(float(cfg.get("slippage", 0.001)), 0.5))
        self._maker_fee = max(0.0, float(cfg.get("maker_fee", 0.0008)))
        self._taker_fee = max(0.0, float(cfg.get("taker_fee", 0.001)))
        self._initial_capital = float(cfg.get("initial_capital", 1_000_000.0))
        raw_ratio = cfg.get("partial_fill_ratio")
        self._partial_fill_ratio: float | None = (
            max(0.01, min(float(raw_ratio), 0.99)) if raw_ratio is not None else None
        )
        ob = cfg.get("orderbook_fill")
        if not isinstance(ob, dict):
            ob = {}
        self._orderbook_fill_enabled = bool(
            cfg.get("orderbook_fill_enabled", ob.get("enabled", False))
        )
        self._orderbook_extra_slip = max(
            0.0,
            min(float(ob.get("extra_slippage", cfg.get("orderbook_extra_slippage", 0.0))), 0.5),
        )
        self._bbo_max_age_sec = max(
            0.0,
            float(ob.get("bbo_max_age_sec", cfg.get("bbo_max_age_sec", 0.0)) or 0.0),
        )
        self._positions: dict[str, Position] = {}
        self._open_orders: dict[str, tuple[Order, float, float]] = {}  # oid -> (order, rem, ts)
        self._order_counter = 0
        self._prices: dict[str, float] = {}
        self._bbo: dict[str, tuple[float, float]] = {}
        self._bbo_ts: dict[str, float] = {}
        self._ws_task: asyncio.Task[Any] | None = None

    def set_clock(self, clock: Clock) -> None:
        """Bind a deterministic or custom clock after construction."""
        self._clock = clock

    async def connect(self, config: dict[str, Any] | None = None) -> None:
        self._positions.clear()
        self._open_orders.clear()
        logger.info(
            "PaperGateway connected: slippage=%.4f, taker_fee=%.4f, maker_fee=%.4f, "
            "orderbook_fill=%s",
            self._slippage,
            self._taker_fee,
            self._maker_fee,
            self._orderbook_fill_enabled,
        )

    async def disconnect(self) -> None:
        if self._ws_task is not None and not self._ws_task.done():
            self._ws_task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await self._ws_task
            self._ws_task = None
        logger.info("PaperGateway disconnected. Open positions: %d", len(self._positions))

    async def send_order(self, order: Order) -> str:
        """Simulate conservative order execution with slippage, fees, and limit resting."""
        validate_quantity(order.quantity)
        validate_symbol(order.symbol)
        self._order_counter += 1
        order_id = f"paper-{self._order_counter}"
        order.order_id = order_id

        symbol = order.symbol
        side = order.side.value
        quantity = order.quantity
        price = order.price
        is_limit = order.order_type == "limit"

        if self._orderbook_fill_enabled and self._bbo_stale(symbol):
            logger.warning(
                "Paper order REJECTED: stale BBO for %s max_age=%.1fs (order_id=%s)",
                symbol,
                self._bbo_max_age_sec,
                order_id,
            )
            order.status = OrderStatus.REJECTED
            return order_id

        # W2-PR1 conservative reduceOnly: reject flat AND same-direction increases.
        if order.params.get("reduceOnly"):
            held = self._positions.get(symbol)
            held_qty = held.quantity if held is not None else 0.0
            if abs(held_qty) < POSITION_EPSILON:
                logger.warning(
                    "Paper reduceOnly order REJECTED: no position to reduce for %s (order_id=%s)",
                    symbol,
                    order_id,
                )
                order.status = OrderStatus.REJECTED
                return order_id
            if (side == "buy" and held_qty > 0) or (side == "sell" and held_qty < 0):
                logger.warning(
                    "Paper reduceOnly order REJECTED: same-direction increase %s on held=%.6f "
                    "for %s (order_id=%s)",
                    side,
                    held_qty,
                    symbol,
                    order_id,
                )
                order.status = OrderStatus.REJECTED
                return order_id
            quantity = min(quantity, abs(held_qty))

        if is_limit:
            market_ref = self._market_reference_price(symbol, side)
            if price is not None and float(price) > 0:
                limit_px = float(price)
                if market_ref > 0:
                    triggered = (side == "buy" and market_ref <= limit_px) or (
                        side == "sell" and market_ref >= limit_px
                    )
                    if not triggered:
                        order.status = OrderStatus.ACCEPTED
                        order.filled_quantity = 0.0
                        order.filled_price = 0.0
                        order.fee = 0.0
                        self._open_orders[order_id] = (order, quantity, self._clock.now_s())
                        logger.info(
                            "Paper limit order resting OPEN: %s %s %.6f @ %.2f (mkt=%.2f)",
                            side,
                            symbol,
                            quantity,
                            limit_px,
                            market_ref,
                        )
                        return order_id
                    fill_price = (
                        min(market_ref, limit_px) if side == "buy" else max(market_ref, limit_px)
                    )
                else:
                    fill_price = limit_px
            else:
                fill_price = market_ref
            if fill_price <= 0:
                logger.warning(
                    "Paper order REJECTED: no fill price for %s (order_id=%s)", symbol, order_id
                )
                order.status = OrderStatus.REJECTED
                return order_id
            fee_rate = self._maker_fee
        else:
            fill_price = self._resolve_fill_price(symbol, side, order_price=price)
            if fill_price <= 0:
                logger.warning(
                    "Paper order REJECTED: no fill price for %s (order_id=%s)", symbol, order_id
                )
                order.status = OrderStatus.REJECTED
                return order_id
            if self._orderbook_fill_enabled and symbol in self._bbo:
                extra = self._orderbook_extra_slip
                if extra > 0:
                    slip_mult = 1 + extra if side == "buy" else 1 - extra
                    fill_price *= slip_mult
            else:
                slip_mult = 1 + self._slippage if side == "buy" else 1 - self._slippage
                fill_price *= slip_mult
            fee_rate = self._taker_fee

        # W2-PR1: compute partial fill quantity BEFORE updating local _positions!
        is_partial = is_limit and self._partial_fill_ratio is not None
        fill_qty = (
            quantity * self._partial_fill_ratio
            if is_partial and self._partial_fill_ratio is not None
            else quantity
        )
        fee = fill_price * fill_qty * fee_rate

        self._update_position(
            symbol,
            fill_qty if side == "buy" else -fill_qty,
            fill_price,
            strategy_id=order.strategy_id,
        )
        self._prices[symbol] = fill_price

        logger.info(
            "Paper fill: %s %s %.6f/%.6f @ %.2f (fee=%.4f, type=%s)",
            side,
            symbol,
            fill_qty,
            quantity,
            fill_price,
            fee,
            order.order_type,
        )

        order.filled_quantity = fill_qty
        order.filled_price = fill_price
        order.fee = fee
        if is_partial:
            order.status = OrderStatus.PARTIAL
            remaining = max(0.0, quantity - fill_qty)
            self._open_orders[order_id] = (order, remaining, self._clock.now_s())
            return order_id

        order.status = OrderStatus.FILLED
        return order_id

    def match_open_orders(self, symbol: str, market_price: float) -> list[Order]:
        """Match and fill resting limit orders for ``symbol`` triggered by ``market_price``."""
        filled: list[Order] = []
        for oid, (order, remaining, _ts) in list(self._open_orders.items()):
            if order.symbol != symbol or order.price is None:
                continue
            limit_px = float(order.price)
            side = order.side.value
            triggered = (side == "buy" and market_price <= limit_px) or (
                side == "sell" and market_price >= limit_px
            )
            if not triggered:
                continue
            exec_px = min(market_price, limit_px) if side == "buy" else max(market_price, limit_px)
            add_fee = remaining * exec_px * self._maker_fee
            self._update_position(
                symbol,
                remaining if side == "buy" else -remaining,
                exec_px,
                strategy_id=order.strategy_id,
            )
            self._prices[symbol] = exec_px
            prev_qty = order.filled_quantity
            total_qty = prev_qty + remaining
            order.filled_price = (
                (order.filled_price * prev_qty + exec_px * remaining) / total_qty
                if prev_qty > 0
                else exec_px
            )
            order.filled_quantity = total_qty
            order.fee += add_fee
            order.status = OrderStatus.FILLED
            del self._open_orders[oid]
            filled.append(order)
        return filled

    async def cancel_order(self, order_id: str, symbol: str = "") -> bool:
        if symbol:
            validate_symbol(symbol)
        entry = self._open_orders.pop(order_id, None)
        if entry is not None:
            entry[0].status = OrderStatus.CANCELLED
            logger.info("Paper cancel: cancelled resting order %s", order_id)
        else:
            logger.debug("Paper cancel: %s (not in open book)", order_id)
        return True

    async def cancel_all_orders(self, symbol: str | None = None) -> list[bool]:
        if symbol is not None:
            validate_symbol(symbol)
        results: list[bool] = []
        for oid, (order, _rem, _ts) in list(self._open_orders.items()):
            if symbol is None or order.symbol == symbol:
                order.status = OrderStatus.CANCELLED
                del self._open_orders[oid]
                results.append(True)
        return results

    async def query_positions(self) -> list[Position]:
        return list(self._positions.values())

    async def query_open_orders(self, symbol: str) -> list[OpenOrder]:
        """Return resting/partially-filled open limit orders for ``symbol``."""
        if symbol:
            validate_symbol(symbol)
        open_list: list[OpenOrder] = []
        for oid, (order, _rem, ts) in self._open_orders.items():
            if not symbol or order.symbol == symbol:
                open_list.append(
                    OpenOrder(
                        id=oid,
                        symbol=order.symbol,
                        side=order.side.value,
                        order_type=order.order_type,
                        price=float(order.price or 0.0),
                        filled_amount=float(order.filled_quantity),
                        status="open",
                        timestamp=ts,
                    )
                )
        return open_list

    async def subscribe(self, channel: str, callback: Any = None) -> None:
        if channel == "ohlcv" and callback is not None:
            self._ws_task = asyncio.create_task(self._mock_ohlcv_loop(callback))
        else:
            logger.debug("PaperGateway.subscribe('%s'): no-op (channel or callback)", channel)

    async def _mock_ohlcv_loop(self, callback: Any) -> None:
        while True:
            await asyncio.sleep(1.0)
            ts = self._clock.now_ms()
            for _symbol, pos in list(self._positions.items()):
                price = pos.current_price
                bar = [[ts, price, price, price, price, 0.0]]
                if inspect.iscoroutinefunction(callback):
                    await callback(bar)
                else:
                    callback(bar)

    def update_market_price(self, symbol: str, price: float) -> None:
        """Update last known price for a symbol (called by data feed)."""
        self._prices[symbol] = price
        pos = self._positions.get(symbol)
        if pos is not None:
            self._positions[symbol] = pos.with_current_price(price)

    def update_orderbook(
        self,
        symbol: str,
        bid: float,
        ask: float,
        *,
        mid_to_last: bool = True,
    ) -> None:
        """Push best bid/ask for optional orderbook fill (W16)."""
        try:
            b = float(bid)
            a = float(ask)
        except (TypeError, ValueError):
            return
        if b <= 0 or a <= 0 or b > a:
            logger.debug(
                "PaperGateway.update_orderbook ignored invalid BBO %s bid=%s ask=%s",
                symbol,
                bid,
                ask,
            )
            return
        self._bbo[symbol] = (b, a)
        self._bbo_ts[symbol] = self._clock.monotonic_s()
        if mid_to_last:
            mid = (b + a) / 2.0
            self.update_market_price(symbol, mid)

    def _bbo_stale(self, symbol: str) -> bool:
        if not self._orderbook_fill_enabled or self._bbo_max_age_sec <= 0:
            return False
        if symbol not in self._bbo:
            return True
        age = self._clock.monotonic_s() - float(self._bbo_ts.get(symbol, 0.0))
        return age > self._bbo_max_age_sec

    def _market_reference_price(self, symbol: str, side: str) -> float:
        """Current known market touch/last price (0.0 if none observed yet)."""
        if self._orderbook_fill_enabled:
            bbo = self._bbo.get(symbol)
            if bbo is not None:
                bid, ask = bbo
                return float(ask) if side == "buy" else float(bid)
        return float(self._prices.get(symbol, 0.0) or 0.0)

    def _resolve_fill_price(
        self,
        symbol: str,
        side: str,
        *,
        order_price: float | None,
    ) -> float:
        """Pick reference fill price before slip (W16 orderbook opt-in)."""
        if self._orderbook_fill_enabled:
            bbo = self._bbo.get(symbol)
            if bbo is not None:
                bid, ask = bbo
                if side == "buy":
                    return float(ask)
                return float(bid)
        if order_price is not None and float(order_price) > 0:
            return float(order_price)
        return float(self._prices.get(symbol, 0.0) or 0.0)

    def _update_position(
        self, symbol: str, quantity: float, price: float, *, strategy_id: str = ""
    ) -> None:
        existing = self._positions.get(symbol)
        if existing is None:
            if abs(quantity) < POSITION_EPSILON:
                return
            self._positions[symbol] = Position(
                symbol=symbol,
                quantity=quantity,
                entry_price=price,
                current_price=price,
                unrealized_pnl=0.0,
                strategy_id=strategy_id,
            )
            return

        new_qty = existing.quantity + quantity
        if abs(new_qty) < POSITION_EPSILON:
            del self._positions[symbol]
            return

        if (quantity > 0 and existing.quantity > 0) or (quantity < 0 and existing.quantity < 0):
            total_cost = existing.entry_price * abs(existing.quantity) + price * abs(quantity)
            avg_price = total_cost / abs(new_qty)
        elif existing.quantity * new_qty < 0:
            avg_price = price
        else:
            avg_price = existing.entry_price

        self._positions[symbol] = Position(
            symbol=symbol,
            quantity=new_qty,
            entry_price=avg_price,
            current_price=price,
            unrealized_pnl=(price - avg_price) * new_qty,
            strategy_id=existing.strategy_id or strategy_id,
        )

    async def fetch_time(self) -> int | None:
        """Return simulated exchange server time in epoch milliseconds."""
        return self._clock.now_ms()

    @property
    def is_connected(self) -> bool:
        return True
