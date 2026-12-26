"""Comprehensive tests for W3-PR1: signed ModelArtifact, DriftMonitor, Signal trust & Sentiment."""

from __future__ import annotations

import math
import sys
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any

import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression

from quantflow.common.config import AppConfig
from quantflow.common.drift_protocol import (
    DriftMonitor,
    DriftReport,
    DriftSeverity,
    FallbackAction,
    ModelArtifactManifest,
)
from quantflow.common.models import Bar, Direction, FactorAttribution, Signal
from quantflow.common.monitoring_sink import NullMonitoringSink
from quantflow.indicators.canonical_pipeline import DefaultCanonicalFeaturePipeline
from quantflow.monitoring.metrics import (
    ML_CONCEPT_BRIER_DELTA,
    ML_COVARIATE_PSI,
    ML_DRIFT_ACTIONS,
    update_drift_metrics,
)
from quantflow.monitoring.sink import DefaultMonitoringSink
from quantflow.strategy.ai_training import AITrainingPipeline, TrainedModelReport
from quantflow.strategy.base import StrategyBase, StrategyContext
from quantflow.strategy.drift_monitor import (
    DefaultDriftMonitor,
    _parse_iso_ms,
    _reconstruct_reference_sample,
    compute_feature_psi,
    page_hinkley_detect,
)
from quantflow.strategy.model_artifact import (
    ModelArtifactError,
    ModelArtifactLoader,
    compute_baseline_bins,
    compute_dataset_sha256,
    compute_local_attributions,
    manifest_path_for_weights,
    save_signed_artifact,
)
from quantflow.strategy.model_registry import ModelRegistry
from quantflow.strategy.sentiment import NewsCollector, SentimentAnalyzer
from quantflow.strategy.templates.ai_factor_strategy import AIFactorStrategy, _is_model_fitted
from quantflow.strategy.templates.ml_ensemble import MLEnsembleStrategy
from quantflow.trading.session import TradingSession


def _make_ohlcv(n: int = 120, *, start_price: float = 100.0, drift: float = 0.25) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    idx = pd.date_range("2026-01-01", periods=n, freq="h", tz="UTC")
    noise = rng.normal(0.0, 0.3, n)
    close = pd.Series(start_price + np.arange(n) * drift + np.cumsum(noise), index=idx)
    close = close.clip(lower=10.0)
    return pd.DataFrame(
        {
            "timestamp": [int(ts.timestamp() * 1000) for ts in idx],
            "open": close - 0.1,
            "high": close + 0.5,
            "low": close - 0.5,
            "close": close,
            "volume": np.linspace(1000.0, 2000.0, n),
        },
        index=idx,
    )


def _go_validation_report() -> dict[str, Any]:
    from quantflow.strategy.validation.cost_fidelity import build_funding_tca

    return {
        "decision": "GO",
        "reason": "gate passed",
        "fee_slip_grid": [
            {"taker_fee": 0.0, "slippage": 0.0, "sharpe": 1.2, "return_pct": 18.0},
            {"taker_fee": 0.001, "slippage": 0.001, "sharpe": 0.7, "return_pct": 10.0},
        ],
        "funding_tca": build_funding_tca(mode="assumption"),
        "execution_path": "paper_replay",
        "data_fingerprint": {"aggregate": "w3-pr1-test"},
    }


class TestModelArtifactVerification:
    """Signed ModelArtifactManifest + fail-closed ModelArtifactLoader."""

    def test_save_and_load_round_trip_with_hmac(self, tmp_path: Path) -> None:
        rng = np.random.default_rng(7)
        feats = pd.DataFrame({"f1": rng.normal(0, 1, 80), "f2": rng.normal(5, 2, 80)})
        y = (feats["f1"] > 0).astype(int)
        model = LogisticRegression(random_state=42).fit(feats, y)

        weights_path = tmp_path / "m1.joblib"
        manifest, m_path = save_signed_artifact(
            model=model,
            model_id="m1",
            weights_path=weights_path,
            pipeline_dag_hash="dag-abc",
            features=feats,
            baseline_positive_rate=float(y.mean()),
            baseline_brier_score=0.12,
            calibration_half_width=0.08,
            max_age_hours=240.0,
            hmac_key="secret-k",
            base_dir=tmp_path,
        )
        assert m_path == manifest_path_for_weights(weights_path)
        assert manifest.manifest_hmac != ""
        assert manifest.to_dict()["model_id"] == "m1"

        loader = ModelArtifactLoader(require_hmac=True)
        loaded_model, loaded_manifest = loader.load(
            m_path,
            base_dir=tmp_path,
            expected_pipeline_dag_hash="dag-abc",
            hmac_key="secret-k",
        )
        assert isinstance(loaded_model, LogisticRegression)
        assert loaded_manifest == manifest

        # Also test loading directly from ModelArtifactManifest and Mapping.
        m2, _ = loader.load(manifest, base_dir=tmp_path, hmac_key="secret-k")
        assert isinstance(m2, LogisticRegression)
        m3, _ = loader.load(manifest.to_dict(), base_dir=tmp_path, hmac_key="secret-k")
        assert isinstance(m3, LogisticRegression)

    def test_tampered_weights_rejected_before_load(self, tmp_path: Path) -> None:
        feats = pd.DataFrame({"f1": [0.1, 0.2, 0.3, 0.4], "f2": [1.0, 2.0, 3.0, 4.0]})
        model = RandomForestClassifier(n_estimators=4, random_state=42).fit(feats, [0, 1, 0, 1])
        weights_path = tmp_path / "tamper.joblib"
        manifest, _ = save_signed_artifact(
            model=model,
            model_id="tamper",
            weights_path=weights_path,
            pipeline_dag_hash="dag-1",
            features=feats,
        )
        weights_path.write_bytes(weights_path.read_bytes() + b"CORRUPTED")

        with pytest.raises(ModelArtifactError, match="SHA-256 mismatch"):
            ModelArtifactLoader(require_hmac=False).load(manifest, base_dir=tmp_path)

    def test_loader_rejects_hmac_dag_ttl_traversal_allowlist_and_corrupt_manifest(
        self, tmp_path: Path
    ) -> None:
        feats = pd.DataFrame({"f1": [0.1, 0.2, 0.3, 0.4]})
        model = LogisticRegression().fit(feats, [0, 1, 0, 1])
        weights_path = tmp_path / "ok.joblib"
        trained_iso = "2026-01-01T00:00:00+00:00"
        manifest, _ = save_signed_artifact(
            model=model,
            model_id="ok",
            weights_path=weights_path,
            pipeline_dag_hash="dag-expected",
            features=feats,
            trained_at_utc=trained_iso,
            max_age_hours=24.0,
            hmac_key="good-key",
        )

        # Require HMAC without key
        with pytest.raises(ModelArtifactError, match="HMAC key required"):
            ModelArtifactLoader(require_hmac=True).load(manifest, base_dir=tmp_path, hmac_key="")

        # Signed manifest without key
        with pytest.raises(ModelArtifactError, match="Signed manifest requires HMAC key"):
            ModelArtifactLoader(require_hmac=False).load(manifest, base_dir=tmp_path, hmac_key="")

        # Wrong HMAC key
        with pytest.raises(ModelArtifactError, match="HMAC verification failed"):
            ModelArtifactLoader().load(manifest, base_dir=tmp_path, hmac_key="wrong-key")

        # Pipeline DAG hash mismatch
        with pytest.raises(ModelArtifactError, match="pipeline_dag_hash mismatch"):
            ModelArtifactLoader().load(
                manifest,
                base_dir=tmp_path,
                expected_pipeline_dag_hash="dag-other",
                hmac_key="good-key",
                check_ttl=False,
            )

        # TTL expired
        expired_ms = int(
            (datetime.fromisoformat(trained_iso) + timedelta(hours=30)).timestamp() * 1000
        )
        with pytest.raises(ModelArtifactError, match="TTL expired"):
            ModelArtifactLoader().load(
                manifest,
                base_dir=tmp_path,
                now_ms=expired_ms,
                hmac_key="good-key",
            )

        # Naive ISO timestamp + bad ISO timestamp (explicit unsigned test loader)
        unsigned_loader = ModelArtifactLoader(require_hmac=False)
        naive_manifest = ModelArtifactManifest.from_dict(
            {**manifest.to_dict(), "trained_at_utc": "2026-01-01T00:00:00", "manifest_hmac": ""}
        )
        within_ms = int(
            (datetime.fromisoformat(trained_iso) + timedelta(hours=2)).timestamp() * 1000
        )
        loaded, _ = unsigned_loader.load(naive_manifest, base_dir=tmp_path, now_ms=within_ms)
        assert isinstance(loaded, LogisticRegression)

        bad_ts_manifest = ModelArtifactManifest.from_dict(
            {**manifest.to_dict(), "trained_at_utc": "not-a-timestamp", "manifest_hmac": ""}
        )
        with pytest.raises(ModelArtifactError, match="Invalid trained_at_utc"):
            unsigned_loader.load(bad_ts_manifest, base_dir=tmp_path)

        # Disallowed model class
        bad_cls = ModelArtifactManifest.from_dict(
            {**manifest.to_dict(), "model_cls": "EvilPickle", "manifest_hmac": ""}
        )
        with pytest.raises(ModelArtifactError, match="not in allowlist"):
            unsigned_loader.load(bad_cls, base_dir=tmp_path, check_ttl=False)

        # Path traversal blocked
        trav = ModelArtifactManifest.from_dict(
            {**manifest.to_dict(), "weights_relpath": "../escape.joblib", "manifest_hmac": ""}
        )
        with pytest.raises(ModelArtifactError, match="Path traversal blocked"):
            unsigned_loader.load(trav, base_dir=tmp_path, check_ttl=False)

        # Missing weights file
        missing_w = ModelArtifactManifest.from_dict(
            {**manifest.to_dict(), "weights_relpath": "absent.joblib", "manifest_hmac": ""}
        )
        with pytest.raises(ModelArtifactError, match="Weights file missing"):
            unsigned_loader.load(missing_w, base_dir=tmp_path, check_ttl=False)

        # Missing & corrupt manifest path
        with pytest.raises(ModelArtifactError, match="Manifest file missing"):
            unsigned_loader.load(tmp_path / "nope.manifest.json", base_dir=tmp_path)
        bad_json = tmp_path / "bad.manifest.json"
        bad_json.write_text("{corrupt", encoding="utf-8")
        with pytest.raises(ModelArtifactError, match="Corrupt manifest JSON"):
            unsigned_loader.load(bad_json, base_dir=tmp_path)

        # Deserialized class mismatch
        mismatch_cls = ModelArtifactManifest.from_dict(
            {**manifest.to_dict(), "model_cls": "RandomForestClassifier", "manifest_hmac": ""}
        )
        with pytest.raises(ModelArtifactError, match="does not match manifest model_cls"):
            unsigned_loader.load(mismatch_cls, base_dir=tmp_path, check_ttl=False)

        # Model without predict_proba rejected when require_predict_proba=True
        from joblib import dump

        class _NoProba:
            pass

        # Save plain dict with allowlisted class name "dict" to verify missing predict_proba guard
        dict_path = tmp_path / "dict.joblib"
        dump({"a": 1}, dict_path)
        dict_m, _ = save_signed_artifact(
            model={"a": 1},
            model_id="d1",
            weights_path=dict_path,
            pipeline_dag_hash="dag",
            features=pd.DataFrame(),
        )
        loader_dict = ModelArtifactLoader(allowed_classes=frozenset({"dict"}), require_hmac=False)
        with pytest.raises(ModelArtifactError, match="does not expose predict_proba"):
            loader_dict.load(dict_m, base_dir=tmp_path, check_ttl=False)
        obj, _ = loader_dict.load(
            dict_m, base_dir=tmp_path, check_ttl=False, require_predict_proba=False
        )
        assert obj == {"a": 1}

        # save_signed_artifact outside base_dir raises
        other_dir = tmp_path / "sub"
        other_dir.mkdir()
        with pytest.raises(ModelArtifactError, match="must reside under base_dir"):
            save_signed_artifact(
                model=model,
                model_id="outside",
                weights_path=tmp_path / "outside.joblib",
                pipeline_dag_hash="dag",
                features=feats,
                base_dir=other_dir,
            )

    def test_helpers_bins_dataset_hash_and_local_attributions(self) -> None:
        empty_df = pd.DataFrame()
        assert len(compute_dataset_sha256(empty_df)) == 64

        feats = pd.DataFrame(
            {
                "tiny": [1.0, np.nan, np.nan],
                "const": [5.0, 5.0, 5.0],
                "spread": [1.0, 2.0, 3.0],
            }
        )
        edges, probs = compute_baseline_bins(feats, n_bins=4)
        assert "tiny" not in edges
        assert "const" in edges and len(edges["const"]) == 2
        assert "spread" in probs

        # Local attributions: empty, linear 2D/1D, tree importances, fallback, mismatched weight len
        assert compute_local_attributions(object(), {}, []) == ()
        assert compute_local_attributions(object(), {"a": 1.0}, ["a"], top_k=0) == ()

        lin_2d = SimpleNamespace(coef_=np.array([[2.0, -3.0, 0.0, 0.5]]))
        attrs = compute_local_attributions(
            lin_2d, {"a": 1.0, "b": 2.0, "c": 0.0, "d": 1.0}, ["a", "b", "c", "d"], top_k=3
        )
        assert [a.name for a in attrs] == ["b", "a", "d"]
        assert attrs[0].direction == "bearish"
        assert attrs[1].direction == "bullish"
        assert attrs[0].to_dict()["name"] == "b"

        lin_1d = SimpleNamespace(coef_=np.array([0.0, 1.0]))
        attrs_1d = compute_local_attributions(lin_1d, {"a": 1.0, "b": 0.0}, ["a", "b"], top_k=2)
        assert all(a.direction == "neutral" for a in attrs_1d)

        tree = SimpleNamespace(feature_importances_=np.array([0.1, 0.9]))
        attrs_tree = compute_local_attributions(tree, {"a": 1.0, "b": -2.0}, ["a", "b"], top_k=2)
        assert attrs_tree[0].name == "b"

        bad_w = SimpleNamespace(coef_=np.array([1.0]), feature_importances_=np.array([1.0]))
        attrs_fallback = compute_local_attributions(bad_w, {"a": 3.0, "b": -1.0}, ["a", "b"])
        assert attrs_fallback[0].name == "a"


class TestDriftMonitorDifferentiated:
    """Synthetic drift injection proving PSI/KS/Wasserstein/Label/Concept auto de-risking."""

    @staticmethod
    def _base_manifest(
        max_age_hours: float = 720.0, trained_at: str | None = None
    ) -> ModelArtifactManifest:
        rng = np.random.default_rng(123)
        df = pd.DataFrame({"f1": rng.normal(0.0, 1.0, 500), "f2": rng.normal(10.0, 2.0, 500)})
        edges, probs = compute_baseline_bins(df, n_bins=10)
        return ModelArtifactManifest(
            model_id="drift-m1",
            model_cls="RandomForestClassifier",
            weights_relpath="drift-m1.joblib",
            weights_sha256="0" * 64,
            pipeline_dag_hash="dag-hash",
            feature_columns=("f1", "f2"),
            train_dataset_sha256="1" * 64,
            trained_at_utc=trained_at or "2026-01-01T00:00:00+00:00",
            max_age_hours=max_age_hours,
            baseline_bin_edges=edges,
            baseline_bin_probs=probs,
            baseline_positive_rate=0.50,
            baseline_brier_score=0.18,
            calibration_half_width=0.08,
        )

    def test_synthetic_drift_levels_active_throttle_fallback_halt(self) -> None:
        manifest = self._base_manifest()
        assert isinstance(DefaultDriftMonitor(), DriftMonitor)
        now_ms = int(datetime(2026, 1, 2, tzinfo=UTC).timestamp() * 1000)

        # Wire DefaultMonitoringSink & NullMonitoringSink
        null_sink = NullMonitoringSink()
        null_sink.record_drift(model_id="m", max_psi=0.05, severity="ok", action="active")
        real_sink = DefaultMonitoringSink()
        monitor = DefaultDriftMonitor(sink=real_sink)

        rng = np.random.default_rng(999)
        clean_feats = {"f1": rng.normal(0.0, 1.0, 400), "f2": rng.normal(10.0, 2.0, 400)}
        clean_probas = rng.uniform(0.25, 0.75, 400)
        y_good = (clean_probas + rng.normal(0.0, 0.15, 400) > 0.5).astype(float)
        r_ok = monitor.evaluate(
            manifest=manifest,
            recent_features=clean_feats,
            recent_probas=clean_probas,
            realized_outcomes=y_good,
            now_ms=now_ms,
        )
        assert r_ok.severity == DriftSeverity.OK
        assert r_ok.recommended_action == FallbackAction.ACTIVE
        assert r_ok.to_dict()["recommended_action"] == "active"
        assert ML_COVARIATE_PSI.labels(model_id="drift-m1")._value.get() >= 0.0
        assert (
            ML_DRIFT_ACTIONS.labels(
                model_id="drift-m1", severity="ok", action="active"
            )._value.get()
            >= 1.0
        )

        # Non-finite update_drift_metrics branch
        update_drift_metrics(
            model_id="drift-m1",
            max_psi=float("nan"),
            severity="ok",
            action="active",
            concept_brier_delta=float("nan"),
        )
        assert ML_CONCEPT_BRIER_DELTA.labels(model_id="drift-m1")._value.get() is not None

        # Moderate covariate shift (0.10 <= PSI < 0.20) -> THROTTLE_50
        mild_feats = {"f1": rng.normal(0.32, 1.0, 800), "f2": rng.normal(10.0, 2.0, 800)}
        r_warn = monitor.evaluate(
            manifest=manifest,
            recent_features=mild_feats,
            recent_probas=clean_probas,
            realized_outcomes=None,
            now_ms=now_ms,
        )
        assert r_warn.severity == DriftSeverity.WARN
        assert r_warn.recommended_action == FallbackAction.THROTTLE_50

        # Severe covariate shift (PSI >= 0.20 & Wasserstein >= 3*IQR) -> DETERMINISTIC_FALLBACK
        severe_feats = {"f1": rng.normal(8.0, 1.0, 400), "f2": rng.normal(10.0, 2.0, 400)}
        r_act = monitor.evaluate(
            manifest=manifest,
            recent_features=severe_feats,
            recent_probas=clean_probas,
            realized_outcomes=None,
            now_ms=now_ms,
        )
        assert r_act.severity == DriftSeverity.ACT
        assert r_act.recommended_action == FallbackAction.DETERMINISTIC_FALLBACK
        assert r_act.max_psi >= 0.20
        assert r_act.max_wasserstein >= 3.0

        # Label shift (> 0.15 delta) -> THROTTLE_50
        skewed_probas = rng.uniform(0.75, 0.95, 200)
        r_lbl = monitor.evaluate(
            manifest=manifest,
            recent_features=clean_feats,
            recent_probas=skewed_probas,
            realized_outcomes=None,
            now_ms=now_ms,
        )
        assert r_lbl.recommended_action == FallbackAction.THROTTLE_50
        assert "label_shift" in r_lbl.reason

        # Concept drift (inverted outcomes: IC <= 0, Brier delta > +0.05, Page-Hinkley triggered)
        p_concept = np.concatenate([np.full(30, 0.2), np.linspace(0.65, 0.95, 60)])
        y_concept = np.concatenate([np.zeros(30), np.zeros(60)])
        y_concept[0] = 1.0  # ensure non-zero variance in y_clean
        r_concept = monitor.evaluate(
            manifest=manifest,
            recent_features=clean_feats,
            recent_probas=p_concept,
            realized_outcomes=y_concept,
            now_ms=now_ms,
        )
        assert r_concept.recommended_action == FallbackAction.DETERMINISTIC_FALLBACK
        assert r_concept.page_hinkley_triggered is True
        assert r_concept.concept_drift_brier_delta > 0.05

        # Non-finite & degenerate constant probas -> HALT_ENTRIES
        r_nan = monitor.evaluate(
            manifest=manifest,
            recent_features=clean_feats,
            recent_probas=np.array([0.5, float("nan"), 0.6]),
            realized_outcomes=None,
            now_ms=now_ms,
        )
        assert r_nan.recommended_action == FallbackAction.HALT_ENTRIES

        r_const = monitor.evaluate(
            manifest=manifest,
            recent_features=clean_feats,
            recent_probas=np.full(30, 0.5),
            realized_outcomes=None,
            now_ms=now_ms,
        )
        assert r_const.recommended_action == FallbackAction.HALT_ENTRIES

    def test_drift_staleness_and_edge_branches(self) -> None:
        # Aging (80% TTL) -> THROTTLE_50; Expired (>100% TTL) -> DETERMINISTIC_FALLBACK
        manifest = self._base_manifest(max_age_hours=100.0, trained_at="2026-01-01T00:00:00")
        mon = DefaultDriftMonitor()
        aging_ms = int(datetime(2026, 1, 4, 15, tzinfo=UTC).timestamp() * 1000)  # 87h
        r_aging = mon.evaluate(
            manifest=manifest,
            recent_features={"f1": np.array([]), "missing": np.array([1.0])},
            recent_probas=np.array([]),
            realized_outcomes=np.array([1.0]),
            now_ms=aging_ms,
        )
        assert r_aging.recommended_action == FallbackAction.THROTTLE_50

        expired_ms = int(datetime(2026, 1, 6, 0, tzinfo=UTC).timestamp() * 1000)  # 120h
        r_exp = mon.evaluate(
            manifest=manifest,
            recent_features={},
            recent_probas=np.array([0.4, 0.6]),
            realized_outcomes=np.array([0.0, 1.0]),
            now_ms=expired_ms,
        )
        assert r_exp.recommended_action == FallbackAction.DETERMINISTIC_FALLBACK

        # Malformed timestamp & max_age_hours=0 branches + missing ref_probs + constant y_clean
        weird = ModelArtifactManifest(
            model_id="w",
            model_cls="LogisticRegression",
            weights_relpath="w.joblib",
            weights_sha256="0" * 64,
            pipeline_dag_hash="d",
            feature_columns=("f1",),
            train_dataset_sha256="1" * 64,
            trained_at_utc="bad-date",
            max_age_hours=10.0,
            baseline_bin_edges={"f1": (0.0, 1.0)},
            baseline_bin_probs={},
        )
        r_weird = mon.evaluate(
            manifest=weird,
            recent_features={"f1": np.array([0.5, 0.6])},
            recent_probas=np.linspace(0.4, 0.6, 40),
            realized_outcomes=np.zeros(40),
            now_ms=expired_ms,
        )
        assert r_weird.model_id == "w"

        no_ttl = ModelArtifactManifest(
            model_id="nt",
            model_cls="LogisticRegression",
            weights_relpath="nt.joblib",
            weights_sha256="0" * 64,
            pipeline_dag_hash="d",
            feature_columns=(),
            train_dataset_sha256="",
            trained_at_utc="2026-01-01T00:00:00+00:00",
            max_age_hours=0.0,
        )
        r_nt = mon.evaluate(
            manifest=no_ttl,
            recent_features={},
            recent_probas=np.array([0.45, 0.55]),
            realized_outcomes=None,
            now_ms=expired_ms,
        )
        assert r_nt.recommended_action == FallbackAction.ACTIVE

        # Direct helper edge cases
        assert compute_feature_psi(np.array([]), (0.0, 1.0), (1.0,)) == 0.0
        assert _reconstruct_reference_sample((0.0, 1.0), (0.0,)).size > 0
        assert page_hinkley_detect(np.array([0.1, 0.2]), min_samples=10) is False
        assert page_hinkley_detect(np.zeros(40), min_samples=10, threshold=10.0) is False
        assert _parse_iso_ms("not-iso") is None


class TestTemplatesTrainingAndSessionTrust:
    """End-to-end signed artifact loading, drift fallback, calibrated Signal & Sentiment."""

    def test_ai_training_persists_signed_artifact_and_registry_stores_manifest(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("QUANTFLOW_ARTIFACT_HMAC_KEY", "test-ai-hmac-key")
        df = _make_ohlcv(160)
        pipeline = DefaultCanonicalFeaturePipeline()
        frame = pipeline.compute_preset(df, "ai_factor")
        feats = frame.df.fillna(0.0)

        trainer = AITrainingPipeline(
            forecast_horizon=3,
            test_size=0.3,
            validation_kwargs={"cpcv_groups": 4, "wfo_windows": 2, "n_trials": 5},
        )
        report = trainer.train(
            feats,
            df["close"],
            RandomForestClassifier,
            artifact_dir=tmp_path,
            model_id="ai-signed-1",
            pipeline_dag_hash=frame.pipeline_dag_hash,
            n_estimators=10,
        )
        assert report.model_id == "ai-signed-1"
        assert report.weights_sha256 != ""
        assert report.brier_score is not None
        assert report.calibration_half_width is not None
        assert report.artifact_manifest is not None
        assert Path(report.manifest_path).is_file()
        as_dict = report.to_dict()
        assert "artifact_manifest" in as_dict
        assert as_dict["pipeline_dag_hash"] == frame.pipeline_dag_hash

        # Register into ModelRegistry with manifest and load via AIFactorStrategy
        reg = ModelRegistry(tmp_path)
        entry = reg.register(
            model_id="ai-signed-1",
            model_cls="RandomForestClassifier",
            features_hash=report.features_hash,
            validation_report=_go_validation_report(),
            artifact_manifest=report.artifact_manifest,
        )
        assert "artifact_manifest" in entry

        # Also test register with dict manifest
        entry2 = reg.register(
            model_id="ai-signed-2",
            model_cls="RandomForestClassifier",
            features_hash=report.features_hash,
            validation_report=_go_validation_report(),
            artifact_manifest=report.artifact_manifest.to_dict(),
        )
        assert entry2["artifact_manifest"]["model_id"] == "ai-signed-1"

        strat = AIFactorStrategy(
            params={
                "registry_dir": str(tmp_path),
                "model_id": "ai-signed-1",
                "fast_ma_period": 3,
                "slow_ma_period": 5,
            }
        )
        strat._load_model()
        assert strat._model is not None
        assert strat._manifest is not None

        # Evaluate drift: normal, throttle, fallback, halt
        rep = strat.evaluate_drift(df, now_ms=int(datetime.now(UTC).timestamp() * 1000))
        assert rep is not None
        assert strat.last_drift_report is rep

        # Empty df evaluate_drift branch + no manifest branch
        assert strat.evaluate_drift(pd.DataFrame()) is None
        unloaded = AIFactorStrategy()
        assert unloaded.evaluate_drift(df) is None

        # Synthetic drift actions inside AIFactorStrategy.on_bar + generate_signals
        ctx = StrategyContext()
        throttle_report = DriftReport(
            timestamp_ms=0,
            model_id="ai-signed-1",
            max_psi=0.15,
            feature_psi={},
            max_ks_stat=0.0,
            min_ks_pvalue=1.0,
            max_wasserstein=0.0,
            label_shift_delta=0.0,
            concept_drift_ic=float("nan"),
            concept_drift_brier_delta=0.0,
            page_hinkley_triggered=False,
            severity=DriftSeverity.WARN,
            recommended_action=FallbackAction.THROTTLE_50,
            reason="synthetic_throttle_50",
        )
        monkeypatch.setattr(strat._drift_monitor, "evaluate", lambda **kw: throttle_report)
        strat._bars = []
        seq = [100.0] * 10 + [101.0, 102.0, 103.0, 104.0, 105.0, 99.0, 98.0, 97.0, 96.0, 95.0]
        strat._model = SimpleNamespace(
            predict_proba=lambda x: np.tile([0.1, 0.9], (len(x), 1)),
            feature_importances_=np.array([0.4, 0.3, 0.2, 0.1]),
        )
        for i, price in enumerate(seq):
            strat.on_bar(
                ctx,
                Bar(
                    symbol="BTC/USDT",
                    timestamp=i * 3600_000,
                    open=price,
                    high=price + 0.5,
                    low=price - 0.5,
                    close=price,
                    volume=1000.0,
                ),
            )
        sigs = ctx.flush_signals()
        long_sigs = [s for s in sigs if s.direction == Direction.LONG]
        assert long_sigs
        assert long_sigs[0].strength == pytest.approx(0.45)  # 0.9 * 0.5 throttle
        assert long_sigs[0].confidence_interval is not None
        assert len(long_sigs[0].top_attributions) == 3
        assert long_sigs[0].model_version == "ai-signed-1"

        # DETERMINISTIC_FALLBACK emits explicit deterministic_fallback lane even without ML model
        strat._fallback_action = FallbackAction.DETERMINISTIC_FALLBACK
        strat._model = None
        entries_fb, exits_fb = strat.generate_signals(df)
        assert isinstance(entries_fb, pd.Series) and isinstance(exits_fb, pd.Series)
        proba_fb, ci_fb, attr_fb = strat._signal_trust_snapshot(df)
        assert proba_fb == 0.5 and attr_fb == () and ci_fb[0] < ci_fb[1]

        # HALT_ENTRIES blocks new entries while permitting exits
        strat._model = SimpleNamespace(predict_proba=lambda x: np.tile([0.1, 0.9], (len(x), 1)))
        strat._fallback_action = FallbackAction.HALT_ENTRIES
        entries_halt, _ = strat.generate_signals(df)
        assert not entries_halt.any()
        assert strat.fallback_action == FallbackAction.HALT_ENTRIES

    def test_ml_ensemble_drift_fallback_and_calibrated_signals(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("QUANTFLOW_ARTIFACT_HMAC_KEY", "test-ens-hmac-key")
        df = _make_ohlcv(140)
        strat = MLEnsembleStrategy(
            params={
                "lookback": 60,
                "model_path": str(tmp_path / "ens.joblib"),
                "entry_threshold": 0.55,
                "exit_threshold": 0.45,
                "bars_per_year": 2190.0,
            }
        )
        feats = strat._extract_features(df)
        labels = pd.Series(
            (df["close"].pct_change().shift(-1).loc[feats.index].fillna(0.0) > 0).astype(int),
            index=feats.index,
        )
        res = strat.train_model(df, labels)
        assert "pipeline_dag_hash" in res
        assert (tmp_path / "ens.manifest.json").is_file()

        # Reload via signed artifact loader
        strat2 = MLEnsembleStrategy(
            params={"lookback": 60, "model_path": str(tmp_path / "ens.joblib")}
        )
        strat2._load_model()
        assert isinstance(strat2._model, GradientBoostingClassifier)
        assert strat2._manifest is not None

        # Evaluate drift
        drift_rep = strat2.evaluate_drift(df, now_ms=int(datetime.now(UTC).timestamp() * 1000))
        assert drift_rep is not None
        assert strat2.last_drift_report is drift_rep
        assert strat2.evaluate_drift(pd.DataFrame()) is None
        assert MLEnsembleStrategy().evaluate_drift(df) is None

        # on_bar calibrated trust + THROTTLE_50 + DETERMINISTIC_FALLBACK + HALT_ENTRIES
        throttle_report = DriftReport(
            timestamp_ms=0,
            model_id="ens",
            max_psi=0.15,
            feature_psi={},
            max_ks_stat=0.0,
            min_ks_pvalue=1.0,
            max_wasserstein=0.0,
            label_shift_delta=0.0,
            concept_drift_ic=float("nan"),
            concept_drift_brier_delta=0.0,
            page_hinkley_triggered=False,
            severity=DriftSeverity.WARN,
            recommended_action=FallbackAction.THROTTLE_50,
            reason="synthetic_throttle_50",
        )
        monkeypatch.setattr(strat2._drift_monitor, "evaluate", lambda **kw: throttle_report)
        strat2._lookback = 3
        strat2._max_bars = 80
        strat2._model = SimpleNamespace(
            predict_proba=lambda x: np.tile([0.15, 0.85], (len(x), 1)),
            feature_importances_=np.ones(len(feats.columns)),
            classes_=[0, 1],
        )
        ctx = StrategyContext()
        for row in df.iloc[:70].itertuples():
            strat2.on_bar(
                ctx,
                Bar(
                    symbol="BTC/USDT",
                    timestamp=int(row.timestamp),
                    open=float(row.open),
                    high=float(row.high),
                    low=float(row.low),
                    close=float(row.close),
                    volume=float(row.volume),
                ),
            )
        sigs = ctx.flush_signals()
        assert sigs
        assert sigs[0].strength == pytest.approx(0.425)  # 0.85 * 0.5
        assert sigs[0].confidence_interval is not None
        assert len(sigs[0].top_attributions) == 3

        # DETERMINISTIC_FALLBACK works even when _model is None
        strat2._fallback_action = FallbackAction.DETERMINISTIC_FALLBACK
        strat2._model = None
        e_fb, x_fb = strat2.generate_signals(df)
        assert isinstance(e_fb, pd.Series) and isinstance(x_fb, pd.Series)
        assert strat2._signal_trust_snapshot(df)[2] == ()

        # Non-predict_proba stub in _signal_trust_snapshot
        strat2._fallback_action = FallbackAction.ACTIVE
        strat2._model = object()
        assert strat2._signal_trust_snapshot(df)[0] == 0.5

        # HALT_ENTRIES blocks new entries
        strat2._fallback_action = FallbackAction.HALT_ENTRIES
        strat2._model = SimpleNamespace(predict_proba=lambda x: np.tile([0.1, 0.9], (len(x), 1)))
        e_halt, _ = strat2.generate_signals(df)
        assert not e_halt.any()
        assert strat2.fallback_action == FallbackAction.HALT_ENTRIES

    def test_sentiment_id2label_pad_token_and_causal_bar_alignment(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        sa = SentimentAnalyzer()

        class FakeTensor:
            def __init__(self, payload: Any) -> None:
                self.payload = payload

            def to(self, device: str) -> FakeTensor:
                return self

            def cpu(self) -> FakeTensor:
                return self

            def numpy(self) -> list[Any]:
                return [self.payload]

        @contextmanager
        def fake_no_grad() -> Any:
            yield

        torch_mod: Any = ModuleType("torch")
        torch_mod.no_grad = fake_no_grad
        torch_mod.softmax = lambda logits, dim=-1: FakeTensor([0.1, 0.2, 0.7])
        monkeypatch.setitem(sys.modules, "torch", torch_mod)

        # Model with reversed id2label: 0->negative, 1->neutral, 2->positive
        class _FakeModel:
            def __init__(self, id2label: dict[int, str]) -> None:
                self.config = SimpleNamespace(id2label=id2label)

            def __call__(self, **kw: Any) -> Any:
                return SimpleNamespace(logits="x")

        sa._tokenizer = lambda text, **kw: {"input_ids": FakeTensor([1, 2])}
        sa._model = _FakeModel({0: "NEGATIVE", 1: "NEUTRAL", 2: "POSITIVE"})
        mapped = sa.analyze_text("Great rally")
        assert mapped == {"negative": 0.1, "neutral": 0.2, "positive": 0.7}

        # Partial id2label falls back to canonical order
        sa._model.config.id2label = {0: "LABEL_0"}
        fallback_mapped = sa.analyze_text("Great rally")
        assert fallback_mapped == {"positive": 0.1, "negative": 0.2, "neutral": 0.7}

        # Dynamic pad_token_id resolution
        sa._tokenizer = SimpleNamespace(pad_token_id=99, eos_token_id=100)
        assert sa._resolve_pad_token_id() == 99
        sa._tokenizer = SimpleNamespace(pad_token_id=None, eos_token_id=100)
        assert sa._resolve_pad_token_id() == 100
        sa._tokenizer = SimpleNamespace()
        sa._model = SimpleNamespace(config=SimpleNamespace(eos_token_id=77))
        assert sa._resolve_pad_token_id() == 77
        sa._model = SimpleNamespace()
        assert sa._resolve_pad_token_id() == 50256

        # Causal bar alignment: news published AFTER bar_ts MUST NOT leak into bar_ts!
        monkeypatch.setattr(
            sa,
            "sentiment_score",
            lambda text, reach=None: 1.0 if "good" in text else -1.0,
        )
        t0 = 1_700_000_000_000
        news_df = pd.DataFrame(
            {
                "timestamp": [t0 - 1000, t0 + 1000],  # 2nd news is strictly in the future of t0!
                "title": ["good news", "bad future news"],
                "reach": [1.0, 1.0],
            }
        )
        bars_ts = pd.Series([t0, t0 + 2000, float("nan")], index=[0, 1, 2])
        aligned = sa.align_sentiment_to_bars(news_df, bars_ts, lookback_ms=5000)
        assert aligned.iloc[0] == pytest.approx(1.0)  # zero lookahead!
        assert aligned.iloc[1] == pytest.approx(0.0)  # mean(1.0, -1.0)
        assert math.isnan(aligned.iloc[2])

        # Edge cases for align_sentiment_to_bars
        assert sa.align_sentiment_to_bars(pd.DataFrame(), bars_ts).isna().all()
        assert sa.align_sentiment_to_bars(pd.DataFrame({"timestamp": [t0]}), bars_ts).isna().all()
        no_valid = pd.DataFrame({"timestamp": [float("nan")], "title": ["good"]})
        assert sa.align_sentiment_to_bars(no_valid, bars_ts).isna().all()
        far_future = pd.DataFrame({"timestamp": [t0 + 999_999], "title": ["good"]})
        assert sa.align_sentiment_to_bars(far_future, pd.Series([t0])).isna().all()
        zero_reach = pd.DataFrame({"timestamp": [t0 - 100], "title": ["good"], "reach": [0.0]})
        assert sa.align_sentiment_to_bars(zero_reach, pd.Series([t0])).isna().all()

    @pytest.mark.asyncio
    async def test_news_collector_emits_utc_timestamp_via_to_thread(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        nc = NewsCollector()
        feedparser: Any = ModuleType("feedparser")
        feedparser.parse = lambda url: SimpleNamespace(
            entries=[
                {"published": "2026-01-05T12:30:00Z", "title": "BTC"},
                {"published": "unparseable", "title": "Bad"},
            ]
        )
        monkeypatch.setitem(sys.modules, "feedparser", feedparser)
        df = await nc.fetch_news()
        assert "timestamp" in df.columns
        assert math.isfinite(float(df["timestamp"].iloc[0]))
        assert math.isnan(float(df["timestamp"].iloc[1]))

        # Already includes cryptopanic source branch
        nc2 = NewsCollector()
        nc2._sources = ["cryptopanic"]
        df2 = await nc2.fetch_news()
        assert not df2.empty

        # Extra branch coverage for unfitted sklearn check & default TrainedModelReport.to_dict
        assert _is_model_fitted(RandomForestClassifier()) is False
        bare_report = TrainedModelReport(
            model_id="m0",
            model_cls="RandomForestClassifier",
            features_hash="h",
            n_samples=10,
            decision="NO-GO",
            reason="r",
            trained_at="2026-01-01T00:00:00+00:00",
        )
        d0 = bare_report.to_dict()
        assert "manifest_path" not in d0
        assert "artifact_manifest" not in d0

        # MLEnsembleStrategy on_init & empty _bars_to_df
        ml_empty = MLEnsembleStrategy(params={"model_path": "nonexistent_signed_model.joblib"})
        ctx_init = StrategyContext()
        ml_empty.on_init(ctx_init)
        assert ml_empty._bars_to_df().empty

    @pytest.mark.asyncio
    async def test_trading_session_propagates_signal_trust_and_correlation_id(self) -> None:
        class _TrustStrategy(StrategyBase):
            def __init__(self) -> None:
                super().__init__(name="trust_strat")

            def on_bar(self, ctx: StrategyContext, bar: Bar) -> None:
                ctx.emit_signal(
                    bar.symbol,
                    Direction.LONG,
                    strength=0.72,
                    price=bar.close,
                    strategy_id=self.name,
                    confidence_interval=(0.60, 0.84),
                    top_attributions=(
                        FactorAttribution("ret_5", 0.03, 0.12, "bullish"),
                        FactorAttribution("vol_20", 0.01, -0.02, "bearish"),
                    ),
                    model_version="m-v1",
                    ai_lane="ml_verified",
                )

            def generate_signals(self, df: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
                empty = pd.Series(False, index=df.index)
                return empty, empty

        session = TradingSession(config=AppConfig(), strategies=[_TrustStrategy()])
        captured: list[dict[str, Any]] = []
        session.event_bus.subscribe("signal", lambda ev: captured.append(dict(ev.data)))

        await session.start()
        try:
            await session.on_bar(
                Bar(
                    symbol="BTC/USDT",
                    timestamp=1_700_000_000_000,
                    open=100.0,
                    high=101.0,
                    low=99.0,
                    close=100.0,
                    volume=1000.0,
                )
            )
        finally:
            await session.stop()
        assert len(captured) == 1
        ev = captured[0]
        assert ev["correlation_id"] != ""
        assert ev["confidence_interval"] == [0.60, 0.84]
        assert len(ev["top_attributions"]) == 2
        assert ev["model_version"] == "m-v1"
        assert ev["ai_lane"] == "ml_verified"

        # Direct Signal dataclass smoke
        s = Signal(symbol="ETH/USDT", direction=Direction.LONG, model_version="v2")
        assert s.model_version == "v2"
