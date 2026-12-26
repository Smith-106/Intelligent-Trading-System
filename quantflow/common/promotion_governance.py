"""L0 quasi-institutional canary promotion, dual-human approval & RTS 6 inventory (SEAM-QI-02)."""

from __future__ import annotations

import hashlib
import hmac
import math
from dataclasses import dataclass
from enum import StrEnum

__all__ = [
    "AlgorithmInventoryRecord",
    "BlueGreenHandoverPlan",
    "DualHumanApproval",
    "HumanApprovalSignature",
    "HysteresisRollbackPolicy",
    "RollbackTriggerKind",
]


class RollbackTriggerKind(StrEnum):
    ERROR_BUDGET_EXHAUSTED = "error_budget_exhausted"
    DRIFT_FALLBACK = "drift_fallback"
    OVERRIDE_BLOCK = "override_block"
    IS_BREACH = "is_breach"


@dataclass(frozen=True, slots=True)
class HumanApprovalSignature:
    """Single human cryptographic approval receipt."""

    approver_id: str
    role: str
    signature_hex: str
    signed_at_utc: str


@dataclass(frozen=True, slots=True)
class DualHumanApproval:
    """Two distinct approvers with HMAC-SHA256 verified signatures & explicit notional cap."""

    model_id: str
    notional_cap_usd: float
    primary: HumanApprovalSignature
    secondary: HumanApprovalSignature

    def canonical_message(self) -> bytes:
        return f"{self.model_id}|{self.notional_cap_usd:.2f}".encode()

    def verify(self, hmac_key: str) -> list[str]:
        errors: list[str] = []
        if not hmac_key:
            errors.append("missing hmac_key for dual-human approval verification")
            return errors
        if not math.isfinite(self.notional_cap_usd) or self.notional_cap_usd <= 0.0:
            errors.append("notional_cap_usd must be finite > 0")
        if self.primary.approver_id.strip() == self.secondary.approver_id.strip():
            errors.append("dual approval requires two distinct approver_ids")
        for label, sig in (("primary", self.primary), ("secondary", self.secondary)):
            msg = self.canonical_message() + f"|{sig.approver_id}|{sig.signed_at_utc}".encode()
            expected = hmac.new(hmac_key.encode("utf-8"), msg, hashlib.sha256).hexdigest()
            if not hmac.compare_digest(sig.signature_hex.lower(), expected.lower()):
                errors.append(f"{label} cryptographic signature invalid")
        return errors


@dataclass(frozen=True, slots=True)
class BlueGreenHandoverPlan:
    """Ordered position/order sync handover contract from Blue (shadow) to Green (canary)."""

    blue_session_id: str
    green_session_id: str
    symbol_scope: tuple[str, ...]
    notional_cap_usd: float
    reconciled_before_cutover: bool


@dataclass(frozen=True, slots=True)
class HysteresisRollbackPolicy:
    """Jitter-safe & loop-safe rollback hysteresis parameters."""

    consecutive_breaches_required: int = 2
    cooldown_seconds: float = 900.0
    max_rollbacks_per_24h: int = 2


@dataclass(frozen=True, slots=True)
class AlgorithmInventoryRecord:
    """RTS 6-style machine-readable algorithm inventory entry."""

    algo_id: str
    owner: str
    operator: str
    venue: str
    strategy_version: str
    max_notional_usd: float
    status: str
