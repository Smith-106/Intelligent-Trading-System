"""9-field SHA-256 hash-chained decision audit sink (W1-PR3).

Layer: L0 (``quantflow.common``) — stdlib + L0 ``clock`` only.

Implements the personal-edition WORM-equivalent audit log: every material
decision (order intent, pre-trade allow/reject, fill, kill switch, degradation
transition, reconciliation) is persisted as a canonical 9-field record chained
via SHA-256 (``prev_hash -> entry_hash``) with optional HMAC-SHA256 signing and
``fsync`` durability. Any byte-level tampering, deletion, or reordering causes
:meth:`HashChainedAuditSink.verify_chain` to return ``False``.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import logging
import os
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol, runtime_checkable

from quantflow.common.clock import (
    Clock,
    IdProvider,
    SystemClock,
    UuidIdProvider,
)

logger = logging.getLogger(__name__)

GENESIS_HASH = "0" * 64

__all__ = [
    "GENESIS_HASH",
    "DecisionAuditRecord",
    "DecisionAuditSink",
    "HashChainedAuditSink",
    "NullDecisionAuditSink",
    "compute_payload_hash",
]


def compute_payload_hash(payload: dict[str, Any] | None) -> str:
    """Compute canonical SHA-256 digest of a decision payload dictionary."""
    canonical = json.dumps(payload or {}, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


@dataclass(frozen=True, slots=True)
class DecisionAuditRecord:
    """Canonical 9-field tamper-evident audit record.

    Required 9 core fields:
    1. ``record_id``
    2. ``timestamp_ms``
    3. ``correlation_id``
    4. ``strategy_id``
    5. ``symbol``
    6. ``decision``
    7. ``reason``
    8. ``payload_hash``
    9. ``prev_hash`` (paired with ``entry_hash`` for chain integrity)
    """

    record_id: str
    timestamp_ms: int
    correlation_id: str
    strategy_id: str
    symbol: str
    decision: str
    reason: str
    payload_hash: str
    prev_hash: str
    entry_hash: str = ""
    hmac_signature: str = ""

    def core_dict(self) -> dict[str, Any]:
        """Return the 9 core fields hashed to produce ``entry_hash``."""
        return {
            "record_id": self.record_id,
            "timestamp_ms": int(self.timestamp_ms),
            "correlation_id": self.correlation_id,
            "strategy_id": self.strategy_id,
            "symbol": self.symbol,
            "decision": self.decision,
            "reason": self.reason,
            "payload_hash": self.payload_hash,
            "prev_hash": self.prev_hash,
        }

    def compute_entry_hash(self) -> str:
        """Compute deterministic SHA-256 digest over the 9 core fields."""
        canonical = json.dumps(self.core_dict(), sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def to_dict(self) -> dict[str, Any]:
        """Serialize full record including ``entry_hash`` and optional HMAC."""
        out = self.core_dict()
        out["entry_hash"] = self.entry_hash
        if self.hmac_signature:
            out["hmac_signature"] = self.hmac_signature
        return out

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> DecisionAuditRecord:
        """Reconstruct a record from a parsed JSON mapping."""
        return cls(
            record_id=str(raw["record_id"]),
            timestamp_ms=int(raw["timestamp_ms"]),
            correlation_id=str(raw["correlation_id"]),
            strategy_id=str(raw["strategy_id"]),
            symbol=str(raw["symbol"]),
            decision=str(raw["decision"]),
            reason=str(raw["reason"]),
            payload_hash=str(raw["payload_hash"]),
            prev_hash=str(raw["prev_hash"]),
            entry_hash=str(raw.get("entry_hash", "")),
            hmac_signature=str(raw.get("hmac_signature", "")),
        )


@runtime_checkable
class DecisionAuditSink(Protocol):
    """Append-only tamper-evident audit sink contract."""

    def record(
        self,
        *,
        decision: str,
        reason: str = "",
        symbol: str = "",
        strategy_id: str = "",
        correlation_id: str = "",
        payload: dict[str, Any] | None = None,
    ) -> DecisionAuditRecord:
        """Append one 9-field audit entry and return the sealed record."""
        ...

    def verify_chain(self) -> bool:
        """Verify SHA-256 hash chain (and HMAC if configured) integrity."""
        ...


class NullDecisionAuditSink:
    """No-op audit sink used when auditing is disabled."""

    def __init__(
        self,
        *,
        clock: Clock | None = None,
        id_provider: IdProvider | None = None,
    ) -> None:
        self._clock: Clock = clock or SystemClock()
        self._id_provider: IdProvider = id_provider or UuidIdProvider()

    def record(
        self,
        *,
        decision: str,
        reason: str = "",
        symbol: str = "",
        strategy_id: str = "",
        correlation_id: str = "",
        payload: dict[str, Any] | None = None,
    ) -> DecisionAuditRecord:
        base = DecisionAuditRecord(
            record_id=self._id_provider.next_id("AUD"),
            timestamp_ms=self._clock.now_ms(),
            correlation_id=correlation_id,
            strategy_id=strategy_id,
            symbol=symbol,
            decision=decision,
            reason=reason,
            payload_hash=compute_payload_hash(payload),
            prev_hash=GENESIS_HASH,
        )
        return DecisionAuditRecord(
            **base.core_dict(),
            entry_hash=base.compute_entry_hash(),
        )

    def verify_chain(self) -> bool:
        return True


class HashChainedAuditSink:
    """Append-only SHA-256 hash-chained decision audit log (JSONL + fsync or in-memory)."""

    def __init__(
        self,
        path: str | Path | None = None,
        *,
        hmac_secret: str | None = None,
        clock: Clock | None = None,
        id_provider: IdProvider | None = None,
    ) -> None:
        self._path: Path | None = Path(path) if path is not None else None
        secret = (
            hmac_secret
            if hmac_secret is not None
            else os.environ.get("QUANTFLOW_AUDIT_HMAC_KEY", "")
        )
        self._hmac_key: bytes | None = secret.encode("utf-8") if secret else None
        self._clock: Clock = clock or SystemClock()
        self._id_provider: IdProvider = id_provider or UuidIdProvider()
        self._lock = threading.RLock()
        self._records: list[DecisionAuditRecord] = []
        self._last_hash: str = GENESIS_HASH

        if self._path is not None:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            if self._path.exists():
                self._resume_from_disk()

    def _resume_from_disk(self) -> None:
        assert self._path is not None
        if not self.verify_chain():
            raise ValueError(f"Audit log chain verification failed on resume: {self._path}")
        raw_text = self._path.read_text(encoding="utf-8")
        for line in raw_text.splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            rec = DecisionAuditRecord.from_dict(json.loads(stripped))
            self._records.append(rec)
            self._last_hash = rec.entry_hash

    def _sign(self, entry_hash: str) -> str:
        if self._hmac_key is None:
            return ""
        return hmac.new(self._hmac_key, entry_hash.encode("utf-8"), hashlib.sha256).hexdigest()

    @property
    def last_hash(self) -> str:
        with self._lock:
            return self._last_hash

    @property
    def records(self) -> tuple[DecisionAuditRecord, ...]:
        with self._lock:
            return tuple(self._records)

    def record(
        self,
        *,
        decision: str,
        reason: str = "",
        symbol: str = "",
        strategy_id: str = "",
        correlation_id: str = "",
        payload: dict[str, Any] | None = None,
    ) -> DecisionAuditRecord:
        with self._lock:
            draft = DecisionAuditRecord(
                record_id=self._id_provider.next_id("AUD"),
                timestamp_ms=self._clock.now_ms(),
                correlation_id=correlation_id,
                strategy_id=strategy_id,
                symbol=symbol,
                decision=decision,
                reason=reason,
                payload_hash=compute_payload_hash(payload),
                prev_hash=self._last_hash,
            )
            entry_hash = draft.compute_entry_hash()
            sig = self._sign(entry_hash)
            sealed = DecisionAuditRecord(
                **draft.core_dict(),
                entry_hash=entry_hash,
                hmac_signature=sig,
            )
            if self._path is not None:
                line = json.dumps(sealed.to_dict(), sort_keys=True, separators=(",", ":")) + "\n"
                with open(self._path, "a", encoding="utf-8") as fh:
                    fh.write(line)
                    fh.flush()
                    os.fsync(fh.fileno())
            self._records.append(sealed)
            self._last_hash = entry_hash
            return sealed

    def verify_chain(self) -> bool:
        """Verify full chain from disk (if persisted) or memory.

        Returns ``False`` on any corrupted JSON, missing field, broken
        ``prev_hash`` link, altered field, or invalid HMAC signature.
        """
        with self._lock:
            if self._path is not None:
                if not self._path.exists():
                    return True
                try:
                    raw_lines = [
                        ln.strip()
                        for ln in self._path.read_text(encoding="utf-8").splitlines()
                        if ln.strip()
                    ]
                    entries = [DecisionAuditRecord.from_dict(json.loads(ln)) for ln in raw_lines]
                except Exception as exc:
                    logger.error("Audit chain parse error: %s", exc)
                    return False
            else:
                entries = list(self._records)

            expected_prev = GENESIS_HASH
            for rec in entries:
                if rec.prev_hash != expected_prev:
                    return False
                expected_hash = rec.compute_entry_hash()
                if not hmac.compare_digest(rec.entry_hash, expected_hash):
                    return False
                if self._hmac_key is not None:
                    expected_sig = self._sign(expected_hash)
                    if not hmac.compare_digest(rec.hmac_signature, expected_sig):
                        return False
                expected_prev = rec.entry_hash
            return True
