"""Contract & regression tests for W3-PR2 (Pydantic -> OpenAPI -> TS & drift fixes)."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

import pandas as pd
import pytest
from aiohttp.test_utils import TestClient, TestServer
from pydantic import ValidationError

from quantflow.web.app import create_app
from quantflow.web.multi_tf import MultiTfRequest, _analyze_symbol_frames
from quantflow.web.schemas import (
    STATION_API_OPERATIONS,
    DataSourceTagRequest,
    ExecutionSnapshotResponse,
    HumanOverrideRequest,
    KillSwitchResponse,
    OverviewResponse,
    ResearchResponse,
    SessionSnapshotResponse,
    SessionStartRequest,
    SessionWhatIfRequest,
    StrategySummary,
    ValidationRequest,
    ValidationResponse,
    build_station_openapi_schema,
)
from quantflow.web.service import StationService
from quantflow.web.session_manager import StationSessionManager


def _load_export_script() -> Any:
    script_path = Path(__file__).resolve().parents[2] / "scripts" / "export_station_openapi.py"
    spec = importlib.util.spec_from_file_location("export_station_openapi", script_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestStationOpenApiContract:
    def test_openapi_schema_and_exporter_check(self, tmp_path: Path) -> None:
        doc = build_station_openapi_schema()
        assert doc["openapi"] == "3.1.0"
        schemas = doc["components"]["schemas"]
        assert "ExecutionSummaryPayload" in schemas
        assert "ResearchResponse" in schemas
        assert "ValidationResponse" in schemas
        assert "KillSwitchResponse" in schemas
        assert "SessionWhatIfResponse" in schemas
        assert "HumanOverrideResponse" in schemas
        for _method, path, _op_id, _req, _resp, _is_list in STATION_API_OPERATIONS:
            assert path in doc["paths"]

        exporter = _load_export_script()
        # Missing files -> exit 1
        assert exporter.export_contracts(output_dir=tmp_path, check=True) == 1
        # Write fresh -> check passes
        assert exporter.export_contracts(output_dir=tmp_path, check=False) == 0
        assert exporter.export_contracts(output_dir=tmp_path, check=True) == 0
        # Tamper TS -> check fails
        ts_path = tmp_path / exporter.TS_FILENAME
        ts_path.write_text("// drifted\n", encoding="utf-8")
        assert exporter.export_contracts(output_dir=tmp_path, check=True) == 1
        # Real repository files must match generated output
        assert exporter.main(["--check"]) == 0

    def test_request_and_response_schema_invariants(self) -> None:
        # SessionStartRequest keeps BTC/USDT without mutating "/" to "_" and supports sandbox
        req = SessionStartRequest(mode="sandbox", symbol="BTC/USDT")
        assert req.symbol == "BTC/USDT"
        assert req.mode == "sandbox"
        with pytest.raises(ValidationError):
            SessionStartRequest(mode="invalid")  # type: ignore[arg-type]

        # ValidationRequest accepts dsr & rejects unknown methods
        val_req = ValidationRequest(method="dsr", symbol="BTC/USDT")
        assert val_req.method == "dsr"
        with pytest.raises(ValidationError):
            ValidationRequest(method="bogus")  # type: ignore[arg-type]

        # DataSourceTagRequest expects data_source (not source)
        tag = DataSourceTagRequest(symbol="ETH/USDT", data_source="okx")
        assert tag.data_source == "okx"

        # Forward-compatible PR5 schemas validate cleanly
        wi = SessionWhatIfRequest(mode="live", symbol="BTC/USDT", capital=25000.0)
        assert wi.capital == 25000.0
        ov = HumanOverrideRequest(decision="overridden", reason="manual regime check")
        assert ov.decision == "overridden"
        ks = KillSwitchResponse(status="partial", cancelled_orders=2, errors=["timeout"])
        assert ks.status == "partial"

        # Nested ResearchResponse & ValidationResponse contracts
        r_resp = ResearchResponse.model_validate(
            {
                "request": {"strategy": "trend_following", "symbol": "BTC/USDT"},
                "data_source": "demo",
                "config_summary": {"exchange": "okx"},
                "result": {
                    "strategy_id": "trend_following",
                    "symbol": "BTC/USDT",
                    "initial_capital": 10000.0,
                    "final_capital": 11200.0,
                    "total_return": 0.12,
                    "annual_return": 0.24,
                    "sharpe_ratio": 1.45,
                    "sortino_ratio": 2.1,
                    "calmar_ratio": 1.8,
                    "max_drawdown": -0.06,
                    "win_rate": 0.55,
                    "profit_factor": 1.6,
                    "num_trades": 14,
                    "report_markdown": "# Report",
                },
                "chart": {},
                "signals": {"entries": 14, "exits": 14, "bars": 200},
                "history_record": {"record_id": "r-1"},
            }
        )
        assert r_resp.result.sharpe_ratio == pytest.approx(1.45)

        v_resp = ValidationResponse.model_validate(
            {
                "method": "gate",
                "request": {"strategy": "trend_following", "symbol": "BTC/USDT"},
                "data_source": "demo",
                "result": {"decision": "GO"},
                "signals": {"entries": 10, "exits": 10, "bars": 200},
                "summary": {
                    "method": "gate",
                    "method_label": "GO / NO-GO Gate",
                    "decision": "GO",
                    "outcome_label": "GO",
                    "outcome_tone": "accent",
                    "reason": "all checks passed",
                    "secondary_metrics": [{"label": "DSR", "value": 0.96, "format": "number"}],
                },
                "history_record": {"record_id": "v-1"},
            }
        )
        assert v_resp.summary.decision == "GO"

    def test_multi_tf_validates_and_resolves_symbols(self) -> None:
        req = MultiTfRequest({"symbols": ["BTC/USDT"], "timeframes": ["1h"]})
        assert req.symbols == ["BTC/USDT"]
        with pytest.raises(ValueError, match="Invalid symbol format"):
            MultiTfRequest({"symbols": ["../etc/passwd"], "timeframes": ["1h"]})

        queried: list[str] = []

        class _ResolvingStore:
            def resolve_symbol(self, sym: str) -> str:
                return f"RESOLVED:{sym}"

            def query(
                self,
                symbol: str,
                timeframe: str = "1h",
                start: int | None = None,
                end: int | None = None,
            ) -> pd.DataFrame:
                queried.append(symbol)
                return pd.DataFrame()

        res = _analyze_symbol_frames(_ResolvingStore(), "BTC/USDT", ["1h"], None, None, False)
        assert queried == ["RESOLVED:BTC/USDT"]
        assert res["symbol"] == "BTC/USDT"

    @pytest.mark.asyncio
    async def test_http_strategies_redacts_config_path_and_execution_exposure_fraction(
        self, tmp_path: Path
    ) -> None:
        from quantflow.web.history import StationHistoryStore

        store = StationHistoryStore(base_dir=tmp_path)
        svc = StationService(history_store=store)
        mgr = StationSessionManager(history_store=store)
        app = create_app(service=svc, session_manager=mgr, history_store=store)

        async with TestClient(TestServer(app)) as client:
            resp_strat = await client.get("/api/strategies")
            assert resp_strat.status == 200
            strategies = await resp_strat.json()
            assert len(strategies) > 0
            for item in strategies:
                assert "config_path" not in item
                StrategySummary.model_validate(item)

            resp_ov = await client.get("/api/overview")
            assert resp_ov.status == 200
            ov_payload = await resp_ov.json()
            assert "server_time_utc" in ov_payload
            OverviewResponse.model_validate(ov_payload)

            resp_sess = await client.get("/api/session")
            assert resp_sess.status == 200
            sess_payload = await resp_sess.json()
            assert "server_time_utc" in sess_payload
            SessionSnapshotResponse.model_validate(sess_payload)

        # Verify execution_snapshot emits exposure_pct & exposure_ratio as 0..1 fraction (0.50 -> 50%)
        snap = svc.execution_snapshot(
            session_snapshot={
                "session_id": "s-1",
                "running": True,
                "request": {
                    "mode": "paper",
                    "symbol": "BTC/USDT",
                    "timeframe": "1h",
                    "strategies": ["trend_following"],
                    "interval_seconds": 60,
                    "capital": 10000.0,
                },
                "portfolio": {
                    "equity": 10000.0,
                    "total_value": 10000.0,
                    "cash": 5000.0,
                    "market_value": 5000.0,
                    "drawdown": -0.01,
                },
                "health": {
                    "running": True,
                    "drawdown_ok": True,
                    "open_positions": 1,
                    "pending_orders": 0,
                },
                "kill_switch": {"active": False, "reason": None},
                "positions": [
                    {
                        "symbol": "BTC/USDT",
                        "side": "long",
                        "quantity": 0.1,
                        "entry_price": 50000.0,
                        "current_price": 50000.0,
                        "market_value": 5000.0,
                        "unrealized_pnl": 0.0,
                        "pnl_pct": 0.0,
                    }
                ],
                "open_orders": [],
                "dashboard": {
                    "exposure_pct": 0.50,
                    "exposure_ratio": 0.50,
                    "status_label": "Running",
                    "status_tone": "accent",
                },
                "telemetry": {},
            }
        )
        validated = ExecutionSnapshotResponse.model_validate(snap)
        assert validated.summary.exposure_pct == pytest.approx(0.50)
        assert validated.summary.exposure_ratio == pytest.approx(0.50)
        assert validated.server_time_utc is not None
