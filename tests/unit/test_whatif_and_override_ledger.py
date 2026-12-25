"""W3-PR5 regression tests:
1. RiskEngine.dry_run_check is strictly side-effect-free (zero monitoring emissions,
   zero VaR cache mutation) and enforces 8%/15% human override governance.
2. Hash-chained append-only human_overrides ledger: genesis chain, rolling 8%/15%
   NORMAL/LIMIT/BLOCK classification, tamper detection (modified/corrupt/deleted lines).
3. POST /api/session/what-if blocks unpromoted AI/ML strategies in live mode, flags
   position_limit breaches, and honors override governance + chain integrity.
4. POST/GET /api/session/override enforces HTTP 409 on non-emergency overrides in BLOCK
   state while permitting emergency overrides and updating Prometheus metrics.
5. GET /api/session/stream single-process SSE framing, heartbeat, event fan-out,
   drop-oldest overflow, Bearer auth protection, and subscriber cleanup.
6. monitoring_snapshot lifts alerts[:6] truncation so critical/actionable alerts are
   never evicted by low-priority Docker/data/Prometheus notices.
"""

from __future__ import annotations

import asyncio
import json
import math
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from aiohttp.test_utils import TestClient, TestServer

from quantflow.common.config import RiskConfig
from quantflow.common.models import Direction, Portfolio, Signal
from quantflow.common.monitoring_sink import NullMonitoringSink
from quantflow.monitoring.metrics import HUMAN_OVERRIDE_RATE, HUMAN_OVERRIDES_TOTAL
from quantflow.monitoring.sink import DefaultMonitoringSink
from quantflow.signal.risk_engine import RiskEngine, classify_override_governance
from quantflow.web.app import create_app
from quantflow.web.history import GENESIS_OVERRIDE_HASH, StationHistoryStore
from quantflow.web.rate_limit import RateLimiter
from quantflow.web.schemas import SessionWhatIfRequest
from quantflow.web.service import StationService
from quantflow.web.session_manager import StationSessionManager


def _make_signal(
    *,
    symbol: str = "BTC/USDT",
    direction: Direction = Direction.LONG,
    price: float = 100.0,
    strength: float = 0.5,
) -> Signal:
    return Signal(
        timestamp=int(datetime.now(UTC).timestamp() * 1000),
        symbol=symbol,
        direction=direction,
        strength=strength,
        strategy_id="trend_following",
        price=price,
    )


def test_classify_override_governance_thresholds() -> None:
    """Thresholds only engage at n>=20: <=8% NORMAL, (8%, 15%] LIMIT, >15% BLOCK."""
    assert classify_override_governance(0.50, 19) == "NORMAL"
    assert classify_override_governance(0.08, 20) == "NORMAL"
    assert classify_override_governance(0.081, 20) == "LIMIT"
    assert classify_override_governance(0.15, 20) == "LIMIT"
    assert classify_override_governance(0.151, 20) == "BLOCK"


def test_risk_engine_dry_run_check_is_pure_and_side_effect_free() -> None:
    """dry_run_check emits ZERO monitoring events and leaves VaR cache untouched."""
    sink = MagicMock()
    engine = RiskEngine(RiskConfig(cvar_limit=-0.05), monitoring_sink=sink)
    for _ in range(35):
        engine.add_return(-0.08)
    assert engine._var_cache_len == -1

    portfolio = Portfolio(cash=10000.0)
    # Non-finite signal fails in dry_run without calling sink.
    bad = engine.dry_run_check(_make_signal(price=float("nan")), portfolio)
    assert bad.passed is False
    assert bad.reason == "non_finite_signal"
    sink.record_risk_event.assert_not_called()

    # VaR breach fails in dry_run, restores _var_cache_len to -1, and emits zero events.
    breach = engine.dry_run_check(_make_signal(), portfolio)
    assert breach.passed is False
    assert breach.reason == "var_breach"
    assert engine._var_cache_len == -1
    sink.record_risk_event.assert_not_called()

    # Clean engine passes dry_run cleanly.
    clean_engine = RiskEngine(RiskConfig(), monitoring_sink=sink)
    ok = clean_engine.dry_run_check(_make_signal(), portfolio)
    assert ok.passed is True
    sink.record_risk_event.assert_not_called()


def test_risk_engine_override_rate_governance_blocks_entries_but_allows_exits() -> None:
    """Override rate >15% (n>=20) blocks LONG/SHORT entries but permits FLAT exits."""
    portfolio = Portfolio(cash=10000.0)

    blocked_engine = RiskEngine(RiskConfig(), override_rate_provider=lambda: (0.20, 25))
    entry_res = blocked_engine.check(_make_signal(direction=Direction.LONG), portfolio)
    assert entry_res.passed is False
    assert entry_res.reason == "human_override_rate_blocked"

    exit_res = blocked_engine.check(_make_signal(direction=Direction.FLAT), portfolio)
    assert exit_res.passed is True

    limit_engine = RiskEngine(RiskConfig(), override_rate_provider=lambda: (0.10, 25))
    assert limit_engine.check(_make_signal(direction=Direction.LONG), portfolio).passed is True

    nan_engine = RiskEngine(RiskConfig(), override_rate_provider=lambda: (math.nan, 25))
    nan_res = nan_engine.check(_make_signal(direction=Direction.LONG), portfolio)
    assert nan_res.passed is False
    assert nan_res.reason == "override_rate_non_finite"


def test_override_metrics_and_sinks() -> None:
    """NullMonitoringSink and DefaultMonitoringSink both support record_human_override."""
    NullMonitoringSink().record_human_override(
        decision="overridden", override_rate=0.05, governance_state="NORMAL"
    )
    sink = DefaultMonitoringSink()
    before = HUMAN_OVERRIDES_TOTAL.labels(
        decision="overridden", governance_state="LIMIT"
    )._value.get()
    sink.record_human_override(decision="overridden", override_rate=0.12, governance_state="LIMIT")
    after = HUMAN_OVERRIDES_TOTAL.labels(
        decision="overridden", governance_state="LIMIT"
    )._value.get()
    assert after == before + 1.0
    assert HUMAN_OVERRIDE_RATE._value.get() == pytest.approx(0.12)
    # Non-finite override rate does not poison Gauge.
    sink.record_human_override(
        decision="approved", override_rate=math.nan, governance_state="NORMAL"
    )
    assert HUMAN_OVERRIDE_RATE._value.get() == pytest.approx(0.12)


def test_human_override_hash_chain_and_tamper_detection(tmp_path: Path) -> None:
    """Append-only SHA-256 chain links every entry and detects any tampering."""
    store = StationHistoryStore(base_dir=tmp_path)
    empty_summary = store.human_override_summary()
    assert empty_summary["entry_hash"] == GENESIS_OVERRIDE_HASH
    assert empty_summary["chain_valid"] is True
    assert empty_summary["governance_state"] == "NORMAL"

    first = store.append_human_override(
        decision="approved",
        strategy_id="trend_following",
        symbol="BTC/USDT",
        reason="verified signal",
    )
    assert first["prev_hash"] == GENESIS_OVERRIDE_HASH
    assert first["chain_valid"] is True

    second = store.append_human_override(
        decision="overridden",
        strategy_id="trend_following",
        symbol="BTC/USDT",
        reason="manual sizing trim",
    )
    assert second["prev_hash"] == first["entry_hash"]
    assert len(store.list_human_overrides(limit=10)) == 2
    valid, records = store.verify_human_override_chain()
    assert valid is True
    assert len(records) == 2

    # 1. Tamper entry content -> verify_human_override_chain returns False.
    ledger_path = tmp_path / "human_overrides.jsonl"
    raw_lines = ledger_path.read_text(encoding="utf-8").splitlines()
    tampered = json.loads(raw_lines[0])
    tampered["reason"] = "tampered reason"
    ledger_path.write_text(
        "\n".join([json.dumps(tampered, sort_keys=True), raw_lines[1]]) + "\n",
        encoding="utf-8",
    )
    valid_after_tamper, _ = store.verify_human_override_chain()
    assert valid_after_tamper is False

    # 2. Broken prev_hash link -> returns False.
    bad_prev = json.loads(raw_lines[1])
    bad_prev["prev_hash"] = "wrong-prev"
    ledger_path.write_text(
        "\n".join([raw_lines[0], json.dumps(bad_prev, sort_keys=True)]) + "\n",
        encoding="utf-8",
    )
    assert store.verify_human_override_chain()[0] is False

    # 3. Non-dict JSON line -> returns False.
    ledger_path.write_text("[1, 2, 3]\n", encoding="utf-8")
    assert store.verify_human_override_chain()[0] is False

    # 4. Corrupt JSON line -> returns False (with blank lines tolerated).
    ledger_path.write_text("\nnot-valid-json\n", encoding="utf-8")
    assert store.verify_human_override_chain()[0] is False


@pytest.mark.asyncio
async def test_what_if_and_override_endpoints_governance(tmp_path: Path) -> None:
    """what-if blocks unpromoted AI strategies in live mode; override enforces 409 on BLOCK."""
    store = StationHistoryStore(base_dir=tmp_path)
    service = StationService(history_store=store)
    manager = StationSessionManager(history_store=store)
    app = create_app(
        service=service,
        session_manager=manager,
        rate_limiter=RateLimiter(capacity=100.0, refill_per_sec=100.0),
    )

    async with TestClient(TestServer(app)) as client:
        # 1. what-if passes for non-AI paper/live with valid notional.
        resp_ok = await client.post(
            "/api/session/what-if",
            json={
                "mode": "live",
                "strategies": ["trend_following"],
                "symbol": "BTC/USDT",
                "capital": 10000.0,
                "order_notional": 1000.0,
            },
        )
        assert resp_ok.status == 200
        data_ok = await resp_ok.json()
        assert data_ok["can_proceed"] is True
        assert data_ok["ai_live_blocked"] is False
        assert data_ok["risk_passed"] is True

        # 2. what-if blocks unpromoted AI strategy in live mode.
        resp_ai = await client.post(
            "/api/session/what-if",
            json={
                "mode": "live",
                "strategies": ["ai_factor_strategy"],
                "symbol": "BTC/USDT",
                "capital": 10000.0,
                "order_notional": 1000.0,
            },
        )
        assert resp_ai.status == 200
        data_ai = await resp_ai.json()
        assert data_ai["can_proceed"] is False
        assert data_ai["ai_live_blocked"] is True
        assert data_ai["blocked_strategies"] == ["ai_factor_strategy"]

        # 3. what-if blocks excessive order_notional (> position_limit_pct).
        resp_big = await client.post(
            "/api/session/what-if",
            json={
                "mode": "paper",
                "strategies": ["trend_following"],
                "symbol": "BTC/USDT",
                "capital": 10000.0,
                "order_notional": 9000.0,
            },
        )
        assert resp_big.status == 200
        data_big = await resp_big.json()
        assert data_big["can_proceed"] is False
        assert data_big["risk_passed"] is False
        assert data_big["risk_reason"] == "position_limit"

        # 4. Bad symbol / bad JSON -> HTTP 400.
        resp_bad_sym = await client.post(
            "/api/session/what-if",
            json={"symbol": "../BAD", "capital": 10000.0},
        )
        assert resp_bad_sym.status == 400
        resp_bad_json = await client.post("/api/session/what-if", data="not-json")
        assert resp_bad_json.status == 400

        # 5. Seed 16 approved + 4 overridden -> 20% (>15% BLOCK, n=20).
        for _ in range(16):
            r = await client.post(
                "/api/session/override",
                json={"decision": "approved", "reason": "ok"},
            )
            assert r.status == 200
        for _ in range(4):
            r = await client.post(
                "/api/session/override",
                json={"decision": "overridden", "reason": "trim"},
            )
            assert r.status == 200

        status_resp = await client.get("/api/session/override")
        assert status_resp.status == 200
        status_data = await status_resp.json()
        assert status_data["governance_state"] == "BLOCK"
        assert status_data["sample_count"] == 20
        assert status_data["override_count"] == 4
        assert status_data["chain_valid"] is True

        # Non-emergency override in BLOCK state -> HTTP 409.
        blocked_override = await client.post(
            "/api/session/override",
            json={"decision": "overridden", "reason": "manual fiddle", "emergency": False},
        )
        assert blocked_override.status == 409

        # Emergency override in BLOCK state -> HTTP 200 permitted.
        emerg_override = await client.post(
            "/api/session/override",
            json={"decision": "overridden", "reason": "emergency flatten", "emergency": True},
        )
        assert emerg_override.status == 200

        # Invalid override payload -> HTTP 400.
        bad_override = await client.post("/api/session/override", json={"decision": "invalid"})
        assert bad_override.status == 400


def test_what_if_with_running_session_positions_and_disabled_kill_switch(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Covers running session snapshot position hydration, zero-cash fallback, and live registry check."""
    from quantflow.common.config import load_config
    from quantflow.strategy.model_registry import STATUS_LIVE, STATUS_PAPER, ModelRegistry
    from quantflow.web import service as service_mod

    store = StationHistoryStore(base_dir=tmp_path)
    service = StationService(history_store=store)
    result = service.what_if_session(
        SessionWhatIfRequest(mode="paper", strategies=["trend_following"], capital=10000.0),
        session_snapshot={
            "running": True,
            "portfolio": {"cash": 5000.0},
            "positions": [
                "ignore-non-dict",
                {
                    "symbol": "ETH/USDT",
                    "quantity": 1.0,
                    "entry_price": 2000.0,
                    "current_price": 2500.0,
                },
                {"symbol": "", "quantity": 0.0, "current_price": 0.0},
            ],
        },
    )
    assert result["can_proceed"] is True
    assert result["projected_exposure_ratio"] > 0.25

    # Running snapshot with zero cash falls back to requested capital.
    zero_cash_res = service.what_if_session(
        SessionWhatIfRequest(mode="paper", strategies=["trend_following"], capital=10000.0),
        session_snapshot={"running": True, "portfolio": {"cash": 0.0}, "positions": []},
    )
    assert zero_cash_res["can_proceed"] is True

    # Live mode checks existing ModelRegistry directory for promoted live AI models.
    fake_parquet_dir = tmp_path / "data" / "parquet"
    fake_parquet_dir.mkdir(parents=True, exist_ok=True)
    models_dir = tmp_path / "data" / "models"
    reg = ModelRegistry(models_dir)
    reg._write({"model_id": "ai_factor_strategy", "status": STATUS_LIVE})
    reg._write({"model_id": "ml_ensemble", "status": STATUS_PAPER})

    cfg = load_config(None)
    cfg.data.parquet_dir = str(fake_parquet_dir)
    monkeypatch.setattr(service_mod, "load_config", lambda _p: cfg)

    live_res = service.what_if_session(
        SessionWhatIfRequest(
            mode="live",
            strategies=["ai_factor_strategy", "ml_ensemble"],
            capital=10000.0,
            order_notional=500.0,
        )
    )
    assert live_res["ai_live_blocked"] is True
    assert live_res["blocked_strategies"] == ["ml_ensemble"]

    # Live mode when models registry directory does not exist yet -> fails closed on AI.
    cfg.data.parquet_dir = str(tmp_path / "no_models_root" / "parquet")
    live_no_dir = service.what_if_session(
        SessionWhatIfRequest(
            mode="live",
            strategies=["ai_factor_strategy"],
            capital=10000.0,
            order_notional=500.0,
        )
    )
    assert live_no_dir["ai_live_blocked"] is True
    assert live_no_dir["blocked_strategies"] == ["ai_factor_strategy"]


def test_monitoring_snapshot_lifts_alerts_truncation_and_surfaces_governance(
    tmp_path: Path,
) -> None:
    """Critical session/governance alerts are never evicted by Docker/data/Prometheus notices."""
    store = StationHistoryStore(base_dir=tmp_path)
    # Seed 20 samples with 10% override rate -> LIMIT governance alert.
    for _ in range(18):
        store.append_human_override(
            decision="approved", strategy_id="s1", symbol="BTC/USDT", reason="ok"
        )
    for _ in range(2):
        store.append_human_override(
            decision="overridden", strategy_id="s1", symbol="BTC/USDT", reason="trim"
        )
    service = StationService(history_store=store)
    events = [
        {
            "level": "warning",
            "event_type": "risk",
            "title": f"Warn {i}",
            "message": f"warn msg {i}",
            "created_at": datetime.now(UTC).isoformat(),
        }
        for i in range(8)
    ] + [
        {
            "level": "critical",
            "event_type": "kill_switch",
            "title": "Kill switch activated",
            "message": "P0 critical stop",
            "created_at": datetime.now(UTC).isoformat(),
        }
    ]
    snap = service.monitoring_snapshot(session_events=events)
    actionable = snap["actionable_alerts"]
    # All 8 warnings + 1 critical + 1 governance LIMIT = 10 (> old [:6] cap!)
    assert len(actionable) >= 10
    assert actionable[0]["severity"] == "critical"
    assert actionable[0]["title"] == "Kill switch activated"
    assert any(a["source"] == "governance" for a in actionable)

    # Corrupt override ledger -> critical integrity alert.
    (tmp_path / "human_overrides.jsonl").write_text("corrupted\n", encoding="utf-8")
    snap_corrupt = service.monitoring_snapshot(session_events=[])
    assert any(
        a["source"] == "governance" and a["severity"] == "critical"
        for a in snap_corrupt["actionable_alerts"]
    )


@pytest.mark.asyncio
async def test_session_sse_stream_events_heartbeat_overflow_and_auth(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """GET /api/session/stream delivers snapshot, live events, heartbeat, and cleans up."""
    store = StationHistoryStore(base_dir=tmp_path)
    manager = StationSessionManager(history_store=store)
    app = create_app(service=StationService(history_store=store), session_manager=manager)

    # Verify queue overflow drops oldest without raising, and no-op when empty.
    manager.publish_stream_event("noop", {"ok": True})
    q_tiny = manager.subscribe_stream(maxsize=1)
    manager.publish_stream_event("e1", {"n": 1})
    manager.publish_stream_event("e2", {"n": 2})
    assert q_tiny.get_nowait()["event"] == "e2"
    manager.unsubscribe_stream(q_tiny)

    async with TestClient(TestServer(app)) as client:
        # Invalid max_events -> 400
        bad = await client.get("/api/session/stream?max_events=abc")
        assert bad.status == 400

        # Heartbeat frame when idle (invalid heartbeat_seconds falls back gracefully).
        hb_resp = await client.get("/api/session/stream?max_events=2&heartbeat_seconds=0.05")
        assert hb_resp.status == 200
        assert hb_resp.headers["Content-Type"].startswith("text/event-stream")
        hb_text = await hb_resp.text()
        assert "event: snapshot" in hb_text
        assert ": heartbeat " in hb_text

        # Live event push during active stream.
        async def _push_later() -> None:
            await asyncio.sleep(0.03)
            manager.publish_stream_event("kill_switch", {"reason": "sse_test"})

        push_task = asyncio.create_task(_push_later())
        ev_resp = await client.get("/api/session/stream?max_events=2&heartbeat_seconds=bad")
        ev_text = await ev_resp.text()
        await push_task
        assert "event: snapshot" in ev_text
        assert "event: kill_switch" in ev_text
        assert "sse_test" in ev_text
        # Subscriber cleaned up after disconnect.
        assert len(manager._stream_subscribers) == 0

        # Bearer auth enforced on SSE stream when QUANTFLOW_STATION_TOKEN is set.
        monkeypatch.setenv("QUANTFLOW_STATION_TOKEN", "sse-secret")
        unauth = await client.get("/api/session/stream?max_events=1")
        assert unauth.status == 401
        authed = await client.get(
            "/api/session/stream?max_events=1",
            headers={"Authorization": "Bearer sse-secret"},
        )
        assert authed.status == 200
        await authed.text()

        # Unbounded stream (no max_events) handles client disconnect cleanly.
        monkeypatch.delenv("QUANTFLOW_STATION_TOKEN", raising=False)
        from aiohttp import web as aiohttp_web

        orig_write = aiohttp_web.StreamResponse.write
        calls = {"count": 0}

        async def _write_then_disconnect(
            self_resp: aiohttp_web.StreamResponse, data: bytes
        ) -> None:
            calls["count"] += 1
            if calls["count"] >= 2:
                raise ConnectionResetError("client closed SSE connection")
            await orig_write(self_resp, data)

        monkeypatch.setattr(aiohttp_web.StreamResponse, "write", _write_then_disconnect)
        disc = await client.get("/api/session/stream?heartbeat_seconds=0.05")
        assert disc.status == 200
        await disc.text()
        assert len(manager._stream_subscribers) == 0
