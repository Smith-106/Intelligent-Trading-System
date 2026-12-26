"""W2-PR3 mathematical reference golden tests for DSR, MinTRL, CSCV-PBO, CPCV, WFO, IAF & Model-5."""

from __future__ import annotations

import math
import sqlite3
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from quantflow.common.trial_ledger import TrialStatus
from quantflow.strategy.research.backtest import BacktestEngine
from quantflow.strategy.research.benchmark_excess import (
    ExcessReport,
    buy_hold_equity_from_close,
    excess_vs_benchmark,
    gate_beats_benchmark,
)
from quantflow.strategy.research.iaf_prune import IAF_FACTOR_NAMES
from quantflow.strategy.research.iaf_prune_cpcv import run_iaf_prune_cpcv
from quantflow.strategy.validation import gate as gate_module
from quantflow.strategy.validation.barriers import (
    minimum_track_record_length,
    summarize_triple_barrier_labels,
    triple_barrier_labels,
)
from quantflow.strategy.validation.cpcv import (
    _contiguous_segments,
    _eval_segmented_backtest,
    cpcv_backtest,
    split_cpcv,
)
from quantflow.strategy.validation.dsr import EULER_MASCHERONI, deflated_sharpe_ratio
from quantflow.strategy.validation.gate import validation_gate
from quantflow.strategy.validation.pbo import compute_cscv_pbo
from quantflow.strategy.validation.trial_ledger_sqlite import SQLiteTrialLedger
from quantflow.strategy.validation.wfo import _sanitize_metric_array, walk_forward_optimization


class TestDSRGoldenReference:
    def test_dsr_n1_degenerates_to_exact_psr(self) -> None:
        # Exact Bailey & López de Prado (2012/2014) PSR closed-form reference
        sr_ann = 2.0
        t_obs = 504
        ann = 252
        skew = -0.5
        excess_kurt = 3.0  # Pearson kurtosis = 6.0
        sr_bar = sr_ann / math.sqrt(ann)
        var_bar = (1.0 - skew * sr_bar + ((excess_kurt + 2.0) / 4.0) * (sr_bar**2)) / (t_obs - 1)
        expected_psr = float(stats.norm.cdf(sr_bar / math.sqrt(var_bar)))

        res = deflated_sharpe_ratio(
            observed_sharpe=sr_ann,
            n_trials=1,
            skew=skew,
            excess_kurtosis=excess_kurt,
            sample_length=t_obs,
            annualize_factor=ann,
        )
        assert res["is_psr"] is True
        assert res["dsr"] == pytest.approx(expected_psr, abs=1e-12)
        assert res["expected_max_sharpe"] == 0.0

        # Pearson kurtosis=6.0 yields identical answer to excess_kurtosis=3.0
        res_pearson = deflated_sharpe_ratio(
            observed_sharpe=sr_ann,
            n_trials=1,
            skew=skew,
            kurtosis=6.0,
            sample_length=t_obs,
            annualize_factor=ann,
        )
        assert res_pearson["dsr"] == pytest.approx(expected_psr, abs=1e-12)

    def test_dsr_monotonic_across_n_1_10_1000_and_heavy_tails(self) -> None:
        r1 = deflated_sharpe_ratio(observed_sharpe=3.0, n_trials=1, sample_length=504)
        r10 = deflated_sharpe_ratio(observed_sharpe=3.0, n_trials=10, sample_length=504)
        r1000 = deflated_sharpe_ratio(observed_sharpe=3.0, n_trials=1000, sample_length=504)
        assert r1["dsr"] > r10["dsr"] > r1000["dsr"]
        assert r10["passed"] is True
        assert r1000["passed"] is False

        # Exact closed-form reference for N=1000 with explicit cross-trial variance
        v_trials_bar = 0.0025
        z1 = float(stats.norm.ppf(1.0 - 1.0 / 1000))
        z2 = float(stats.norm.ppf(1.0 - 1.0 / (1000 * math.e)))
        sr_star_bar = math.sqrt(v_trials_bar) * (
            (1.0 - EULER_MASCHERONI) * z1 + EULER_MASCHERONI * z2
        )
        sr_bar = 0.20
        var_bar = (1.0 - (-1.2) * sr_bar + ((6.0 + 2.0) / 4.0) * (sr_bar**2)) / 999.0
        expected_dsr = float(stats.norm.cdf((sr_bar - sr_star_bar) / math.sqrt(var_bar)))

        res_exact = deflated_sharpe_ratio(
            observed_sharpe=sr_bar,
            n_trials=1000,
            skew=-1.2,
            excess_kurtosis=6.0,
            sample_length=1000,
            is_annualized=False,
            sr_variance_trials=v_trials_bar,
        )
        assert res_exact["dsr"] == pytest.approx(expected_dsr, abs=1e-12)

        # Negative skew & fat tails strictly lower DSR compared to Gaussian
        res_gauss = deflated_sharpe_ratio(
            observed_sharpe=sr_bar,
            n_trials=1000,
            skew=0.0,
            excess_kurtosis=0.0,
            sample_length=1000,
            is_annualized=False,
            sr_variance_trials=v_trials_bar,
        )
        assert res_exact["dsr"] < res_gauss["dsr"]

    def test_dsr_scale_invariance_1d_vs_1h_and_returns_and_ledger(self, tmp_path: Path) -> None:
        # 2-year daily (T=504, A=252) vs 2-year hourly (T=17520, A=8760) with same SR_ann=2.5
        d_1d = deflated_sharpe_ratio(2.5, n_trials=10, sample_length=504, annualize_factor=252)
        d_1h = deflated_sharpe_ratio(2.5, n_trials=10, sample_length=17520, annualize_factor=8760)
        assert abs(d_1d["dsr"] - d_1h["dsr"]) < 0.02

        # Direct per-bar returns input
        rng = np.random.default_rng(42)
        rets = rng.normal(0.002, 0.01, size=400)
        r_from_rets = deflated_sharpe_ratio(0.0, n_trials=5, returns=rets, annualize_factor=252)
        assert r_from_rets["sample_length"] == 400
        assert r_from_rets["observed_sharpe_per_bar"] > 0.1

        # Constant returns / tiny sample edge cases
        r_const = deflated_sharpe_ratio(0.0, n_trials=1, returns=np.array([0.0, 0.0]))
        assert r_const["observed_sharpe_per_bar"] == 0.0

        # TrialLedger integration + tamper fail-closed
        db = tmp_path / "dsr_ledger.db"
        with SQLiteTrialLedger(db) as ledger:
            for sr in (0.5, 1.0, 1.5, 2.0, 2.5):
                ledger.record_trial(
                    strategy_id="s1",
                    symbol="BTC/USDT",
                    source="optuna",
                    status=TrialStatus.COMPLETED,
                    sharpe_ratio=sr,
                )
            res_led = deflated_sharpe_ratio(
                observed_sharpe=2.5,
                n_trials=1,
                sample_length=504,
                trial_ledger=ledger,
                strategy_id="s1",
                symbol="BTC/USDT",
            )
            assert res_led["n_trials"] == 5
            assert res_led["is_psr"] is False

            # Tamper ledger -> fail-closed
            conn = sqlite3.connect(str(db))
            conn.execute("UPDATE trials SET sharpe_ratio = 99.0 WHERE seq = 1")
            conn.commit()
            conn.close()
            res_tamp = deflated_sharpe_ratio(2.5, n_trials=1, trial_ledger=ledger)
            assert res_tamp["passed"] is False
            assert res_tamp["reason"] == "trial_ledger_tampered"


class TestMinTRLAndBarriersGolden:
    def test_min_trl_golden_reference_and_frequency_invariance(self) -> None:
        # Daily SR=1.5 Gaussian, 95% confidence -> ~1.2 years (~304 trading days)
        res_1d = minimum_track_record_length(
            1.5, skew=0.0, excess_kurtosis=0.0, confidence=0.95, annualize_factor=252
        )
        res_1h = minimum_track_record_length(
            1.5, skew=0.0, excess_kurtosis=0.0, confidence=0.95, annualize_factor=8760
        )
        assert abs(res_1d["min_trl_years"] - res_1h["min_trl_years"]) < 0.05
        assert 1.1 < res_1d["min_trl_years"] < 1.3

        # Observed length pass/fail
        short = minimum_track_record_length(1.5, observed_length=100)
        long_ = minimum_track_record_length(1.5, observed_length=500)
        assert short["passed"] is False
        assert long_["passed"] is True

        # Triple-barrier summary empty vs populated
        assert summarize_triple_barrier_labels(pd.DataFrame())["passed"] is False
        close = pd.Series([100.0, 103.0, 97.0, 100.0, 100.1])
        summary = summarize_triple_barrier_labels(triple_barrier_labels(close))
        assert summary["passed"] is True
        assert summary["profit_count"] >= 1


class TestSegmentedCPCVAndCoupledPurgeEmbargo:
    def test_split_cpcv_couples_purge_and_embargo_to_horizon_and_warmup(self) -> None:
        splits = split_cpcv(200, n_groups=4, n_test_groups=2, label_horizon=8, max_warmup=12)
        assert len(splits) == 6
        for train_idx, test_idx in splits:
            for seg in _contiguous_segments(test_idx):
                start, end = int(seg[0]), int(seg[-1])
                # No train index within 12 bars before start or 12 bars after end
                assert not np.any((train_idx >= start - 12) & (train_idx < start))
                assert not np.any((train_idx > end) & (train_idx <= end + 12))

        # Explicit purge_bars > embargo_bars asymmetric check
        asym = split_cpcv(200, n_groups=4, n_test_groups=1, purge_bars=15, embargo_bars=3)
        for train_idx, test_idx in asym:
            start, end = int(test_idx[0]), int(test_idx[-1])
            assert not np.any((train_idx >= start - 15) & (train_idx < start))
            assert not np.any((train_idx > end) & (train_idx <= end + 3))

        # Empty indices helper guard
        assert _contiguous_segments(np.array([], dtype=int)) == []
        sh, ret, dd, tr, wr = _eval_segmented_backtest(
            BacktestEngine(),
            pd.Series([100.0, 101.0]),
            pd.Series([False, False]),
            pd.Series([False, False]),
            np.array([], dtype=int),
            initial_capital=1000.0,
            fee=0.0,
            strategy_id="empty",
        )
        assert math.isnan(sh) and math.isnan(ret) and math.isnan(dd) and tr == 0 and math.isnan(wr)

    def test_cpcv_evaluates_discontinuous_oos_segments_independently_no_gap_artifact(self) -> None:
        # 4 groups of 30 bars: group 0 at ~100, group 1 at ~100, group 2 jumps 10x to ~1000!
        # In path testing (group 0, group 2), stitching them would fabricate a +900% jump!
        idx = pd.date_range("2024-01-01", periods=120, freq="D")
        prices = np.concatenate(
            [
                np.linspace(100.0, 102.0, 30),
                np.linspace(102.0, 104.0, 30),
                np.linspace(1000.0, 1020.0, 30),
                np.linspace(1020.0, 1040.0, 30),
            ]
        )
        close = pd.Series(prices, index=idx)
        # Enter on bar 5 of each group and hold until bar 25
        entries = pd.Series(False, index=idx)
        exits = pd.Series(False, index=idx)
        for g in range(4):
            entries.iloc[g * 30 + 5] = True
            exits.iloc[g * 30 + 25] = True

        res = cpcv_backtest(close, entries, exits, n_groups=4, n_test_groups=2, fee=0.0)
        # Path (0, 2) has 2 disjoint OOS segments and ~2% compounded return, NOT +900%!
        two_seg_paths = [p for p in res["path_results"] if p["n_oos_segments"] == 2]
        assert len(two_seg_paths) > 0
        for p in two_seg_paths:
            assert p["oos_return"] < 0.15
            assert p["oos_max_dd"] < 0.05

        # Also test multi-segment zero-trade win_rate branch
        empty = pd.Series(False, index=idx)
        res_zero = cpcv_backtest(close, empty, empty, n_groups=4, n_test_groups=2, fee=0.0)
        assert all(p["oos_win_rate"] == 0.0 for p in res_zero["path_results"])


class TestMultiStrategyCSCVPBOGolden:
    def test_cscv_pbo_separates_overfit_noise_from_genuine_alpha(self) -> None:
        rng = np.random.default_rng(12345)
        t_obs, m_strats = 320, 20

        # Case 1: Pure zero-mean Gaussian noise across 20 strategies -> high PBO (~0.5+)
        noise_mat = rng.normal(0.0, 0.01, size=(t_obs, m_strats))
        res_noise = compute_cscv_pbo(noise_mat, n_blocks=8)
        assert res_noise["n_combinations"] == 70  # C(8, 4)
        assert res_noise["n_strategies"] == 20
        assert res_noise["pbo"] >= 0.40

        # Case 2: Strategy 0 has genuine persistent positive drift; rest are noise -> PBO ~ 0
        alpha_mat = noise_mat.copy()
        alpha_mat[:, 0] = rng.normal(0.008, 0.005, size=t_obs)
        res_alpha = compute_cscv_pbo(pd.DataFrame(alpha_mat), n_blocks=8)
        assert res_alpha["pbo"] < 0.05
        assert res_alpha["passed"] is True
        assert res_alpha["mean_logit"] > 1.0

        # Max combinations subsampling + NaN handling
        noisy_nan = alpha_mat.copy()
        noisy_nan[0, 1] = float("nan")
        res_sub = compute_cscv_pbo(noisy_nan, n_blocks=8, max_combinations=10)
        assert res_sub["n_combinations"] == 10

    def test_cscv_pbo_input_validation(self) -> None:
        with pytest.raises(ValueError, match="2D"):
            compute_cscv_pbo(np.ones(20))
        with pytest.raises(ValueError, match="at least 2 strategies"):
            compute_cscv_pbo(np.ones((40, 1)))
        with pytest.raises(ValueError, match="even integer"):
            compute_cscv_pbo(np.ones((40, 3)), n_blocks=5)
        with pytest.raises(ValueError, match="at least 2 observations per block"):
            compute_cscv_pbo(np.ones((10, 3)), n_blocks=8)


class TestPurgedWFOInFoldIAFAndModel5Gate:
    def test_purged_wfo_respects_purge_and_embargo_and_fail_loud(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        idx = pd.date_range("2024-01-01", periods=200, freq="D")
        close = pd.Series(np.linspace(100.0, 150.0, 200), index=idx)
        entries = pd.Series(False, index=idx)
        exits = pd.Series(False, index=idx)
        entries.iloc[::15] = True
        exits.iloc[5::15] = True

        res = walk_forward_optimization(
            close, entries, exits, n_windows=4, mode="rolling", purge_bars=6, embargo_bars=4
        )
        assert res["purge_bars"] == 6
        assert res["embargo_bars"] == 4
        assert res["failed_windows"] == 0
        for w in res["window_results"]:
            assert w["is_end"] + 6 <= w["oos_start"]
        # Window 1 rolling IS start shifted forward by embargo_bars=4
        assert res["window_results"][1]["is_start"] == 50 + 4

        # OOS fail_loud=True raises RuntimeError; fail_loud=False all-failed -> NO-GO
        class _OOSBoomEngine:
            def __init__(self) -> None:
                self.n = 0

            def run_backtest(self, *args, **kwargs):
                self.n += 1
                if self.n % 2 == 0:
                    raise RuntimeError("oos boom")
                return SimpleNamespace(
                    sharpe_ratio=1.0, total_return=0.1, max_drawdown=0.02, num_trades=1
                )

        monkeypatch.setattr("quantflow.strategy.research.backtest.BacktestEngine", _OOSBoomEngine)
        with pytest.raises(RuntimeError, match="oos boom"):
            walk_forward_optimization(close, entries, exits, n_windows=2, fail_loud=True)
        res_soft = walk_forward_optimization(close, entries, exits, n_windows=2, fail_loud=False)
        assert res_soft["passed"] is False
        assert res_soft["n_valid_windows"] == 0
        assert res_soft["failed_windows"] == 2
        assert list(_sanitize_metric_array([1.0, float("nan"), float("inf"), 2.0])) == [
            1.0,
            0.0,
            0.0,
            2.0,
        ]

    def test_iaf_prune_cpcv_is_strictly_in_fold_no_oos_leakage(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        rng = np.random.default_rng(99)
        n = 400
        close = pd.Series(100.0 * np.exp(np.cumsum(rng.normal(0.0005, 0.01, n))))
        df = pd.DataFrame({"close": close})
        f_names = list(IAF_FACTOR_NAMES[:4])
        base_factors = pd.DataFrame({c: rng.normal(size=n) for c in f_names})

        # Perturb ONLY the last 100 bars (group 3) to make col0 & col1 100% collinear in OOS
        perturbed = base_factors.copy()
        perturbed.iloc[300:, 1] = perturbed.iloc[300:, 0]

        monkeypatch.setattr(
            "quantflow.strategy.research.iaf_prune_cpcv._compute_iaf_frame",
            lambda _df: base_factors,
        )
        rep1 = run_iaf_prune_cpcv(df, cpcv_groups=4, cpcv_test_groups=1)
        assert rep1["in_fold_pruning"] is True
        assert len(rep1["prune"]["per_fold_kept"]) == 4

        monkeypatch.setattr(
            "quantflow.strategy.research.iaf_prune_cpcv._compute_iaf_frame",
            lambda _df: perturbed,
        )
        rep2 = run_iaf_prune_cpcv(df, cpcv_groups=4, cpcv_test_groups=1)
        # Fold 3 tests group 3 (indices 300:400), so its training fold is strictly [0:300],
        # completely untouched by the OOS perturbation -> identical kept set!
        assert rep1["prune"]["per_fold_kept"][3] == rep2["prune"]["per_fold_kept"][3]

    def test_model5_net_excess_and_validation_gate_full_wiring(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        # Gross excess = +3%, but compute(1%) + latency(1%) + IS(1.5%) = 3.5% -> net = -0.5% FAIL
        bh = pd.Series([1.0, 1.05, 1.10])
        strat = pd.Series([1.0, 1.07, 1.13])
        rep = excess_vs_benchmark(
            strat,
            bh,
            compute_cost_pct=1.0,
            latency_cost_pct=1.0,
            is_drag_pct=1.5,
        )
        assert rep.excess_return_pct == pytest.approx(3.0, abs=1e-4)
        assert rep.net_excess_return_pct == pytest.approx(-0.5, abs=1e-4)
        assert rep.beats_benchmark is False
        assert gate_beats_benchmark(rep)["decision"] == "FAIL"

        # Legacy manual ExcessReport with net_excess_return_pct=None falls back to gross excess
        legacy = ExcessReport(
            label="l",
            benchmark_label="b",
            n_bars=3,
            strategy_return_pct=10.0,
            benchmark_return_pct=5.0,
            excess_return_pct=5.0,
            strategy_max_dd_pct=1.0,
            benchmark_max_dd_pct=2.0,
            strategy_sharpe=1.0,
            benchmark_sharpe=0.5,
            information_ratio=0.5,
            beats_benchmark=True,
        )
        assert gate_beats_benchmark(legacy)["decision"] == "PASS"

        # Wire all W2-PR3 checks through validation_gate
        idx = pd.date_range("2024-01-01", periods=100, freq="D")
        close = pd.Series(np.linspace(100.0, 140.0, 100), index=idx)
        entries = pd.Series(False, index=idx)
        exits = pd.Series(False, index=idx)
        entries.iloc[0] = True
        exits.iloc[90] = True

        monkeypatch.setattr(
            gate_module,
            "cpcv_backtest",
            lambda *a, **kw: {
                "passed": True,
                "pbo": 0.1,
                "path_results": [{"oos_sharpe": 2.0, "oos_win_rate": 0.6}],
            },
        )
        monkeypatch.setattr(
            gate_module,
            "deflated_sharpe_ratio",
            lambda **kw: {"passed": True, "dsr": 0.99, **kw},
        )
        monkeypatch.setattr(
            gate_module,
            "walk_forward_optimization",
            lambda *a, **kw: {"passed": True, "oos_efficiency": 0.8},
        )

        # 1) CSCV-PBO reject branch
        rng = np.random.default_rng(7)
        bad_mat = rng.normal(0.0, 0.01, size=(160, 10))
        monkeypatch.setattr(
            gate_module, "compute_cscv_pbo", lambda *a, **kw: {"passed": False, "pbo": 0.72}
        )
        g_cscv = validation_gate(close, entries, exits, strategy_returns_matrix=bad_mat)
        assert g_cscv["decision"] == "NO-GO"
        assert "CSCV-PBO" in g_cscv["reason"]

        # Restore compute_cscv_pbo to pass
        monkeypatch.setattr(
            gate_module, "compute_cscv_pbo", lambda *a, **kw: {"passed": True, "pbo": 0.10}
        )

        # 2) MinTRL reject branch (100 bars < ~175 bars for SR=2.0)
        g_trl = validation_gate(close, entries, exits, require_min_trl=True)
        assert g_trl["decision"] == "NO-GO"
        assert "MinTRL" in g_trl["reason"]

        # 3) Triple-barrier reject when no decisive hit (flat close)
        flat_close = pd.Series(np.full(100, 100.0), index=idx)
        g_tb = validation_gate(
            flat_close,
            entries,
            exits,
            require_min_trl=False,
            triple_barrier_config={"profit_take_pct": 0.5, "stop_loss_pct": 0.5, "max_holding": 5},
        )
        assert g_tb["decision"] == "NO-GO"
        assert "Triple-barrier" in g_tb["reason"]

        # 4) Model-5 benchmark excess reject (strategy flat vs booming benchmark)
        bench_boom = pd.Series(np.linspace(100.0, 300.0, 100), index=idx)
        g_m5_fail = validation_gate(
            close,
            entries,
            exits,
            require_min_trl=False,
            benchmark_close=bench_boom,
            is_drag_pct=5.0,
        )
        assert g_m5_fail["decision"] == "NO-GO"
        assert "Model-5" in g_m5_fail["reason"]

        # 5) Full GO with ledger sr_variance + CSCV + MinTRL (satisfied) + TripleBarrier + Model-5
        db = tmp_path / "gate_ledger.db"
        with SQLiteTrialLedger(db) as ledger:
            ledger.record_trial(
                strategy_id="s",
                symbol="BTC/USDT",
                source="optuna",
                status=TrialStatus.COMPLETED,
                sharpe_ratio=1.0,
            )
            ledger.record_trial(
                strategy_id="s",
                symbol="BTC/USDT",
                source="optuna",
                status=TrialStatus.COMPLETED,
                sharpe_ratio=2.0,
            )
            bench_flat = pd.Series(np.full(100, 100.0), index=idx)
            # Use 400 bars so MinTRL for SR=2.0 (~330 bars with real strategy-return
            # entry/exit fee+slippage skew and excess kurtosis) passes.
            idx300 = pd.date_range("2024-01-01", periods=400, freq="D")
            c300 = pd.Series(np.linspace(100.0, 180.0, 400), index=idx300)
            e300 = pd.Series(False, index=idx300)
            x300 = pd.Series(False, index=idx300)
            e300.iloc[0] = True
            x300.iloc[390] = True
            b300 = pd.Series(np.full(400, 100.0), index=idx300)

            g_go = validation_gate(
                c300,
                e300,
                x300,
                trial_ledger=ledger,
                strategy_id="s",
                symbol="BTC/USDT",
                annualize_factor=365,
                label_horizon=5,
                max_warmup=10,
                wfo_purge_bars=5,
                wfo_embargo_bars=3,
                require_min_trl=True,
                strategy_returns_matrix=bad_mat,
                triple_barrier_config={
                    "profit_take_pct": 0.02,
                    "stop_loss_pct": 0.02,
                    "max_holding": 20,
                },
                benchmark_close=b300,
                compute_cost_pct=0.5,
                latency_cost_pct=0.2,
                is_drag_pct=0.3,
            )
            assert g_go["decision"] == "GO"
            assert g_go["checks"]["benchmark_excess"]["passed"] is True
            assert g_go["checks"]["min_trl"]["passed"] is True
            assert g_go["checks"]["triple_barrier"]["passed"] is True
            assert g_go["checks"]["cscv_pbo"]["passed"] is True
            assert g_go["checks"]["dsr"]["sr_variance_trials"] == pytest.approx(0.5)
            assert bench_flat.iloc[0] == 100.0
            assert buy_hold_equity_from_close(b300).iloc[-1] == 1.0

    def test_single_trial_ledger_zero_variance_and_cpcv_data_without_close(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        # 1) Single-trial ledger -> summary.sr_variance == 0.0 (covers dsr.py & gate.py false branches)
        db = tmp_path / "single_trial.db"
        with SQLiteTrialLedger(db) as ledger:
            ledger.record_trial(
                strategy_id="solo",
                symbol="BTC/USDT",
                source="optuna",
                status=TrialStatus.COMPLETED,
                sharpe_ratio=1.5,
            )
            dsr_res = deflated_sharpe_ratio(
                observed_sharpe=1.5,
                n_trials=1,
                sample_length=504,
                trial_ledger=ledger,
                strategy_id="solo",
                symbol="BTC/USDT",
            )
            assert dsr_res["n_trials"] == 1

            idx = pd.date_range("2024-01-01", periods=80, freq="D")
            close = pd.Series(np.linspace(100.0, 120.0, 80), index=idx)
            entries = pd.Series(False, index=idx)
            exits = pd.Series(False, index=idx)
            entries.iloc[5] = True
            exits.iloc[70] = True

            monkeypatch.setattr(
                gate_module,
                "cpcv_backtest",
                lambda *a, **kw: {
                    "passed": True,
                    "pbo": 0.1,
                    "path_results": [{"oos_sharpe": 1.5, "oos_win_rate": 0.6}],
                },
            )
            monkeypatch.setattr(
                gate_module,
                "deflated_sharpe_ratio",
                lambda **kw: {"passed": True, "dsr": 0.99, **kw},
            )
            monkeypatch.setattr(
                gate_module,
                "walk_forward_optimization",
                lambda *a, **kw: {"passed": True, "oos_efficiency": 0.8},
            )
            gate_res = validation_gate(
                close,
                entries,
                exits,
                trial_ledger=ledger,
                strategy_id="solo",
                symbol="BTC/USDT",
                require_min_trl=False,
            )
            assert gate_res["decision"] == "GO"
            assert "sr_variance_trials" not in gate_res["checks"]["dsr"]

        # 2) CPCV function-interface with data lacking a "close" column (cpcv.py:278 false branch)
        idx = pd.date_range("2024-01-01", periods=100, freq="D")
        close = pd.Series(np.linspace(100.0, 130.0, 100), index=idx)
        data_no_close = pd.DataFrame({"feat": np.arange(100, dtype=float)}, index=idx)

        def _sig_no_close(frame: pd.DataFrame, k: int = 1) -> tuple[pd.Series, pd.Series]:
            ent = pd.Series(False, index=frame.index)
            ext = pd.Series(False, index=frame.index)
            if len(frame) > k + 2:
                ent.iloc[k] = True
                ext.iloc[-1] = True
            return ent, ext

        cpcv_res = cpcv_backtest(
            close,
            None,
            None,
            n_groups=4,
            n_test_groups=1,
            signal_fn=_sig_no_close,
            param_space={"k": {"type": "int", "low": 1, "high": 2}},
            data=data_no_close,
            n_trials=2,
            method="grid",
        )
        assert cpcv_res["n_paths"] == 4
