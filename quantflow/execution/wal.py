"""SQLite WAL durable order journal & execution deduplicator (W1-PR3).

Layer: L5 (``quantflow.execution``) — stdlib ``sqlite3`` + L0 only.

Guarantees crash-safe order lifecycle durability on a single host without
external broker/database infrastructure:
- ``PRAGMA journal_mode=WAL; PRAGMA synchronous=FULL; PRAGMA foreign_keys=ON``
- Write-ahead ``INTENT_LOGGED`` persisted BEFORE any gateway ``send_order``
- ``(venue, exec_id)`` deduplication table preventing duplicate WS/REST fills
- Durable ``KillSwitch`` state surviving process crashes / restarts
"""

from __future__ import annotations

import json
import logging
import sqlite3
import threading
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Any

from quantflow.common.clock import Clock, SystemClock
from quantflow.common.models import Order

logger = logging.getLogger(__name__)

__all__ = [
    "SqliteOrderWal",
    "WalOrderRecord",
    "WalOrderState",
]


class WalOrderState(StrEnum):
    """Durable WAL states for a single order intent."""

    INTENT_LOGGED = "intent_logged"
    DISPATCHED = "dispatched"
    PARTIAL = "partial"
    FILLED = "filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"


_TERMINAL_STATES = frozenset(
    {
        WalOrderState.FILLED.value,
        WalOrderState.CANCELLED.value,
        WalOrderState.REJECTED.value,
    }
)


@dataclass(frozen=True, slots=True)
class WalOrderRecord:
    """Snapshot of one persisted row in ``wal_orders``."""

    client_order_id: str
    symbol: str
    side: str
    order_type: str
    quantity: float
    price: float | None
    strategy_id: str
    correlation_id: str
    state: WalOrderState
    exchange_order_id: str
    filled_qty: float
    filled_price: float
    fee: float
    created_at_ms: int
    updated_at_ms: int
    payload_json: str


class SqliteOrderWal:
    """Stdlib ``sqlite3`` WAL journal for crash-safe OMS durability."""

    def __init__(
        self,
        db_path: str | Path = ":memory:",
        *,
        clock: Clock | None = None,
    ) -> None:
        self._db_path = str(db_path)
        self._clock: Clock = clock or SystemClock()
        self._lock = threading.RLock()
        if self._db_path != ":memory:":
            Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(
            self._db_path,
            check_same_thread=False,
            isolation_level=None,  # explicit BEGIN IMMEDIATE transactions
        )
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        with self._lock:
            self._conn.execute("PRAGMA journal_mode=WAL")
            self._conn.execute("PRAGMA synchronous=FULL")
            self._conn.execute("PRAGMA foreign_keys=ON")
            self._conn.execute("PRAGMA busy_timeout=5000")
            self._conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS wal_orders (
                    client_order_id TEXT PRIMARY KEY,
                    symbol TEXT NOT NULL,
                    side TEXT NOT NULL,
                    order_type TEXT NOT NULL,
                    quantity REAL NOT NULL,
                    price REAL,
                    strategy_id TEXT NOT NULL,
                    correlation_id TEXT NOT NULL,
                    state TEXT NOT NULL,
                    exchange_order_id TEXT NOT NULL DEFAULT '',
                    filled_qty REAL NOT NULL DEFAULT 0.0,
                    filled_price REAL NOT NULL DEFAULT 0.0,
                    fee REAL NOT NULL DEFAULT 0.0,
                    created_at_ms INTEGER NOT NULL,
                    updated_at_ms INTEGER NOT NULL,
                    payload_json TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_wal_orders_state
                    ON wal_orders (state);

                CREATE INDEX IF NOT EXISTS idx_wal_orders_exchange_id
                    ON wal_orders (exchange_order_id);

                CREATE TABLE IF NOT EXISTS wal_exec_dedup (
                    venue TEXT NOT NULL,
                    exec_id TEXT NOT NULL,
                    client_order_id TEXT NOT NULL,
                    applied_at_ms INTEGER NOT NULL,
                    PRIMARY KEY (venue, exec_id)
                );

                CREATE TABLE IF NOT EXISTS wal_kill_switch (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    active INTEGER NOT NULL,
                    state TEXT NOT NULL,
                    reason TEXT,
                    updated_at_ms INTEGER NOT NULL
                );
                """
            )

    @staticmethod
    def _row_to_record(row: sqlite3.Row) -> WalOrderRecord:
        return WalOrderRecord(
            client_order_id=str(row["client_order_id"]),
            symbol=str(row["symbol"]),
            side=str(row["side"]),
            order_type=str(row["order_type"]),
            quantity=float(row["quantity"]),
            price=float(row["price"]) if row["price"] is not None else None,
            strategy_id=str(row["strategy_id"]),
            correlation_id=str(row["correlation_id"]),
            state=WalOrderState(str(row["state"])),
            exchange_order_id=str(row["exchange_order_id"]),
            filled_qty=float(row["filled_qty"]),
            filled_price=float(row["filled_price"]),
            fee=float(row["fee"]),
            created_at_ms=int(row["created_at_ms"]),
            updated_at_ms=int(row["updated_at_ms"]),
            payload_json=str(row["payload_json"]),
        )

    def log_intent(self, order: Order) -> WalOrderRecord:
        """Persist ``INTENT_LOGGED`` atomically BEFORE gateway dispatch (idempotent)."""
        coid = order.client_order_id or order.order_id
        if not coid:
            raise ValueError("Order must carry client_order_id or order_id before WAL logging")
        now_ms = self._clock.now_ms()
        payload = json.dumps(
            {
                "symbol": order.symbol,
                "side": order.side.value,
                "order_type": order.order_type,
                "quantity": float(order.quantity),
                "price": order.price,
                "strategy_id": order.strategy_id,
                "params": order.params,
                "correlation_id": order.correlation_id,
            },
            sort_keys=True,
            separators=(",", ":"),
            default=str,
        )
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                self._conn.execute(
                    """
                    INSERT OR IGNORE INTO wal_orders (
                        client_order_id, symbol, side, order_type, quantity, price,
                        strategy_id, correlation_id, state, exchange_order_id,
                        filled_qty, filled_price, fee, created_at_ms, updated_at_ms,
                        payload_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, '', 0.0, 0.0, 0.0, ?, ?, ?)
                    """,
                    (
                        coid,
                        order.symbol,
                        order.side.value,
                        order.order_type,
                        float(order.quantity),
                        float(order.price) if order.price is not None else None,
                        order.strategy_id,
                        order.correlation_id,
                        WalOrderState.INTENT_LOGGED.value,
                        now_ms,
                        now_ms,
                        payload,
                    ),
                )
                row = self._conn.execute(
                    "SELECT * FROM wal_orders WHERE client_order_id = ?",
                    (coid,),
                ).fetchone()
                self._conn.execute("COMMIT")
            except Exception:
                self._conn.execute("ROLLBACK")
                raise
            assert row is not None
            return self._row_to_record(row)

    def mark_dispatched(self, client_order_id: str, exchange_order_id: str) -> None:
        """Transition an intent to ``DISPATCHED`` once the exchange assigns an order id."""
        now_ms = self._clock.now_ms()
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                self._conn.execute(
                    """
                    UPDATE wal_orders
                       SET state = CASE
                               WHEN state IN ('filled', 'cancelled', 'rejected') THEN state
                               ELSE ?
                           END,
                           exchange_order_id = ?,
                           updated_at_ms = ?
                     WHERE client_order_id = ?
                    """,
                    (
                        WalOrderState.DISPATCHED.value,
                        exchange_order_id,
                        now_ms,
                        client_order_id,
                    ),
                )
                self._conn.execute("COMMIT")
            except Exception:
                self._conn.execute("ROLLBACK")
                raise

    def update_partial(
        self,
        client_order_id: str,
        *,
        filled_qty: float,
        filled_price: float,
        fee: float = 0.0,
    ) -> None:
        """Record cumulative partial fill progress (never downgrades terminal states)."""
        now_ms = self._clock.now_ms()
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                self._conn.execute(
                    """
                    UPDATE wal_orders
                       SET state = CASE
                               WHEN state IN ('filled', 'cancelled', 'rejected') THEN state
                               ELSE ?
                           END,
                           filled_qty = MAX(filled_qty, ?),
                           filled_price = CASE WHEN ? > 0 THEN ? ELSE filled_price END,
                           fee = MAX(fee, ?),
                           updated_at_ms = ?
                     WHERE client_order_id = ?
                    """,
                    (
                        WalOrderState.PARTIAL.value,
                        float(filled_qty),
                        float(filled_price),
                        float(filled_price),
                        float(fee),
                        now_ms,
                        client_order_id,
                    ),
                )
                self._conn.execute("COMMIT")
            except Exception:
                self._conn.execute("ROLLBACK")
                raise

    def mark_terminal(
        self,
        client_order_id: str,
        state: WalOrderState,
        *,
        filled_qty: float = 0.0,
        filled_price: float = 0.0,
        fee: float = 0.0,
        exchange_order_id: str = "",
    ) -> None:
        """Mark an order as terminal (``FILLED`` / ``CANCELLED`` / ``REJECTED``)."""
        if state.value not in _TERMINAL_STATES:
            raise ValueError(f"State {state!r} is not a terminal WAL state")
        now_ms = self._clock.now_ms()
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                self._conn.execute(
                    """
                    UPDATE wal_orders
                       SET state = ?,
                           exchange_order_id = CASE
                               WHEN ? != '' THEN ? ELSE exchange_order_id
                           END,
                           filled_qty = MAX(filled_qty, ?),
                           filled_price = CASE WHEN ? > 0 THEN ? ELSE filled_price END,
                           fee = MAX(fee, ?),
                           updated_at_ms = ?
                     WHERE client_order_id = ?
                    """,
                    (
                        state.value,
                        exchange_order_id,
                        exchange_order_id,
                        float(filled_qty),
                        float(filled_price),
                        float(filled_price),
                        float(fee),
                        now_ms,
                        client_order_id,
                    ),
                )
                self._conn.execute("COMMIT")
            except Exception:
                self._conn.execute("ROLLBACK")
                raise

    def record_exec_if_new(self, venue: str, exec_id: str, client_order_id: str = "") -> bool:
        """Atomically record ``(venue, exec_id)``. Returns ``True`` iff first seen."""
        if not venue or not exec_id:
            raise ValueError("venue and exec_id must be non-empty")
        now_ms = self._clock.now_ms()
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                cur = self._conn.execute(
                    """
                    INSERT OR IGNORE INTO wal_exec_dedup (
                        venue, exec_id, client_order_id, applied_at_ms
                    ) VALUES (?, ?, ?, ?)
                    """,
                    (venue.lower(), exec_id, client_order_id, now_ms),
                )
                inserted = cur.rowcount == 1
                self._conn.execute("COMMIT")
                return inserted
            except Exception:
                self._conn.execute("ROLLBACK")
                raise

    def get_order(self, client_order_id: str) -> WalOrderRecord | None:
        """Fetch one order record by ``client_order_id``."""
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM wal_orders WHERE client_order_id = ?",
                (client_order_id,),
            ).fetchone()
            return self._row_to_record(row) if row is not None else None

    def get_by_exchange_id(self, exchange_order_id: str) -> WalOrderRecord | None:
        """Fetch one order record by ``exchange_order_id``."""
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM wal_orders WHERE exchange_order_id = ?",
                (exchange_order_id,),
            ).fetchone()
            return self._row_to_record(row) if row is not None else None

    def list_inflight(self) -> list[WalOrderRecord]:
        """List all non-terminal orders for crash recovery & reconciliation."""
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT * FROM wal_orders
                 WHERE state IN ('intent_logged', 'dispatched', 'partial')
                 ORDER BY created_at_ms ASC, client_order_id ASC
                """
            ).fetchall()
            return [self._row_to_record(row) for row in rows]

    def save_kill_switch_state(
        self,
        *,
        active: bool,
        state: str,
        reason: str | None,
    ) -> None:
        """Durably persist the emergency KillSwitch state across restarts."""
        now_ms = self._clock.now_ms()
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                self._conn.execute(
                    """
                    INSERT INTO wal_kill_switch (id, active, state, reason, updated_at_ms)
                    VALUES (1, ?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        active = excluded.active,
                        state = excluded.state,
                        reason = excluded.reason,
                        updated_at_ms = excluded.updated_at_ms
                    """,
                    (1 if active else 0, state, reason, now_ms),
                )
                self._conn.execute("COMMIT")
            except Exception:
                self._conn.execute("ROLLBACK")
                raise

    def load_kill_switch_state(self) -> dict[str, Any] | None:
        """Load persisted KillSwitch state, or ``None`` if never persisted."""
        with self._lock:
            row = self._conn.execute(
                "SELECT active, state, reason, updated_at_ms FROM wal_kill_switch WHERE id = 1"
            ).fetchone()
            if row is None:
                return None
            return {
                "active": bool(row["active"]),
                "state": str(row["state"]),
                "reason": row["reason"],
                "updated_at_ms": int(row["updated_at_ms"]),
            }

    def close(self) -> None:
        """Close the SQLite connection cleanly."""
        with self._lock:
            self._conn.close()
