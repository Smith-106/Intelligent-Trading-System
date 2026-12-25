"""L0 trial ledger protocol and immutable data models (W2-PR2).

Provides an append-only, hash-chained ledger contract so every research trial
(completed, pruned, or failed across Optuna, Grid, RD-Agent, AI training, and
AutoResearchLoop) is durably accounted for — eliminating file-drawer bias in
Deflated Sharpe Ratio (DSR) evaluation.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import Any, Protocol, runtime_checkable


class TrialStatus(StrEnum):
    """Lifecycle outcome of a single research/optimization trial."""

    COMPLETED = "completed"
    PRUNED = "pruned"
    FAILED = "failed"


@dataclass(frozen=True, slots=True)
class TrialRecord:
    """Immutable hash-chained trial ledger entry."""

    trial_id: str
    strategy_id: str
    symbol: str
    source: str
    status: TrialStatus
    sharpe_ratio: float | None
    objective_value: float | None
    params_hash: str
    params_json: str
    timestamp_ms: int
    metadata_json: str = "{}"
    prev_hash: str = ""
    entry_hash: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "trial_id": self.trial_id,
            "strategy_id": self.strategy_id,
            "symbol": self.symbol,
            "source": self.source,
            "status": self.status.value,
            "sharpe_ratio": self.sharpe_ratio,
            "objective_value": self.objective_value,
            "params_hash": self.params_hash,
            "params_json": self.params_json,
            "timestamp_ms": self.timestamp_ms,
            "metadata_json": self.metadata_json,
            "prev_hash": self.prev_hash,
            "entry_hash": self.entry_hash,
        }


@dataclass(frozen=True, slots=True)
class TrialSummary:
    """Aggregated trial statistics read by DSR and search-budget gates."""

    n_trials: int
    completed_count: int
    pruned_count: int
    failed_count: int
    sharpes: tuple[float, ...]
    sr_variance: float
    max_sharpe: float | None
    chain_valid: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "n_trials": self.n_trials,
            "completed_count": self.completed_count,
            "pruned_count": self.pruned_count,
            "failed_count": self.failed_count,
            "sr_variance": self.sr_variance,
            "max_sharpe": self.max_sharpe,
            "chain_valid": self.chain_valid,
        }


def canonical_params_json(params: Mapping[str, Any] | None) -> str:
    """Serialize parameters deterministically for hashing and persistence."""
    return json.dumps(dict(params or {}), sort_keys=True, separators=(",", ":"), default=str)


def canonical_params_hash(params: Mapping[str, Any] | None) -> str:
    """Return deterministic SHA-256 hex digest of ``params``."""
    return hashlib.sha256(canonical_params_json(params).encode("utf-8")).hexdigest()


@runtime_checkable
class TrialLedger(Protocol):
    """Port for durable, tamper-evident research trial accounting."""

    def record_trial(
        self,
        *,
        strategy_id: str,
        symbol: str,
        source: str,
        status: TrialStatus,
        params: Mapping[str, Any] | None = None,
        sharpe_ratio: float | None = None,
        objective_value: float | None = None,
        metadata: Mapping[str, Any] | None = None,
        trial_id: str | None = None,
    ) -> TrialRecord:
        """Append a trial record (completed, pruned, or failed) to the ledger."""
        ...

    def query_summary(
        self,
        *,
        strategy_id: str | None = None,
        symbol: str | None = None,
    ) -> TrialSummary:
        """Return honest trial counts and Sharpe variance for DSR."""
        ...

    def count_trials(
        self,
        *,
        strategy_id: str | None = None,
        symbol: str | None = None,
    ) -> int:
        """Return total number of recorded trials (including pruned/failed)."""
        ...

    def verify_chain(self) -> bool:
        """Verify tamper-evident hash chain integrity across all stored trials."""
        ...


class NullTrialLedger:
    """No-op in-memory null implementation satisfying :class:`TrialLedger`."""

    def record_trial(
        self,
        *,
        strategy_id: str,
        symbol: str,
        source: str,
        status: TrialStatus,
        params: Mapping[str, Any] | None = None,
        sharpe_ratio: float | None = None,
        objective_value: float | None = None,
        metadata: Mapping[str, Any] | None = None,
        trial_id: str | None = None,
    ) -> TrialRecord:
        params_json = canonical_params_json(params)
        return TrialRecord(
            trial_id=trial_id or "null-trial",
            strategy_id=strategy_id,
            symbol=symbol,
            source=source,
            status=status,
            sharpe_ratio=sharpe_ratio,
            objective_value=objective_value,
            params_hash=canonical_params_hash(params),
            params_json=params_json,
            timestamp_ms=0,
            metadata_json=canonical_params_json(metadata),
        )

    def query_summary(
        self,
        *,
        strategy_id: str | None = None,
        symbol: str | None = None,
    ) -> TrialSummary:
        del strategy_id, symbol
        return TrialSummary(
            n_trials=0,
            completed_count=0,
            pruned_count=0,
            failed_count=0,
            sharpes=(),
            sr_variance=0.0,
            max_sharpe=None,
            chain_valid=True,
        )

    def count_trials(
        self,
        *,
        strategy_id: str | None = None,
        symbol: str | None = None,
    ) -> int:
        del strategy_id, symbol
        return 0

    def verify_chain(self) -> bool:
        return True
