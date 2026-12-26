"""ML ensemble strategy — signed artifacts, DriftMonitor fallback, and calibrated trust (W3-PR1)."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from quantflow.common.drift_protocol import (
    DriftReport,
    FallbackAction,
    ModelArtifactManifest,
)
from quantflow.common.models import Bar, Direction, FactorAttribution
from quantflow.common.monitoring_sink import MonitoringSink
from quantflow.indicators.canonical_pipeline import DefaultCanonicalFeaturePipeline
from quantflow.strategy.base import StrategyBase, StrategyContext
from quantflow.strategy.drift_monitor import DefaultDriftMonitor
from quantflow.strategy.model_artifact import (
    ModelArtifactError,
    ModelArtifactLoader,
    compute_local_attributions,
    manifest_path_for_weights,
    save_signed_artifact,
)

logger = logging.getLogger(__name__)


def _positive_class_probability(model: Any, features: pd.DataFrame) -> np.ndarray:
    probas = np.asarray(model.predict_proba(features), dtype=float)
    if probas.shape[1] == 1:
        return np.ones(len(features), dtype=float) * float(probas[:, 0].mean())

    classes = list(getattr(model, "classes_", []))
    if 1 in classes:
        return probas[:, classes.index(1)]
    return probas[:, -1]


def _time_series_splits(
    n_samples: int,
    max_splits: int = 5,
    purge_bars: int = 5,
) -> list[tuple[slice, slice]]:
    if n_samples < 3:
        return []
    n_splits = min(max_splits, max(1, n_samples - 2))
    test_size = max(1, n_samples // (n_splits + 1))
    first_test_start = max(2, n_samples - n_splits * test_size)
    splits: list[tuple[slice, slice]] = []
    for test_start in range(first_test_start, n_samples, test_size):
        train_end = max(1, test_start - max(0, purge_bars))
        test_end = min(test_start + test_size, n_samples)
        splits.append((slice(0, train_end), slice(test_start, test_end)))
    return splits


def _safe_sharpe(returns: pd.Series, bars_per_year: float = 252.0) -> float:
    r = returns.replace([np.inf, -np.inf], np.nan).dropna()
    if len(r) < 2 or r.std() == 0:
        return 0.0
    return float(r.mean() / r.std() * np.sqrt(max(1.0, float(bars_per_year))))


def _classification_metrics(
    y_true: pd.Series,
    y_pred: pd.Series,
    y_proba: pd.Series,
) -> dict[str, float]:
    true = y_true.astype(int)
    pred = y_pred.astype(int)
    tp = int(((true == 1) & (pred == 1)).sum())
    fp = int(((true == 0) & (pred == 1)).sum())
    fn = int(((true == 1) & (pred == 0)).sum())
    accuracy = float((true == pred).mean()) if len(true) > 0 else 0.0
    precision = tp / (tp + fp) if tp + fp > 0 else 0.0
    recall = tp / (tp + fn) if tp + fn > 0 else 0.0
    brier = float(np.mean((y_proba.astype(float) - true.astype(float)) ** 2))
    return {
        "accuracy": accuracy,
        "precision": float(precision),
        "recall": float(recall),
        "brier_score": brier,
    }


class MLEnsembleStrategy(StrategyBase):
    """ML ensemble alpha strategy with signed artifacts, DriftMonitor, and calibrated signals."""

    def __init__(
        self,
        params: dict[str, Any] | None = None,
        *,
        drift_monitor: DefaultDriftMonitor | None = None,
        monitoring_sink: MonitoringSink | None = None,
    ) -> None:
        super().__init__(name="ml_ensemble", params=params)
        p = self._params
        self._entry_threshold = p.get("entry_threshold", 0.6)
        self._exit_threshold = p.get("exit_threshold", 0.4)
        self._lookback = p.get("lookback", 252)
        self._retrain_interval = p.get("retrain_interval", 10080)  # max_age_hours hint only
        self._model_path = p.get("model_path", "models/ml_ensemble.joblib")
        self._bars_per_year = float(p.get("bars_per_year", 252.0))
        self._max_age_hours = float(p.get("max_age_hours", 720.0))

        self._model: Any = None
        self._meta_model: Any = None
        self._manifest: ModelArtifactManifest | None = None
        self._meta_manifest: ModelArtifactManifest | None = None
        self._model_error: str | None = None
        self._feature_cols: list[str] = []
        self._bars: list[Bar] = []
        self._max_bars = self._lookback + 50
        self._bar_count = 0

        self._drift_monitor = drift_monitor or DefaultDriftMonitor(sink=monitoring_sink)
        self._sink = monitoring_sink
        self._fallback_action: FallbackAction = FallbackAction.ACTIVE
        self._last_drift_report: DriftReport | None = None

    @property
    def fallback_action(self) -> FallbackAction:
        return self._fallback_action

    @property
    def last_drift_report(self) -> DriftReport | None:
        return self._last_drift_report

    def on_init(self, ctx: StrategyContext) -> None:
        ctx.params = self._params
        self._load_model()

    def evaluate_drift(
        self,
        df: pd.DataFrame,
        *,
        realized_outcomes: np.ndarray | None = None,
        now_ms: int = 0,
    ) -> DriftReport | None:
        """Evaluate covariate/label/concept drift and set FallbackAction (never auto-retrain)."""
        if self._manifest is None or self._model is None:
            return None
        features = self._extract_features(df)
        if features.empty:
            return None
        probas = _positive_class_probability(self._model, features)
        recent_features = {col: features[col].to_numpy(dtype=float) for col in features.columns}
        report = self._drift_monitor.evaluate(
            manifest=self._manifest,
            recent_features=recent_features,
            recent_probas=probas,
            realized_outcomes=realized_outcomes,
            now_ms=now_ms,
            sink=self._sink,
        )
        self._last_drift_report = report
        self._fallback_action = report.recommended_action
        return report

    def on_bar(self, ctx: StrategyContext, bar: Bar) -> None:
        self._bars.append(bar)
        self._bar_count += 1
        if len(self._bars) > self._max_bars:
            self._bars = self._bars[-self._max_bars :]

        if (
            self._model is None and self._fallback_action != FallbackAction.DETERMINISTIC_FALLBACK
        ) or len(self._bars) < self._lookback:
            return

        df = self._bars_to_df()
        if df.empty:
            return

        self.evaluate_drift(df, now_ms=int(bar.timestamp))
        entries, exits = self.generate_signals(df)
        if entries.empty:
            return

        last_idx = len(entries) - 1
        is_entry = bool(entries.iloc[last_idx])
        is_exit = bool(exits.iloc[last_idx])
        if not is_entry and not is_exit:
            return

        proba_val, conf_interval, attributions = self._signal_trust_snapshot(df)
        lane = (
            "deterministic_fallback"
            if self._fallback_action == FallbackAction.DETERMINISTIC_FALLBACK
            else "ml_verified"
        )
        model_version = self._manifest.model_id if self._manifest is not None else self.name
        symbol = bar.symbol

        if is_entry:
            base_strength = max(0.05, min(1.0, proba_val))
            if self._fallback_action == FallbackAction.THROTTLE_50:
                base_strength = max(0.05, base_strength * 0.5)
            ctx.emit_signal(
                symbol,
                Direction.LONG,
                strength=base_strength,
                price=bar.close,
                strategy_id=self.name,
                confidence_interval=conf_interval,
                top_attributions=attributions,
                model_version=model_version,
                ai_lane=lane,
            )
        else:
            exit_strength = max(0.05, min(1.0, 1.0 - proba_val))
            ctx.emit_signal(
                symbol,
                Direction.FLAT,
                strength=exit_strength,
                price=bar.close,
                strategy_id=self.name,
                confidence_interval=conf_interval,
                top_attributions=attributions,
                model_version=model_version,
                ai_lane=lane,
            )

    def _signal_trust_snapshot(
        self, df: pd.DataFrame
    ) -> tuple[float, tuple[float, float], tuple[FactorAttribution, ...]]:
        """Return calibrated probability, confidence interval, and top-3 local attributions."""
        half_width = self._manifest.calibration_half_width if self._manifest is not None else 0.10
        if self._fallback_action == FallbackAction.DETERMINISTIC_FALLBACK or self._model is None:
            return 0.5, (max(0.0, 0.5 - half_width), min(1.0, 0.5 + half_width)), ()
        features = self._extract_features(df)
        if features.empty or not callable(getattr(self._model, "predict_proba", None)):
            return 0.5, (max(0.0, 0.5 - half_width), min(1.0, 0.5 + half_width)), ()
        proba = float(_positive_class_probability(self._model, features.iloc[[-1]])[0])
        lo = max(0.0, proba - half_width)
        hi = min(1.0, proba + half_width)
        attributions = compute_local_attributions(
            self._model,
            features.iloc[-1],
            list(features.columns),
            top_k=3,
        )
        return proba, (lo, hi), attributions

    def generate_signals(self, df: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
        empty = pd.Series(False, index=df.index)
        if len(df) < self._lookback:
            return empty, empty

        if self._fallback_action == FallbackAction.DETERMINISTIC_FALLBACK:
            close = df["close"]
            fast_ma = close.rolling(10).mean()
            slow_ma = close.rolling(30).mean()
            base_long = fast_ma > slow_ma
            base_short = fast_ma < slow_ma
            entries = base_long & ~base_long.shift(1, fill_value=False)
            exits = base_short & ~base_short.shift(1, fill_value=False)
            return entries.fillna(False).astype(bool), exits.fillna(False).astype(bool)

        if self._model is None:
            return empty, empty

        features = self._extract_features(df)
        if features.empty:
            return empty, empty

        try:
            probas = self._model.predict_proba(features)
            if probas.shape[1] == 2:
                long_proba = pd.Series(probas[:, 1], index=features.index)
            else:
                long_proba = pd.Series(probas[:, 0], index=features.index)
        except Exception:
            logger.warning("Model prediction failed, returning no signals")
            return empty, empty

        meta_labels = self._apply_meta_labeling(df, long_proba)

        if self._fallback_action == FallbackAction.HALT_ENTRIES:
            entries = empty
        else:
            entries = ((long_proba > self._entry_threshold) & meta_labels).reindex(
                df.index, fill_value=False
            )

        low_confidence = long_proba < self._exit_threshold
        meta_reject = ~meta_labels
        exits = (low_confidence | meta_reject).reindex(df.index, fill_value=False)

        return entries.fillna(False).astype(bool), exits.fillna(False).astype(bool)

    def train_model(
        self,
        df: pd.DataFrame,
        labels: pd.Series,
        meta_labels: pd.Series | None = None,
    ) -> dict[str, Any]:
        """Train primary + optional meta model and persist signed artifacts."""
        try:
            from sklearn.ensemble import GradientBoostingClassifier
        except ImportError as e:
            raise ImportError("scikit-learn required: pip install scikit-learn") from e

        features = self._extract_features(df)
        if features.empty or len(features) != len(labels):
            return {"error": "Feature extraction failed or length mismatch"}

        valid = features.dropna()
        valid_labels = labels.loc[valid.index]
        splits = _time_series_splits(len(valid))
        if not splits:
            return {"error": "Insufficient data for time-series validation"}

        oos_pred = pd.Series(index=valid.index, dtype=int)
        oos_proba = pd.Series(index=valid.index, dtype=float)
        fold_accs: list[float] = []

        for train_slice, test_slice in splits:
            fold_model = GradientBoostingClassifier(
                n_estimators=100, max_depth=4, learning_rate=0.1, random_state=42
            )
            train_x = valid.iloc[train_slice]
            train_y = valid_labels.iloc[train_slice]
            test_x = valid.iloc[test_slice]
            fold_model.fit(train_x, train_y)
            fold_proba = _positive_class_probability(fold_model, test_x)
            fold_pred = (fold_proba >= 0.5).astype(int)
            oos_proba.loc[test_x.index] = fold_proba
            oos_pred.loc[test_x.index] = fold_pred
            fold_accs.append(float((valid_labels.iloc[test_slice].astype(int) == fold_pred).mean()))

        evaluated_idx = oos_proba.dropna().index
        if len(evaluated_idx) == 0:
            return {"error": "No out-of-sample predictions produced"}

        y_oos = valid_labels.loc[evaluated_idx].astype(int)
        pred_oos = oos_pred.loc[evaluated_idx].astype(int)
        proba_oos = oos_proba.loc[evaluated_idx].astype(float).clip(0.0, 1.0)

        forward_returns = df["close"].pct_change().shift(-1).reindex(evaluated_idx).fillna(0.0)
        signed_returns = forward_returns.where(pred_oos == 1, -forward_returns)
        oos_sharpe = _safe_sharpe(signed_returns, bars_per_year=self._bars_per_year)
        metrics = _classification_metrics(y_oos, pred_oos, proba_oos)
        cal_half_width = float(
            np.clip(
                np.quantile(np.abs(y_oos.to_numpy(dtype=float) - proba_oos.to_numpy()), 0.90),
                0.02,
                0.35,
            )
        )

        self._model = GradientBoostingClassifier(
            n_estimators=100, max_depth=4, learning_rate=0.1, random_state=42
        )
        self._model.fit(valid, valid_labels)
        self._feature_cols = list(valid.columns)

        meta_features: pd.DataFrame | None = None
        if meta_labels is not None:
            meta_valid = meta_labels.loc[evaluated_idx]
            meta_features = pd.DataFrame(
                {
                    "primary_pred": pred_oos.to_numpy(),
                    "primary_proba": proba_oos.to_numpy(),
                },
                index=evaluated_idx,
            )
            self._meta_model = GradientBoostingClassifier(
                n_estimators=50, max_depth=3, random_state=42
            )
            self._meta_model.fit(meta_features, meta_valid)

        dag_hash = DefaultCanonicalFeaturePipeline().dag_hash(preset="ml_ensemble")
        try:
            primary_path = Path(self._model_path)
            manifest, _ = save_signed_artifact(
                model=self._model,
                model_id=primary_path.stem,
                weights_path=primary_path,
                pipeline_dag_hash=dag_hash,
                features=valid,
                baseline_positive_rate=float(np.mean(valid_labels.astype(float) > 0.5)),
                baseline_brier_score=metrics["brier_score"],
                calibration_half_width=cal_half_width,
                max_age_hours=self._max_age_hours,
            )
            self._manifest = manifest
            if self._meta_model is not None and meta_features is not None:
                meta_path = Path(str(primary_path).replace(".joblib", "_meta.joblib"))
                meta_manifest, _ = save_signed_artifact(
                    model=self._meta_model,
                    model_id=meta_path.stem,
                    weights_path=meta_path,
                    pipeline_dag_hash=dag_hash,
                    features=meta_features,
                    baseline_positive_rate=0.5,
                    baseline_brier_score=metrics["brier_score"],
                    calibration_half_width=cal_half_width,
                    max_age_hours=self._max_age_hours,
                )
                self._meta_manifest = meta_manifest
        except Exception as e:
            logger.warning("Failed to save signed model artifact: %s", e)

        return {
            "validation_method": "time_series_expanding_oos",
            "cv_accuracy_mean": metrics["accuracy"],
            "cv_accuracy_std": float(np.std(fold_accs)) if len(fold_accs) > 1 else 0.0,
            "oos_accuracy": metrics["accuracy"],
            "oos_precision": metrics["precision"],
            "oos_recall": metrics["recall"],
            "oos_brier_score": metrics["brier_score"],
            "oos_sharpe": oos_sharpe,
            "n_features": len(self._feature_cols),
            "n_samples": len(valid),
            "n_oos_samples": len(evaluated_idx),
            "pipeline_dag_hash": dag_hash,
        }

    def compute_meta_labels(
        self,
        df: pd.DataFrame,
        entries: pd.Series,
        exits: pd.Series,
        profit_take_pct: float = 0.02,
        stop_loss_pct: float = 0.01,
    ) -> pd.Series:
        """Compute meta-labels from trade outcomes using triple barrier method."""
        close = df["close"]
        meta = pd.Series(0, index=df.index, dtype=int)

        in_position = False
        entry_price = 0.0
        entry_idx = -1

        for i in range(len(close)):
            if entries.iloc[i] and not in_position:
                in_position = True
                entry_price = close.iloc[i]
                entry_idx = i
            elif in_position:
                ret = (close.iloc[i] - entry_price) / entry_price
                if ret >= profit_take_pct or ret <= -stop_loss_pct or exits.iloc[i]:
                    meta.iloc[entry_idx] = 1 if ret > 0 else 0
                    in_position = False

        return meta

    def _extract_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract canonical feature matrix via Single-DAG CanonicalFeaturePipeline."""
        frame = DefaultCanonicalFeaturePipeline().compute_preset(df, "ml_ensemble")
        return frame.df.dropna()

    def _apply_meta_labeling(
        self,
        df: pd.DataFrame,
        primary_proba: pd.Series,
    ) -> pd.Series:
        """Apply meta-labeling filter to primary model predictions (fail-closed on error)."""
        if self._meta_model is None:
            return pd.Series(True, index=primary_proba.index)

        try:
            primary_preds = (primary_proba > 0.5).astype(int)
            meta_features = pd.DataFrame(
                {
                    "primary_pred": primary_preds.values,
                    "primary_proba": primary_proba.values,
                }
            )
            meta_labels = self._meta_model.predict(meta_features)
            return pd.Series(meta_labels.astype(bool), index=primary_proba.index)
        except Exception as e:
            logger.error(
                "Meta-model predict failed — fail-closed reject-all (no entries "
                "will be generated until resolved): %s",
                e,
            )
            return pd.Series(False, index=primary_proba.index)

    def _load_model(self) -> None:
        """Load signed pre-trained model artifacts via ModelArtifactLoader (no bare joblib.load)."""
        path = Path(self._model_path)
        m_path = manifest_path_for_weights(path)
        if not path.exists() and not m_path.exists():
            return

        loader = ModelArtifactLoader(require_hmac=bool(self._params.get("require_hmac", True)))
        dag_hash = DefaultCanonicalFeaturePipeline().dag_hash(preset="ml_ensemble")
        try:
            model, manifest = loader.load(
                m_path,
                base_dir=path.parent,
                expected_pipeline_dag_hash=dag_hash,
            )
            self._model = model
            self._manifest = manifest
            self._feature_cols = list(manifest.feature_columns)

            meta_path = Path(str(path).replace(".joblib", "_meta.joblib"))
            meta_m_path = manifest_path_for_weights(meta_path)
            if meta_m_path.exists():
                meta_model, meta_manifest = loader.load(
                    meta_m_path,
                    base_dir=meta_path.parent,
                    expected_pipeline_dag_hash=dag_hash,
                    require_predict_proba=False,
                )
                self._meta_model = meta_model
                self._meta_manifest = meta_manifest
            logger.info("Loaded verified ML model artifact from %s", path)
        except (ModelArtifactError, Exception) as e:
            self._model = None
            self._meta_model = None
            self._manifest = None
            self._meta_manifest = None
            self._model_error = str(e)
            logger.warning("Failed to verify/load ML model artifact (fail-closed): %s", e)

    def _bars_to_df(self) -> pd.DataFrame:
        if not self._bars:
            return pd.DataFrame()
        data = {
            "timestamp": [b.timestamp for b in self._bars],
            "open": [b.open for b in self._bars],
            "high": [b.high for b in self._bars],
            "low": [b.low for b in self._bars],
            "close": [b.close for b in self._bars],
            "volume": [b.volume for b in self._bars],
        }
        df = pd.DataFrame(data)
        df["symbol"] = self._bars[0].symbol
        return df

    def get_required_indicators(self) -> list[dict[str, Any]]:
        return [
            {"name": "all_factors", "params": {}},
        ]
