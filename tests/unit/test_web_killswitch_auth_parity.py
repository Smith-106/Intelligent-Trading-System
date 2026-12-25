"""W3-PR4 regression tests:
1. KillSwitch endpoint NEVER receives HTTP 429 even when rate limiter is exhausted.
2. KillSwitch maps activated/already_active -> 200, partial -> 207, failed -> 503.
3. Full-endpoint Bearer parity when QUANTFLOW_STATION_TOKEN is configured:
   all /api/* GET and POST endpoints require constant-time Bearer auth, while
   SPA HTML (/) and static assets remain accessible for AuthTokenDialog bootstrap.
"""

from __future__ import annotations

from typing import Any

import pytest
from aiohttp.test_utils import TestClient, TestServer

from quantflow.web.app import create_app
from quantflow.web.history import StationHistoryStore
from quantflow.web.rate_limit import RateLimiter
from quantflow.web.service import StationService
from quantflow.web.session_manager import StationSessionManager


class _StubKillSwitchManager(StationSessionManager):
    """Stub session manager returning controlled KillSwitch outcomes."""

    def __init__(self, payload: dict[str, Any]) -> None:
        super().__init__(history_store=StationHistoryStore())
        self._payload = payload

    async def trigger_kill_switch(self, reason: str) -> dict[str, Any]:
        return {**self._payload, "reason": reason}


@pytest.mark.asyncio
async def test_kill_switch_is_never_rate_limited_under_exhausted_bucket() -> None:
    """Exhausting the rate-limit bucket on /api/workbench/state must NEVER 429 kill-switch."""
    # Exhausted bucket: capacity=1, no refill.
    limiter = RateLimiter(capacity=1.0, refill_per_sec=0.0)
    manager = _StubKillSwitchManager(
        {"status": "activated", "state": "active_complete", "errors": []}
    )
    app = create_app(
        service=StationService(history_store=StationHistoryStore()),
        session_manager=manager,
        rate_limiter=limiter,
    )
    async with TestClient(TestServer(app)) as client:
        r1 = await client.post("/api/workbench/state", json={"theme": "dark"})
        assert r1.status == 200
        r2 = await client.post("/api/workbench/state", json={"theme": "light"})
        assert r2.status == 429

        # Even with 0 tokens left, repeated KillSwitch hits MUST succeed without 429.
        for idx in range(5):
            ks = await client.post(
                "/api/session/kill-switch",
                json={"reason": f"emergency_{idx}"},
            )
            assert ks.status == 200
            data = await ks.json()
            assert data["status"] == "activated"
            assert data["reason"] == f"emergency_{idx}"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("kill_status", "expected_http"),
    [
        ("activated", 200),
        ("already_active", 200),
        ("partial", 207),
        ("failed", 503),
    ],
)
async def test_kill_switch_http_status_semantics(kill_status: str, expected_http: int) -> None:
    """KillSwitch endpoint must surface partial (207) and failed (503) honestly."""
    manager = _StubKillSwitchManager(
        {
            "status": kill_status,
            "state": f"active_{kill_status}",
            "cancelled_orders": [],
            "closed_positions": [],
            "errors": ["exchange timeout"] if kill_status in {"partial", "failed"} else [],
        }
    )
    app = create_app(
        service=StationService(history_store=StationHistoryStore()),
        session_manager=manager,
    )
    async with TestClient(TestServer(app)) as client:
        resp = await client.post("/api/session/kill-switch", json={"reason": "slippage"})
        assert resp.status == expected_http
        body = await resp.json()
        assert body["status"] == kill_status


@pytest.mark.asyncio
async def test_full_endpoint_bearer_auth_parity(monkeypatch: pytest.MonkeyPatch) -> None:
    """When QUANTFLOW_STATION_TOKEN is set, EVERY /api/* GET & POST requires Bearer auth."""
    token = "w3-pr4-super-secret-token"
    monkeypatch.setenv("QUANTFLOW_STATION_TOKEN", token)
    manager = _StubKillSwitchManager({"status": "activated", "errors": []})
    app = create_app(
        service=StationService(history_store=StationHistoryStore()),
        session_manager=manager,
    )
    auth_headers = {"Authorization": f"Bearer {token}"}

    async with TestClient(TestServer(app)) as client:
        # GET /api/* must reject unauthenticated & wrong-token callers.
        for path in ("/api/overview", "/api/strategies", "/api/monitoring", "/api/session"):
            unauth = await client.get(path)
            assert unauth.status == 401
            assert "Bearer" in unauth.headers.get("WWW-Authenticate", "")

            wrong = await client.get(path, headers={"Authorization": "Bearer wrong"})
            assert wrong.status == 401

            ok = await client.get(path, headers=auth_headers)
            assert ok.status == 200

        # POST /api/session/kill-switch still requires Bearer auth when token is set.
        ks_unauth = await client.post("/api/session/kill-switch", json={"reason": "test"})
        assert ks_unauth.status == 401

        ks_ok = await client.post(
            "/api/session/kill-switch",
            json={"reason": "test"},
            headers=auth_headers,
        )
        assert ks_ok.status == 200

        # SPA shell & static assets stay open so browser can render AuthTokenDialog.
        root = await client.get("/")
        assert root.status == 200
