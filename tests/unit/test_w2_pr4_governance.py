"""W2-PR4 governance tests: pragma ratchet (<= 31), 9 removed pragmas, CI/wheel/scripts."""

from __future__ import annotations

import importlib.util
import sys
import tomllib
import zipfile
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from quantflow.common.config import DataConfig
from quantflow.common.exceptions import GatewayConnectionError
from quantflow.data.market_meta_fetcher import MarketMetaFetcher
from quantflow.strategy.kol_signals.chart_ocr import download_attachment, ocr_image
from quantflow.strategy.templates.ai_factor_strategy import AIFactorStrategy
from quantflow.strategy.templates.ml_ensemble import _time_series_splits
from quantflow.strategy.templates.non_ma_signal import NonMaSignalStrategy
from quantflow.strategy.templates.trend_following import TrendFollowingStrategy

REPO_ROOT = Path(__file__).resolve().parents[2]
PRAGMA_RATCHET_LIMIT = 31


def _load_script(name: str, rel_path: str) -> ModuleType:
    path = REPO_ROOT / rel_path
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestPragmaRatchetAndRemovedBranches:
    def test_quantflow_pragma_count_within_ratchet_limit(self) -> None:
        quantflow_dir = REPO_ROOT / "quantflow"
        hits: list[str] = []
        for py_file in sorted(quantflow_dir.rglob("*.py")):
            rel = py_file.relative_to(REPO_ROOT).as_posix()
            for lineno, line in enumerate(py_file.read_text(encoding="utf-8").splitlines(), 1):
                if "# pragma:" in line:
                    hits.append(f"{rel}:{lineno}: {line.strip()}")

        assert len(hits) <= PRAGMA_RATCHET_LIMIT, (
            f"W2-PR4 pragma ratchet exceeded: {len(hits)} > {PRAGMA_RATCHET_LIMIT}\n"
            + "\n".join(hits)
        )

        # None of the 6 cleaned modules may reintroduce `# pragma:`.
        cleaned_modules = (
            "quantflow/data/market_meta_fetcher.py",
            "quantflow/strategy/kol_signals/chart_ocr.py",
            "quantflow/strategy/templates/ai_factor_strategy.py",
            "quantflow/strategy/templates/ml_ensemble.py",
            "quantflow/strategy/templates/non_ma_signal.py",
            "quantflow/strategy/templates/trend_following.py",
        )
        for rel in cleaned_modules:
            text = (REPO_ROOT / rel).read_text(encoding="utf-8")
            assert "# pragma:" not in text, f"Unexpected `# pragma:` left in {rel}"

    @pytest.mark.asyncio
    async def test_market_meta_fetcher_connect_and_disconnect_close_failures(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        # Covers connect() best-effort close exception swallowing + GatewayConnectionError
        bad_exchange = MagicMock()
        bad_exchange.set_sandbox_mode = MagicMock()
        bad_exchange.load_markets = AsyncMock(side_effect=RuntimeError("load failed"))
        bad_exchange.close = AsyncMock(side_effect=RuntimeError("close failed"))
        monkeypatch.setattr("quantflow.data.market_meta_fetcher.ccxt.okx", lambda cfg: bad_exchange)

        fetcher = MarketMetaFetcher(DataConfig(sandbox=True))
        with pytest.raises(GatewayConnectionError, match="load failed"):
            await fetcher.connect()
        bad_exchange.close.assert_awaited_once()

        # Covers disconnect() teardown best-effort close exception swallowing
        owned_exchange = MagicMock()
        owned_exchange.close = AsyncMock(side_effect=RuntimeError("teardown failed"))
        fetcher2 = MarketMetaFetcher(DataConfig())
        fetcher2._exchange = owned_exchange
        fetcher2._owns_exchange = True
        await fetcher2.disconnect()
        assert fetcher2._exchange is None
        owned_exchange.close.assert_awaited_once()

    def test_chart_ocr_download_network_failure_and_tesseract_runtime_error(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        # Covers download_attachment() network exception branch
        monkeypatch.setattr(
            "quantflow.strategy.kol_signals.chart_ocr.validate_outbound_url",
            lambda url, require_https=True: url,
        )
        monkeypatch.setattr(
            "urllib.request.urlopen",
            lambda req, timeout=20.0: (_ for _ in ()).throw(OSError("network unreachable")),
        )
        res = download_attachment(
            "https://cdn.discordapp.com/attachments/1/2/chart.png",
            tmp_path / "dl",
        )
        assert res is None

        # Covers ocr_image() tesseract runtime exception branch
        img_file = tmp_path / "chart.png"
        img_file.write_bytes(b"fake-png-bytes")
        fake_pytesseract = ModuleType("pytesseract")
        fake_pytesseract.image_to_string = lambda _img: (_ for _ in ()).throw(  # type: ignore[attr-defined]
            RuntimeError("tesseract crashed")
        )
        fake_pil = ModuleType("PIL")
        fake_image = SimpleNamespace(open=lambda _p: object())
        fake_pil.Image = fake_image  # type: ignore[attr-defined]
        monkeypatch.setitem(sys.modules, "pytesseract", fake_pytesseract)
        monkeypatch.setitem(sys.modules, "PIL", fake_pil)
        monkeypatch.setitem(sys.modules, "PIL.Image", fake_image)

        text, backend = ocr_image(img_file, backend="tesseract")
        assert (text, backend) == ("", "none")

    def test_ai_factor_strategy_load_model_defensive_exception(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        def _boom(_registry_dir: str) -> object:
            raise RuntimeError("corrupt registry index")

        monkeypatch.setattr("quantflow.strategy.model_registry.ModelRegistry", _boom)
        strat = AIFactorStrategy({"registry_dir": "does/not/matter"})
        strat._load_model()
        assert strat._model is None
        assert strat._model_error == "corrupt registry index"

    def test_ml_ensemble_splits_non_ma_and_trend_pullback_zero_lookback(self) -> None:
        # ml_ensemble _time_series_splits without dead pragma guard
        splits = _time_series_splits(12, max_splits=4)
        assert len(splits) >= 1
        assert all(test.stop > test.start for _, test in splits)

        # non_ma_signal donchian & rsi_thrust branches without pragma guards
        donch = NonMaSignalStrategy(
            {"signal_family": "donchian", "channel_period": 2, "exit_period": 5}
        )
        assert donch._donchian_latest([10.0, 11.0], [10.0, 11.0], [9.0, 10.0], 1) == (False, False)
        assert donch._donchian_latest(
            [10.0, 11.0, 12.0], [10.0, 11.0, 12.0], [9.0, 10.0, 11.0], 2
        ) == (True, False)
        assert donch._donchian_latest(
            [10.0] * 6, [10.0] * 6, [9.5, 9.5, 9.5, 9.5, 9.5, 9.5], 5
        ) == (False, False)

        rsi_strat = NonMaSignalStrategy(
            {"signal_family": "rsi_thrust", "rsi_period": 2, "vol_period": 2}
        )
        assert rsi_strat._rsi_at([100.0, 101.0], 1) is None
        assert rsi_strat._rsi_at([100.0, 101.0, 102.0], 2) == 100.0
        assert rsi_strat._rsi_thrust_latest([100.0, 101.0], [10.0, 10.0], 1) == (False, False)
        ent, ext = rsi_strat._rsi_thrust_latest(
            [100.0, 99.0, 98.0, 105.0],
            [10.0, 10.0, 10.0, 20.0],
            3,
        )
        assert isinstance(ent, bool) and isinstance(ext, bool)

        # trend_following pullback_lookback=0 hits `if not window: return False`
        tf = TrendFollowingStrategy({"entry_structure": "pullback", "pullback_lookback": 0})
        assert (
            tf._structure_ok_latest(
                [100.0, 101.0, 102.0],
                [101.0, 102.0, 103.0],
                [99.0, 100.0, 101.0],
                last_idx=2,
                fast_ma=101.0,
                trend_up=True,
            )
            is False
        )


class TestW2PR4GovernanceContracts:
    def test_pyproject_coverage_and_wheel_frontend_artifacts(self) -> None:
        data = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        assert data["tool"]["coverage"]["run"]["branch"] is True
        assert data["tool"]["coverage"]["report"]["fail_under"] == 100
        artifacts = data["tool"]["hatch"]["build"]["targets"]["wheel"]["artifacts"]
        assert "quantflow/web/static/dist/**" in artifacts

    def test_check_env_removes_legacy_vectorbt_and_redis(self) -> None:
        text = (REPO_ROOT / "scripts" / "check_env.py").read_text(encoding="utf-8")
        assert "vectorbt" not in text
        assert '"redis"' not in text

    def test_repo_root_cleaned_and_scripts_classified(self) -> None:
        assert not (REPO_ROOT / "normalize-dry6.json").exists()
        assert not (REPO_ROOT / "no").exists()
        research_files = list((REPO_ROOT / "scripts" / "research").glob("*.py"))
        archive_files = [p for p in (REPO_ROOT / "scripts" / "archive").iterdir() if p.is_file()]
        assert len(research_files) == 12
        assert len(archive_files) == 33

    def test_build_release_verifies_frontend_dist_in_wheel(self, tmp_path: Path) -> None:
        mod = _load_script("build_release", "scripts/build_release.py")

        good_whl = tmp_path / "quantflow-0.11.2-py3-none-any.whl"
        with zipfile.ZipFile(good_whl, "w") as zf:
            zf.writestr("quantflow/web/static/dist/index.html", "<!doctype html>")
        mod.verify_wheel_contains_frontend(good_whl)

        bad_whl = tmp_path / "quantflow-bad.whl"
        with zipfile.ZipFile(bad_whl, "w") as zf:
            zf.writestr("quantflow/__init__.py", '__version__ = "0.11.2"\n')
        with pytest.raises(RuntimeError, match="missing required Station frontend asset"):
            mod.verify_wheel_contains_frontend(bad_whl)

        with pytest.raises(FileNotFoundError, match="Missing wheel artifact"):
            mod.verify_wheel_contains_frontend(tmp_path / "missing.whl")

    def test_ci_release_and_dockerfile_wire_frontend_wheel_and_pragma_gates(self) -> None:
        ci = (REPO_ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        rel = (REPO_ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
        df = (REPO_ROOT / "docker" / "Dockerfile").read_text(encoding="utf-8")

        for wf in (ci, rel):
            assert "actions/setup-node@" in wf
            assert "npm ci" in wf
            assert "npm run lint" in wf
            assert "npm test" in wf
            assert "npm run build" in wf
            assert "pragma count=" in wf
            assert "index.html" in wf
            assert "quantflow --help" in wf

        assert "AS frontend-builder" in df
        assert "COPY --from=frontend-builder" in df
        assert "quantflow/web/static/dist" in df

    def test_station_monitoring_health_accent_to_warning_transitions(self) -> None:
        """Deterministic branch coverage for StationService._monitoring_health warning transitions."""
        from quantflow.web.service import StationService

        svc = StationService.__new__(StationService)
        base_overview = {"data": {"mode": "market"}, "docker_available": True}
        live_idle: dict[str, object] = {"running": False}
        ok_prom = {"status_kind": "running", "started_in_process": False}

        # 1) external_unavailable + started_in_process
        r1 = svc._monitoring_health(
            base_overview,
            [],
            [],
            live_idle,
            [],
            1,
            {"status_kind": "external_unavailable", "started_in_process": True},
        )
        assert r1["health_tone"] == "warning"

        # 2) registry_only
        r2 = svc._monitoring_health(
            base_overview,
            [],
            [],
            live_idle,
            [],
            1,
            {"status_kind": "registry_only", "started_in_process": True},
        )
        assert r2["health_tone"] == "warning"

        # 3) warning_events
        r3 = svc._monitoring_health(
            base_overview, [], [{"level": "warning"}], live_idle, [], 1, ok_prom
        )
        assert r3["health_tone"] == "warning"

        # 4) services present but reachable_total == 0
        r4 = svc._monitoring_health(
            base_overview, [], [], live_idle, [{"name": "prometheus"}], 0, ok_prom
        )
        assert r4["health_tone"] == "warning"

        # 5) docker_available == False
        r5 = svc._monitoring_health(
            {"data": {"mode": "market"}, "docker_available": False},
            [],
            [],
            live_idle,
            [],
            1,
            ok_prom,
        )
        assert r5["health_tone"] == "warning"
