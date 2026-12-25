"""SQLite WAL hash-chained TrialLedger (W2-PR2, personal WORM).

Persists every research trial (completed, pruned, failed) in an append-only
SQLite WAL database where every row links to ``prev_hash`` via SHA-256. Any
post-hoc mutation, cherry-picking deletion, or score tampering causes
``verify_chain()`` to return ``False`` (and ``verify_chain_or_raise()`` to fail
closed).
"""

from __future__ import annotations

import hashlib
import json
import math
import sqlite3
import threading
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from quantflow.common.clock import Clock, IdProvider, SystemClock, UuidIdProvider
from quantflow.common.trial_ledger import (
    TrialRecord,
    TrialStatus,
    TrialSummary,
    canonical_params_hash,
    canonical_params_json,
)

GENESIS_HASH = "0" * 64


class TrialLedgerTamperedError(ValueError):
    """Raised when the TrialLedger SHA-256 hash chain fails integrity verification."""


def _clean_float(value: float | None) -> float | None:
    if value is None:
        return None
    f = float(value)
    return f if math.isfinite(f) else None


def _compute_entry_hash(
    *,
    prev_hash: str,
    trial_id: str,
    strategy_id: str,
    symbol: str,
    source: str,
    status: str,
    sharpe_ratio: float | None,
    objective_value: float | None,
    params_hash: str,
    params_json: str,
    metadata_json: str,
    timestamp_ms: int,
) -> str:
    payload = {
        "prev_hash": prev_hash,
        "trial_id": trial_id,
        "strategy_id": strategy_id,
        "symbol": symbol,
        "source": source,
        "status": status,
        "sharpe_ratio": None if sharpe_ratio is None else repr(float(sharpe_ratio)),
        "objective_value": None if objective_value is None else repr(float(objective_value)),
        "params_hash": params_hash,
        "params_json": params_json,
        "metadata_json": metadata_json,
        "timestamp_ms": int(timestamp_ms),
    }
    blob = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


class SQLiteTrialLedger:
    """Append-only, hash-chained SQLite WAL research trial ledger."""

    def __init__(
        self,
        db_path: str | Path,
        *,
        clock: Clock | None = None,
        id_provider: IdProvider | None = None,
    ) -> None:
        self._db_path = Path(db_path)
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._clock: Clock = clock or SystemClock()
        self._ids: IdProvider = id_provider or UuidIdProvider()
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(
            str(self._db_path),
            timeout=30.0,
            isolation_level=None,
            check_same_thread=False,
        )
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        with self._lock:
            self._conn.execute("PRAGMA journal_mode=WAL")
            self._conn.execute("PRAGMA synchronous=FULL")
            self._conn.execute("PRAGMA foreign_keys=ON")
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS trials (
                    seq INTEGER PRIMARY KEY AUTOINCREMENT,
                    trial_id TEXT NOT NULL UNIQUE,
                    strategy_id TEXT NOT NULL,
                    symbol TEXT NOT NULL,
                    source TEXT NOT NULL,
                    status TEXT NOT NULL,
                    sharpe_ratio REAL,
                    objective_value REAL,
                    params_hash TEXT NOT NULL,
                    params_json TEXT NOT NULL,
                    metadata_json TEXT NOT NULL,
                    timestamp_ms INTEGER NOT NULL,
                    prev_hash TEXT NOT NULL,
                    entry_hash TEXT NOT NULL
                )
                """
            )
            self._conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_trials_strat_sym ON trials(strategy_id, symbol)"
            )

    @property
    def db_path(self) -> Path:
        return self._db_path

    def record_trial(
        self,
        *,
        strategy_id: str,
        symbol: str,
        source: str,
        status: TrialStatus | str,
        params: Mapping[str, Any] | None = None,
        sharpe_ratio: float | None = None,
        objective_value: float | None = None,
        metadata: Mapping[str, Any] | None = None,
        trial_id: str | None = None,
    ) -> TrialRecord:
        """Append one trial inside an atomic ``BEGIN IMMEDIATE`` WAL transaction."""
        tid = trial_id or self._ids.next_id("trial")
        ts_ms = int(self._clock.now_ms())
        sr = _clean_float(sharpe_ratio)
        obj = _clean_float(objective_value)
        p_json = canonical_params_json(params)
        p_hash = canonical_params_hash(params)
        m_json = canonical_params_json(metadata)
        status_enum = status if isinstance(status, TrialStatus) else TrialStatus(str(status))

        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                row = self._conn.execute(
                    "SELECT entry_hash FROM trials ORDER BY seq DESC LIMIT 1"
                ).fetchone()
                prev_hash = str(row["entry_hash"]) if row is not None else GENESIS_HASH
                entry_hash = _compute_entry_hash(
                    prev_hash=prev_hash,
                    trial_id=tid,
                    strategy_id=strategy_id,
                    symbol=symbol,
                    source=source,
                    status=status_enum.value,
                    sharpe_ratio=sr,
                    objective_value=obj,
                    params_hash=p_hash,
                    params_json=p_json,
                    metadata_json=m_json,
                    timestamp_ms=ts_ms,
                )
                self._conn.execute(
                    """
                    INSERT INTO trials (
                        trial_id, strategy_id, symbol, source, status,
                        sharpe_ratio, objective_value, params_hash, params_json,
                        metadata_json, timestamp_ms, prev_hash, entry_hash
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        tid,
                        strategy_id,
                        symbol,
                        source,
                        status_enum.value,
                        sr,
                        obj,
                        p_hash,
                        p_json,
                        m_json,
                        ts_ms,
                        prev_hash,
                        entry_hash,
                    ),
                )
                self._conn.execute("COMMIT")
            except Exception:
                self._conn.execute("ROLLBACK")
                raise

        return TrialRecord(
            trial_id=tid,
            strategy_id=strategy_id,
            symbol=symbol,
            source=source,
            status=status_enum,
            sharpe_ratio=sr,
            objective_value=obj,
            params_hash=p_hash,
            params_json=p_json,
            timestamp_ms=ts_ms,
            metadata_json=m_json,
            prev_hash=prev_hash,
            entry_hash=entry_hash,
        )

    def _build_where(
        self,
        *,
        strategy_id: str | None = None,
        symbol: str | None = None,
    ) -> tuple[str, list[Any]]:
        clauses: list[str] = []
        args: list[Any] = []
        if strategy_id is not None:
            clauses.append("strategy_id = ?")
            args.append(strategy_id)
        if symbol is not None:
            clauses.append("symbol = ?")
            args.append(symbol)
        where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
        return where, args

    def list_trials(
        self,
        *,
        strategy_id: str | None = None,
        symbol: str | None = None,
    ) -> list[TrialRecord]:
        """Return matching trials in chronological insertion order."""
        where, args = self._build_where(strategy_id=strategy_id, symbol=symbol)
        with self._lock:
            rows = self._conn.execute(
                f"SELECT * FROM trials{where} ORDER BY seq ASC",
                args,
            ).fetchall()
        return [
            TrialRecord(
                trial_id=str(r["trial_id"]),
                strategy_id=str(r["strategy_id"]),
                symbol=str(r["symbol"]),
                source=str(r["source"]),
                status=TrialStatus(str(r["status"])),
                sharpe_ratio=None if r["sharpe_ratio"] is None else float(r["sharpe_ratio"]),
                objective_value=(
                    None if r["objective_value"] is None else float(r["objective_value"])
                ),
                params_hash=str(r["params_hash"]),
                params_json=str(r["params_json"]),
                timestamp_ms=int(r["timestamp_ms"]),
                metadata_json=str(r["metadata_json"]),
                prev_hash=str(r["prev_hash"]),
                entry_hash=str(r["entry_hash"]),
            )
            for r in rows
        ]

    def verify_chain(self) -> bool:
        """Verify SHA-256 hash chain from GENESIS across every stored row."""
        with self._lock:
            rows = self._conn.execute("SELECT * FROM trials ORDER BY seq ASC").fetchall()
        expected_prev = GENESIS_HASH
        for row in rows:
            if str(row["prev_hash"]) != expected_prev:
                return False
            sr = None if row["sharpe_ratio"] is None else float(row["sharpe_ratio"])
            obj = None if row["objective_value"] is None else float(row["objective_value"])
            recomputed = _compute_entry_hash(
                prev_hash=expected_prev,
                trial_id=str(row["trial_id"]),
                strategy_id=str(row["strategy_id"]),
                symbol=str(row["symbol"]),
                source=str(row["source"]),
                status=str(row["status"]),
                sharpe_ratio=sr,
                objective_value=obj,
                params_hash=str(row["params_hash"]),
                params_json=str(row["params_json"]),
                metadata_json=str(row["metadata_json"]),
                timestamp_ms=int(row["timestamp_ms"]),
            )
            if str(row["entry_hash"]) != recomputed:
                return False
            expected_prev = recomputed
        return True

    def verify_chain_or_raise(self) -> None:
        """Raise :class:`TrialLedgerTamperedError` if the chain is invalid."""
        if not self.verify_chain():
            raise TrialLedgerTamperedError(f"TrialLedger SHA-256 chain tampered in {self._db_path}")

    def count_trials(
        self,
        *,
        strategy_id: str | None = None,
        symbol: str | None = None,
    ) -> int:
        """Count all trials (completed + pruned + failed) matching filter."""
        where, args = self._build_where(strategy_id=strategy_id, symbol=symbol)
        with self._lock:
            row = self._conn.execute(f"SELECT COUNT(*) AS c FROM trials{where}", args).fetchone()
        return int(row["c"])

    def query_summary(
        self,
        *,
        strategy_id: str | None = None,
        symbol: str | None = None,
    ) -> TrialSummary:
        """Aggregate trial counts and sample Sharpe variance ``V[{SR_n}]``."""
        records = self.list_trials(strategy_id=strategy_id, symbol=symbol)
        completed = sum(1 for r in records if r.status == TrialStatus.COMPLETED)
        pruned = sum(1 for r in records if r.status == TrialStatus.PRUNED)
        failed = sum(1 for r in records if r.status == TrialStatus.FAILED)
        sharpes = tuple(
            r.sharpe_ratio
            for r in records
            if r.sharpe_ratio is not None and math.isfinite(r.sharpe_ratio)
        )
        if len(sharpes) >= 2:
            mean_sr = sum(sharpes) / len(sharpes)
            sr_var = sum((s - mean_sr) ** 2 for s in sharpes) / (len(sharpes) - 1)
        else:
            sr_var = 0.0
        max_sr = max(sharpes) if sharpes else None
        return TrialSummary(
            n_trials=len(records),
            completed_count=completed,
            pruned_count=pruned,
            failed_count=failed,
            sharpes=sharpes,
            sr_variance=float(sr_var),
            max_sharpe=max_sr,
            chain_valid=self.verify_chain(),
        )

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    def __enter__(self) -> SQLiteTrialLedger:
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.close()
