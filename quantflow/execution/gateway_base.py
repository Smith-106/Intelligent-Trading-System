"""Abstract gateway interface for exchange connectivity.

Defines the canonical interface that all gateways (OKX, Paper, etc.) must implement.
Matches the documented API: connect, send_order, cancel_order, query_positions.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from quantflow.common.models import Order, Position


class OpenOrder:
    """Lightweight representation of an open order from exchange side.

    Used by ReconciliationEngine to detect orphan orders (ISS-20260720-004).
    """

    def __init__(
        self,
        id: str,
        symbol: str,
        side: str,
        order_type: str,
        price: float,
        filled_amount: float,
        status: str,
        timestamp: float,
    ) -> None:
        self.id = id
        self.symbol = symbol
        self.side = side
        self.order_type = order_type
        self.price = price
        self.filled_amount = filled_amount
        self.status = status
        self.timestamp = timestamp

    def __repr__(self) -> str:
        return f"OpenOrder(id={self.id}, symbol={self.symbol}, status={self.status})"


class GatewayError(RuntimeError):
    """Typed failure for a gateway operation (odyssey-improve SEC-H5/REL-H2).

    Distinct from a benign empty result: a ``GatewayError`` means the gateway
    could not complete the request (reconnect failed, query timed out, parse
    error). Callers that MUST know the difference — notably KillSwitch —
    branch on this instead of silently treating ``[]`` as "no positions",
    which previously caused an emergency stop to report success while real
    positions stayed open on the exchange.
    """


class GatewayBase(ABC):
    """Base class for all trading gateways.

    Subclasses must implement: connect, send_order, cancel_order, query_positions.
    Optional overrides: disconnect, cancel_all_orders, update_market_price, subscribe.
    """

    @abstractmethod
    async def connect(self, config: dict[str, Any] | None = None) -> None:
        """Connect to the exchange.

        Args:
            config: Exchange-specific configuration (API keys, sandbox mode, etc.).
        """

    @abstractmethod
    async def send_order(self, order: Order) -> str:
        """Send an order to the exchange.

        Args:
            order: Order object with symbol, side, type, quantity, price.

        Returns:
            Exchange-assigned order ID as string.
        """

    @abstractmethod
    async def cancel_order(self, order_id: str, symbol: str) -> bool:
        """Cancel an existing order.

        Args:
            order_id: Exchange order ID to cancel.
            symbol: Trading pair symbol (required by some exchanges).

        Returns:
            True if cancellation succeeded, False otherwise.
        """

    @abstractmethod
    async def query_positions(self) -> list[Position]:
        """Query all open positions.

        Raises ``GatewayError`` on failure (do not return ``[]`` to mean
        "query failed" — that is indistinguishable from a genuine empty
        result and breaks fail-closed callers like KillSwitch).

        ISS-20260723-005 (spot limitation): in spot mode (OKXGateway
        ``market_type='spot'``) there are no persistent leveraged positions;
        OKX ``fetch_positions`` returns ``[]``. The spot gateway therefore
        derives holdings from ``fetch_balance`` (each non-quote asset with a
        non-zero balance is a Position). Spot Positions carry no
        entry_price/unrealized_pnl (those default to 0) — spot KillSwitch
        flattens by quantity, not PnL. Swap mode reads the derivatives
        ``contracts`` schema as before.

        Returns:
            List of Position objects for all open positions (empty if none).
        """

    @abstractmethod
    async def query_open_orders(self, symbol: str) -> list[OpenOrder]:
        """Query currently open orders from exchange side.

        ISS-20260720-004 (Reconciliation): This method enables detection of
        orphan orders — orders that exist on the exchange but are not tracked
        locally. Without this capability, position drift can accumulate silently.

        Args:
            symbol: Trading pair to query (e.g., "BTC/USDT")

        Returns:
            List of OpenOrder objects for all open orders on exchange side.
            Empty list if no open orders exist.

        Raises:
            GatewayError: If query fails (network error, API error, etc.)

        Implementation Notes:
            - OKXGateway: Use CCXT's fetch_open_orders() method
            - PaperGateway: Return locally tracked pending orders
            - Must handle rate limiting with exponential backoff
            - Should cache results briefly (5-10s) to avoid excessive API calls
        """

    async def disconnect(self) -> None:
        """Disconnect from the exchange. Override if cleanup needed."""

    async def cancel_all_orders(self, symbol: str | None = None) -> list[bool]:
        """Cancel all open orders, optionally filtered by symbol.

        Returns:
            List of cancellation results.
        """
        return []

    def update_market_price(self, symbol: str, price: float) -> None:
        """Push a mark-price update to the gateway (optional override).

        PaperGateway overrides this to revalue its local book; OKXGateway
        leaves it as a no-op (live mark prices come from the exchange feed).
        Declared on the base (odyssey-improve ARCH-M2) so ExecutionEngine
        calls it directly instead of getattr/callable duck-typing past the
        interface, which broke live/paper parity for gateway-side marks.
        """

    def update_orderbook(
        self,
        symbol: str,
        bid: float,
        ask: float,
        *,
        mid_to_last: bool = True,
    ) -> None:
        """Push best bid/ask (optional override; W18b).

        PaperGateway stores BBO for opt-in orderbook fills. OKX/live leave
        this as a no-op (exchange feed owns the book).
        """

    async def fetch_time(self) -> int | None:
        """Fetch exchange server time in epoch milliseconds (optional override).

        Returns ``None`` when the gateway does not expose a time endpoint.
        Concrete default keeps custom and test ``GatewayBase`` subclasses
        instantiable without modification.
        """
        return None

    async def subscribe(self, channel: str, callback: Any = None) -> None:
        """Subscribe to a market data channel. Override for WebSocket support."""
