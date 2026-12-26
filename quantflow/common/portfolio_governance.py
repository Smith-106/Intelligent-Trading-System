"""L0 multi-sleeve capital governance, PendingReservationLedger, and CVaR repair (SEAM-QI-01)."""

from __future__ import annotations

import math
import threading
from dataclasses import dataclass
from typing import Protocol, runtime_checkable

__all__ = [
    "CVaRConstraintRepairer",
    "CVaRRepairResult",
    "LinearCVaRConstraintRepairer",
    "PendingReservation",
    "PendingReservationLedger",
    "SleevePolicy",
    "SleeveRegistry",
]


@dataclass(frozen=True, slots=True)
class SleevePolicy:
    """Declarative capital & risk budget for one strategy sleeve."""

    sleeve_id: str
    max_gross_pct: float
    max_net_pct: float
    max_cvar_95: float
    max_correlation_cluster_pct: float = 0.50
    isolated_pause: bool = True


@dataclass(frozen=True, slots=True)
class PendingReservation:
    """In-flight notional reservation scoped by order, symbol, strategy, and sleeve."""

    order_id: str
    symbol: str
    strategy_id: str
    sleeve_id: str
    notional_usd: float
    reserved_at_ms: int


@dataclass(frozen=True, slots=True)
class CVaRRepairResult:
    """Outcome of projecting a proposed order notional onto the CVaR-feasible set."""

    approved: bool
    original_notional_usd: float
    repaired_notional_usd: float
    projected_cvar_95: float
    reason: str = "ok"


class SleeveRegistry:
    """Typed registry mapping strategy_id -> SleevePolicy (replaces substring _infer_sleeve)."""

    def __init__(self, policies: dict[str, SleevePolicy] | None = None) -> None:
        self._policies: dict[str, SleevePolicy] = dict(policies or {})
        self._strategy_map: dict[str, str] = {}

    def register_policy(self, policy: SleevePolicy) -> None:
        self._policies[policy.sleeve_id] = policy

    def bind(self, strategy_id: str, sleeve_id: str) -> None:
        if sleeve_id not in self._policies:
            raise KeyError(f"Unknown sleeve_id: {sleeve_id!r}")
        self._strategy_map[strategy_id] = sleeve_id

    def resolve(self, strategy_id: str) -> SleevePolicy | None:
        sid = self._strategy_map.get(strategy_id)
        return self._policies.get(sid) if sid is not None else None


class PendingReservationLedger:
    """Atomic cross-symbol & cross-sleeve in-flight exposure reservation ledger."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._entries: dict[str, PendingReservation] = {}

    def reserve(self, entry: PendingReservation) -> None:
        if not math.isfinite(entry.notional_usd) or entry.notional_usd <= 0.0:
            raise ValueError("notional_usd must be finite and > 0")
        with self._lock:
            self._entries[entry.order_id] = entry

    def release(self, order_id: str) -> PendingReservation | None:
        with self._lock:
            return self._entries.pop(order_id, None)

    def sleeve_notional(self, sleeve_id: str) -> float:
        with self._lock:
            return sum(e.notional_usd for e in self._entries.values() if e.sleeve_id == sleeve_id)

    def symbol_notional(self, symbol: str) -> float:
        with self._lock:
            return sum(e.notional_usd for e in self._entries.values() if e.symbol == symbol)

    def total_notional(self) -> float:
        with self._lock:
            return sum(e.notional_usd for e in self._entries.values())


@runtime_checkable
class CVaRConstraintRepairer(Protocol):
    """Feasible-set action repair scaling proposed notional to satisfy CVaR limit."""

    def repair(
        self,
        *,
        proposed_notional_usd: float,
        current_cvar_95: float,
        cvar_limit_95: float,
    ) -> CVaRRepairResult: ...


class LinearCVaRConstraintRepairer:
    """Proportional CVaR feasible-set projection scaling notional when CVaR exceeds limit."""

    def repair(
        self,
        *,
        proposed_notional_usd: float,
        current_cvar_95: float,
        cvar_limit_95: float,
    ) -> CVaRRepairResult:
        if not (
            math.isfinite(proposed_notional_usd)
            and math.isfinite(current_cvar_95)
            and math.isfinite(cvar_limit_95)
        ):
            return CVaRRepairResult(
                approved=False,
                original_notional_usd=proposed_notional_usd,
                repaired_notional_usd=0.0,
                projected_cvar_95=current_cvar_95,
                reason="non_finite_input",
            )
        if proposed_notional_usd <= 0.0 or cvar_limit_95 <= 0.0:
            return CVaRRepairResult(
                approved=False,
                original_notional_usd=proposed_notional_usd,
                repaired_notional_usd=0.0,
                projected_cvar_95=current_cvar_95,
                reason="non_positive_notional_or_limit",
            )
        if current_cvar_95 <= cvar_limit_95:
            return CVaRRepairResult(
                approved=True,
                original_notional_usd=proposed_notional_usd,
                repaired_notional_usd=proposed_notional_usd,
                projected_cvar_95=current_cvar_95,
                reason="ok",
            )
        scale = cvar_limit_95 / current_cvar_95
        repaired = proposed_notional_usd * scale
        return CVaRRepairResult(
            approved=True,
            original_notional_usd=proposed_notional_usd,
            repaired_notional_usd=repaired,
            projected_cvar_95=cvar_limit_95,
            reason="scaled_to_cvar_limit",
        )
