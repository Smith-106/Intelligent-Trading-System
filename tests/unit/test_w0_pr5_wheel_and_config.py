"""W0-PR5 regression & coverage tests: wheel decoupling, CLI wiring, Strict Config Step 1."""

from __future__ import annotations

import ast
import importlib.metadata
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import MagicMock, patch

import numpy as np
import pandas as pd
import pytest
from typer.testing import CliRunner

from quantflow import __version__
from quantflow.cli import main as cli_main
from quantflow.cli.main import _resolve_package_version, app
from quantflow.cli.services import btc_overlay_eval
from quantflow.common.config import (
    _OPERATIONAL_ENV_VARS,
    AppConfig,
    ExecutionConfig,
    _load_env_overrides,
    _parse_env_value,
    load_config,
)
from quantflow.indicators.engine import FACTOR_NAMES
from quantflow.strategy.kol_signals import cli_service as kol_cli_service
from quantflow.strategy.kol_signals.aggregator import ConsensusReport
from quantflow.strategy.kol_signals.models import SignalSide
from quantflow.strategy.research.beta_overlay import dual_ma_long_flat, simulate_beta_overlay
from quantflow.strategy.research.multi_symbol_dual_path import _simulate_path_a
from quantflow.strategy.validation import b4_freeze
from quantflow.trading import elliott_cost_package

runner = CliRunner()


# ---------------------------------------------------------------------------
# 1. Zero scripts.* imports inside quantflow/ (wheel safety gate)
# ---------------------------------------------------------------------------


def test_zero_scripts_imports_inside_quantflow() -> None:
    """No production module under quantflow/ may import from scripts.*."""
    pkg_root = Path(__file__).resolve().parents[2] / "quantflow"
    offenders: list[str] = []
    for py_file in sorted(pkg_root.rglob("*.py")):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name == "scripts" or alias.name.startswith("scripts."):
                        offenders.append(f"{py_file.name}:{node.lineno}: import {alias.name}")
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if mod == "scripts" or mod.startswith("scripts."):
                    offenders.append(f"{py_file.name}:{node.lineno}: from {mod}")
    assert offenders == [], f"Found forbidden scripts.* imports in quantflow/: {offenders}"


# ---------------------------------------------------------------------------
# 2. Strict Config Step 1 (NO ConfigDict(extra='forbid') in Wave 0)
# ---------------------------------------------------------------------------


class TestStrictConfigStep1:
    def test_load_config_none_loads_packaged_default_yaml(self) -> None:
        cfg = load_config(None)
        assert isinstance(cfg, AppConfig)
        # Comes from packaged default.yaml (Pydantic default is None)
        assert cfg.risk.exchange_exposure_limit_pct == pytest.approx(0.8)

    def test_load_config_deep_merges_partial_overlay_onto_default_yaml(
        self, tmp_path: Path
    ) -> None:
        overlay = tmp_path / "overlay.yaml"
        overlay.write_text(
            "execution:\n"
            "  orderbook_fill_enabled: true\n"
            "  ws_order_stream: true\n"
            "  partial_fill_ratio: 0.4\n",
            encoding="utf-8",
        )
        cfg = load_config(overlay)
        # Overlay fields applied on ExecutionConfig
        assert cfg.execution.orderbook_fill_enabled is True
        assert cfg.execution.ws_order_stream is True
        assert cfg.execution.partial_fill_ratio == pytest.approx(0.4)
        # Base default.yaml values preserved by deep-merge (NOT reset to None!)
        assert cfg.risk.exchange_exposure_limit_pct == pytest.approx(0.8)
        assert cfg.execution.maker_fee == pytest.approx(0.0008)

    def test_load_config_missing_explicit_file_fails_fast(self, tmp_path: Path) -> None:
        missing = tmp_path / "does_not_exist.yaml"
        with pytest.raises(FileNotFoundError, match="Config file not found"):
            load_config(missing)

    def test_execution_config_defaults_and_wave0_extra_compatibility(self) -> None:
        ex = ExecutionConfig()
        assert ex.orderbook_fill_enabled is False
        assert ex.ws_order_stream is False
        assert ex.partial_fill_ratio is None
        # Wave 0 MUST NOT enable extra='forbid' yet (existing overlays carry extra keys)
        cfg = load_config("quantflow/config/paper_orderbook_fill_overlay.yaml")
        assert cfg.execution.orderbook_fill_enabled is True

    def test_operational_env_vars_are_isolated_from_app_config(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        for var in _OPERATIONAL_ENV_VARS:
            monkeypatch.setenv(var, "secret-op-val")
        monkeypatch.setenv("QUANTFLOW_RISK__MAX_POSITIONS", "1")
        monkeypatch.setenv("QUANTFLOW_RISK__PAPER_READINESS__MIN_ORDERS", "0")
        monkeypatch.setenv("QUANTFLOW_DATA__SANDBOX", "true")

        overrides = _load_env_overrides()
        for var in _OPERATIONAL_ENV_VARS:
            stripped = var[len("QUANTFLOW_") :].lower()
            assert stripped not in overrides

        # int-before-bool: "1" and "0" stay int, not bool!
        assert overrides["risk"]["max_positions"] == 1
        assert type(overrides["risk"]["max_positions"]) is int
        assert overrides["risk"]["paper_readiness"]["min_orders"] == 0
        assert type(overrides["risk"]["paper_readiness"]["min_orders"]) is int
        assert overrides["data"]["sandbox"] is True
        assert type(overrides["data"]["sandbox"]) is bool

    def test_parse_env_value_int_before_bool_order(self) -> None:
        assert _parse_env_value("0") == 0 and type(_parse_env_value("0")) is int
        assert _parse_env_value("1") == 1 and type(_parse_env_value("1")) is int
        assert _parse_env_value("-5") == -5 and type(_parse_env_value("-5")) is int
        assert _parse_env_value("true") is True
        assert _parse_env_value("yes") is True
        assert _parse_env_value("false") is False
        assert _parse_env_value("no") is False
        assert _parse_env_value("3.14") == pytest.approx(3.14)
        assert _parse_env_value("paper") == "paper"


# ---------------------------------------------------------------------------
# 3. elliott_cost_package (migrated from scripts/assert_elliott_cost_package.py)
# ---------------------------------------------------------------------------


class TestElliottCostPackage:
    def test_load_package_report_variants(self, tmp_path: Path) -> None:
        d_cost = tmp_path / "c"
        d_cost.mkdir()
        (d_cost / "cost_report.json").write_text(
            json.dumps({"decision": "NO_GO"}), encoding="utf-8"
        )
        assert elliott_cost_package.load_package_report(d_cost)["decision"] == "NO_GO"

        d_meta = tmp_path / "m"
        d_meta.mkdir()
        (d_meta / "run_meta.json").write_text(
            json.dumps({"execution_path": "paper_replay", "data_fingerprint": "fp1"}),
            encoding="utf-8",
        )
        rep = elliott_cost_package.load_package_report(d_meta)
        assert rep["execution_path"] == "paper_replay"
        assert rep["data_fingerprint"] == "fp1"

        d_empty = tmp_path / "empty"
        d_empty.mkdir()
        with pytest.raises(FileNotFoundError):
            elliott_cost_package.load_package_report(d_empty)

    def test_run_assert_elliott_branches_and_main(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        # Missing dir without --build returns 2
        assert elliott_cost_package.run_assert_elliott(None, build=False) == 2

        # Build with default output dir (monkeypatched to tmp_path)
        default_dir = tmp_path / "default_out"
        monkeypatch.setattr(elliott_cost_package, "DEFAULT_OUTPUT_DIR", default_dir)
        assert (
            elliott_cost_package.run_assert_elliott(None, build=True, n_bars=50, reseat=False) == 0
        )
        assert (default_dir / "cost_report.json").is_file()

        # Empty run_meta fails require_full=True AND require_full=False (cost/path check)
        bad_dir = tmp_path / "bad"
        bad_dir.mkdir()
        (bad_dir / "run_meta.json").write_text("{}", encoding="utf-8")
        assert elliott_cost_package.run_assert_elliott(bad_dir, require_full=True) == 1
        assert elliott_cost_package.run_assert_elliott(bad_dir, require_full=False) == 1

        # Thin script shell delegates cleanly
        import scripts.assert_elliott_cost_package as script_mod

        assert script_mod.main(["--dir", str(default_dir)]) == 0


# ---------------------------------------------------------------------------
# 4. b4_freeze (importlib.resources template + baseline3 refusal)
# ---------------------------------------------------------------------------


class TestB4Freeze:
    def test_load_freeze_template_from_package_resources(self) -> None:
        tmpl = b4_freeze.load_freeze_template()
        assert tmpl["baseline"] == "B4"
        assert tmpl["upgrade"] is False
        assert tmpl["keep_baseline0"] is True

    def test_freeze_all_branches_and_refusals(self, tmp_path: Path) -> None:
        # Refuses baseline3 path
        b3 = tmp_path / "baseline3" / "run1"
        b3.mkdir(parents=True)
        with pytest.raises(ValueError, match="REFUSED baseline3"):
            b4_freeze.freeze(b3)
        assert b4_freeze.run_freeze_b4(b3) == 2

        # Missing dir -> error code 2
        assert b4_freeze.run_freeze_b4(tmp_path / "missing_run") == 2

        # Dir with run_meta.json (contract_id + params + results)
        r1 = tmp_path / "baseline4" / "r1"
        r1.mkdir(parents=True)
        (r1 / "run_meta.json").write_text(
            json.dumps(
                {
                    "contract_id": "B4-META",
                    "mode": "smoke",
                    "params": {"entry_threshold": 0.0004},
                    "results": {
                        "funding_rate_b4": {
                            "n_fills": 12,
                            "total_return_pct": 1.2,
                            "sharpe_annualized": 0.5,
                        },
                        "classic": {
                            "n_fills": 10,
                            "total_return_pct": 1.0,
                            "sharpe_annualized": 0.4,
                        },
                    },
                }
            ),
            encoding="utf-8",
        )
        dest1 = b4_freeze.freeze(r1)
        data1 = json.loads(dest1.read_text(encoding="utf-8"))
        assert data1["contract_id"] == "B4-META"
        assert data1["b4_params"] == {"entry_threshold": 0.0004}
        assert data1["challenger"]["full_orders"] == 12

        # Dir with adjudication.json contract_id fallback (no meta)
        r2 = tmp_path / "baseline4" / "r2"
        r2.mkdir(parents=True)
        (r2 / "adjudication.json").write_text(
            json.dumps({"contract_id": "B4-ADJ", "verdict": "KEEP_B0", "status": "DONE"}),
            encoding="utf-8",
        )
        dest2 = b4_freeze.freeze(r2)
        data2 = json.loads(dest2.read_text(encoding="utf-8"))
        assert data2["contract_id"] == "B4-ADJ"
        assert data2["verdict"] == "KEEP_B0"

        # Empty dir (neither meta nor adjudication) + thin script main
        r3 = tmp_path / "baseline4" / "r3"
        r3.mkdir(parents=True)
        import scripts.freeze_baseline4_adjudication as script_mod

        assert script_mod.main(["--run-dir", str(r3)]) == 0
        assert (r3 / "adjudication_frozen.json").is_file()


# ---------------------------------------------------------------------------
# 5. beta_overlay + btc_overlay_eval + multi_symbol_dual_path
# ---------------------------------------------------------------------------


class TestBetaOverlayAndEvalService:
    def _synthetic_btc_df(self, n: int = 450, start_iso: str = "2023-01-01") -> pd.DataFrame:
        idx = pd.date_range(start_iso, periods=n, freq="h", tz="UTC")
        ts = np.array([int(p.timestamp() * 1000) for p in idx], dtype="int64")
        # Oscillating series so fast MA crosses slow MA multiple times
        t = np.linspace(0, 6 * np.pi, n)
        close = 20_000.0 + 3_000.0 * np.sin(t) + np.linspace(0, 5_000.0, n)
        return pd.DataFrame({"timestamp": ts, "close": close})

    def test_simulate_beta_overlay_modes_and_validation(self) -> None:
        df = self._synthetic_btc_df(n=120)
        close = df["close"]
        sig = dual_ma_long_flat(close, fast=5, slow=20)
        assert set(sig.unique()).issubset({0.0, 1.0})

        eq_add, meta_add = simulate_beta_overlay(
            close, overlay_weight=0.2, fee=0.001, slip=0.001, fast=5, slow=20, mode="add_on"
        )
        eq_red, meta_red = simulate_beta_overlay(
            close, overlay_weight=0.2, fee=0.001, slip=0.001, fast=5, slow=20, mode="reduce_off"
        )
        assert len(eq_add) == len(close) and len(eq_red) == len(close)
        assert meta_add["overlay_turnover_units"] > 0
        assert meta_red["mean_exposure"] < meta_add["mean_exposure"]

        with pytest.raises(ValueError, match="unknown mode"):
            simulate_beta_overlay(close, fast=5, slow=20, mode="invalid")
        with pytest.raises(ValueError, match="need more bars"):
            simulate_beta_overlay(close.iloc[:10], fast=5, slow=20, mode="add_on")

        # multi_symbol_dual_path._simulate_path_a uses packaged beta_overlay cleanly
        res = _simulate_path_a(
            close,
            {
                "overlay_weight": 0.2,
                "fee": 0.001,
                "slip": 0.001,
                "fast": 5,
                "slow": 20,
                "mode": "reduce_off",
            },
        )
        assert "primary_overlay_reduce_off" in res and "hodl" in res

    def test_load_btc_1h_happy_and_empty(self) -> None:
        df = self._synthetic_btc_df(n=20)
        fake_store = MagicMock()
        fake_store.query.return_value = df
        with patch("quantflow.cli.services.btc_overlay_eval.DataStore", return_value=fake_store):
            loaded = btc_overlay_eval.load_btc_1h("2023-01-01", "2023-01-05")
        assert len(loaded) == 20
        fake_store.close.assert_called_once()

        empty_store = MagicMock()
        empty_store.query.return_value = pd.DataFrame()
        with (
            patch("quantflow.cli.services.btc_overlay_eval.DataStore", return_value=empty_store),
            pytest.raises(ValueError, match="no BTC/USDT 1h bars"),
        ):
            btc_overlay_eval.load_btc_1h("2023-01-01", "2023-01-05")

    def test_run_btc_overlay_eval_full_sweep_b0_and_edge_cases(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        df_post = self._synthetic_btc_df(n=450, start_iso="2023-01-01")
        b0_path = tmp_path / "b0.json"
        b0_path.write_text(
            json.dumps(
                {
                    "shared_risk_parity": {
                        "return_pct": 5.0,
                        "max_drawdown_pct": 8.0,
                        "sharpe_annualized": 0.3,
                        "orders": 100,
                    },
                    "window": {"start": "2021-01-01"},
                }
            ),
            encoding="utf-8",
        )
        out1 = tmp_path / "eval_sweep.json"
        monkeypatch.setattr(btc_overlay_eval, "load_btc_1h", lambda s, e: df_post)

        # 1) sweep=True + b0 artifact + post-2022 cycle slice + json_stdout=True
        rc = btc_overlay_eval.run_btc_overlay_eval(
            start="2023-01-01",
            end="2026-08-04",
            fast=48,
            slow=200,
            mode="reduce_off",
            sweep=True,
            b0_artifact=b0_path,
            out=out1,
            json_stdout=True,
        )
        assert rc == 0
        payload = json.loads(out1.read_text(encoding="utf-8"))
        assert len(payload["sweep"]) > 0
        assert payload["b0_vs_btc_scalar"] is not None
        assert payload["cycle_slice_post_2022_low"] is not None
        assert len(payload["cost_matrix"]) == 3

        # 2) sweep=False + missing b0 + pre-2022 timestamps (short cycle slice -> None)
        df_pre = self._synthetic_btc_df(n=450, start_iso="2021-01-01")
        monkeypatch.setattr(btc_overlay_eval, "load_btc_1h", lambda s, e: df_pre)
        out2 = tmp_path / "eval_plain.json"
        import scripts.run_btc_beta_overlay_eval as script_mod

        rc2 = script_mod.main(
            [
                "--start",
                "2021-01-01",
                "--end",
                "2023-06-01",
                "--fast",
                "48",
                "--slow",
                "200",
                "--b0-artifact",
                str(tmp_path / "missing_b0.json"),
                "--out",
                str(out2),
            ]
        )
        assert rc2 == 0
        payload2 = json.loads(out2.read_text(encoding="utf-8"))
        assert payload2["b0_shared_rp_artifact"] is None
        assert payload2["cycle_slice_post_2022_low"] is None

        # 3) Cycle slice exception branch -> {"error": ...}
        out3 = tmp_path / "eval_cycle_err.json"
        with patch(
            "quantflow.cli.services.btc_overlay_eval.parse_window_ms",
            side_effect=RuntimeError("bad window"),
        ):
            rc3 = btc_overlay_eval.run_btc_overlay_eval(
                start="2021-01-01",
                end="2026-08-04",
                fast=48,
                slow=200,
                b0_artifact=tmp_path / "missing_b0.json",
                out=out3,
            )
        assert rc3 == 0
        assert json.loads(out3.read_text(encoding="utf-8"))["cycle_slice_post_2022_low"] == {
            "error": "bad window"
        }


# ---------------------------------------------------------------------------
# 6. kol_signals/cli_service (migrated from scripts/kol_discord_ingest.py)
# ---------------------------------------------------------------------------


class TestKolCliService:
    def test_export_poll_consensus_reference_and_main(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        data_dir = str(tmp_path / "kol_data")

        # export via run_kol_ingest and thin script main
        with patch.object(
            kol_cli_service,
            "ingest_export_file",
            return_value={"ingested": 2, "skipped": 0},
        ) as mock_exp:
            assert (
                kol_cli_service.run_kol_ingest(
                    "export", path="ch.json", data_dir=data_dir, images=True, ocr="none"
                )
                == 0
            )
            import scripts.kol_discord_ingest as script_mod

            assert script_mod.main(["--data-dir", data_dir, "export", "ch.json"]) == 0
        assert mock_exp.call_count == 2

        # poll: no channels -> returns 2
        disabled_src = SimpleNamespace(enabled=False, platform="discord", channel_ids=["c0"])
        other_src = SimpleNamespace(enabled=True, platform="telegram", channel_ids=["c9"])
        with patch.object(
            kol_cli_service, "load_kol_registry", return_value=[disabled_src, other_src]
        ):
            assert kol_cli_service.run_kol_poll(data_dir=data_dir) == 2

        # poll: registry channels + one success + one redacted exception
        en_src = SimpleNamespace(enabled=True, platform="discord", channel_ids=["c1", "c2"])
        with (
            patch.object(kol_cli_service, "load_kol_registry", return_value=[en_src, disabled_src]),
            patch.object(
                kol_cli_service,
                "ingest_channel_poll",
                side_effect=[
                    {"ingested": 1, "skipped": 0},
                    RuntimeError("Authorization: Bearer sk-secret-token-12345678901234567890"),
                ],
            ),
        ):
            assert kol_cli_service.main(["--data-dir", data_dir, "poll"]) == 0

        # poll via run_kol_ingest with explicit channel + ocr="none" -> "auto"
        with (
            patch.object(kol_cli_service, "load_kol_registry", return_value=[]),
            patch.object(
                kol_cli_service,
                "ingest_channel_poll",
                return_value={"ingested": 0, "skipped": 1},
            ) as mock_poll,
        ):
            assert (
                kol_cli_service.run_kol_ingest(
                    "poll", channel="c7", data_dir=data_dir, ocr="none", images=False
                )
                == 0
            )
            assert mock_poll.call_args.kwargs["ocr_backend"] == "auto"

        # consensus: with out file and with out=""
        rep = ConsensusReport(
            symbol="BTC/USDT",
            window_start_ms=1000,
            window_end_ms=2000,
            side=SignalSide.LONG,
            score=0.7,
            long_weight=2.0,
            short_weight=0.0,
            flat_weight=0.0,
            n_signals=2,
            n_sources=2,
            avg_confidence=0.8,
            actionable=True,
        )
        cons_out = tmp_path / "latest_consensus.json"
        with patch.object(kol_cli_service, "aggregate_consensus", return_value=[rep]):
            assert (
                kol_cli_service.main(["--data-dir", data_dir, "consensus", "--out", str(cons_out)])
                == 0
            )
            assert cons_out.is_file()
            assert kol_cli_service.run_kol_consensus(out="", data_dir=data_dir) == 0
            assert kol_cli_service.run_kol_ingest("consensus", data_dir=data_dir) == 0

        # reference: (a) loaded reports + explicit symbols + system_side (with invalid token) + out
        ref_out = tmp_path / "latest_ref.json"
        with patch.object(kol_cli_service, "load_consensus_reports", return_value=[rep]):
            assert (
                kol_cli_service.main(
                    [
                        "--data-dir",
                        data_dir,
                        "reference",
                        "--symbols",
                        "BTC/USDT",
                        "--system-side",
                        "BTC/USDT=long,ignored_no_eq",
                        "--out",
                        str(ref_out),
                    ]
                )
                == 0
            )
            assert ref_out.is_file()

        # reference: (b) empty consensus -> fallback aggregate_consensus, empty symbols -> market_assessment, out=""
        with (
            patch.object(kol_cli_service, "load_consensus_reports", return_value=[]),
            patch.object(kol_cli_service, "aggregate_consensus", return_value=[]),
        ):
            assert kol_cli_service.run_kol_reference(out="", data_dir=data_dir) == 0

        # Unsupported action raises ValueError
        with pytest.raises(ValueError, match="Unsupported kol-ingest action"):
            kol_cli_service.run_kol_ingest("bogus")


# ---------------------------------------------------------------------------
# 7. CLI main W0-PR5 fixes (--capital, ai train numeric/resolved_ml, status, no sys.argv)
# ---------------------------------------------------------------------------


class TestCliMainW0Pr5:
    def test_run_wires_capital_to_trading_session(self, monkeypatch: pytest.MonkeyPatch) -> None:
        captured: dict[str, Any] = {}

        class _CapSession:
            def __init__(
                self,
                config: Any,
                strategies: Any,
                initial_capital: float = 100000.0,
                monitoring_sink: Any = None,
            ) -> None:
                captured["initial_capital"] = initial_capital

            async def start(self, **kwargs: Any) -> None:
                pass

            async def run_data_loop(self, **kwargs: Any) -> None:
                pass

            async def stop(self) -> None:
                pass

        monkeypatch.setattr("quantflow.trading.session.TradingSession", _CapSession)
        result = runner.invoke(
            app,
            ["run", "--mode", "paper", "--strategy", "trend_following", "--capital", "42500"],
        )
        assert result.exit_code == 0, result.output
        assert captured["initial_capital"] == pytest.approx(42500.0)

    def test_ai_train_uses_resolved_ml_and_numeric_only_features(self) -> None:
        raw_df = pd.DataFrame(
            {
                "timestamp": [1000, 2000, 3000],
                "open": [100.0, 101.0, 102.0],
                "high": [101.0, 102.0, 103.0],
                "low": [99.0, 100.0, 101.0],
                "close": [100.5, 101.5, 102.5],
                "volume": [10.0, 11.0, 12.0],
            }
        )
        feature_df = pd.DataFrame(
            {
                "timestamp": [1000, 2000, 3000],
                "symbol": ["BTC_USDT", "BTC_USDT", "BTC_USDT"],
                "computed_at": ["2026-01-01", "2026-01-02", "2026-01-03"],
                "close": [100.5, 101.5, 102.5],
                "rsi_14": [45.0, 50.0, 55.0],
                "regime_label": ["trending", "ranging", "trending"],
            }
        )
        fake_store = MagicMock()
        fake_store.resolve_symbol.return_value = "BTC_USDT"
        fake_store.query.return_value = raw_df
        fake_store.close = MagicMock()

        fake_fs = MagicMock()
        fake_fs.compute_features.return_value = feature_df

        captured: dict[str, Any] = {}
        fake_report = SimpleNamespace(
            decision="NO-GO",
            reason="oos",
            n_samples=3,
            features_hash="h1",
            model_cls="RF",
            feature_importance={},
            to_dict=lambda: {"decision": "NO-GO", "features_hash": "h1"},
        )

        def _capture_train(features: pd.DataFrame, close: pd.Series, *a: Any, **k: Any) -> Any:
            captured["columns"] = list(features.columns)
            return fake_report

        fake_pipe = MagicMock()
        fake_pipe.train.side_effect = _capture_train

        with (
            patch("quantflow.data.store.DataStore", return_value=fake_store),
            patch("quantflow.data.feature_store.FeatureStore", return_value=fake_fs),
            patch("quantflow.strategy.ai_training.AITrainingPipeline", return_value=fake_pipe),
            patch("pathlib.Path.mkdir"),
            patch("pathlib.Path.write_text"),
        ):
            result = runner.invoke(app, ["ai", "train", "--symbol", "BTC/USDT"])

        assert result.exit_code == 0, result.output
        # Must call compute_features with resolved_ml ("BTC_USDT"), NOT raw "BTC/USDT"
        assert fake_fs.compute_features.call_args.args[0] == "BTC_USDT"
        # Must strip timestamp/symbol/computed_at/regime_label string columns before sklearn.fit
        assert captured["columns"] == ["close", "rsi_14"]

    def test_status_dynamic_version_and_factor_count(self) -> None:
        result = runner.invoke(app, ["status"])
        assert result.exit_code == 0
        assert "v0.6" not in result.output
        assert f"v{_resolve_package_version()}" in result.output
        assert f"Ready ({len(FACTOR_NAMES)} factors)" in result.output

        # Fallback path when package metadata is not installed
        with patch.object(
            importlib.metadata,
            "version",
            side_effect=importlib.metadata.PackageNotFoundError("quantflow"),
        ):
            assert _resolve_package_version() == __version__

    def test_eval_overlay_and_kol_ingest_do_not_mutate_sys_argv(self) -> None:
        argv_before = list(sys.argv)
        with patch(
            "quantflow.cli.services.btc_overlay_eval.run_btc_overlay_eval", return_value=0
        ) as mock_eval:
            r1 = runner.invoke(app, ["eval-btc-overlay", "--sweep"])
            assert r1.exit_code == 0
            assert mock_eval.call_args.kwargs["sweep"] is True
        assert sys.argv == argv_before

        with patch(
            "quantflow.strategy.kol_signals.cli_service.run_kol_ingest", return_value=0
        ) as mock_kol:
            r2 = runner.invoke(app, ["kol-ingest", "consensus", "--min-sources", "3"])
            assert r2.exit_code == 0
            assert mock_kol.call_args.kwargs["min_sources"] == 3
        assert sys.argv == argv_before
        assert cli_main is not None
