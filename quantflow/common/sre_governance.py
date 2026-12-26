"""L0 24x7 SRE Error Budget 3-tier release freeze & DR rehearsal contracts (SEAM-QI-05)."""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import StrEnum


class ErrorBudgetTier(StrEnum):
    NORMAL = "NORMAL"
    DUAL_REVIEW = "DUAL_REVIEW"
    FREEZE = "FREEZE"


@dataclass(frozen=True, slots=True)
class ErrorBudgetSnapshot:
    """Rolling 28/30-day availability & error-budget remaining snapshot."""

    slo_target: float = 0.9999
    window_days: int = 30
    downtime_minutes: float = 0.0
    single_incident_burn_pct: float = 0.0

    @property
    def total_budget_minutes(self) -> float:
        return float(self.window_days) * 24.0 * 60.0 * (1.0 - self.slo_target)

    @property
    def remaining_pct(self) -> float:
        total = self.total_budget_minutes
        if total <= 0.0 or not math.isfinite(self.downtime_minutes):
            return 0.0
        return max(0.0, (1.0 - max(0.0, self.downtime_minutes) / total) * 100.0)


@dataclass(frozen=True, slots=True)
class ErrorBudgetDecision:
    tier: ErrorBudgetTier
    remaining_pct: float
    postmortem_required: bool
    feature_releases_allowed: bool
    reason: str


class ErrorBudgetPolicy:
    """3-tier release freeze (>50% NORMAL, 25-50% DUAL_REVIEW, <25% FREEZE) + >=20% burn postmortem."""

    def evaluate(self, snapshot: ErrorBudgetSnapshot) -> ErrorBudgetDecision:
        rem = snapshot.remaining_pct
        pm = snapshot.single_incident_burn_pct >= 20.0
        if rem < 25.0:
            return ErrorBudgetDecision(
                tier=ErrorBudgetTier.FREEZE,
                remaining_pct=rem,
                postmortem_required=pm,
                feature_releases_allowed=False,
                reason=f"error_budget_remaining={rem:.1f}% < 25% (feature freeze; signed exception only)",
            )
        if rem <= 50.0:
            return ErrorBudgetDecision(
                tier=ErrorBudgetTier.DUAL_REVIEW,
                remaining_pct=rem,
                postmortem_required=pm,
                feature_releases_allowed=True,
                reason=f"error_budget_remaining={rem:.1f}% in [25%, 50%] (dual-review required)",
            )
        return ErrorBudgetDecision(
            tier=ErrorBudgetTier.NORMAL,
            remaining_pct=rem,
            postmortem_required=pm,
            feature_releases_allowed=True,
            reason=f"error_budget_remaining={rem:.1f}% > 50% (normal velocity)",
        )


@dataclass(frozen=True, slots=True)
class RehearsalDrillReceipt:
    """Signed evidence receipt for quarterly KillSwitch or annual DORA DR drills."""

    drill_type: str  # kill_switch_quarterly | dora_dr_annual | post_major_change_retest
    executed_at_utc: str
    operator_id: str
    passed: bool
    recovery_seconds: float
    notes: str = ""


def pending_quarterly_drill_receipt() -> RehearsalDrillReceipt:
    """Return an honest pending receipt until a real quarterly KillSwitch drill runs."""
    return RehearsalDrillReceipt(
        drill_type="kill_switch_quarterly",
        executed_at_utc="",
        operator_id="unassigned",
        passed=False,
        recovery_seconds=0.0,
        notes="pending_quarterly_drill",
    )
