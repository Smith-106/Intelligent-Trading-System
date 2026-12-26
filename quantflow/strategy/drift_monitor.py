"""Differentiated ML drift monitor with automatic de-risking & fallback (W3-PR1 / SEAM-03).

Layer: L3 (``quantflow.strategy``) — depends only on L0 + stdlib/numpy/scipy.

Implements:
- Covariate shift: PSI (``<0.10`` OK / ``0.10–0.20`` WARN → ``THROTTLE_50`` /
  ``>=0.20`` ACT → ``DETERMINISTIC_FALLBACK``), two-sample KS test, and
  spread-normalized 1-Wasserstein distance.
- Label shift: rolling positive prediction rate delta vs training baseline.
- Concept drift: rolling Spearman rank-IC, Brier score degradation vs baseline,
  and Page-Hinkley sequential change detection on squared prediction errors.
- Numerical stability & staleness: non-finite / out-of-range / constant-entropy
  probabilities immediately fail-closed to ``HALT_ENTRIES``; TTL expiry triggers
  ``DETERMINISTIC_FALLBACK``.

HARD SAFETY INVARIANT:
This monitor NEVER triggers unattended online retraining and NEVER submits
orders. It outputs deterministic ``FallbackAction`` recommendations only.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from datetime import UTC, datetime
from typing import Any

import numpy as np
from scipy import stats

from quantflow.common.drift_protocol import (
    DriftReport,
    DriftSeverity,
    FallbackAction,
    ModelArtifactManifest,
)
from quantflow.common.ml_governance import (
    EsmaRecalibrationBudget,
    EsmaRecalibrationGuard,
    RecalibrationRecord,
    RecalibrationVerdict,
)
from quantflow.common.monitoring_sink import MonitoringSink

__all__ = [
    "DefaultDriftMonitor",
    "EsmaRecalibrationBudget",
    "EsmaRecalibrationGuard",
    "RecalibrationRecord",
    "RecalibrationVerdict",
    "compute_feature_psi",
    "page_hinkley_detect",
]

_EPS = 1e-6

_ACTION_PRECEDENCE: dict[FallbackAction, int] = {
    FallbackAction.ACTIVE: 0,
    FallbackAction.THROTTLE_50: 1,
    FallbackAction.DETERMINISTIC_FALLBACK: 2,
    FallbackAction.HALT_ENTRIES: 3,
}

_SEVERITY_PRECEDENCE: dict[DriftSeverity, int] = {
    DriftSeverity.OK: 0,
    DriftSeverity.WARN: 1,
    DriftSeverity.ACT: 2,
}


def compute_feature_psi(
    recent_values: np.ndarray,
    bin_edges: tuple[float, ...],
    baseline_probs: tuple[float, ...],
) -> float:
    """Compute Population Stability Index (PSI) against training histogram bins."""
    vals = np.asarray(recent_values, dtype=float)
    vals = vals[np.isfinite(vals)]
    if vals.size == 0 or len(bin_edges) < 2 or len(baseline_probs) != len(bin_edges) - 1:
        return 0.0

    # Clamp outer bin bounds to +/-inf so tail excursions fall into outer bins.
    edges = np.array(bin_edges, dtype=float)
    edges[0] = -np.inf
    edges[-1] = np.inf
    counts, _ = np.histogram(vals, bins=edges)
    cur_probs = counts.astype(float) / float(vals.size)
    ref_probs = np.asarray(baseline_probs, dtype=float)

    cur_clipped = np.clip(cur_probs, _EPS, 1.0)
    ref_clipped = np.clip(ref_probs, _EPS, 1.0)
    cur_clipped = cur_clipped / cur_clipped.sum()
    ref_clipped = ref_clipped / ref_clipped.sum()

    psi = float(np.sum((cur_clipped - ref_clipped) * np.log(cur_clipped / ref_clipped)))
    return max(0.0, psi)


def _reconstruct_reference_sample(
    bin_edges: tuple[float, ...],
    baseline_probs: tuple[float, ...],
    n_points: int = 200,
) -> np.ndarray:
    """Reconstruct a deterministic reference sample from baseline quantile bins."""
    edges = np.asarray(bin_edges, dtype=float)
    probs = np.asarray(baseline_probs, dtype=float)
    probs = np.clip(probs, 0.0, None)
    total = float(probs.sum())
    probs = np.full(len(probs), 1.0 / len(probs)) if total <= 0.0 else probs / total

    segments: list[np.ndarray] = []
    for i, prob in enumerate(probs):
        count = max(1, round(prob * n_points))
        lo = float(edges[i])
        hi = float(edges[i + 1])
        segments.append(np.linspace(lo, hi, count, endpoint=True))
    return np.concatenate(segments)


def page_hinkley_detect(
    errors: np.ndarray,
    *,
    delta: float = 0.025,
    threshold: float = 2.0,
    min_samples: int = 20,
) -> bool:
    """Sequential Page-Hinkley change-point detector for rising prediction error."""
    arr = np.asarray(errors, dtype=float)
    arr = arr[np.isfinite(arr)]
    if arr.size < min_samples:
        return False

    running_mean = 0.0
    cum_sum = 0.0
    min_cum = 0.0
    for idx, val in enumerate(arr, start=1):
        running_mean += (float(val) - running_mean) / idx
        cum_sum += float(val) - running_mean - delta
        if cum_sum < min_cum:
            min_cum = cum_sum
        if idx >= min_samples and (cum_sum - min_cum) > threshold:
            return True
    return False


def _parse_iso_ms(ts_iso: str) -> int | None:
    try:
        dt = datetime.fromisoformat(ts_iso)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=UTC)
    return int(dt.timestamp() * 1000)


class DefaultDriftMonitor:
    """Differentiated covariate, label, concept, and staleness drift monitor."""

    def __init__(
        self,
        *,
        psi_warn: float = 0.10,
        psi_act: float = 0.20,
        ks_warn: float = 0.25,
        ks_pvalue_alpha: float = 0.01,
        wasserstein_act_iqr: float = 3.0,
        label_shift_warn: float = 0.15,
        concept_ic_floor: float = 0.0,
        concept_brier_delta_act: float = 0.05,
        min_realized_samples: int = 30,
        ph_delta: float = 0.025,
        ph_threshold: float = 2.0,
        min_proba_samples_for_entropy: int = 20,
        sink: MonitoringSink | None = None,
    ) -> None:
        self._psi_warn = psi_warn
        self._psi_act = psi_act
        self._ks_warn = ks_warn
        self._ks_pvalue_alpha = ks_pvalue_alpha
        self._wasserstein_act_iqr = wasserstein_act_iqr
        self._label_shift_warn = label_shift_warn
        self._concept_ic_floor = concept_ic_floor
        self._concept_brier_delta_act = concept_brier_delta_act
        self._min_realized_samples = min_realized_samples
        self._ph_delta = ph_delta
        self._ph_threshold = ph_threshold
        self._min_proba_samples_for_entropy = min_proba_samples_for_entropy
        self._sink = sink

    @staticmethod
    def _escalate(
        cur_sev: DriftSeverity,
        cur_act: FallbackAction,
        new_sev: DriftSeverity,
        new_act: FallbackAction,
    ) -> tuple[DriftSeverity, FallbackAction]:
        sev = new_sev if _SEVERITY_PRECEDENCE[new_sev] > _SEVERITY_PRECEDENCE[cur_sev] else cur_sev
        act = new_act if _ACTION_PRECEDENCE[new_act] > _ACTION_PRECEDENCE[cur_act] else cur_act
        return sev, act

    def evaluate(
        self,
        *,
        manifest: ModelArtifactManifest,
        recent_features: Mapping[str, Any],
        recent_probas: Any,
        realized_outcomes: Any | None,
        now_ms: int,
        sink: MonitoringSink | None = None,
    ) -> DriftReport:
        """Evaluate covariate, label, concept drift, stability, and staleness."""
        severity = DriftSeverity.OK
        action = FallbackAction.ACTIVE
        reasons: list[str] = []

        # 1. Numerical stability fail-closed guard on predicted probabilities.
        probas = np.asarray(recent_probas, dtype=float).ravel()
        if probas.size > 0:
            if not np.all(np.isfinite(probas)) or np.any(probas < 0.0) or np.any(probas > 1.0):
                severity, action = self._escalate(
                    severity, action, DriftSeverity.ACT, FallbackAction.HALT_ENTRIES
                )
                reasons.append("non_finite_or_out_of_range_probas")
            elif (
                probas.size >= self._min_proba_samples_for_entropy and float(np.std(probas)) < 1e-12
            ):
                severity, action = self._escalate(
                    severity, action, DriftSeverity.ACT, FallbackAction.HALT_ENTRIES
                )
                reasons.append("degenerate_constant_probas")

        # 2. Covariate shift: PSI + KS + spread-normalized Wasserstein.
        feature_psi: dict[str, float] = {}
        max_psi = 0.0
        max_ks_stat = 0.0
        min_ks_pvalue = 1.0
        max_wasserstein = 0.0

        for col, edges in manifest.baseline_bin_edges.items():
            if col not in recent_features:
                continue
            ref_probs = manifest.baseline_bin_probs.get(col)
            if not ref_probs or len(edges) < 2:
                continue
            cur_arr = np.asarray(recent_features[col], dtype=float).ravel()
            cur_arr = cur_arr[np.isfinite(cur_arr)]
            if cur_arr.size == 0:
                continue

            psi = compute_feature_psi(cur_arr, edges, ref_probs)
            feature_psi[col] = psi
            if psi > max_psi:
                max_psi = psi

            ref_sample = _reconstruct_reference_sample(edges, ref_probs)
            ks_res = stats.ks_2samp(ref_sample, cur_arr)
            ks_stat = float(ks_res.statistic)
            ks_pval = float(ks_res.pvalue)
            if ks_stat > max_ks_stat:
                max_ks_stat = ks_stat
            if ks_pval < min_ks_pvalue:
                min_ks_pvalue = ks_pval

            ref_iqr = float(np.percentile(ref_sample, 75) - np.percentile(ref_sample, 25))
            scale = ref_iqr if ref_iqr > 1e-9 else max(float(np.std(ref_sample)), 1e-6)
            w_norm = float(stats.wasserstein_distance(ref_sample, cur_arr)) / scale
            if w_norm > max_wasserstein:
                max_wasserstein = w_norm

        if max_psi >= self._psi_act:
            severity, action = self._escalate(
                severity, action, DriftSeverity.ACT, FallbackAction.DETERMINISTIC_FALLBACK
            )
            reasons.append(f"psi_act({max_psi:.3f}>={self._psi_act:.2f})")
        elif max_psi >= self._psi_warn:
            severity, action = self._escalate(
                severity, action, DriftSeverity.WARN, FallbackAction.THROTTLE_50
            )
            reasons.append(f"psi_warn({max_psi:.3f}>={self._psi_warn:.2f})")

        if max_ks_stat >= self._ks_warn and min_ks_pvalue < self._ks_pvalue_alpha:
            severity, action = self._escalate(
                severity, action, DriftSeverity.WARN, FallbackAction.THROTTLE_50
            )
            reasons.append(f"ks_shift(stat={max_ks_stat:.3f},p={min_ks_pvalue:.4f})")

        if max_wasserstein >= self._wasserstein_act_iqr:
            severity, action = self._escalate(
                severity, action, DriftSeverity.ACT, FallbackAction.DETERMINISTIC_FALLBACK
            )
            reasons.append(
                f"wasserstein_act({max_wasserstein:.2f}>={self._wasserstein_act_iqr:.2f}iqr)"
            )

        # 3. Label shift: predicted positive rate divergence from baseline.
        finite_probas = probas[np.isfinite(probas)]
        if finite_probas.size > 0:
            pred_pos_rate = float(np.mean(finite_probas >= 0.5))
            label_shift_delta = abs(pred_pos_rate - float(manifest.baseline_positive_rate))
        else:
            label_shift_delta = 0.0

        if label_shift_delta > self._label_shift_warn:
            severity, action = self._escalate(
                severity, action, DriftSeverity.WARN, FallbackAction.THROTTLE_50
            )
            reasons.append(f"label_shift({label_shift_delta:.3f}>{self._label_shift_warn:.2f})")

        # 4. Concept drift: realized Spearman rank-IC + Brier delta + Page-Hinkley.
        concept_ic = float("nan")
        concept_brier_delta = 0.0
        ph_triggered = False

        if realized_outcomes is not None and probas.size > 0:
            y_true = np.asarray(realized_outcomes, dtype=float).ravel()
            n_pair = min(probas.size, y_true.size)
            p_sub = probas[-n_pair:]
            y_sub = y_true[-n_pair:]
            valid_mask = np.isfinite(p_sub) & np.isfinite(y_sub)
            p_clean = p_sub[valid_mask]
            y_clean = y_sub[valid_mask]
            if p_clean.size >= self._min_realized_samples:
                if float(np.std(p_clean)) > 1e-12 and float(np.std(y_clean)) > 1e-12:
                    rho_res = stats.spearmanr(p_clean, y_clean)
                    concept_ic = float(rho_res.statistic)
                    if math.isfinite(concept_ic) and concept_ic <= self._concept_ic_floor:
                        severity, action = self._escalate(
                            severity,
                            action,
                            DriftSeverity.ACT,
                            FallbackAction.DETERMINISTIC_FALLBACK,
                        )
                        reasons.append(
                            f"concept_ic_decay({concept_ic:.3f}<={self._concept_ic_floor:.2f})"
                        )

                sq_errors = (p_clean - y_clean) ** 2
                rolling_brier = float(np.mean(sq_errors))
                concept_brier_delta = rolling_brier - float(manifest.baseline_brier_score)
                if concept_brier_delta > self._concept_brier_delta_act:
                    severity, action = self._escalate(
                        severity,
                        action,
                        DriftSeverity.ACT,
                        FallbackAction.DETERMINISTIC_FALLBACK,
                    )
                    reasons.append(
                        f"concept_brier_decay(+{concept_brier_delta:.3f}>{self._concept_brier_delta_act:.2f})"
                    )

                ph_triggered = page_hinkley_detect(
                    sq_errors,
                    delta=self._ph_delta,
                    threshold=self._ph_threshold,
                    min_samples=min(20, self._min_realized_samples),
                )
                if ph_triggered:
                    severity, action = self._escalate(
                        severity,
                        action,
                        DriftSeverity.ACT,
                        FallbackAction.DETERMINISTIC_FALLBACK,
                    )
                    reasons.append("page_hinkley_concept_shift")

        # 5. Model staleness TTL check.
        if manifest.max_age_hours > 0:
            trained_ms = _parse_iso_ms(manifest.trained_at_utc)
            if trained_ms is not None:
                age_hours = (int(now_ms) - trained_ms) / 3_600_000.0
                if age_hours > manifest.max_age_hours:
                    severity, action = self._escalate(
                        severity,
                        action,
                        DriftSeverity.ACT,
                        FallbackAction.DETERMINISTIC_FALLBACK,
                    )
                    reasons.append(f"model_stale({age_hours:.1f}h>{manifest.max_age_hours:.1f}h)")
                elif age_hours >= 0.8 * manifest.max_age_hours:
                    severity, action = self._escalate(
                        severity, action, DriftSeverity.WARN, FallbackAction.THROTTLE_50
                    )
                    reasons.append(f"model_aging({age_hours:.1f}h)")

        report = DriftReport(
            timestamp_ms=int(now_ms),
            model_id=manifest.model_id,
            max_psi=max_psi,
            feature_psi=feature_psi,
            max_ks_stat=max_ks_stat,
            min_ks_pvalue=min_ks_pvalue,
            max_wasserstein=max_wasserstein,
            label_shift_delta=label_shift_delta,
            concept_drift_ic=concept_ic,
            concept_drift_brier_delta=concept_brier_delta,
            page_hinkley_triggered=ph_triggered,
            severity=severity,
            recommended_action=action,
            reason="; ".join(reasons) if reasons else "within_thresholds",
        )

        target_sink = sink if sink is not None else self._sink
        if target_sink is not None:
            target_sink.record_drift(
                model_id=manifest.model_id,
                max_psi=report.max_psi,
                severity=report.severity.value,
                action=report.recommended_action.value,
                concept_brier_delta=report.concept_drift_brier_delta,
            )
        return report
