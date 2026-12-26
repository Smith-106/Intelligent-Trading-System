"""AI factor strategy — signed registry model + DriftMonitor + calibrated Signal trust (W3-PR1).

Consumes models registered in :class:`ModelRegistry` (status paper/live):
- Loads signed weights via :class:`ModelArtifactLoader` (verifying SHA-256,
  ``pipeline_dag_hash``, and TTL) when ``artifact_manifest`` is present.
- Runs differentiated :class:`DefaultDriftMonitor` checks driving deterministic
  ``ACTIVE`` / ``THROTTLE_50`` / ``DETERMINISTIC_FALLBACK`` / ``HALT_ENTRIES``
  actions (NEVER unattended online retraining).
- Emits calibrated :class:`Signal` metadata (``confidence_interval``, 2–3
  ``top_attributions``, ``model_version``, ``ai_lane``) replacing hardcoded
  ``0.8`` / ``0.5`` strengths.
"""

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
)

logger = logging.getLogger(__name__)

STATUS_LIVE = "live"
STATUS_PAPER = "paper"
_USABLE_STATUSES = (STATUS_LIVE, STATUS_PAPER)


class AIFactorStrategy(StrategyBase):
    """Registry-driven AI factor strategy with signed artifacts and drift fallback."""

    def __init__(
        self,
        params: dict[str, Any] | None = None,
        *,
        drift_monitor: DefaultDriftMonitor | None = None,
        monitoring_sink: MonitoringSink | None = None,
    ) -> None:
        super().__init__(name="ai_factor", params=params)
        p = self._params
        self._fast_period = p.get("fast_ma_period", 10)
        self._slow_period = p.get("slow_ma_period", 30)
        self._ai_entry_threshold = p.get("ai_entry_threshold", 0.55)
        self._ai_exit_threshold = p.get("ai_exit_threshold", 0.45)
        self._registry_dir = p.get("registry_dir", "./data/models")
        self._model_id: str | None = p.get("model_id", None)
        self._min_history = self._slow_period + 5

        self._bars: list[Bar] = []
        self._max_bars = self._slow_period * 3
        self._model: Any = None
        self._manifest: ModelArtifactManifest | None = None
        self._model_loaded = False
        self._model_error: str | None = None
        self._ai_lane: str = "ml_verified"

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

    # ------------------------------------------------------------------
    # Model loading (signed artifact verification + fail-closed)
    # ------------------------------------------------------------------
    def _load_model(self) -> None:
        """Load the registry-gated model (paper/live) for prediction."""
        if self._model_loaded:
            return
        self._model_loaded = True
        try:
            from quantflow.strategy.model_registry import ModelRegistry

            registry = ModelRegistry(self._registry_dir)
            candidate = self._model_id
            if candidate is None:
                entries = [e for e in registry.list_models() if e.get("status") in _USABLE_STATUSES]
                if not entries:
                    logger.warning(
                        "ai_factor: no paper/live models in registry %s", self._registry_dir
                    )
                    return
                entries.sort(key=lambda e: str(e.get("registered_at", "")), reverse=True)
                candidate = str(entries[0]["model_id"])
            entry = registry.get(candidate)
            if entry is None or entry.get("status") not in _USABLE_STATUSES:
                logger.warning(
                    "ai_factor: model %s not usable (status=%s)",
                    candidate,
                    entry and entry.get("status"),
                )
                return

            self._ai_lane = str(entry.get("ai_lane") or "ml_verified")
            raw_manifest = entry.get("artifact_manifest")
            if isinstance(raw_manifest, dict):
                loader = ModelArtifactLoader(
                    require_hmac=bool(self._params.get("require_hmac", True))
                )
                expected_dag = str(
                    self._params.get("expected_pipeline_dag_hash")
                    or DefaultCanonicalFeaturePipeline().dag_hash(preset="ai_factor")
                )
                model, manifest = loader.load(
                    raw_manifest,
                    base_dir=Path(self._registry_dir),
                    expected_pipeline_dag_hash=expected_dag,
                )
                self._model = model
                self._manifest = manifest
                self._model_id = candidate
                logger.info(
                    "ai_factor: verified signed artifact %s (%s)", candidate, manifest.model_cls
                )
                return

            model_cls = entry.get("model_cls", "")
            self._model = _instantiate_model(model_cls)
            if self._model is None:
                logger.warning("ai_factor: unknown model_cls %r", model_cls)
                return
            self._model_id = candidate
            logger.info("ai_factor: loaded model %s (%s)", candidate, model_cls)
        except (ModelArtifactError, Exception) as exc:
            self._model = None
            self._manifest = None
            self._model_error = str(exc)
            logger.warning("ai_factor: registry/artifact load failed (fail-closed): %s", exc)

    def evaluate_drift(
        self,
        df: pd.DataFrame,
        *,
        realized_outcomes: np.ndarray | None = None,
        now_ms: int = 0,
    ) -> DriftReport | None:
        """Evaluate differentiated drift and update active FallbackAction (never auto-retrain)."""
        if self._manifest is None or not _is_model_fitted(self._model):
            return None
        features = self._feature_matrix(df)
        if features.empty:
            return None
        probas = self._predict_up(df).to_numpy(dtype=float)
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

    # ------------------------------------------------------------------
    # StrategyBase interface
    # ------------------------------------------------------------------
    def on_init(self, ctx: StrategyContext) -> None:
        ctx.params = self._params
        self._load_model()

    def on_bar(self, ctx: StrategyContext, bar: Bar) -> None:
        self._bars.append(bar)
        if len(self._bars) > self._max_bars:
            self._bars = self._bars[-self._max_bars :]
        if len(self._bars) < self._min_history:
            return
        self._load_model()
        df = _bars_to_df(self._bars)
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
            else self._ai_lane
        )
        version = self._model_id or ""
        if is_entry:
            base_strength = max(0.05, min(1.0, proba_val))
            if self._fallback_action == FallbackAction.THROTTLE_50:
                base_strength = max(0.05, base_strength * 0.5)
            ctx.emit_signal(
                bar.symbol,
                Direction.LONG,
                strength=base_strength,
                price=bar.close,
                strategy_id=self.name,
                confidence_interval=conf_interval,
                top_attributions=attributions,
                model_version=version,
                ai_lane=lane,
            )
        else:
            exit_strength = max(0.05, min(1.0, 1.0 - proba_val))
            ctx.emit_signal(
                bar.symbol,
                Direction.FLAT,
                strength=exit_strength,
                price=bar.close,
                strategy_id=self.name,
                confidence_interval=conf_interval,
                top_attributions=attributions,
                model_version=version,
                ai_lane=lane,
            )

    def _signal_trust_snapshot(
        self, df: pd.DataFrame
    ) -> tuple[float, tuple[float, float], tuple[FactorAttribution, ...]]:
        """Build calibrated probability, uncertainty interval, and top-3 attributions."""
        half_width = self._manifest.calibration_half_width if self._manifest is not None else 0.10
        if self._fallback_action == FallbackAction.DETERMINISTIC_FALLBACK or not _is_model_fitted(
            self._model
        ):
            return 0.5, (max(0.0, 0.5 - half_width), min(1.0, 0.5 + half_width)), ()
        features = self._feature_matrix(df)
        proba = float(self._predict_up(df).iloc[-1])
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
        """Vectorized signal generation with drift fallback & fail-closed guarantees."""
        empty = pd.Series(False, index=df.index)
        if len(df) < self._min_history:
            return empty, empty

        close = df["close"]
        fast_ma = close.rolling(self._fast_period).mean()
        slow_ma = close.rolling(self._slow_period).mean()
        base_long = fast_ma > slow_ma
        base_short = fast_ma < slow_ma

        if self._fallback_action == FallbackAction.DETERMINISTIC_FALLBACK:
            entries = base_long & ~base_long.shift(1, fill_value=False)
            exits = base_short & ~base_short.shift(1, fill_value=False)
            return entries, exits

        if not _is_model_fitted(self._model):
            logger.warning(
                "ai_factor: no fitted model available (fail-closed, returning empty signals)"
            )
            return empty, empty

        try:
            proba = self._predict_up(df)
            entries = base_long & (proba >= self._ai_entry_threshold)
            exits = base_short | ((~base_long) & (proba <= self._ai_exit_threshold))
        except Exception:
            logger.warning("ai_factor: prediction failed (fail-closed, returning empty signals)")
            return empty, empty

        if self._fallback_action == FallbackAction.HALT_ENTRIES:
            entries = empty

        entries = entries & ~entries.shift(1, fill_value=False)
        exits = exits & ~exits.shift(1, fill_value=False)
        return entries, exits

    # ------------------------------------------------------------------
    # Prediction helpers
    # ------------------------------------------------------------------
    def _predict_up(self, df: pd.DataFrame) -> pd.Series:
        """Predict P(up) from the trained model on the feature matrix."""
        features = self._feature_matrix(df)
        if features.empty:
            return pd.Series(0.5, index=df.index)
        probas = self._model.predict_proba(features)
        if probas.shape[1] >= 2:
            return pd.Series(probas[:, 1], index=df.index)
        return pd.Series(probas[:, 0], index=df.index)

    def _feature_matrix(self, df: pd.DataFrame) -> pd.DataFrame:
        """Feature matrix aligned to df index via Single-DAG CanonicalFeaturePipeline."""
        frame = DefaultCanonicalFeaturePipeline().compute_preset(df, "ai_factor")
        return frame.df.fillna(0.0)


def _is_model_fitted(model: Any) -> bool:
    """Return True only when ``model`` is fitted and exposes ``predict_proba``."""
    if model is None or not callable(getattr(model, "predict_proba", None)):
        return False
    from sklearn.base import BaseEstimator
    from sklearn.exceptions import NotFittedError
    from sklearn.utils.validation import check_is_fitted

    if isinstance(model, BaseEstimator):
        try:
            check_is_fitted(model)
        except NotFittedError:
            return False
    return True


def _instantiate_model(model_cls: str) -> Any:
    """Instantiate a registry model class by name (allowlisted classifiers)."""
    if model_cls == "RandomForestClassifier":
        from sklearn.ensemble import RandomForestClassifier

        return RandomForestClassifier()
    if model_cls == "LogisticRegression":
        from sklearn.linear_model import LogisticRegression

        return LogisticRegression()
    if model_cls == "GradientBoostingClassifier":
        from sklearn.ensemble import GradientBoostingClassifier

        return GradientBoostingClassifier()
    logger.warning("ai_factor: model_cls %r not in allowlist", model_cls)
    return None


def _bars_to_df(bars: list[Bar]) -> pd.DataFrame:
    """Convert Bar objects to an OHLCV DataFrame (event-driven path)."""
    return pd.DataFrame(
        {
            "open": [b.open for b in bars],
            "high": [b.high for b in bars],
            "low": [b.low for b in bars],
            "close": [b.close for b in bars],
            "volume": [b.volume for b in bars],
        }
    )
