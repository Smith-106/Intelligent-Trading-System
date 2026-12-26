"""Signed ML model artifact serialization, verification, and local attribution (W3-PR1).

Layer: L3 (``quantflow.strategy``) — depends only on L0 + stdlib/numpy/pandas/joblib.

Replaces raw ``joblib.load`` with fail-closed artifact verification:
1. Path traversal guard (weights must resolve inside ``base_dir``).
2. Constant-time SHA-256 digest verification BEFORE deserialization.
3. Optional HMAC-SHA256 manifest signature verification.
4. Exact ``pipeline_dag_hash`` match when provided.
5. Expiry TTL guard (``max_age_hours``).
6. Model class allowlist & ``predict_proba`` capability check.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from quantflow.common.drift_protocol import ModelArtifactManifest
from quantflow.common.models import FactorAttribution

__all__ = [
    "ALLOWED_MODEL_CLASSES",
    "ModelArtifactError",
    "ModelArtifactLoader",
    "compute_baseline_bins",
    "compute_dataset_sha256",
    "compute_file_sha256",
    "compute_local_attributions",
    "compute_manifest_hmac",
    "manifest_path_for_weights",
    "save_signed_artifact",
]

ALLOWED_MODEL_CLASSES: frozenset[str] = frozenset(
    {
        "RandomForestClassifier",
        "GradientBoostingClassifier",
        "ExtraTreesClassifier",
        "LogisticRegression",
        "CalibratedClassifierCV",
        "Pipeline",
    }
)


class ModelArtifactError(RuntimeError):
    """Raised when an ML artifact fails integrity, schema, or TTL verification."""


def manifest_path_for_weights(weights_path: Path) -> Path:
    """Return canonical sidecar manifest path for a serialized weights file."""
    return weights_path.with_suffix(".manifest.json")


def compute_file_sha256(path: Path) -> str:
    """Compute hex SHA-256 digest of a file on disk."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def compute_dataset_sha256(df: pd.DataFrame) -> str:
    """Compute deterministic SHA-256 fingerprint of a numeric feature DataFrame."""
    digest = hashlib.sha256()
    cols = [str(c) for c in df.columns]
    digest.update(json.dumps(cols, separators=(",", ":")).encode("utf-8"))
    if not df.empty:
        arr = np.ascontiguousarray(df.to_numpy(dtype=float, na_value=np.nan))
        digest.update(arr.tobytes())
    return digest.hexdigest()


def compute_manifest_hmac(manifest: ModelArtifactManifest, hmac_key: str) -> str:
    """Compute HMAC-SHA256 hex digest over ``manifest.canonical_payload()``."""
    canonical = json.dumps(
        manifest.canonical_payload(), sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hmac.new(hmac_key.encode("utf-8"), canonical, hashlib.sha256).hexdigest()


def compute_baseline_bins(
    features: pd.DataFrame,
    *,
    n_bins: int = 10,
) -> tuple[dict[str, tuple[float, ...]], dict[str, tuple[float, ...]]]:
    """Compute per-feature quantile bin edges and probabilities for PSI monitoring."""
    edges_map: dict[str, tuple[float, ...]] = {}
    probs_map: dict[str, tuple[float, ...]] = {}
    bins = max(2, int(n_bins))

    for col in features.columns:
        vals = pd.to_numeric(features[col], errors="coerce").to_numpy(dtype=float)
        vals = vals[np.isfinite(vals)]
        if vals.size < 2:
            continue
        quantiles = np.linspace(0.0, 1.0, bins + 1)
        raw_edges = np.quantile(vals, quantiles)
        unique_edges = np.unique(raw_edges)
        if unique_edges.size < 2:
            center = float(unique_edges[0])
            unique_edges = np.array([center - 1e-6, center + 1e-6], dtype=float)
        counts, _ = np.histogram(vals, bins=unique_edges)
        total = float(counts.sum())
        probs = (
            counts.astype(float) / total if total > 0 else np.full(len(counts), 1.0 / len(counts))
        )
        edges_map[str(col)] = tuple(float(v) for v in unique_edges)
        probs_map[str(col)] = tuple(float(v) for v in probs)
    return edges_map, probs_map


def _extract_estimator_weights(estimator: Any, n_features: int) -> np.ndarray | None:
    """Extract 1D feature weights from linear, tree, or calibrated sklearn estimators."""
    if hasattr(estimator, "calibrated_classifiers_"):
        fold_weights: list[np.ndarray] = []
        for cal_clf in estimator.calibrated_classifiers_:
            inner = getattr(cal_clf, "estimator", None)
            w = _extract_estimator_weights(inner, n_features)
            if w is not None:
                fold_weights.append(w)
        if fold_weights:
            return np.asarray(np.mean(np.vstack(fold_weights), axis=0), dtype=float)
        return None

    coef = getattr(estimator, "coef_", None)
    if coef is not None:
        coef_arr = np.asarray(coef, dtype=float)
        flat = coef_arr[-1] if coef_arr.ndim > 1 else coef_arr
        if flat.shape[0] == n_features:
            return flat

    imp = getattr(estimator, "feature_importances_", None)
    if imp is not None:
        imp_arr = np.asarray(imp, dtype=float).ravel()
        if imp_arr.shape[0] == n_features:
            return imp_arr
    return None


def compute_local_attributions(
    model: Any,
    feature_row: Mapping[str, float] | pd.Series,
    feature_names: Sequence[str],
    *,
    top_k: int = 3,
) -> tuple[FactorAttribution, ...]:
    """Compute top-k deterministic local factor attributions (unwrapping Pipeline/CalibratedCV)."""
    names = [str(n) for n in feature_names]
    if not names or top_k <= 0:
        return ()

    values = np.array(
        [
            float(feature_row[n])
            if n in feature_row and np.isfinite(float(feature_row[n]))
            else 0.0
            for n in names
        ],
        dtype=float,
    )

    eval_model = model
    eval_values = values
    if hasattr(eval_model, "steps"):
        steps = eval_model.steps
        row_2d = eval_values.reshape(1, -1)
        for _, transformer in steps[:-1]:
            if hasattr(transformer, "transform"):
                row_2d = np.asarray(transformer.transform(row_2d), dtype=float)
        transformed = row_2d.ravel()
        if transformed.shape[0] == len(names):
            eval_values = transformed
        eval_model = steps[-1][1]

    weights = _extract_estimator_weights(eval_model, len(names))
    raw_contribs = eval_values if weights is None else weights * eval_values

    scored: list[FactorAttribution] = []
    for name, val, contrib in zip(names, values, raw_contribs, strict=True):
        c_val = float(contrib)
        direction = "bullish" if c_val > 0 else ("bearish" if c_val < 0 else "neutral")
        scored.append(
            FactorAttribution(
                name=name,
                value=float(val),
                contribution=c_val,
                direction=direction,
            )
        )
    scored.sort(key=lambda item: abs(item.contribution), reverse=True)
    return tuple(scored[:top_k])


def _resolve_hmac_key(hmac_key: str | None) -> str:
    if hmac_key is not None:
        return hmac_key
    return os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY", "")


def _parse_utc_iso_ms(ts_iso: str) -> int:
    try:
        parsed = datetime.fromisoformat(ts_iso)
    except ValueError as exc:
        raise ModelArtifactError(f"Invalid trained_at_utc timestamp: {ts_iso!r}") from exc
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return int(parsed.timestamp() * 1000)


def save_signed_artifact(
    *,
    model: Any,
    model_id: str,
    weights_path: Path,
    pipeline_dag_hash: str,
    features: pd.DataFrame,
    baseline_positive_rate: float = 0.5,
    baseline_brier_score: float = 0.25,
    calibration_half_width: float = 0.10,
    max_age_hours: float = 720.0,
    trained_at_utc: str | None = None,
    hmac_key: str | None = None,
    base_dir: Path | None = None,
) -> tuple[ModelArtifactManifest, Path]:
    """Persist model weights + signed sidecar manifest atomically."""
    from joblib import dump

    resolved_weights = Path(weights_path).resolve()
    resolved_weights.parent.mkdir(parents=True, exist_ok=True)
    root = Path(base_dir).resolve() if base_dir is not None else resolved_weights.parent
    try:
        relpath = resolved_weights.relative_to(root).as_posix()
    except ValueError as exc:
        raise ModelArtifactError(
            f"weights_path {resolved_weights} must reside under base_dir {root}"
        ) from exc

    tmp_weights = resolved_weights.with_suffix(resolved_weights.suffix + ".tmp")
    dump(model, tmp_weights)
    tmp_weights.replace(resolved_weights)

    weights_sha = compute_file_sha256(resolved_weights)
    dataset_sha = compute_dataset_sha256(features)
    edges_map, probs_map = compute_baseline_bins(features)
    ts_utc = trained_at_utc or datetime.now(UTC).isoformat()

    unsigned = ModelArtifactManifest(
        model_id=model_id,
        model_cls=type(model).__name__,
        weights_relpath=relpath,
        weights_sha256=weights_sha,
        pipeline_dag_hash=pipeline_dag_hash,
        feature_columns=tuple(str(c) for c in features.columns),
        train_dataset_sha256=dataset_sha,
        trained_at_utc=ts_utc,
        max_age_hours=float(max_age_hours),
        baseline_bin_edges=edges_map,
        baseline_bin_probs=probs_map,
        baseline_positive_rate=float(baseline_positive_rate),
        baseline_brier_score=float(baseline_brier_score),
        calibration_half_width=float(calibration_half_width),
    )
    key = _resolve_hmac_key(hmac_key)
    signature = compute_manifest_hmac(unsigned, key) if key else ""
    signed = replace(unsigned, manifest_hmac=signature) if signature else unsigned

    m_path = manifest_path_for_weights(resolved_weights)
    tmp_manifest = m_path.with_suffix(".json.tmp")
    tmp_manifest.write_text(
        json.dumps(signed.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    tmp_manifest.replace(m_path)
    return signed, m_path


class ModelArtifactLoader:
    """Fail-closed loader enforcing SHA-256, HMAC, DAG hash, TTL, and allowlist."""

    def __init__(
        self,
        *,
        allowed_classes: frozenset[str] = ALLOWED_MODEL_CLASSES,
        require_hmac: bool = True,
    ) -> None:
        self._allowed_classes = allowed_classes
        self._require_hmac = require_hmac

    def load(
        self,
        manifest_or_path: ModelArtifactManifest | Path | Mapping[str, Any],
        *,
        base_dir: Path,
        expected_pipeline_dag_hash: str | None = None,
        now_ms: int | None = None,
        check_ttl: bool = True,
        hmac_key: str | None = None,
        require_predict_proba: bool = True,
    ) -> tuple[Any, ModelArtifactManifest]:
        """Verify manifest & weights integrity before deserializing with joblib."""
        manifest = self._coerce_manifest(manifest_or_path)

        key = _resolve_hmac_key(hmac_key)
        if self._require_hmac and not key:
            raise ModelArtifactError("HMAC key required to verify model artifact manifest")
        if manifest.manifest_hmac or key:
            if not key:
                raise ModelArtifactError("Signed manifest requires HMAC key for verification")
            expected_sig = compute_manifest_hmac(manifest, key)
            if not hmac.compare_digest(manifest.manifest_hmac, expected_sig):
                raise ModelArtifactError(
                    f"Manifest HMAC verification failed for model {manifest.model_id!r}"
                )

        if manifest.model_cls not in self._allowed_classes:
            raise ModelArtifactError(f"Model class {manifest.model_cls!r} is not in allowlist")

        if (
            expected_pipeline_dag_hash is not None
            and manifest.pipeline_dag_hash != expected_pipeline_dag_hash
        ):
            raise ModelArtifactError(
                f"pipeline_dag_hash mismatch for {manifest.model_id!r}: "
                f"manifest={manifest.pipeline_dag_hash!r} expected={expected_pipeline_dag_hash!r}"
            )

        if check_ttl and manifest.max_age_hours > 0:
            trained_ms = _parse_utc_iso_ms(manifest.trained_at_utc)
            current_ms = (
                int(now_ms) if now_ms is not None else int(datetime.now(UTC).timestamp() * 1000)
            )
            age_hours = (current_ms - trained_ms) / 3_600_000.0
            if age_hours > manifest.max_age_hours:
                raise ModelArtifactError(
                    f"Artifact TTL expired for {manifest.model_id!r}: "
                    f"age={age_hours:.2f}h > max_age_hours={manifest.max_age_hours:.2f}h"
                )

        resolved_base = Path(base_dir).resolve()
        weights_path = (resolved_base / manifest.weights_relpath).resolve()
        try:
            weights_path.relative_to(resolved_base)
        except ValueError as exc:
            raise ModelArtifactError(
                f"Path traversal blocked for weights_relpath={manifest.weights_relpath!r}"
            ) from exc

        if not weights_path.is_file():
            raise ModelArtifactError(f"Weights file missing: {weights_path}")

        actual_sha = compute_file_sha256(weights_path)
        if not hmac.compare_digest(actual_sha, manifest.weights_sha256):
            raise ModelArtifactError(
                f"Weights SHA-256 mismatch for {manifest.model_id!r}: "
                f"expected={manifest.weights_sha256} actual={actual_sha}"
            )

        from joblib import load as joblib_load

        model = joblib_load(weights_path)
        if type(model).__name__ != manifest.model_cls:
            raise ModelArtifactError(
                f"Deserialized class {type(model).__name__!r} does not match "
                f"manifest model_cls {manifest.model_cls!r}"
            )
        if require_predict_proba and not callable(getattr(model, "predict_proba", None)):
            raise ModelArtifactError(
                f"Loaded model {manifest.model_id!r} does not expose predict_proba()"
            )
        return model, manifest

    @staticmethod
    def _coerce_manifest(
        manifest_or_path: ModelArtifactManifest | Path | Mapping[str, Any],
    ) -> ModelArtifactManifest:
        if isinstance(manifest_or_path, ModelArtifactManifest):
            return manifest_or_path
        if isinstance(manifest_or_path, Path):
            if not manifest_or_path.is_file():
                raise ModelArtifactError(f"Manifest file missing: {manifest_or_path}")
            try:
                raw = json.loads(manifest_or_path.read_text(encoding="utf-8"))
            except (OSError, ValueError) as exc:
                raise ModelArtifactError(f"Corrupt manifest JSON: {manifest_or_path}") from exc
            return ModelArtifactManifest.from_dict(raw)
        return ModelArtifactManifest.from_dict(manifest_or_path)
