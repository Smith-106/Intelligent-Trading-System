"""AI model training pipeline — features → labels → model → validation report.

s3-ai-research-pipeline (wave2, T-s3-03): orchestrates the ML model
training loop and produces a validation report consumable by
:class:`quantflow.strategy.model_registry.ModelRegistry`. The report's
``decision`` field is the GO/NO-GO output of the existing
``validation.gate.validation_gate`` — the registry refuses to register
anything that did not pass the gate (fail-closed).
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from quantflow.common.drift_protocol import ModelArtifactManifest
from quantflow.common.trial_ledger import TrialLedger, TrialStatus
from quantflow.strategy.model_artifact import compute_dataset_sha256, save_signed_artifact

logger = logging.getLogger(__name__)


@dataclass
class TrainedModelReport:
    """Outcome of training + validation for one model candidate."""

    model_id: str
    model_cls: str
    features_hash: str
    n_samples: int
    validation: dict[str, Any] = field(default_factory=dict)
    feature_importance: dict[str, float] = field(default_factory=dict)
    decision: str = "NO-GO"  # GO | NO-GO (from validation_gate)
    reason: str = "not validated"
    trained_at: str = ""
    manifest_path: str = ""
    weights_sha256: str = ""
    pipeline_dag_hash: str = ""
    brier_score: float | None = None
    calibration_half_width: float | None = None
    artifact_manifest: ModelArtifactManifest | None = None

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "model_id": self.model_id,
            "model_cls": self.model_cls,
            "features_hash": self.features_hash,
            "n_samples": self.n_samples,
            "validation": self.validation,
            "feature_importance": self.feature_importance,
            "decision": self.decision,
            "reason": self.reason,
            "trained_at": self.trained_at,
        }
        if self.manifest_path:
            payload["manifest_path"] = self.manifest_path
        if self.weights_sha256:
            payload["weights_sha256"] = self.weights_sha256
        if self.pipeline_dag_hash:
            payload["pipeline_dag_hash"] = self.pipeline_dag_hash
        if self.brier_score is not None:
            payload["brier_score"] = self.brier_score
        if self.calibration_half_width is not None:
            payload["calibration_half_width"] = self.calibration_half_width
        if self.artifact_manifest is not None:
            payload["artifact_manifest"] = self.artifact_manifest.to_dict()
        return payload


def _features_hash(features: pd.DataFrame) -> str:
    """Stable hash of feature matrix shape + column names (not values)."""
    import hashlib

    blob = f"{features.shape}|{','.join(features.columns)}".encode()
    return hashlib.sha256(blob).hexdigest()[:16]


def _signals_from_probability(
    proba: pd.Series,
    threshold: float = 0.55,
    direction: int = 1,
    exit_threshold: float | None = None,
) -> pd.Series:
    """Turn P(up) into directional signals: +1 long / 0 flat / -1 short.

    When ``exit_threshold < threshold`` (default ``1 - threshold`` for
    ``threshold > 0.5``), probabilities inside ``(exit_threshold, threshold)``
    remain ``0`` (flat deadband) so exit transitions are non-zero.
    """
    out = pd.Series(0, index=proba.index, dtype=int)
    low_thr = (
        float(exit_threshold) if exit_threshold is not None else min(1.0 - threshold, threshold)
    )
    out[proba >= threshold] = direction
    if low_thr < threshold:
        out[proba <= low_thr] = -direction
    else:
        out[proba < low_thr] = -direction
    return out


class AITrainingPipeline:
    """Train an ML classifier and validate it via the standard gate.

    The pipeline is deliberately model-agnostic (any sklearn-style
    classifier with ``fit`` / ``predict_proba`` works). Signals are derived
    from predicted probabilities and validated with CPCV/DSR/WFO through
    ``validation_gate`` — the same gate strategies must pass.
    """

    def __init__(
        self,
        forecast_horizon: int = 5,
        test_size: float = 0.3,
        random_state: int = 42,
        validation_kwargs: dict[str, Any] | None = None,
        entry_threshold: float = 0.55,
        exit_threshold: float | None = None,
        *,
        trial_ledger: TrialLedger | None = None,
        strategy_id: str = "ai_model",
        symbol: str = "UNKNOWN",
    ) -> None:
        self.forecast_horizon = forecast_horizon
        self.test_size = test_size
        self.random_state = random_state
        #: Extra kwargs forwarded to validation_gate (e.g. cpcv_groups,
        #: wfo_windows, n_trials) — tests shrink them for speed.
        self.validation_kwargs = validation_kwargs or {}
        self.entry_threshold = entry_threshold
        self.exit_threshold = exit_threshold
        self.trial_ledger = trial_ledger
        self.strategy_id = strategy_id
        self.symbol = symbol

    def _record_trial(
        self,
        *,
        model_cls_name: str,
        features_hash: str,
        status: TrialStatus,
        model_kwargs: dict[str, Any],
        sharpe_ratio: float | None = None,
        decision: str = "NO-GO",
        reason: str = "",
    ) -> None:
        if self.trial_ledger is None:
            return
        params = {
            "model_cls": model_cls_name,
            "features_hash": features_hash,
            "forecast_horizon": self.forecast_horizon,
            "entry_threshold": self.entry_threshold,
            "exit_threshold": self.exit_threshold,
            "random_state": self.random_state,
            **model_kwargs,
        }
        self.trial_ledger.record_trial(
            strategy_id=self.strategy_id,
            symbol=self.symbol,
            source="ai_training",
            status=status,
            params=params,
            sharpe_ratio=sharpe_ratio,
            objective_value=sharpe_ratio,
            metadata={"decision": decision, "reason": reason},
        )

    def train(
        self,
        features: pd.DataFrame,
        close: pd.Series,
        model_cls: Any,
        *,
        artifact_dir: str | Path | None = None,
        model_id: str = "",
        pipeline_dag_hash: str = "",
        max_age_hours: float = 720.0,
        **model_kwargs: Any,
    ) -> TrainedModelReport:
        """Train + validate.

        Args:
            features: Feature matrix indexed like ``close`` (must contain
                ``timestamp`` for alignment when index is not datetime).
            close: Close-price series (index aligned to features).
            model_cls: sklearn-style classifier class.
            **model_kwargs: kwargs for the classifier constructor.

        Returns:
            TrainedModelReport with ``decision`` GO/NO-GO.
        """
        from sklearn.ensemble import RandomForestClassifier

        model_cls = model_cls or RandomForestClassifier
        model = model_cls(random_state=self.random_state, **model_kwargs)

        # Label: forward return > 0 → 1 (time-point safe: shift(-h) is the
        # label definition, never a feature). If the feature frame already
        # contains a 'close' column, drop it — close is the label source only.
        train_features = features.drop(columns=["close"], errors="ignore")
        aligned = pd.concat(
            [train_features, close.rename("close")],
            axis=1,
            join="inner",
        ).dropna()
        fwd_ret = aligned["close"].pct_change(self.forecast_horizon).shift(-self.forecast_horizon)
        valid_label_mask = fwd_ret.notna()
        aligned = aligned.loc[valid_label_mask]
        fwd_ret = fwd_ret.loc[valid_label_mask]
        if len(aligned) < 60:
            logger.warning("AITrainingPipeline: insufficient rows (%d)", len(aligned))
            f_hash = _features_hash(features)
            self._record_trial(
                model_cls_name=model_cls.__name__,
                features_hash=f_hash,
                status=TrialStatus.FAILED,
                model_kwargs=model_kwargs,
                reason="insufficient samples (< 60)",
            )
            return TrainedModelReport(
                model_id="",
                model_cls=model_cls.__name__,
                features_hash=f_hash,
                n_samples=len(aligned),
                decision="NO-GO",
                reason="insufficient samples (< 60)",
            )

        # Chronological split with label-horizon purge (never shuffle — time series).
        split = int(len(aligned) * (1 - self.test_size))
        purge = max(0, int(self.forecast_horizon))
        train_end = split - purge
        oos_len = len(aligned) - split
        if train_end < 20 or oos_len < 20:
            logger.warning(
                "AITrainingPipeline: insufficient purged split (train=%d, oos=%d)",
                train_end,
                oos_len,
            )
            f_hash = _features_hash(features)
            self._record_trial(
                model_cls_name=model_cls.__name__,
                features_hash=f_hash,
                status=TrialStatus.FAILED,
                model_kwargs=model_kwargs,
                reason="insufficient purged train/OOS samples",
            )
            return TrainedModelReport(
                model_id="",
                model_cls=model_cls.__name__,
                features_hash=f_hash,
                n_samples=len(aligned),
                decision="NO-GO",
                reason="insufficient purged train/OOS samples",
            )

        feature_cols = [c for c in aligned.columns if c != "close"]
        X = aligned[feature_cols].values
        y = fwd_ret.gt(0.0).to_numpy(dtype=int)
        model.fit(X[:train_end], y[:train_end])

        # Strictly out-of-sample probability + signals on [split:] only (zero IS leakage).
        oos_index = aligned.index[split:]
        oos_close = aligned["close"].iloc[split:]
        proba_matrix = np.asarray(model.predict_proba(X[split:]), dtype=float)
        proba = proba_matrix[:, 1] if proba_matrix.shape[1] > 1 else np.ones(len(oos_index))
        proba_series = pd.Series(proba, index=oos_index)
        y_oos = y[split:].astype(float)
        brier_score = float(np.mean((proba - y_oos) ** 2))
        cal_half_width = float(np.clip(np.quantile(np.abs(y_oos - proba), 0.90), 0.02, 0.35))
        signals = _signals_from_probability(
            proba_series,
            threshold=self.entry_threshold,
            exit_threshold=self.exit_threshold,
        )

        # Build OOS entries/exits for the validation gate.
        prev = signals.shift(1, fill_value=0)
        entries = pd.Series(0, index=oos_index, dtype=int)
        exits = pd.Series(0, index=oos_index, dtype=int)
        entries[(signals == 1) & (prev != 1)] = 1
        entries[(signals == -1) & (prev != -1)] = -1
        exits[(prev != 0) & (signals != prev)] = 1

        from quantflow.strategy.validation.gate import validation_gate

        gate_kwargs = dict(self.validation_kwargs)
        if self.trial_ledger is not None and "trial_ledger" not in gate_kwargs:
            gate_kwargs["trial_ledger"] = self.trial_ledger
            gate_kwargs.setdefault("strategy_id", self.strategy_id)
            gate_kwargs.setdefault("symbol", self.symbol)

        gate_result = validation_gate(
            close=oos_close,
            entries=entries,
            exits=exits,
            **gate_kwargs,
        )

        importance: dict[str, float] = {}
        if hasattr(model, "feature_importances_"):
            importances = np.asarray(model.feature_importances_, dtype=float)
            importance = dict(
                sorted(
                    zip(feature_cols, importances, strict=True),
                    key=lambda kv: kv[1],
                    reverse=True,
                )[:10]
            )

        # P1 T006: surface cost-fidelity requirement inside validation payload.
        # Registry still fail-closed without fee_slip_grid even if decision=GO.
        validation = dict(gate_result)
        validation.setdefault(
            "promotion_requirements",
            {
                "fee_slip_grid": "required for paper register (zero + 0.1%/0.1%)",
                "zero_cost_only_go": "rejected",
            },
        )
        f_hash = _features_hash(features)
        best_sr: float | None = None
        dsr_check = validation.get("checks", {}).get("dsr")
        if isinstance(dsr_check, dict) and dsr_check.get("observed_sharpe") is not None:
            best_sr = float(dsr_check["observed_sharpe"])
        decision_str = str(validation.get("decision", "NO-GO"))
        reason_str = str(validation.get("reason", "gate ran"))
        self._record_trial(
            model_cls_name=model_cls.__name__,
            features_hash=f_hash,
            status=TrialStatus.COMPLETED,
            model_kwargs=model_kwargs,
            sharpe_ratio=best_sr,
            decision=decision_str,
            reason=reason_str,
        )

        resolved_dag_hash = pipeline_dag_hash.strip()
        if not resolved_dag_hash:
            resolved_dag_hash = f"dataset:{compute_dataset_sha256(aligned[feature_cols])}"
        manifest_path_str = ""
        weights_sha = ""
        signed_manifest: ModelArtifactManifest | None = None
        if artifact_dir is not None:
            resolved_id = model_id or f"model-{f_hash[:12]}"
            art_root = Path(artifact_dir)
            weights_file = art_root / f"{resolved_id}.joblib"
            signed_manifest, m_path = save_signed_artifact(
                model=model,
                model_id=resolved_id,
                weights_path=weights_file,
                pipeline_dag_hash=resolved_dag_hash,
                features=aligned[feature_cols].iloc[:train_end],
                baseline_positive_rate=float(np.mean(y[:train_end] > 0.5)),
                baseline_brier_score=brier_score,
                calibration_half_width=cal_half_width,
                max_age_hours=max_age_hours,
                base_dir=art_root,
            )
            manifest_path_str = str(m_path)
            weights_sha = signed_manifest.weights_sha256

        return TrainedModelReport(
            model_id=signed_manifest.model_id if signed_manifest is not None else model_id,
            model_cls=model_cls.__name__,
            features_hash=f_hash,
            n_samples=len(aligned),
            validation=validation,
            feature_importance=importance,
            decision=decision_str,
            reason=reason_str,
            manifest_path=manifest_path_str,
            weights_sha256=weights_sha,
            pipeline_dag_hash=resolved_dag_hash,
            brier_score=brier_score,
            calibration_half_width=cal_half_width,
            artifact_manifest=signed_manifest,
        )
