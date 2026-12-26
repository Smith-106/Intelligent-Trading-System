"""QI-W1 behavioral & branch-coverage tests for Quant/TCA/ML governance (W1-01..W1-16)."""

from __future__ import annotations

import inspect
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import patch

import numpy as np
import pandas as pd
import pytest
from sklearn.calibration import CalibratedClassifierCV
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from quantflow.common.exceptions import DataError
from quantflow.common.feature_protocol import OpenInterestUnit
from quantflow.common.ml_governance import (
    EsmaRecalibrationBudget,
    EsmaRecalibrationGuard,
    RecalibrationRecord,
    RecalibrationVerdict,
)
from quantflow.common.models import Bar
from quantflow.common.tca_models import ISDiagnosticBand, OrderExecutionSample
from quantflow.data.cleaner import clean_ohlcv
from quantflow.indicators.meta_features import OpenInterestFeatures
from quantflow.strategy.ai_training import AITrainingPipeline
from quantflow.strategy.base import StrategyContext
from quantflow.strategy.model_artifact import (
    ModelArtifactError,
    ModelArtifactLoader,
    compute_local_attributions,
    save_signed_artifact,
)
from quantflow.strategy.research.tca_is import compute_implementation_shortfall
from quantflow.strategy.templates.ai_factor_strategy import AIFactorStrategy
from quantflow.strategy.templates.ml_ensemble import MLEnsembleStrategy, _time_series_splits
from quantflow.strategy.validation import gate as gate_module
from quantflow.strategy.validation.cost_fidelity import (
    CostFidelityError,
    assert_promotion_cost_ready,
    attach_cost_fidelity,
    build_funding_tca,
    require_implementation_shortfall,
)
from quantflow.strategy.validation.dsr import deflated_sharpe_ratio
from quantflow.strategy.validation.gate import validation_gate
from quantflow.strategy.validation.pbo import compute_cscv_pbo
from quantflow.strategy.validation.quant_contracts import (
    CanonicalOIUnitPolicy,
    Model5CostDragSpec,
    NonGaussianDSRInput,
    assert_nonzero_fill_is_report,
)
from scripts.ml_test_score_gate import EvidenceSpec, _check_evidence, evaluate_ml_test_score


class TestQIW1ImplementationShortfallAndContracts:
    """W1-01, W1-02, W1-06 & SEAM-QI-03."""

    def test_zero_fill_is_blocks_live_promotion_fail_closed(self) -> None:
        empty_rep = compute_implementation_shortfall([])
        assert empty_rep.diagnostic_band == ISDiagnosticBand.INSUFFICIENT_SAMPLE
        assert empty_rep.blocks_live_promotion is True
        with pytest.raises(ValueError, match="INSUFFICIENT_SAMPLE"):
            assert_nonzero_fill_is_report(empty_rep)

        unfilled_sample = OrderExecutionSample(
            symbol="BTC/USDT",
            side="buy",
            decision_price=100.0,
            arrival_price=100.0,
            exec_price=100.0,
            benchmark_close_price=100.0,
            target_qty=5.0,
            filled_qty=0.0,
            explicit_fee=0.0,
        )
        zero_fill_rep = compute_implementation_shortfall([unfilled_sample], symbol="BTC/USDT")
        assert zero_fill_rep.diagnostic_band == ISDiagnosticBand.INSUFFICIENT_SAMPLE
        assert zero_fill_rep.blocks_live_promotion is True
        with pytest.raises(ValueError, match="INSUFFICIENT_SAMPLE"):
            assert_nonzero_fill_is_report(zero_fill_rep)

        # STOP_SIGNAL_RESEARCH report with non-zero fills still raises on blocks_live_promotion
        bad_fill = OrderExecutionSample(
            symbol="BTC/USDT",
            side="buy",
            decision_price=100.0,
            arrival_price=101.0,
            exec_price=103.0,
            benchmark_close_price=101.0,
            target_qty=5.0,
            filled_qty=5.0,
            explicit_fee=5.0,
        )
        bad_rep = compute_implementation_shortfall([bad_fill], symbol="BTC/USDT")
        assert bad_rep.blocks_live_promotion is True
        with pytest.raises(ValueError, match="IS blocks promotion"):
            assert_nonzero_fill_is_report(bad_rep)

        # Clean fill passes assert_nonzero_fill_is_report
        good_fill = OrderExecutionSample(
            symbol="BTC/USDT",
            side="buy",
            decision_price=100.0,
            arrival_price=100.0,
            exec_price=100.01,
            benchmark_close_price=105.0,
            target_qty=5.0,
            filled_qty=5.0,
            explicit_fee=0.05,
        )
        good_rep = compute_implementation_shortfall([good_fill], symbol="BTC/USDT")
        assert_nonzero_fill_is_report(good_rep)
        assert good_rep.blocks_live_promotion is False

    def test_require_implementation_shortfall_wired_in_assert_promotion_cost_ready(self) -> None:
        base_report = attach_cost_fidelity(
            {"decision": "GO"},
            fee_slip_grid=[
                {"fee": 0.0, "slip": 0.0, "sharpe": 1.2},
                {"fee": 0.001, "slip": 0.001, "sharpe": 1.1},
            ],
            funding_tca=build_funding_tca(mode="assumption"),
        )
        # Missing IS fails when require_is=True
        with pytest.raises(CostFidelityError, match="implementation_shortfall missing"):
            assert_promotion_cost_ready(
                base_report,
                require_execution_path=False,
                require_is=True,
            )

        # Attached 0-fill IS fails even with default require_is=False
        zero_is_report = attach_cost_fidelity(
            {"decision": "GO"},
            fee_slip_grid=[
                {"fee": 0.0, "slip": 0.0, "sharpe": 1.2},
                {"fee": 0.001, "slip": 0.001, "sharpe": 1.1},
            ],
            funding_tca=build_funding_tca(mode="assumption"),
            implementation_shortfall=compute_implementation_shortfall([]).to_dict(),
        )
        with pytest.raises(CostFidelityError, match="insufficient sample"):
            assert_promotion_cost_ready(zero_is_report, require_execution_path=False)

        # Direct 0-order / 0-notional checks inside require_implementation_shortfall
        with pytest.raises(CostFidelityError, match="insufficient sample"):
            require_implementation_shortfall(
                {"implementation_shortfall": {"n_orders": 0, "total_filled_notional": 100.0}}
            )
        with pytest.raises(CostFidelityError, match="insufficient sample"):
            require_implementation_shortfall(
                {"implementation_shortfall": {"n_orders": 2, "total_filled_notional": 0.0}}
            )
        with pytest.raises(CostFidelityError, match="insufficient sample"):
            require_implementation_shortfall(
                {"implementation_shortfall": {"n_orders": 2, "total_filled_notional": float("nan")}}
            )
        with pytest.raises(CostFidelityError, match="exceeds"):
            require_implementation_shortfall(
                {
                    "implementation_shortfall": {
                        "n_orders": 2,
                        "total_filled_notional": 100.0,
                        "is_share_of_alpha": float("nan"),
                    }
                }
            )

    def test_quant_contracts_dataclasses(self) -> None:
        valid_dsr = NonGaussianDSRInput(
            observed_sharpe=1.8,
            n_trials=10,
            sample_length=120,
            annualize_factor=252,
            skew=-0.5,
            excess_kurtosis=2.0,
        )
        assert valid_dsr.is_valid() is True
        invalid_dsr = NonGaussianDSRInput(
            observed_sharpe=float("nan"),
            n_trials=1,
            sample_length=10,
            annualize_factor=252,
            skew=0.0,
            excess_kurtosis=0.0,
        )
        assert invalid_dsr.is_valid() is False
        spec = Model5CostDragSpec()
        assert spec.slippage == pytest.approx(0.001)
        policy = CanonicalOIUnitPolicy()
        assert policy.required_unit == OpenInterestUnit.USD
        assert policy.forbid_mixed_unit_fallback is True


class TestQIW1StatGatesAndPitData:
    """W1-03..W1-05, W1-07..W1-09."""

    def test_dsr_boundary_and_cscv_pbo_ceiling_25(self) -> None:
        # Exact dsr == 0.95 boundary passes (>= 0.95)
        with patch("quantflow.strategy.validation.dsr.stats.norm.cdf", return_value=0.95):
            res = deflated_sharpe_ratio(observed_sharpe=1.5, n_trials=1, sample_length=252)
        assert res["dsr"] == pytest.approx(0.95)
        assert res["passed"] is True

        rng = np.random.default_rng(42)
        alpha_mat = rng.normal(0.0, 0.01, size=(160, 6))
        alpha_mat[:, 0] += 0.008
        pbo_res = compute_cscv_pbo(alpha_mat, n_blocks=8)
        assert pbo_res["pbo_ceiling"] == pytest.approx(0.25)
        assert pbo_res["passed"] is True

    def test_gate_forwards_moments_and_model5_full_costs(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        assert inspect.signature(validation_gate).parameters["require_min_trl"].default is True
        idx = pd.date_range("2024-01-01", periods=320, freq="D")
        close = pd.Series(100.0 + np.cumsum(np.sin(np.linspace(0, 20, 320)) * 0.5 + 0.4), index=idx)
        entries = pd.Series(False, index=idx)
        exits = pd.Series(False, index=idx)
        entries.iloc[5] = True
        exits.iloc[300] = True
        bench = pd.Series(np.full(320, 100.0), index=idx)

        captured_dsr: dict[str, Any] = {}

        def _spy_dsr(**kw: Any) -> dict[str, Any]:
            captured_dsr.update(kw)
            return {"passed": True, "dsr": 0.99, **kw}

        monkeypatch.setattr(
            gate_module,
            "cpcv_backtest",
            lambda *a, **kw: {"passed": True, "pbo": 0.05, "path_results": [{"oos_sharpe": 2.5}]},
        )
        monkeypatch.setattr(gate_module, "deflated_sharpe_ratio", _spy_dsr)
        monkeypatch.setattr(
            gate_module,
            "walk_forward_optimization",
            lambda *a, **kw: {"passed": True, "oos_efficiency": 0.8},
        )

        # Explicit funding_rates + assumed_abs_funding_per_8h=0.0 branches
        res_default = validation_gate(close, entries, exits, benchmark_close=bench)
        assert res_default["decision"] == "GO"
        assert "skew" in captured_dsr and "excess_kurtosis" in captured_dsr

        res_zero_funding = validation_gate(
            close,
            entries,
            exits,
            benchmark_close=bench,
            assumed_abs_funding_per_8h=0.0,
        )
        assert res_zero_funding["decision"] == "GO"

        custom_funding = pd.Series(0.00005, index=idx)
        res_explicit_funding = validation_gate(
            close,
            entries,
            exits,
            benchmark_close=bench,
            funding_rates=custom_funding,
        )
        assert res_explicit_funding["decision"] == "GO"

        # Zero-trade strategy exercises <4 / zero-std strategy-return moment fallback cleanly
        flat_close = pd.Series(np.full(320, 100.0), index=idx)
        no_entries = pd.Series(False, index=idx)
        res_flat = validation_gate(flat_close, no_entries, exits, require_min_trl=False)
        assert res_flat["decision"] == "GO"
        assert captured_dsr["skew"] == 0.0
        assert captured_dsr["excess_kurtosis"] == 0.0

    def test_cleaner_rejects_interpolate_and_oi_unit_pure(self) -> None:
        df = pd.DataFrame(
            {
                "timestamp": [1700000000000, 1700003600000],
                "open": [100.0, 101.0],
                "high": [101.0, 102.0],
                "low": [99.0, 100.0],
                "close": [100.0, 101.0],
                "volume": [10.0, 12.0],
            }
        )
        with pytest.raises(DataError, match="interpolate"):
            clean_ohlcv(df, fill_method="interpolate", validate_no_future_leak=False)

        # Unit-pure OI with oi_usd ignores spurious open_interest unit jumps
        oi_usd_only = pd.DataFrame(
            {
                "timestamp": [1000, 2000, 3000],
                "oi_usd": [1_000_000.0, 1_000_000.0, 1_100_000.0],
            }
        )
        out_usd_only = OpenInterestFeatures().compute(oi_usd_only)
        assert out_usd_only["oi_change_1"].iloc[1] == pytest.approx(0.0)
        assert out_usd_only["oi_change_1"].iloc[2] == pytest.approx(0.10)
        assert pd.isna(out_usd_only["oi_usd_ratio"].iloc[0])


class TestQIW1MLGovernanceAndAttributions:
    """W1-10..W1-16 & SEAM-QI-04."""

    def test_time_series_splits_default_purge_and_ai_training_causal_labels(self) -> None:
        assert inspect.signature(_time_series_splits).parameters["purge_bars"].default == 5
        rng = np.random.default_rng(17)
        idx = pd.date_range("2025-01-01", periods=100, freq="D")
        feats = pd.DataFrame(
            {"f1": rng.standard_normal(100), "f2": rng.standard_normal(100)}, index=idx
        )
        close = pd.Series(100.0 + np.cumsum(rng.standard_normal(100) * 0.5), index=idx)
        pipe = AITrainingPipeline(
            forecast_horizon=4,
            test_size=0.3,
            validation_kwargs={"cpcv_groups": 4, "wfo_windows": 2, "require_min_trl": False},
        )
        report = pipe.train(feats, close, LogisticRegression)
        assert report.n_samples == 96
        assert report.pipeline_dag_hash.startswith("dataset:")

    def test_model_artifact_hmac_default_and_unwrapped_attributions(self, tmp_path: Path) -> None:
        assert (
            inspect.signature(ModelArtifactLoader.__init__).parameters["require_hmac"].default
            is True
        )

        # Unsigned artifact rejected by default ModelArtifactLoader()
        x_df = pd.DataFrame({"f1": np.linspace(-2, 2, 40), "f2": np.sin(np.linspace(0, 6, 40))})
        y = (x_df["f1"] > 0).astype(int)
        clf = LogisticRegression().fit(x_df, y)
        w_path = tmp_path / "unsigned.joblib"
        manifest, _ = save_signed_artifact(
            model=clf,
            model_id="unsigned",
            weights_path=w_path,
            pipeline_dag_hash="dag-1",
            features=x_df,
            hmac_key="",
        )
        with pytest.raises(ModelArtifactError, match="HMAC key required"):
            ModelArtifactLoader().load(manifest, base_dir=tmp_path, hmac_key="")

        # Pipeline with StandardScaler + passthrough step + LogisticRegression
        pipe = Pipeline(
            [("pass", "passthrough"), ("scale", StandardScaler()), ("clf", LogisticRegression())]
        ).fit(x_df, y)
        row = pd.Series({"f1": 1.5, "f2": 0.5})
        pipe_attrs = compute_local_attributions(pipe, row, ["f1", "f2"], top_k=2)
        assert len(pipe_attrs) == 2
        assert any(abs(a.contribution - a.value) > 1e-6 for a in pipe_attrs)

        # Pipeline with shape-changing transformer falls back safely to original eval_values
        class _ExpandTransformer:
            def transform(self, arr: np.ndarray) -> np.ndarray:
                return np.hstack([arr, arr])

        weird_pipe = SimpleNamespace(steps=[("exp", _ExpandTransformer()), ("clf", clf)])
        weird_attrs = compute_local_attributions(weird_pipe, row, ["f1", "f2"], top_k=2)
        assert len(weird_attrs) == 2

        # CalibratedClassifierCV unwrapping (real + empty-weight estimator)
        cal = CalibratedClassifierCV(LogisticRegression(), cv=3).fit(x_df, y)
        cal_attrs = compute_local_attributions(cal, row, ["f1", "f2"], top_k=2)
        assert len(cal_attrs) == 2
        assert any(abs(a.contribution - a.value) > 1e-6 for a in cal_attrs)

        empty_cal = SimpleNamespace(
            calibrated_classifiers_=[SimpleNamespace(estimator=SimpleNamespace())]
        )
        empty_cal_attrs = compute_local_attributions(empty_cal, row, ["f1", "f2"], top_k=2)
        assert len(empty_cal_attrs) == 2

    def test_esma_recalibration_guard_all_verdicts(self) -> None:
        guard = EsmaRecalibrationGuard(
            EsmaRecalibrationBudget(
                max_recalibrations_per_30d=3,
                warn_cumulative_psi=0.25,
                halt_cumulative_psi=0.40,
                halt_param_l2_delta=0.50,
            )
        )
        now_ms = 1_800_000_000_000
        old_ms = now_ms - 40 * 86_400_000

        # Allow: old record outside 30d window ignored
        verdict, _ = guard.evaluate(
            (
                RecalibrationRecord("m1", old_ms, 0.99, 0.99, "alice"),
                RecalibrationRecord("m1", now_ms - 1000, 0.10, 0.10, "alice"),
            ),
            now_ms=now_ms,
        )
        assert verdict == RecalibrationVerdict.ALLOW

        # Dual review: cumulative PSI >= 0.25 and < 0.40
        verdict_warn, _ = guard.evaluate(
            (
                RecalibrationRecord("m1", now_ms - 2000, 0.15, 0.10, "alice"),
                RecalibrationRecord("m1", now_ms - 1000, 0.15, 0.10, "bob"),
            ),
            now_ms=now_ms,
        )
        assert verdict_warn == RecalibrationVerdict.REQUIRE_DUAL_REVIEW

        # Halt on cumulative PSI >= 0.40
        verdict_psi, _ = guard.evaluate(
            (
                RecalibrationRecord("m1", now_ms - 2000, 0.25, 0.10, "alice"),
                RecalibrationRecord("m1", now_ms - 1000, 0.20, 0.10, "bob"),
            ),
            now_ms=now_ms,
        )
        assert verdict_psi == RecalibrationVerdict.HALT_RECALIBRATION

        # Halt on param L2 >= 0.50
        verdict_l2, _ = guard.evaluate(
            (RecalibrationRecord("m1", now_ms - 1000, 0.05, 0.60, "alice"),),
            now_ms=now_ms,
        )
        assert verdict_l2 == RecalibrationVerdict.HALT_RECALIBRATION

        # Halt on cadence > max_recalibrations_per_30d
        verdict_cap, _ = guard.evaluate(
            tuple(
                RecalibrationRecord("m1", now_ms - i * 1000, 0.01, 0.01, "alice") for i in range(4)
            ),
            now_ms=now_ms,
        )
        assert verdict_cap == RecalibrationVerdict.HALT_RECALIBRATION

        # Non-finite PSI/L2 delta fails closed -> HALT_RECALIBRATION
        verdict_nan, nan_reason = guard.evaluate(
            (RecalibrationRecord("m1", now_ms - 1000, float("nan"), 0.01, "alice"),),
            now_ms=now_ms,
        )
        assert verdict_nan == RecalibrationVerdict.HALT_RECALIBRATION
        assert "non_finite" in nan_reason

    def test_ml_test_score_gate_ast_behavioral_enforcement(self, tmp_path: Path) -> None:
        repo_root = Path(__file__).resolve().parents[2]
        report = evaluate_ml_test_score(repo_root)
        assert report["min_score_threshold"] == pytest.approx(3.5)
        assert report["passed"] is True
        assert report["weakest_score"] == pytest.approx(7.0)

        # Fake zero-assertion test file fails AST check even if symbol appears in comment/body
        fake_test = tmp_path / "test_fake.py"
        fake_test.write_text(
            "def test_empty():\n    x = 'RiskEngine'\n    pass\n",
            encoding="utf-8",
        )
        ok, missing = _check_evidence(
            tmp_path,
            (EvidenceSpec("test_fake.py", ("test_empty",)),),
            is_test=True,
        )
        assert ok is False
        assert any("no behavioral asserting test" in m for m in missing)

        # Real pytest.raises test passes AST check
        real_test = tmp_path / "test_real.py"
        real_test.write_text(
            "import pytest\ndef test_raises():\n    with pytest.raises(ValueError):\n        raise ValueError('x')\n",
            encoding="utf-8",
        )
        ok_real, missing_real = _check_evidence(
            tmp_path,
            (EvidenceSpec("test_real.py", ("test_raises",)),),
            is_test=True,
        )
        assert ok_real is True and missing_real == []

    def test_on_bar_invokes_live_evaluate_drift_in_both_strategies(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("QUANTFLOW_ARTIFACT_HMAC_KEY", "live-drift-key")
        ai_strat = AIFactorStrategy(params={"fast_ma_period": 2, "slow_ma_period": 4})
        calls_ai: list[int] = []
        orig_ai_eval = ai_strat.evaluate_drift

        def _spy_ai(df: pd.DataFrame, **kw: Any) -> Any:
            calls_ai.append(int(kw.get("now_ms", 0)))
            return orig_ai_eval(df, **kw)

        monkeypatch.setattr(ai_strat, "evaluate_drift", _spy_ai)
        ai_strat._model_loaded = True
        ctx = StrategyContext()
        for i in range(12):
            ai_strat.on_bar(
                ctx,
                Bar(
                    "BTC/USDT", (i + 1) * 3600_000, 100.0 + i, 101.0 + i, 99.0 + i, 100.5 + i, 10.0
                ),
            )
        assert len(calls_ai) >= 1 and calls_ai[-1] == 12 * 3600_000

        ml_strat = MLEnsembleStrategy(params={"lookback": 5})
        ml_strat._model = SimpleNamespace(predict_proba=lambda x: np.tile([0.2, 0.8], (len(x), 1)))
        calls_ml: list[int] = []
        orig_ml_eval = ml_strat.evaluate_drift

        def _spy_ml(df: pd.DataFrame, **kw: Any) -> Any:
            calls_ml.append(int(kw.get("now_ms", 0)))
            return orig_ml_eval(df, **kw)

        monkeypatch.setattr(ml_strat, "evaluate_drift", _spy_ml)
        for i in range(8):
            ml_strat.on_bar(
                ctx,
                Bar(
                    "BTC/USDT", (i + 1) * 3600_000, 100.0 + i, 101.0 + i, 99.0 + i, 100.5 + i, 10.0
                ),
            )
        assert len(calls_ml) >= 1 and calls_ml[-1] == 8 * 3600_000
