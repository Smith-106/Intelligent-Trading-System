"""4-Stage Promotion Gate Finite State Machine (W3-PR6).

Layer: L3 (``quantflow.strategy.validation``) — imports only L0 + L3.

Formalizes the promotion lifecycle from research to canary live and safe
retirement without permanently killing models during paper soak:

    STAGE_0_RESEARCH
        --[lookahead, deterministic replay, DSR>=0.95, PBO<0.25, MinTRL,
           cost grid, Model-5 net excess > 0]-->
    STAGE_1_CONFORMANCE
        --[signed manifest, conformance, PreTradeHardGuard, KillSwitch drill,
           Google ML Test Score weakest link > 3.0]-->
    STAGE_2_SHADOW
        --[paper soak passed, IS <= 50%, PSI < 0.20, explicit human signature
           approval + notional cap, Override Rate <= 8%, non-bypass lane]-->
    STAGE_3_CANARY_LIVE
        --[error budget exhausted OR drift fallback/halt OR override BLOCK]-->
    RETIRED

Mid-soak ``PaperReadinessError`` keeps the model in ``STAGE_2_SHADOW`` with
``retryable=True`` (never permanently marking ``RETIRED`` / ``STATUS_REJECTED``).
"""

from __future__ import annotations

import math
import re
import time
from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

from quantflow.common.drift_protocol import FallbackAction
from quantflow.common.ml_governance import (
    EsmaRecalibrationGuard,
    RecalibrationRecord,
    RecalibrationVerdict,
)
from quantflow.common.promotion_governance import DualHumanApproval

__all__ = [
    "HumanLiveApproval",
    "PromotionGateFSM",
    "PromotionStage",
    "PromotionTransitionResult",
]

_ROLLBACK_DRIFT_ACTIONS = frozenset(
    {
        FallbackAction.DETERMINISTIC_FALLBACK.value,
        FallbackAction.HALT_ENTRIES.value,
    }
)

# QI-W2: require 64-128 hex cryptographic signature (HMAC-SHA256 / Ed25519 / SHA-256).
_CRYPTO_SIG_RE = re.compile(r"^(?:(?:hmac-sha256|ed25519|sha256):)?[0-9a-fA-F]{64,128}$")


class PromotionStage(StrEnum):
    """Canonical 4-stage promotion lifecycle plus retired terminal state."""

    STAGE_0_RESEARCH = "stage_0_research"
    STAGE_1_CONFORMANCE = "stage_1_conformance"
    STAGE_2_SHADOW = "stage_2_shadow"
    STAGE_3_CANARY_LIVE = "stage_3_canary_live"
    RETIRED = "retired"


@dataclass(frozen=True)
class HumanLiveApproval:
    """Explicit human authorization contract required for canary live promotion."""

    approved_by: str
    approval_signature: str
    notional_cap_usd: float
    approved_at: str = ""

    def validate(self) -> list[str]:
        """Return validation failure reasons (empty list when valid)."""
        errors: list[str] = []
        if not self.approved_by.strip():
            errors.append("human_approval.approved_by must be non-empty")
        sig = self.approval_signature.strip()
        if not sig:
            errors.append("human_approval.approval_signature must be non-empty")
        elif not _CRYPTO_SIG_RE.fullmatch(sig):
            errors.append(
                "human_approval.approval_signature must be a 64-128 hex cryptographic signature"
            )
        if not math.isfinite(self.notional_cap_usd) or self.notional_cap_usd <= 0.0:
            errors.append("human_approval.notional_cap_usd must be finite and > 0")
        return errors

    def to_dict(self) -> dict[str, Any]:
        """Serialize approval payload to a JSON-safe dictionary."""
        return {
            "approved_by": self.approved_by,
            "approval_signature": self.approval_signature,
            "notional_cap_usd": float(self.notional_cap_usd),
            "approved_at": self.approved_at,
        }


@dataclass(frozen=True)
class PromotionTransitionResult:
    """Outcome of a single PromotionGateFSM stage transition evaluation."""

    allowed: bool
    from_stage: PromotionStage
    to_stage: PromotionStage
    reasons: tuple[str, ...] = ()
    retryable: bool = False
    rollback_triggered: bool = False

    def to_dict(self) -> dict[str, Any]:
        """Serialize transition outcome to a JSON-safe dictionary."""
        return {
            "allowed": self.allowed,
            "from_stage": self.from_stage.value,
            "to_stage": self.to_stage.value,
            "reasons": list(self.reasons),
            "retryable": self.retryable,
            "rollback_triggered": self.rollback_triggered,
        }


class PromotionGateFSM:
    """Fail-closed 4-stage model promotion and canary rollback gate."""

    @staticmethod
    def evaluate_stage_0_to_1(
        *,
        lookahead_clean: bool,
        deterministic_replay_ok: bool,
        dsr: float,
        pbo: float,
        min_trl_passed: bool,
        cost_grid_passed: bool,
        model5_excess_positive: bool = True,
        dsr_floor: float = 0.95,
        pbo_ceiling: float = 0.25,
    ) -> PromotionTransitionResult:
        """Evaluate Stage 0 (Research) -> Stage 1 (Conformance) gate."""
        reasons: list[str] = []
        if not lookahead_clean:
            reasons.append("PIT lookahead audit failed")
        if not deterministic_replay_ok:
            reasons.append("deterministic replay invariance failed")
        if not math.isfinite(dsr) or dsr < dsr_floor:
            reasons.append(f"DSR={dsr} < {dsr_floor}")
        if not math.isfinite(pbo) or pbo >= pbo_ceiling:
            reasons.append(f"CSCV-PBO={pbo} >= {pbo_ceiling}")
        if not min_trl_passed:
            reasons.append("MinTRL sample length gate failed")
        if not cost_grid_passed:
            reasons.append("fee x slippage cost fidelity grid failed")
        if not model5_excess_positive:
            reasons.append("Model-5 net excess over simple baseline <= 0")

        if reasons:
            return PromotionTransitionResult(
                allowed=False,
                from_stage=PromotionStage.STAGE_0_RESEARCH,
                to_stage=PromotionStage.STAGE_0_RESEARCH,
                reasons=tuple(reasons),
                retryable=True,
            )
        return PromotionTransitionResult(
            allowed=True,
            from_stage=PromotionStage.STAGE_0_RESEARCH,
            to_stage=PromotionStage.STAGE_1_CONFORMANCE,
        )

    @staticmethod
    def evaluate_stage_1_to_2(
        *,
        manifest_verified: bool,
        conformance_passed: bool,
        ml_test_score_min: float,
        pretrade_guard_passed: bool = True,
        kill_switch_drill_passed: bool = True,
        min_score_floor: float = 3.5,
    ) -> PromotionTransitionResult:
        """Evaluate Stage 1 (Conformance) -> Stage 2 (Shadow / Paper) gate."""
        reasons: list[str] = []
        if not manifest_verified:
            reasons.append("signed ModelArtifactManifest verification failed")
        if not conformance_passed:
            reasons.append("conformance contract suite failed")
        if not pretrade_guard_passed:
            reasons.append("PreTradeHardGuard contract verification failed")
        if not kill_switch_drill_passed:
            reasons.append("Chaos/KillSwitch drill did not pass")
        if not math.isfinite(ml_test_score_min) or ml_test_score_min <= min_score_floor:
            reasons.append(
                f"Google ML Test Score weakest pillar {ml_test_score_min} <= {min_score_floor}"
            )

        if reasons:
            return PromotionTransitionResult(
                allowed=False,
                from_stage=PromotionStage.STAGE_1_CONFORMANCE,
                to_stage=PromotionStage.STAGE_1_CONFORMANCE,
                reasons=tuple(reasons),
                retryable=True,
            )
        return PromotionTransitionResult(
            allowed=True,
            from_stage=PromotionStage.STAGE_1_CONFORMANCE,
            to_stage=PromotionStage.STAGE_2_SHADOW,
        )

    @staticmethod
    def evaluate_stage_2_to_3(
        *,
        paper_readiness_passed: bool,
        paper_readiness_reasons: Sequence[str] = (),
        implementation_shortfall_pct: float | None = None,
        max_is_pct: float = 50.0,
        max_psi: float | None = None,
        max_psi_ceiling: float = 0.20,
        human_approval: HumanLiveApproval | DualHumanApproval | None = None,
        approval_hmac_key: str | None = None,
        expected_model_id: str | None = None,
        require_human_approval: bool = True,
        override_rate: float = 0.0,
        override_sample_count: int = 0,
        max_override_rate: float = 0.08,
        ai_bypass_lane: bool = False,
        recalibration_records: Sequence[RecalibrationRecord] = (),
        recalibration_now_ms: int | None = None,
        recalibration_guard: EsmaRecalibrationGuard | None = None,
    ) -> PromotionTransitionResult:
        """Evaluate Stage 2 (Shadow / Paper) -> Stage 3 (Canary Live) gate.

        Mid-soak ``paper_readiness_passed=False`` keeps the candidate in
        ``STAGE_2_SHADOW`` with ``retryable=True`` rather than retiring it.
        """
        reasons: list[str] = []
        if ai_bypass_lane:
            reasons.append("AI validation_bypass lane is strictly barred from live promotion")
        if not paper_readiness_passed:
            if paper_readiness_reasons:
                reasons.extend(str(item) for item in paper_readiness_reasons)
            else:
                reasons.append("paper soak readiness thresholds not yet satisfied")
        if implementation_shortfall_pct is not None and (
            not math.isfinite(implementation_shortfall_pct)
            or implementation_shortfall_pct > max_is_pct
        ):
            reasons.append(
                f"implementation shortfall {implementation_shortfall_pct}% > {max_is_pct}%"
            )
        if max_psi is not None and (not math.isfinite(max_psi) or max_psi >= max_psi_ceiling):
            reasons.append(f"covariate PSI {max_psi} >= {max_psi_ceiling}")

        dual_approval_verified = False
        if human_approval is None:
            if require_human_approval:
                reasons.append("explicit verified DualHumanApproval signature and cap required")
        elif isinstance(human_approval, DualHumanApproval):
            approval_errors: list[str] = []
            if (
                expected_model_id is not None
                and human_approval.model_id.strip() != expected_model_id.strip()
            ):
                approval_errors.append(
                    f"dual_human_approval model_id={human_approval.model_id!r} "
                    f"does not match expected_model_id={expected_model_id!r}"
                )
            approval_errors.extend(human_approval.verify(approval_hmac_key or ""))
            if approval_errors:
                reasons.extend(approval_errors)
            else:
                dual_approval_verified = True
        else:
            reasons.extend(human_approval.validate())
            reasons.append(
                "single HumanLiveApproval regex-only payload is insufficient; "
                "verified DualHumanApproval with HMAC-SHA256 is required"
            )

        if recalibration_records:
            guard = recalibration_guard or EsmaRecalibrationGuard()
            now_ms = (
                int(recalibration_now_ms)
                if recalibration_now_ms is not None
                else int(time.time() * 1000)
            )
            verdict, detail = guard.evaluate(tuple(recalibration_records), now_ms=now_ms)
            if verdict == RecalibrationVerdict.HALT_RECALIBRATION:
                reasons.append(f"ESMA recalibration guard halt: {detail}")
            elif verdict == RecalibrationVerdict.REQUIRE_DUAL_REVIEW and not dual_approval_verified:
                reasons.append(f"ESMA recalibration guard requires verified dual review: {detail}")

        if override_sample_count >= 20 and (
            not math.isfinite(override_rate) or override_rate > max_override_rate
        ):
            reasons.append(
                f"rolling 30d Human Override Rate {override_rate:.2%} > {max_override_rate:.2%}"
            )

        if reasons:
            return PromotionTransitionResult(
                allowed=False,
                from_stage=PromotionStage.STAGE_2_SHADOW,
                to_stage=PromotionStage.STAGE_2_SHADOW,
                reasons=tuple(reasons),
                retryable=not ai_bypass_lane,
            )
        return PromotionTransitionResult(
            allowed=True,
            from_stage=PromotionStage.STAGE_2_SHADOW,
            to_stage=PromotionStage.STAGE_3_CANARY_LIVE,
        )

    @staticmethod
    def evaluate_live_rollback(
        *,
        error_budget_exhausted: bool = False,
        drift_action: str | FallbackAction | None = None,
        override_governance_state: str = "NORMAL",
    ) -> PromotionTransitionResult:
        """Evaluate automatic Stage 3 (Canary Live) -> RETIRED rollback triggers."""
        reasons: list[str] = []
        if error_budget_exhausted:
            reasons.append("SLO error budget exhausted")
        normalized_drift = (
            drift_action.value
            if isinstance(drift_action, FallbackAction)
            else str(drift_action or "").strip().lower()
        )
        if normalized_drift in _ROLLBACK_DRIFT_ACTIONS:
            reasons.append(f"drift fallback triggered rollback: {normalized_drift}")
        if override_governance_state.strip().upper() == "BLOCK":
            reasons.append("Human Override Rate governance entered BLOCK state (>15%)")

        if reasons:
            return PromotionTransitionResult(
                allowed=True,
                from_stage=PromotionStage.STAGE_3_CANARY_LIVE,
                to_stage=PromotionStage.RETIRED,
                reasons=tuple(reasons),
                retryable=False,
                rollback_triggered=True,
            )
        return PromotionTransitionResult(
            allowed=False,
            from_stage=PromotionStage.STAGE_3_CANARY_LIVE,
            to_stage=PromotionStage.STAGE_3_CANARY_LIVE,
            reasons=(),
            retryable=False,
            rollback_triggered=False,
        )
