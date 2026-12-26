"""L0 quasi-institutional canary promotion, dual-human approval & RTS 6 inventory (SEAM-QI-02)."""

from __future__ import annotations

import hashlib
import hmac
import math
from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Any

import yaml

from quantflow.common.portfolio_governance import SleevePolicy, SleeveRegistry

__all__ = [
    "AlgorithmInventoryRecord",
    "BlueGreenHandoverPlan",
    "DualHumanApproval",
    "HumanApprovalSignature",
    "HysteresisRollbackPolicy",
    "RollbackTriggerKind",
    "build_sleeve_registry_from_inventory",
    "load_algorithm_inventory",
    "sign_human_approval",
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


def sign_human_approval(
    *,
    model_id: str,
    notional_cap_usd: float,
    approver_id: str,
    role: str,
    signed_at_utc: str,
    hmac_key: str,
) -> HumanApprovalSignature:
    """Create an HMAC-SHA256 signed HumanApprovalSignature bound to role and notional cap."""
    if not hmac_key.strip():
        raise ValueError("hmac_key must be non-empty")
    if not math.isfinite(notional_cap_usd) or notional_cap_usd <= 0.0:
        raise ValueError("notional_cap_usd must be finite > 0")
    clean_model = model_id.strip()
    clean_approver = approver_id.strip()
    clean_role = role.strip()
    clean_ts = signed_at_utc.strip()
    if not clean_model or not clean_approver or not clean_role or not clean_ts:
        raise ValueError("model_id, approver_id, role, and signed_at_utc must be non-empty")
    if any("|" in val for val in (clean_model, clean_approver, clean_role, clean_ts)):
        raise ValueError("approval fields must not contain '|'")
    msg = f"{clean_model}|{notional_cap_usd:.2f}|{clean_approver}|{clean_role}|{clean_ts}".encode()
    sig_hex = hmac.new(hmac_key.encode("utf-8"), msg, hashlib.sha256).hexdigest()
    return HumanApprovalSignature(
        approver_id=clean_approver,
        role=clean_role,
        signature_hex=sig_hex,
        signed_at_utc=clean_ts,
    )


@dataclass(frozen=True, slots=True)
class DualHumanApproval:
    """Two distinct approvers with HMAC-SHA256 verified signatures & explicit notional cap."""

    model_id: str
    notional_cap_usd: float
    primary: HumanApprovalSignature
    secondary: HumanApprovalSignature

    def canonical_message(self) -> bytes:
        return f"{self.model_id.strip()}|{self.notional_cap_usd:.2f}".encode()

    def verify(self, hmac_key: str) -> list[str]:
        errors: list[str] = []
        if not hmac_key.strip():
            errors.append("missing hmac_key for dual-human approval verification")
            return errors
        clean_model = self.model_id.strip()
        if not clean_model or "|" in clean_model:
            errors.append("model_id must be non-empty and must not contain '|'")
        if not math.isfinite(self.notional_cap_usd) or self.notional_cap_usd <= 0.0:
            errors.append("notional_cap_usd must be finite > 0")
        p_id = self.primary.approver_id.strip()
        s_id = self.secondary.approver_id.strip()
        if p_id and s_id and p_id == s_id:
            errors.append("dual approval requires two distinct approver_ids")
        p_role = self.primary.role.strip()
        s_role = self.secondary.role.strip()
        if p_role and s_role and p_role.lower() == s_role.lower():
            errors.append("dual approval requires two distinct approver roles")
        for label, sig in (("primary", self.primary), ("secondary", self.secondary)):
            approver = sig.approver_id.strip()
            role = sig.role.strip()
            signed_at = sig.signed_at_utc.strip()
            if not approver or not role or not signed_at:
                errors.append(f"{label} approver_id, role, and signed_at_utc must be non-empty")
                continue
            if "|" in approver or "|" in role or "|" in signed_at:
                errors.append(f"{label} approval fields must not contain '|'")
                continue
            msg = self.canonical_message() + f"|{approver}|{role}|{signed_at}".encode()
            expected = hmac.new(hmac_key.encode("utf-8"), msg, hashlib.sha256).hexdigest()
            if not hmac.compare_digest(sig.signature_hex.strip().lower(), expected.lower()):
                errors.append(f"{label} cryptographic signature invalid")
        return errors

    def to_dict(self) -> dict[str, Any]:
        """Serialize dual-human approval payload to a JSON-safe dictionary."""
        return {
            "model_id": self.model_id,
            "notional_cap_usd": float(self.notional_cap_usd),
            "primary": {
                "approver_id": self.primary.approver_id,
                "role": self.primary.role,
                "signature_hex": self.primary.signature_hex,
                "signed_at_utc": self.primary.signed_at_utc,
            },
            "secondary": {
                "approver_id": self.secondary.approver_id,
                "role": self.secondary.role,
                "signature_hex": self.secondary.signature_hex,
                "signed_at_utc": self.secondary.signed_at_utc,
            },
        }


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
    sleeve_id: str = "default"


_DEFAULT_ALGO_INVENTORY = Path(__file__).resolve().parent.parent / "config" / "algo_inventory.yaml"


def load_algorithm_inventory(
    path: str | Path | None = None,
) -> tuple[AlgorithmInventoryRecord, ...]:
    """Load machine-readable RTS 6 algorithm inventory from YAML."""
    resolved = Path(path) if path is not None else _DEFAULT_ALGO_INVENTORY
    if not resolved.exists():
        return ()
    raw = yaml.safe_load(resolved.read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or not isinstance(raw.get("algorithms"), list):
        return ()
    records: list[AlgorithmInventoryRecord] = []
    for entry in raw["algorithms"]:
        if not isinstance(entry, dict) or not str(entry.get("algo_id", "")).strip():
            continue
        records.append(
            AlgorithmInventoryRecord(
                algo_id=str(entry["algo_id"]).strip(),
                owner=str(entry.get("owner", "")).strip(),
                operator=str(entry.get("operator", "")).strip(),
                venue=str(entry.get("venue", "")).strip(),
                strategy_version=str(entry.get("strategy_version", "")).strip(),
                max_notional_usd=float(entry.get("max_notional_usd", 0.0)),
                status=str(entry.get("status", "")).strip(),
                sleeve_id=str(entry.get("sleeve_id", "default")).strip() or "default",
            )
        )
    return tuple(records)


def build_sleeve_registry_from_inventory(
    records: Sequence[AlgorithmInventoryRecord] | None = None,
    *,
    beta_limit: float = 1.0,
    overlay_limit: float = 0.30,
    max_cvar_95: float = 0.05,
) -> SleeveRegistry:
    """Build a typed SleeveRegistry bound from RTS 6 ``algo_inventory.yaml`` records."""
    inv = tuple(records) if records is not None else load_algorithm_inventory()
    registry = SleeveRegistry(
        {
            "beta": SleevePolicy(
                sleeve_id="beta",
                max_gross_pct=beta_limit,
                max_net_pct=beta_limit,
                max_cvar_95=max_cvar_95,
            ),
            "overlay": SleevePolicy(
                sleeve_id="overlay",
                max_gross_pct=overlay_limit,
                max_net_pct=overlay_limit,
                max_cvar_95=max_cvar_95,
            ),
        }
    )
    for rec in inv:
        if not registry.has_policy(rec.sleeve_id):
            registry.register_policy(
                SleevePolicy(
                    sleeve_id=rec.sleeve_id,
                    max_gross_pct=overlay_limit,
                    max_net_pct=overlay_limit,
                    max_cvar_95=max_cvar_95,
                )
            )
        registry.bind(rec.algo_id, rec.sleeve_id)
    return registry
