"""L0 ESMA cumulative recalibration drift guard & attribution contracts (SEAM-QI-04)."""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import StrEnum


class RecalibrationVerdict(StrEnum):
    ALLOW = "allow"
    REQUIRE_DUAL_REVIEW = "require_dual_review"
    HALT_RECALIBRATION = "halt_recalibration"


@dataclass(frozen=True, slots=True)
class RecalibrationRecord:
    """Single logged parameter or model recalibration delta against approved Stage-2 baseline."""

    model_id: str
    timestamp_ms: int
    psi_delta_vs_baseline: float
    param_l2_delta_vs_baseline: float
    operator_id: str


@dataclass(frozen=True, slots=True)
class EsmaRecalibrationBudget:
    """Cumulative drift & cadence ceilings preventing unmonitored incremental drift."""

    max_recalibrations_per_30d: int = 4
    warn_cumulative_psi: float = 0.25
    halt_cumulative_psi: float = 0.40
    halt_param_l2_delta: float = 0.50


class EsmaRecalibrationGuard:
    """Evaluates cumulative recalibration drift over rolling 30-day windows."""

    def __init__(self, budget: EsmaRecalibrationBudget | None = None) -> None:
        self._budget = budget or EsmaRecalibrationBudget()

    def evaluate(
        self,
        records: tuple[RecalibrationRecord, ...],
        *,
        now_ms: int,
    ) -> tuple[RecalibrationVerdict, str]:
        if any(r.timestamp_ms > now_ms for r in records):
            return (
                RecalibrationVerdict.HALT_RECALIBRATION,
                "future_recalibration_timestamp",
            )
        window_ms = 30 * 86_400_000
        recent = [r for r in records if (now_ms - r.timestamp_ms) <= window_ms]
        for rec in recent:
            if not (
                math.isfinite(rec.psi_delta_vs_baseline)
                and math.isfinite(rec.param_l2_delta_vs_baseline)
            ):
                return (
                    RecalibrationVerdict.HALT_RECALIBRATION,
                    "non_finite_recalibration_delta",
                )
        cum_psi = sum(max(0.0, float(r.psi_delta_vs_baseline)) for r in recent)
        max_l2 = max((float(r.param_l2_delta_vs_baseline) for r in recent), default=0.0)
        if len(recent) > self._budget.max_recalibrations_per_30d:
            return (
                RecalibrationVerdict.HALT_RECALIBRATION,
                f"recalibrations_30d={len(recent)} exceeds cap",
            )
        if (
            cum_psi >= self._budget.halt_cumulative_psi
            or max_l2 >= self._budget.halt_param_l2_delta
        ):
            return (
                RecalibrationVerdict.HALT_RECALIBRATION,
                f"cumulative_psi={cum_psi:.3f}, max_l2={max_l2:.3f}",
            )
        if cum_psi >= self._budget.warn_cumulative_psi:
            return (
                RecalibrationVerdict.REQUIRE_DUAL_REVIEW,
                f"cumulative_psi={cum_psi:.3f} requires review",
            )
        return RecalibrationVerdict.ALLOW, "within_esma_recalibration_budget"
