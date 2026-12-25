"""ML artifact manifest & differentiated drift monitoring contracts (W3-PR1 / SEAM-03).

Layer: L0 (``quantflow.common``) — stdlib only.

Defines:
- :class:`DriftSeverity`: ``ok`` / ``warn`` / ``act``.
- :class:`FallbackAction`: ``active`` / ``throttle_50`` /
  ``deterministic_fallback`` / ``halt_entries`` (strictly de-risking & fallback;
  NEVER unattended online retraining).
- :class:`ModelArtifactManifest`: immutable signed manifest tying serialized
  weights (SHA-256) to ``pipeline_dag_hash``, feature columns, dataset hash,
  TTL, and training baseline bins/Brier/calibration statistics.
- :class:`DriftReport`: structured covariate/label/concept drift evaluation.
- :class:`DriftMonitor`: L0 Protocol implemented in L3
  (``quantflow.strategy.drift_monitor``).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any, Protocol, runtime_checkable

__all__ = [
    "DriftMonitor",
    "DriftReport",
    "DriftSeverity",
    "FallbackAction",
    "ModelArtifactManifest",
]


class DriftSeverity(StrEnum):
    """Differentiated statistical drift severity level."""

    OK = "ok"
    WARN = "warn"
    ACT = "act"


class FallbackAction(StrEnum):
    """Deterministic risk-reduction response to ML drift (never auto-retrain)."""

    ACTIVE = "active"
    THROTTLE_50 = "throttle_50"
    DETERMINISTIC_FALLBACK = "deterministic_fallback"
    HALT_ENTRIES = "halt_entries"


@dataclass(frozen=True)
class ModelArtifactManifest:
    """Signed provenance and baseline statistics for one serialized ML artifact."""

    model_id: str
    model_cls: str
    weights_relpath: str
    weights_sha256: str
    pipeline_dag_hash: str
    feature_columns: tuple[str, ...]
    train_dataset_sha256: str
    trained_at_utc: str
    max_age_hours: float = 720.0
    baseline_bin_edges: dict[str, tuple[float, ...]] = field(default_factory=dict)
    baseline_bin_probs: dict[str, tuple[float, ...]] = field(default_factory=dict)
    baseline_positive_rate: float = 0.5
    baseline_brier_score: float = 0.25
    calibration_half_width: float = 0.10
    manifest_hmac: str = ""

    def canonical_payload(self) -> dict[str, Any]:
        """Return deterministic signing payload excluding ``manifest_hmac``."""
        return {
            "model_id": self.model_id,
            "model_cls": self.model_cls,
            "weights_relpath": self.weights_relpath,
            "weights_sha256": self.weights_sha256,
            "pipeline_dag_hash": self.pipeline_dag_hash,
            "feature_columns": list(self.feature_columns),
            "train_dataset_sha256": self.train_dataset_sha256,
            "trained_at_utc": self.trained_at_utc,
            "max_age_hours": float(self.max_age_hours),
            "baseline_bin_edges": {
                k: [float(v) for v in edges] for k, edges in sorted(self.baseline_bin_edges.items())
            },
            "baseline_bin_probs": {
                k: [float(v) for v in probs] for k, probs in sorted(self.baseline_bin_probs.items())
            },
            "baseline_positive_rate": float(self.baseline_positive_rate),
            "baseline_brier_score": float(self.baseline_brier_score),
            "calibration_half_width": float(self.calibration_half_width),
        }

    def to_dict(self) -> dict[str, Any]:
        """Serialize manifest to a JSON-safe dictionary."""
        payload = self.canonical_payload()
        payload["manifest_hmac"] = self.manifest_hmac
        return payload

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> ModelArtifactManifest:
        """Deserialize a manifest dictionary with strict type coercion."""
        raw_edges = data.get("baseline_bin_edges") or {}
        raw_probs = data.get("baseline_bin_probs") or {}
        return cls(
            model_id=str(data["model_id"]),
            model_cls=str(data["model_cls"]),
            weights_relpath=str(data["weights_relpath"]),
            weights_sha256=str(data["weights_sha256"]),
            pipeline_dag_hash=str(data["pipeline_dag_hash"]),
            feature_columns=tuple(str(c) for c in data.get("feature_columns", ())),
            train_dataset_sha256=str(data.get("train_dataset_sha256", "")),
            trained_at_utc=str(data["trained_at_utc"]),
            max_age_hours=float(data.get("max_age_hours", 720.0)),
            baseline_bin_edges={
                str(k): tuple(float(v) for v in vals) for k, vals in raw_edges.items()
            },
            baseline_bin_probs={
                str(k): tuple(float(v) for v in vals) for k, vals in raw_probs.items()
            },
            baseline_positive_rate=float(data.get("baseline_positive_rate", 0.5)),
            baseline_brier_score=float(data.get("baseline_brier_score", 0.25)),
            calibration_half_width=float(data.get("calibration_half_width", 0.10)),
            manifest_hmac=str(data.get("manifest_hmac", "")),
        )


@dataclass(frozen=True)
class DriftReport:
    """Outcome of one covariate + label + concept drift evaluation."""

    timestamp_ms: int
    model_id: str
    max_psi: float
    feature_psi: dict[str, float]
    max_ks_stat: float
    min_ks_pvalue: float
    max_wasserstein: float
    label_shift_delta: float
    concept_drift_ic: float
    concept_drift_brier_delta: float
    page_hinkley_triggered: bool
    severity: DriftSeverity
    recommended_action: FallbackAction
    reason: str

    def to_dict(self) -> dict[str, Any]:
        """Serialize report into a JSON-safe dictionary."""
        return {
            "timestamp_ms": int(self.timestamp_ms),
            "model_id": self.model_id,
            "max_psi": float(self.max_psi),
            "feature_psi": {k: float(v) for k, v in self.feature_psi.items()},
            "max_ks_stat": float(self.max_ks_stat),
            "min_ks_pvalue": float(self.min_ks_pvalue),
            "max_wasserstein": float(self.max_wasserstein),
            "label_shift_delta": float(self.label_shift_delta),
            "concept_drift_ic": float(self.concept_drift_ic),
            "concept_drift_brier_delta": float(self.concept_drift_brier_delta),
            "page_hinkley_triggered": bool(self.page_hinkley_triggered),
            "severity": self.severity.value,
            "recommended_action": self.recommended_action.value,
            "reason": self.reason,
        }


@runtime_checkable
class DriftMonitor(Protocol):
    """Protocol for differentiated ML drift detection and auto de-risking."""

    def evaluate(
        self,
        *,
        manifest: ModelArtifactManifest,
        recent_features: Mapping[str, Any],
        recent_probas: Any,
        realized_outcomes: Any | None,
        now_ms: int,
    ) -> DriftReport:
        """Evaluate covariate, label, concept drift and staleness."""
        ...
