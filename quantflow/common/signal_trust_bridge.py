"""L0 Signal-Trust payload bridge & rolling 30d Override Rate contract (SEAM-QI-06)."""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class SignalTrustDTO:
    """Canonical Station UI calibrated trust payload."""

    confidence_lower: float | None
    confidence_upper: float | None
    factor_attributions: dict[str, float] | None
    model_version: str | None
    ai_lane: str | None


@dataclass(frozen=True, slots=True)
class OverrideWindowPolicy:
    """Rolling 30-day time-window Human Override Rate thresholds."""

    window_days: int = 30
    min_samples: int = 20
    limit_threshold: float = 0.08
    block_threshold: float = 0.15


def _coerce_finite_float(value: Any) -> float | None:
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return None
    return parsed if math.isfinite(parsed) else None


def translate_signal_event_for_station(raw_payload: Mapping[str, Any]) -> dict[str, Any]:
    """Bridge session signal fields into Station DecisionTrustDrawer schema."""
    out = dict(raw_payload)
    ci = raw_payload.get("confidence_interval")
    if isinstance(ci, (list, tuple)) and len(ci) == 2:
        low = _coerce_finite_float(ci[0])
        high = _coerce_finite_float(ci[1])
        if low is not None and high is not None:
            out.setdefault("confidence_lower", low)
            out.setdefault("confidence_upper", high)
    top_attr = raw_payload.get("top_attributions")
    if isinstance(top_attr, list) and top_attr and "factor_attributions" not in out:
        mapped: dict[str, float] = {}
        for item in top_attr:
            if isinstance(item, Mapping) and "name" in item and "contribution" in item:
                contrib = _coerce_finite_float(item["contribution"])
                if contrib is not None:
                    mapped[str(item["name"])] = contrib
        if mapped:
            out["factor_attributions"] = mapped
    return out
