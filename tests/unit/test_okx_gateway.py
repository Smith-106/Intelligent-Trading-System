"""Tests for the OKX gateway."""

from __future__ import annotations

import pytest

from quantflow.common.models import Order, OrderSide
from quantflow.execution.gateway_base import GatewayError
from quantflow.execution.okx_gateway import OKXGateway


class _FakeExchange:
    def __init__(self):
        self.sandbox_mode = False
        self.markets: dict[str, object] = {"BTC/USDT": {}, "ETH/USDT": {}}
        self.closed = False
        self.order_requests: list[dict[str, object]] = []
        self.cancel_requests: list[tuple[str, str]] = []
        self.cancel_all_requests: list[dict[str, object]] = []
        self.positions_payload: list[dict[str, object]] = [
            {
                "symbol": "BTC/USDT",
                "contracts": "2",
                "entryPrice": "50000",
                "markPrice": "52000",
                "unrealizedPnl": "4000",
            },
            {
                "symbol": "ETH/USDT",
                "contracts": "0",
                "entryPrice": "3000",
                "markPrice": "2900",
                "unrealizedPnl": "-100",
            },
        ]
        self.fail_create = False
        self.fail_cancel = False
        self.fail_cancel_all = False
        self.fail_positions = False
        self.fail_balance = False
        # ISS-20260723-005: spot-mode balance payload. Spot query_positions
        # derives holdings from fetch_balance; the quote (USDT) is cash and
        # is excluded, BTC is a real holding. Zero-balance assets are skipped.
        self.balance_payload: dict[str, object] = {
            "total": {"BTC": "0.5", "ETH": "0.0", "USDT": "10000"},
            "free": {"BTC": "0.4", "USDT": "9000"},
            "used": {"BTC": "0.1", "USDT": "1000"},
        }
        self.ticker_last: dict[str, float] = {"BTC/USDT": 50000.0}
        self.open_orders_payload: list[dict[str, object]] = []

    def set_sandbox_mode(self, enabled: bool) -> None:
        self.sandbox_mode = enabled

    async def load_markets(self) -> dict[str, object]:
        return self.markets

    async def close(self) -> None:
        self.closed = True

    async def create_order(self, **kwargs: object) -> dict[str, object]:
        if self.fail_create:
            raise RuntimeError("order failed")
        self.order_requests.append(kwargs)
        return {"id": "oid-123"}

    async def cancel_order(self, order_id: str, symbol: str) -> None:
        if self.fail_cancel:
            raise RuntimeError("cancel failed")
        self.cancel_requests.append((order_id, symbol))

    async def cancel_all_orders(self, params: dict[str, object]) -> list[dict[str, object]]:
        if self.fail_cancel_all:
            raise RuntimeError("cancel all failed")
        self.cancel_all_requests.append(params)
        return [{"id": "1"}, {"id": "2"}]

    async def fetch_positions(self) -> list[dict[str, object]]:
        if self.fail_positions:
            raise RuntimeError("positions failed")
        return self.positions_payload

    async def fetch_balance(self) -> dict[str, object]:
        if self.fail_balance:
            raise RuntimeError("balance failed")
        return self.balance_payload

    async def fetch_ticker(self, symbol: str) -> dict[str, object]:
        return {"last": self.ticker_last.get(symbol, 0.0)}

    async def fetch_open_orders(self, symbol: str = "") -> list[dict[str, object]]:
        return self.open_orders_payload


@pytest.mark.asyncio
async def test_connect_sets_exchange_and_sandbox(monkeypatch: pytest.MonkeyPatch) -> None:
    exchange = _FakeExchange()

    def build_okx(config: dict[str, object]) -> _FakeExchange:
        assert config["apiKey"] == "k"
        assert config["secret"] == "s"
        assert config["password"] == "p"
        assert config["enableRateLimit"] is True
        return exchange

    import ccxt.async_support as ccxt

    monkeypatch.setattr(ccxt, "okx", build_okx)
    gateway = OKXGateway(sandbox=False)

    await gateway.connect({"api_key": "k", "secret": "s", "passphrase": "p", "sandbox": True})

    assert gateway.is_connected is True
    assert gateway._exchange is exchange
    assert exchange.sandbox_mode is True


@pytest.mark.asyncio
async def test_disconnect_resets_connection() -> None:
    gateway = OKXGateway()
    exchange = _FakeExchange()
    gateway._exchange = exchange
    gateway._connected = True

    await gateway.disconnect()

    assert gateway.is_connected is False
    assert gateway._exchange is None
    assert exchange.closed is True


@pytest.mark.asyncio
async def test_ensure_connected_returns_when_already_connected() -> None:
    gateway = OKXGateway()
    gateway._exchange = _FakeExchange()
    gateway._connected = True

    await gateway.ensure_connected()

    assert gateway.is_connected is True


@pytest.mark.asyncio
async def test_ensure_connected_retries_until_success(monkeypatch: pytest.MonkeyPatch) -> None:
    gateway = OKXGateway()
    gateway._max_reconnect_attempts = 3
    attempts = {"count": 0}

    async def fake_connect(config=None) -> None:
        attempts["count"] += 1
        if attempts["count"] < 3:
            raise RuntimeError("still down")
        gateway._connected = True
        gateway._exchange = _FakeExchange()

    async def fake_sleep(seconds: float) -> None:
        return None

    gateway.connect = fake_connect
    monkeypatch.setattr("quantflow.execution.okx_gateway.asyncio.sleep", fake_sleep)

    await gateway.ensure_connected()

    assert attempts["count"] == 3
    assert gateway.is_connected is True


@pytest.mark.asyncio
async def test_ensure_connected_stops_after_max_attempts(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    gateway = OKXGateway()
    gateway._max_reconnect_attempts = 2
    attempts = {"count": 0}

    async def fake_connect(config=None) -> None:
        attempts["count"] += 1
        raise RuntimeError("still down")

    async def fake_sleep(seconds: float) -> None:
        return None

    gateway.connect = fake_connect
    monkeypatch.setattr("quantflow.execution.okx_gateway.asyncio.sleep", fake_sleep)

    # Fail-closed (odyssey-improve SEC-H5/REL-H3): after exhausting reconnects
    # the gateway raises GatewayError instead of silently returning, so
    # callers cannot proceed against a dead exchange.
    with pytest.raises(GatewayError):
        await gateway.ensure_connected()

    assert attempts["count"] == 2
    assert gateway.is_connected is False


@pytest.mark.asyncio
async def test_send_order_requires_connection() -> None:
    gateway = OKXGateway()
    order = Order(
        order_id="",
        symbol="BTC/USDT",
        side=OrderSide.BUY,
        order_type="market",
        quantity=0.1,
    )

    with pytest.raises(RuntimeError, match="Not connected"):
        await gateway.send_order(order)


@pytest.mark.asyncio
async def test_send_order_submits_buy_and_sell_orders() -> None:
    gateway = OKXGateway()
    exchange = _FakeExchange()
    gateway._exchange = exchange
    gateway._connected = True

    buy_order = Order(
        order_id="",
        symbol="BTC/USDT",
        side=OrderSide.BUY,
        order_type="limit",
        quantity=0.5,
        price=50000,
    )
    sell_order = Order(
        order_id="",
        symbol="ETH/USDT",
        side=OrderSide.SELL,
        order_type="market",
        quantity=1.0,
        price=3000,
    )

    buy_id = await gateway.send_order(buy_order)
    sell_id = await gateway.send_order(sell_order)

    assert buy_id == "oid-123"
    assert sell_id == "oid-123"
    assert exchange.order_requests[0]["side"] == "buy"
    assert exchange.order_requests[1]["side"] == "sell"


@pytest.mark.asyncio
async def test_send_order_marks_connection_down_on_failure() -> None:
    gateway = OKXGateway()
    exchange = _FakeExchange()
    exchange.fail_create = True
    gateway._exchange = exchange
    gateway._connected = True
    order = Order(
        order_id="",
        symbol="BTC/USDT",
        side=OrderSide.BUY,
        order_type="limit",
        quantity=0.5,
        price=50000,
    )

    with pytest.raises(RuntimeError, match="order failed"):
        await gateway.send_order(order)

    assert gateway.is_connected is False


@pytest.mark.asyncio
async def test_send_order_rejects_invalid_symbol() -> None:
    """ISS-020: a malformed symbol is rejected at the execution choke point
    before it reaches create_order (whose error body may echo it)."""
    gateway = OKXGateway()
    exchange = _FakeExchange()
    gateway._exchange = exchange
    gateway._connected = True
    order = Order(
        order_id="",
        symbol="BTC' OR '1'='1",  # SQL-injection-shaped symbol
        side=OrderSide.BUY,
        order_type="limit",
        quantity=0.5,
        price=50000,
    )
    with pytest.raises(ValueError):
        await gateway.send_order(order)
    # No order request was forwarded to the exchange.
    assert exchange.order_requests == []


@pytest.mark.asyncio
async def test_cancel_order_rejects_invalid_symbol() -> None:
    """ISS-020: cancel_order validates symbol before forwarding to exchange."""
    gateway = OKXGateway()
    exchange = _FakeExchange()
    gateway._exchange = exchange
    gateway._connected = True
    with pytest.raises(ValueError):
        await gateway.cancel_order("1", "../../etc/passwd")
    assert exchange.cancel_requests == []


@pytest.mark.asyncio
async def test_cancel_order_handles_success_failure_and_missing_exchange() -> None:
    gateway = OKXGateway()
    assert await gateway.cancel_order("1", "BTC/USDT") is False

    exchange = _FakeExchange()
    gateway._exchange = exchange
    assert await gateway.cancel_order("1", "BTC/USDT") is True

    exchange.fail_cancel = True
    assert await gateway.cancel_order("2", "BTC/USDT") is False


@pytest.mark.asyncio
async def test_cancel_all_orders_handles_success_failure_and_missing_exchange() -> None:
    gateway = OKXGateway()
    assert await gateway.cancel_all_orders() == []

    exchange = _FakeExchange()
    gateway._exchange = exchange
    assert await gateway.cancel_all_orders("BTC/USDT") == [True, True]
    assert exchange.cancel_all_requests == [{"symbol": "BTC/USDT"}]

    exchange.fail_cancel_all = True
    # Fail-closed (W0-PR2): cancel_all_orders raises GatewayError on failure
    # instead of silently returning [] (indistinguishable from no orders).
    with pytest.raises(GatewayError, match="cancel_all_orders failed"):
        await gateway.cancel_all_orders()
    assert gateway.is_connected is False


@pytest.mark.asyncio
async def test_query_positions_filters_zero_contracts_and_handles_failures() -> None:
    # ISS-20260723-005: this exercises the swap branch (contracts schema).
    gateway = OKXGateway(market_type="swap")
    # Fail-closed (odyssey-improve SEC-H5): a not-connected gateway raises
    # rather than returning [] (which is indistinguishable from "no positions").
    with pytest.raises(GatewayError):
        await gateway.query_positions()

    exchange = _FakeExchange()
    gateway._exchange = exchange
    gateway._connected = True
    positions = await gateway.query_positions()

    assert len(positions) == 1
    assert positions[0].symbol == "BTC/USDT"
    assert positions[0].quantity == 2.0
    assert positions[0].entry_price == 50000.0
    assert positions[0].current_price == 52000.0
    assert positions[0].unrealized_pnl == 4000.0

    # Fail-closed: a fetch_positions failure raises GatewayError (not []),
    # so KillSwitch cannot mistake a failed query for "no positions to close".
    exchange.fail_positions = True
    with pytest.raises(GatewayError):
        await gateway.query_positions()
    assert gateway.is_connected is False


@pytest.mark.asyncio
async def test_ctor_rejects_invalid_market_type() -> None:
    """ISS-20260723-005: market_type is validated at construction — only
    'spot' and 'swap' (the OKX defaultType vocabulary) are accepted, so a
    typo cannot silently fall through to the spot branch."""
    with pytest.raises(ValueError, match="Invalid market_type"):
        OKXGateway(market_type="margin")


@pytest.mark.asyncio
async def test_connect_uses_market_type_for_default_type(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """ISS-20260723-005: connect() forwards market_type to options.defaultType
    so the account scope and the query_positions branch agree."""
    captured: dict[str, object] = {}
    exchange = _FakeExchange()

    def build_okx(config: dict[str, object]) -> _FakeExchange:
        captured.update(config)
        return exchange

    import ccxt.async_support as ccxt

    monkeypatch.setattr(ccxt, "okx", build_okx)
    gateway = OKXGateway(sandbox=False, market_type="swap")

    await gateway.connect({"api_key": "k", "secret": "s", "passphrase": "p"})

    assert captured["options"] == {"defaultType": "swap"}
    assert gateway.is_connected is True


@pytest.mark.asyncio
async def test_query_positions_spot_derives_holdings_from_balance() -> None:
    """ISS-20260723-005: spot mode has no derivatives positions — fetch_positions
    returns [] — so query_positions derives holdings from fetch_balance. Each
    non-quote asset with a non-zero total balance is a Position; the quote
    currency (USDT) is excluded as cash; zero-balance assets are skipped."""
    gateway = OKXGateway(market_type="spot")

    # Fail-closed in spot mode too: a not-connected gateway raises.
    with pytest.raises(GatewayError):
        await gateway.query_positions()

    exchange = _FakeExchange()
    gateway._exchange = exchange
    gateway._connected = True
    positions = await gateway.query_positions()

    # Only BTC (total 0.5) survives — ETH is 0, USDT is the quote (cash).
    assert len(positions) == 1
    assert positions[0].symbol == "BTC/USDT"
    assert positions[0].quantity == 0.5
    # Spot carries no entry/PnL — documented limitation (defaults to 0).
    assert positions[0].entry_price == 0.0
    assert positions[0].unrealized_pnl == 0.0
    # current_price comes from the spot ticker (BTC/USDT last=50000).
    assert positions[0].current_price == 50000.0

    # Fail-closed: a fetch_balance failure raises GatewayError (not []).
    exchange.fail_balance = True
    with pytest.raises(GatewayError):
        await gateway.query_positions()
    assert gateway.is_connected is False


@pytest.mark.asyncio
async def test_query_positions_spot_skips_assets_without_ticker() -> None:
    """ISS-20260723-005: a spot asset with no available ticker (delisted pair
    or rate-limited fetch_ticker) still appears as a Position — current_price
    falls back to 0 rather than dropping the holding."""
    gateway = OKXGateway(market_type="spot")
    exchange = _FakeExchange()
    # DOGE holding, but no DOGE/USDT ticker configured → current_price=0.
    exchange.balance_payload = {"total": {"DOGE": "1000.0", "USDT": "500"}}
    exchange.ticker_last = {}
    gateway._exchange = exchange
    gateway._connected = True

    positions = await gateway.query_positions()

    assert len(positions) == 1
    assert positions[0].symbol == "DOGE/USDT"
    assert positions[0].quantity == 1000.0
    assert positions[0].current_price == 0.0


@pytest.mark.asyncio
async def test_send_order_prefers_explicit_client_order_id() -> None:
    """W0-PR2: explicit order.client_order_id takes precedence over order_id."""
    gateway = OKXGateway()
    exchange = _FakeExchange()
    gateway._exchange = exchange
    gateway._connected = True
    order = Order(
        order_id="local-fallback",
        client_order_id="cid-explicit-001",
        symbol="BTC/USDT",
        side=OrderSide.BUY,
        order_type="limit",
        quantity=0.25,
        price=50000.0,
    )

    await gateway.send_order(order)

    assert exchange.order_requests[-1]["params"]["clientOrderId"] == "cid-explicit-001"


@pytest.mark.asyncio
async def test_query_swap_positions_preserves_signed_short_and_long_quantities() -> None:
    """W0-PR2: swap positions preserve signed quantities for shorts so KillSwitch
    closes them with BUY instead of doubling with SELL."""
    gateway = OKXGateway(market_type="swap")
    exchange = _FakeExchange()
    exchange.positions_payload = [
        {
            "symbol": "BTC/USDT:USDT",
            "contracts": "2.0",
            "side": "short",
            "entryPrice": "50000",
            "markPrice": "49000",
            "unrealizedPnl": "2000",
        },
        {
            "symbol": "ETH/USDT:USDT",
            "contracts": "3.5",
            "side": "long",
            "entryPrice": "3000",
            "markPrice": "3100",
            "unrealizedPnl": "350",
        },
        {
            "symbol": "SOL/USDT:USDT",
            "contracts": "-4.0",
            "entryPrice": "150",
            "markPrice": "140",
            "unrealizedPnl": "40",
        },
    ]
    gateway._exchange = exchange
    gateway._connected = True

    positions = await gateway.query_positions()

    by_sym = {p.symbol: p for p in positions}
    assert by_sym["BTC/USDT:USDT"].quantity == pytest.approx(-2.0)
    assert by_sym["ETH/USDT:USDT"].quantity == pytest.approx(3.5)
    assert by_sym["SOL/USDT:USDT"].quantity == pytest.approx(-4.0)


@pytest.mark.asyncio
async def test_query_open_orders_converts_ccxt_ms_timestamp_to_seconds() -> None:
    """W0-PR2: CCXT epoch-ms timestamps are normalized to seconds for reconciliation."""
    gateway = OKXGateway()
    exchange = _FakeExchange()
    exchange.open_orders_payload = [
        {
            "id": "o-ms",
            "symbol": "BTC/USDT",
            "side": "buy",
            "type": "limit",
            "price": "50000",
            "filled": "0.1",
            "status": "open",
            "timestamp": 1_700_000_000_000,
        },
        {
            "id": "o-sec",
            "symbol": "BTC/USDT",
            "side": "sell",
            "type": "limit",
            "price": "51000",
            "filled": "0.0",
            "status": "open",
            "timestamp": 1_700_000_000,
        },
    ]
    gateway._exchange = exchange
    gateway._connected = True

    orders = await gateway.query_open_orders("BTC/USDT")

    assert len(orders) == 2
    assert orders[0].timestamp == pytest.approx(1_700_000_000.0)
    assert orders[1].timestamp == pytest.approx(1_700_000_000.0)


@pytest.mark.asyncio
async def test_connect_without_config_reuses_last_connect_config(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """connect(None) reuses cached credentials for mid-session reconnects."""
    captured: list[dict[str, object]] = []
    exchange = _FakeExchange()

    def build_okx(config: dict[str, object]) -> _FakeExchange:
        captured.append(config)
        return exchange

    import ccxt.async_support as ccxt

    monkeypatch.setattr(ccxt, "okx", build_okx)
    gateway = OKXGateway(sandbox=False)
    await gateway.connect({"api_key": "k1", "secret": "s1", "passphrase": "p1"})
    await gateway.connect(None)

    assert len(captured) == 2
    assert captured[1]["apiKey"] == "k1"
