"""W2-PR2 tests: hash-chained SQLiteTrialLedger & anti-file-drawer wiring."""

from __future__ import annotations

import json
import sqlite3
import subprocess
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import MagicMock

import numpy as np
import optuna
import pandas as pd
import pytest

from quantflow.common.clock import DeterministicIdProvider, FrozenClock
from quantflow.common.config import AutoLoopConfigModel
from quantflow.common.trial_ledger import (
    NullTrialLedger,
    TrialLedger,
    TrialStatus,
    canonical_params_hash,
)
from quantflow.strategy.ai_training import AITrainingPipeline
from quantflow.strategy.auto_loop import AutoResearchLoop
from quantflow.strategy.rd_agent import RDAgentConfig, RDAgentRunner
from quantflow.strategy.research.n_trials_budget import (
    TrialsBreakdown,
    account_n_trials,
    assert_honest_n_trials,
)
from quantflow.strategy.research.optimizer import StrategyOptimizer
from quantflow.strategy.validation.gate import validation_gate
from quantflow.strategy.validation.trial_ledger_sqlite import (
    GENESIS_HASH,
    SQLiteTrialLedger,
    TrialLedgerTamperedError,
)


def _ohlcv(n: int = 160, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    close = 100.0 * np.exp(np.cumsum(rng.normal(0.001, 0.015, n)))
    idx = pd.date_range("2024-01-01", periods=n, freq="1h")
    return pd.DataFrame(
        {
            "open": close,
            "high": close * 1.01,
            "low": close * 0.99,
            "close": close,
            "volume": np.full(n, 500.0),
        },
        index=idx,
    )


class TestNullAndCommonTrialLedger:
    def test_null_ledger_and_models(self) -> None:
        null = NullTrialLedger()
        assert isinstance(null, TrialLedger)
        rec = null.record_trial(
            strategy_id="s1",
            symbol="BTC/USDT",
            source="test",
            status=TrialStatus.COMPLETED,
            params={"b": 2, "a": 1},
            sharpe_ratio=1.5,
            objective_value=1.5,
        )
        assert rec.to_dict()["status"] == "completed"
        assert rec.params_hash == canonical_params_hash({"a": 1, "b": 2})
        summary = null.query_summary(strategy_id="s1", symbol="BTC/USDT")
        assert summary.to_dict()["n_trials"] == 0
        assert null.count_trials() == 0
        assert null.verify_chain() is True


class TestSQLiteTrialLedger:
    def test_persistence_filtering_variance_and_rollback(self, tmp_path: Path) -> None:
        db = tmp_path / "trials.db"
        clock = FrozenClock(1_700_000_000_000)
        ids = DeterministicIdProvider(prefix="t")

        with SQLiteTrialLedger(db, clock=clock, id_provider=ids) as ledger:
            assert ledger.db_path == db
            r1 = ledger.record_trial(
                strategy_id="trend",
                symbol="BTC/USDT",
                source="optuna",
                status=TrialStatus.COMPLETED,
                params={"fast": 5},
                sharpe_ratio=1.0,
                objective_value=1.0,
            )
            assert r1.prev_hash == GENESIS_HASH
            assert ledger.query_summary(strategy_id="trend").sr_variance == 0.0

            # String status + NaN cleanup + pruned/failed accounting
            clock.advance(1.0)
            r2 = ledger.record_trial(
                strategy_id="trend",
                symbol="BTC/USDT",
                source="optuna",
                status="pruned",
                params={"fast": 8},
                sharpe_ratio=float("nan"),
                objective_value=None,
            )
            assert r2.prev_hash == r1.entry_hash
            assert r2.sharpe_ratio is None

            clock.advance(1.0)
            ledger.record_trial(
                strategy_id="trend",
                symbol="BTC/USDT",
                source="optuna",
                status=TrialStatus.COMPLETED,
                params={"fast": 10},
                sharpe_ratio=3.0,
                objective_value=3.0,
            )
            ledger.record_trial(
                strategy_id="other",
                symbol="ETH/USDT",
                source="grid",
                status=TrialStatus.FAILED,
                params={"x": 1},
                sharpe_ratio=None,
                objective_value=float("inf"),
            )

            # Duplicate trial_id triggers rollback and keeps chain valid
            with pytest.raises(sqlite3.IntegrityError):
                ledger.record_trial(
                    strategy_id="trend",
                    symbol="BTC/USDT",
                    source="optuna",
                    status=TrialStatus.COMPLETED,
                    trial_id=r1.trial_id,
                )

            assert ledger.verify_chain() is True
            ledger.verify_chain_or_raise()

        # Reopen fresh connection across restart -> counts & variance survive
        with SQLiteTrialLedger(db) as reopened:
            assert reopened.count_trials() == 4
            assert reopened.count_trials(strategy_id="trend", symbol="BTC/USDT") == 3
            s_trend = reopened.query_summary(strategy_id="trend", symbol="BTC/USDT")
            assert s_trend.n_trials == 3
            assert s_trend.completed_count == 2
            assert s_trend.pruned_count == 1
            assert s_trend.failed_count == 0
            assert s_trend.max_sharpe == pytest.approx(3.0)
            # Sample variance of [1.0, 3.0] with ddof=1 is 2.0
            assert s_trend.sr_variance == pytest.approx(2.0)
            assert s_trend.chain_valid is True

            s_other = reopened.query_summary(strategy_id="other", symbol="ETH/USDT")
            assert s_other.failed_count == 1
            assert s_other.max_sharpe is None

    def test_tamper_detection_mutation_and_deletion(self, tmp_path: Path) -> None:
        # Case 1: Mutate sharpe_ratio in SQLite directly
        db1 = tmp_path / "tamper_mutate.db"
        with SQLiteTrialLedger(db1) as ledger:
            ledger.record_trial(
                strategy_id="s",
                symbol="BTC/USDT",
                source="optuna",
                status=TrialStatus.COMPLETED,
                sharpe_ratio=0.4,
            )
            ledger.record_trial(
                strategy_id="s",
                symbol="BTC/USDT",
                source="optuna",
                status=TrialStatus.COMPLETED,
                sharpe_ratio=1.2,
            )
            assert ledger.verify_chain() is True
            conn = sqlite3.connect(str(db1))
            conn.execute("UPDATE trials SET sharpe_ratio = 9.9 WHERE seq = 1")
            conn.commit()
            conn.close()
            assert ledger.verify_chain() is False
            with pytest.raises(TrialLedgerTamperedError):
                ledger.verify_chain_or_raise()

        # Case 2: Delete middle row (cherry-picking failed trial out of drawer)
        db2 = tmp_path / "tamper_delete_mid.db"
        with SQLiteTrialLedger(db2) as ledger:
            for i in range(3):
                ledger.record_trial(
                    strategy_id="s",
                    symbol="BTC/USDT",
                    source="optuna",
                    status=TrialStatus.COMPLETED,
                    sharpe_ratio=float(i),
                )
            conn = sqlite3.connect(str(db2))
            conn.execute("DELETE FROM trials WHERE seq = 2")
            conn.commit()
            conn.close()
            assert ledger.verify_chain() is False

        # Case 3: Delete first row -> new first row prev_hash != GENESIS_HASH
        db3 = tmp_path / "tamper_delete_first.db"
        with SQLiteTrialLedger(db3) as ledger:
            for i in range(2):
                ledger.record_trial(
                    strategy_id="s",
                    symbol="BTC/USDT",
                    source="optuna",
                    status=TrialStatus.COMPLETED,
                    sharpe_ratio=float(i),
                )
            conn = sqlite3.connect(str(db3))
            conn.execute("DELETE FROM trials WHERE seq = 1")
            conn.commit()
            conn.close()
            assert ledger.verify_chain() is False


class TestOptimizerAndBudgetWiring:
    def test_optimizer_seed_reproducible_and_logs_completed_pruned_failed(
        self, tmp_path: Path
    ) -> None:
        close = _ohlcv(120)["close"]

        def sig_fn(s: pd.Series, fast: int = 5, thresh: float = 0.0) -> tuple[pd.Series, pd.Series]:
            ma = s.rolling(fast).mean()
            return s > ma * (1.0 + thresh), s < ma

        # Same seed -> identical best_params and best_value
        r1 = StrategyOptimizer(seed=123).optimize(
            close,
            sig_fn,
            {"fast": (3, 15), "thresh": (0.0, 0.01)},
            n_trials=4,
            method="bayesian",
        )
        r2 = StrategyOptimizer(seed=123).optimize(
            close,
            sig_fn,
            {"fast": (3, 15), "thresh": (0.0, 0.01)},
            n_trials=4,
            method="bayesian",
        )
        assert r1["best_params"] == r2["best_params"]
        assert r1["best_value"] == pytest.approx(r2["best_value"])
        assert r1["seed"] == 123

        # Log completed + pruned + failed across Optuna and Grid into SQLiteTrialLedger
        db = tmp_path / "opt.db"
        with SQLiteTrialLedger(db) as ledger:
            call_count = {"n": 0}

            def mixed_sig(s: pd.Series, fast: int = 5) -> tuple[pd.Series, pd.Series]:
                call_count["n"] += 1
                if call_count["n"] == 1:
                    raise optuna.TrialPruned("early prune")
                if call_count["n"] == 2:
                    raise RuntimeError("boom")
                ma = s.rolling(fast).mean()
                return s > ma, s < ma

            opt = StrategyOptimizer(trial_ledger=ledger, seed=7)
            res = opt.optimize(
                close,
                mixed_sig,
                {"fast": (3, 12)},
                n_trials=4,
                method="bayesian",
                strategy_id="s_opt",
                symbol="BTC/USDT",
            )
            assert res["ledger_trials"] == 4
            summary = ledger.query_summary(strategy_id="s_opt", symbol="BTC/USDT")
            assert summary.pruned_count == 1
            assert summary.failed_count == 1
            assert summary.completed_count == 2

            # Also verify TrialPruned without ledger still propagates cleanly
            call_count["n"] = 0
            StrategyOptimizer(seed=7).optimize(
                close, mixed_sig, {"fast": (3, 12)}, n_trials=3, method="bayesian"
            )

            # Grid search logs all evaluated grid trials
            res_grid = opt.optimize(
                close,
                sig_fn,
                {"fast": (3, 9)},
                n_trials=3,
                method="grid",
                strategy_id="s_grid",
                symbol="BTC/USDT",
            )
            assert res_grid["ledger_trials"] == 3

            # n_trials_budget integrates with TrialLedger and flags under-reporting
            acc = account_n_trials(
                TrialsBreakdown(optimize_trials=1),
                trial_ledger=ledger,
                strategy_id="s_opt",
                symbol="BTC/USDT",
            )
            assert acc.n_trials_accounted == 4
            assert acc.breakdown["ledger_recorded"] == 4

            # Breakdown larger than ledger keeps breakdown total
            acc_bigger = account_n_trials(
                TrialsBreakdown(optimize_trials=10),
                trial_ledger=ledger,
                strategy_id="s_opt",
                symbol="BTC/USDT",
            )
            assert acc_bigger.n_trials_accounted == 10

            honest = assert_honest_n_trials(
                2,
                TrialsBreakdown(optimize_trials=2),
                trial_ledger=ledger,
                strategy_id="s_opt",
                symbol="BTC/USDT",
            )
            assert honest.underreported is True
            assert honest.n_trials_accounted == 4

            # Tampered ledger raises ValueError fail-closed
            conn = sqlite3.connect(str(db))
            conn.execute("UPDATE trials SET status = 'completed' WHERE seq = 1")
            conn.commit()
            conn.close()
            with pytest.raises(ValueError, match="hash chain"):
                account_n_trials(TrialsBreakdown(optimize_trials=1), trial_ledger=ledger)


class TestRDAgentAITrainingAutoLoopAndGateWiring:
    def test_rd_agent_isolated_workdir_70_30_oos_and_ledger(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        df = _ohlcv(140)
        db = tmp_path / "rd.db"
        with SQLiteTrialLedger(db) as ledger:
            monkeypatch.setattr(RDAgentRunner, "check_available", staticmethod(lambda: (True, "")))
            monkeypatch.setattr(
                RDAgentRunner, "cli_available", staticmethod(lambda: (False, "missing"))
            )
            runner = RDAgentRunner(
                RDAgentConfig(ic_threshold=0.0),
                trial_ledger=ledger,
                strategy_id="rd_strat",
                symbol="BTC/USDT",
            )
            factors = runner.discover_factors(df)
            assert len(factors) == 5
            assert ledger.count_trials(strategy_id="rd_strat", symbol="BTC/USDT") == 5

            # Strict 70/30 OOS check: altering ONLY first 50% (well before warmup) does not
            # alter OOS IC on the final 30% slice.
            df_perturbed = df.copy()
            df_perturbed.iloc[:30, df_perturbed.columns.get_loc("close")] *= 1.5
            factors2 = RDAgentRunner(RDAgentConfig(ic_threshold=0.0)).discover_factors(df_perturbed)
            for f1, f2 in zip(factors, factors2, strict=True):
                assert f1.ic == pytest.approx(f2.ic, abs=1e-12)

            # Default CLI workdir uses isolated TemporaryDirectory (never writes data/rdagent_work)
            monkeypatch.setattr(
                RDAgentRunner, "cli_available", staticmethod(lambda: (True, "/fake/rdagent"))
            )
            monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
            seen_dirs: list[Path] = []

            def _fake_cli(cmd: list[str], **kwargs: Any) -> Any:
                out_path = Path(cmd[cmd.index("--output") + 1])
                seen_dirs.append(out_path.parent)
                out_path.write_text(
                    json.dumps([{"name": "cli_f1", "formula": "close", "ic": 0.08}]),
                    encoding="utf-8",
                )
                return SimpleNamespace(returncode=0, stdout="", stderr="")

            monkeypatch.setattr(subprocess, "run", _fake_cli)
            cli_factors = runner.discover_factors(df)
            assert len(cli_factors) == 1
            assert len(seen_dirs) == 1
            assert seen_dirs[0] != Path("data/rdagent_work")
            # Temp dir cleaned up automatically after exit
            assert not seen_dirs[0].exists()
            assert ledger.count_trials(strategy_id="rd_strat", symbol="BTC/USDT") == 6

    def test_ai_training_auto_loop_and_gate_ledger_wiring(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        from sklearn.ensemble import RandomForestClassifier

        db = tmp_path / "ai.db"
        df = _ohlcv(160)
        features = pd.DataFrame(
            {
                "f1": df["close"].pct_change().fillna(0.0),
                "f2": df["close"].pct_change(3).fillna(0.0),
            },
            index=df.index,
        )
        with SQLiteTrialLedger(db) as ledger:
            # 1) Insufficient samples -> FAILED recorded
            pipe_short = AITrainingPipeline(
                trial_ledger=ledger, strategy_id="ai1", symbol="BTC/USDT"
            )
            rep_short = pipe_short.train(
                features.iloc[:20], df["close"].iloc[:20], RandomForestClassifier
            )
            assert rep_short.decision == "NO-GO"

            # 2) Insufficient purged split -> FAILED recorded
            pipe_purge = AITrainingPipeline(
                forecast_horizon=50,
                test_size=0.3,
                trial_ledger=ledger,
                strategy_id="ai1",
                symbol="BTC/USDT",
            )
            rep_purge = pipe_purge.train(
                features.iloc[:70], df["close"].iloc[:70], RandomForestClassifier
            )
            assert rep_purge.decision == "NO-GO"

            # 3) Normal training -> forwards trial_ledger to validation_gate & records COMPLETED
            pipe_ok = AITrainingPipeline(
                forecast_horizon=3,
                validation_kwargs={"cpcv_groups": 4, "cpcv_test_groups": 1, "wfo_windows": 2},
                trial_ledger=ledger,
                strategy_id="ai1",
                symbol="BTC/USDT",
            )
            rep_ok = pipe_ok.train(
                features,
                df["close"],
                RandomForestClassifier,
                n_estimators=5,
                max_depth=2,
            )
            assert "trial_ledger" in rep_ok.validation["checks"]
            summary = ledger.query_summary(strategy_id="ai1", symbol="BTC/USDT")
            assert summary.failed_count == 2
            assert summary.completed_count == 1

            # 4) AutoResearchLoop with FileLock JSONL + TrialLedger
            log_path = tmp_path / "auto_loop.jsonl"
            registry = MagicMock()
            registry.new_id.return_value = "m-001"
            registry.register.return_value = {"status": "paper", "reason": "ok"}
            fake_pipe = MagicMock()
            fake_pipe.train.return_value = rep_ok
            loop = AutoResearchLoop(
                registry=registry,
                config=AutoLoopConfigModel(log_path=str(log_path)),
                training_pipeline=fake_pipe,
                trial_ledger=ledger,
                strategy_id="loop1",
                symbol="BTC/USDT",
            )
            dec = loop.run_once(features, df["close"], RandomForestClassifier)
            assert dec.decision == "GO"
            assert log_path.exists()
            assert len(log_path.read_text(encoding="utf-8").splitlines()) == 1
            assert ledger.count_trials(strategy_id="loop1", symbol="BTC/USDT") == 1

            # 5) validation_gate fails closed if TrialLedger chain is tampered
            conn = sqlite3.connect(str(db))
            conn.execute("UPDATE trials SET strategy_id = 'hacked' WHERE seq = 1")
            conn.commit()
            conn.close()
            entries = pd.Series(False, index=df.index)
            exits = pd.Series(False, index=df.index)
            gate_res = validation_gate(
                close=df["close"],
                entries=entries,
                exits=exits,
                trial_ledger=ledger,
            )
            assert gate_res["decision"] == "NO-GO"
            assert "tampered" in gate_res["reason"].lower()
            assert gate_res["checks"]["trial_ledger"]["chain_valid"] is False
