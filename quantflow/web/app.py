"""Aiohttp application for QuantFlow Station."""

from __future__ import annotations

import asyncio
import json
import logging
import os
import secrets
from datetime import UTC, datetime
from importlib import resources
from pathlib import Path
from typing import Any

from aiohttp import web

from quantflow.common.exceptions import DataError, GatewayConnectionError
from quantflow.common.redaction import redact_secrets
from quantflow.web.history import StationHistoryStore
from quantflow.web.multi_tf import MultiTfRequest, multi_tf_analysis
from quantflow.web.rate_limit import RateLimiter, rate_limit_middleware
from quantflow.web.schemas import HumanOverrideRequest, SessionWhatIfRequest
from quantflow.web.security import (
    CSP_NONCE_PLACEHOLDER,
    STATION_TOKEN_ENV,
    _is_loopback_host,
    _station_token,
    build_csp_header,
    security_headers_guard,
)
from quantflow.web.security import (
    same_origin_guard as _same_origin_guard,
)
from quantflow.web.service import (
    DataDownloadRequest,
    DataSourceTagRequest,
    ResearchRequest,
    StationService,
    ValidationRequest,
)
from quantflow.web.session_manager import SessionStartRequest, StationSessionManager

STATIC_PACKAGE = "quantflow.web.static"
STATION_SERVICE_KEY = web.AppKey("station_service", StationService)
SESSION_MANAGER_KEY = web.AppKey("station_session_manager", StationSessionManager)

# ISS-001 (SEC-007): cap request body size. aiohttp defaults to 1 MiB, which is
# far more than any legitimate Station request needs (research/validate params
# are a small dict; the largest payload is workbench state at ~64 KiB). A 256
# KiB ceiling rejects oversized bodies that could be used to starve memory or
# bury a deeply-nested params payload.
MAX_REQUEST_BODY_BYTES = 256 * 1024

logger = logging.getLogger(__name__)

# Auth/CSRF policy now lives in quantflow.web.security (REV-013) so it can be
# audited and tested in isolation and reused by any Station entry point. The
# names below are re-exported for back-compat (tests import the underscored
# forms from this module); the authoritative definitions are in security.py.


def _parse_limit(request: web.Request, default: int = 12, maximum: int = 500) -> int:
    """Parse the ``limit`` query param defensively, clamped to [0, maximum]."""
    raw = request.query.get("limit", str(default))
    try:
        value = int(raw)
    except (TypeError, ValueError) as exc:
        raise web.HTTPBadRequest(
            text='{"error":"invalid limit"}',
            content_type="application/json",
        ) from exc
    if value < 0:
        return 0
    return min(value, maximum)


async def _json_payload(request: web.Request) -> Any:
    """Parse the request body as JSON, raising ValueError for bad bodies.

    REV-019-RT2: bare request.json() leaked json.JSONDecodeError as a 500
    ("Server got itself in trouble") for empty/invalid bodies. Callers
    already map ValueError to a 400 _error_response.
    """
    from aiohttp import web as _web

    try:
        return await request.json()
    except _web.HTTPException:
        # e.g. 413 Payload Too Large — aiohttp's own contract must pass
        # through unchanged (test_request_body_size_cap_rejects_oversized).
        raise
    except Exception as exc:
        raise ValueError("Request body must be valid JSON.") from exc


def _error_response(exc: BaseException, *, status: int = 400) -> web.Response:
    """Build a client-safe 400 response from a service-layer exception.

    ISS-004/ISS-002: service ``ValueError`` echoes user-supplied config paths;
    ``DataError``/``GatewayConnectionError`` may embed internal paths, OKX error
    bodies, or DuckDB text. Redact at this single sink so no secret-shaped
    value (OKX creds, alert tokens, redis URLs) reaches the client. The full
    exception is logged server-side for diagnostics.
    """
    message = redact_secrets(str(exc))
    logger.warning("Station handler error: %s: %s", type(exc).__name__, message)
    return web.json_response({"error": message}, status=status)


def _static_dir() -> Path:
    return Path(str(resources.files(STATIC_PACKAGE)))


def _dist_dir() -> Path:
    """Return the Vite build output directory for the React frontend."""
    return _static_dir() / "dist"


# ISS-036 (CWE-200): internal filesystem paths (parquet_dir, duckdb_path,
# config_path, redis_url) leak the install prefix + user directory to any
# authenticated viewer. They are needed INTERNALLY (data_snapshot and
# monitoring_snapshot consume overview()'s real Path objects for .exists()
# checks), so redaction happens only at the HTTP response boundary here —
# never inside overview()'s dict. Recursive so nested config_summary/storage
# blocks are covered. Booleans derived from the paths (parquet_root_exists,
# duckdb_exists) are a softer indirect leak and kept — they reveal only
# existence, not locations.
_INTERNAL_PATH_FIELDS = frozenset({"parquet_dir", "duckdb_path", "config_path", "redis_url"})


def _redact_paths(value: object) -> object:
    """Strip internal filesystem / connection fields from an API payload.

    Recursively walks dicts and lists, deleting any key in
    ``_INTERNAL_PATH_FIELDS``. Returns a new structure; the input is not
    mutated. Applied at the HTTP boundary so internal service consumers
    still see real values.
    """
    if isinstance(value, dict):
        return {k: _redact_paths(v) for k, v in value.items() if k not in _INTERNAL_PATH_FIELDS}
    if isinstance(value, list | tuple):
        return [_redact_paths(item) for item in value]
    return value


async def _index(_: web.Request) -> web.Response:
    """Serve the React SPA entry point with a fresh per-request CSP nonce.

    Raises HTTPNotFound if the Vite build output is missing — a missing
    dist/ is a deployment accident and should fail loudly.
    """
    dist_index = _dist_dir() / "index.html"
    if dist_index.exists():
        nonce = secrets.token_urlsafe(16)
        html = dist_index.read_text(encoding="utf-8").replace(CSP_NONCE_PLACEHOLDER, nonce)
        return web.Response(
            text=html,
            content_type="text/html",
            charset="utf-8",
            headers={
                "Content-Security-Policy": build_csp_header(nonce),
                "Cache-Control": "no-store",
            },
        )
    raise web.HTTPNotFound()


async def _spa_fallback(request: web.Request) -> web.StreamResponse:
    """Return the React index.html for any non-API, non-asset path (SPA routing).

    REV-019-RT1: unknown /api/* paths used to fall through here and return
    the SPA HTML with status 200 — programmatic clients could not tell a
    typo from a real resource. API prefixes get an explicit JSON 404.
    """
    if request.path.startswith("/api/"):
        # SEC-RV19-006: no path echo — reflected input is an enumeration/log
        # injection surface. Log server-side instead.
        logging.warning("unknown API endpoint requested: %s", request.path)
        return web.json_response({"error": "unknown endpoint"}, status=404)
    return await _index(request)


async def _overview(request: web.Request) -> web.Response:
    service = request.app[STATION_SERVICE_KEY]
    # PERF(P1): parquet scans are CPU/IO bound — keep them off the event loop
    # so control-plane endpoints (kill switch, session) stay responsive.
    overview = await asyncio.to_thread(service.overview)
    return web.json_response(_redact_paths(overview))


async def _strategies(request: web.Request) -> web.Response:
    service = request.app[STATION_SERVICE_KEY]
    strategies = await asyncio.to_thread(service.strategies)
    return web.json_response(_redact_paths(strategies))


async def _multi_tf_analysis(request: web.Request) -> web.Response:
    """PERF-REV015: simultaneous multi-timeframe analysis (up to 24 TFs)."""
    service = request.app[STATION_SERVICE_KEY]
    try:
        # REV-019-RT2: body parsing inside the try — an empty/invalid body is
        # a client error (400), not "Server got itself in trouble" (500).
        payload = await _json_payload(request)
        req = MultiTfRequest(payload)
    except ValueError as e:
        return web.json_response({"error": str(e)}, status=400)
    result = await multi_tf_analysis(service, req)
    return web.json_response(_redact_paths(result))


async def _data_snapshot(request: web.Request) -> web.Response:
    service = request.app[STATION_SERVICE_KEY]
    snapshot = await asyncio.to_thread(service.data_snapshot)
    return web.json_response(_redact_paths(snapshot))


async def _data_download(request: web.Request) -> web.Response:
    service = request.app[STATION_SERVICE_KEY]
    payload = await _json_payload(request)
    try:
        result = await service.download_data(DataDownloadRequest.model_validate(payload))
    except (ValueError, DataError, GatewayConnectionError) as exc:
        return _error_response(exc)
    return web.json_response(_redact_paths(result))


async def _data_seed_demo(request: web.Request) -> web.Response:
    service = request.app[STATION_SERVICE_KEY]
    payload = await _json_payload(request)

    def _seed() -> Any:
        return service.seed_demo_data(DataDownloadRequest.model_validate(payload))

    try:
        result = await asyncio.to_thread(_seed)
    except (ValueError, DataError) as exc:
        return _error_response(exc)
    return web.json_response(_redact_paths(result))


async def _data_tag_source(request: web.Request) -> web.Response:
    service = request.app[STATION_SERVICE_KEY]
    payload = await _json_payload(request)

    def _tag() -> Any:
        return service.tag_data_source(DataSourceTagRequest.model_validate(payload))

    try:
        result = await asyncio.to_thread(_tag)
    except (ValueError, DataError) as exc:
        return _error_response(exc)
    return web.json_response(_redact_paths(result))


async def _research(request: web.Request) -> web.Response:
    service = request.app[STATION_SERVICE_KEY]
    payload = await _json_payload(request)

    def _run_research() -> Any:
        return service.research(ResearchRequest.model_validate(payload))

    try:
        result = await asyncio.to_thread(_run_research)
    except ValueError as exc:
        return _error_response(exc)
    return web.json_response(_redact_paths(result))


async def _research_history(request: web.Request) -> web.Response:
    service = request.app[STATION_SERVICE_KEY]
    limit = _parse_limit(request, default=12)
    items = await asyncio.to_thread(service.research_history, limit=limit)
    return web.json_response({"items": items})


async def _validate(request: web.Request) -> web.Response:
    service = request.app[STATION_SERVICE_KEY]
    payload = await _json_payload(request)

    def _run_validate() -> Any:
        return service.validate(ValidationRequest.model_validate(payload))

    try:
        result = await asyncio.to_thread(_run_validate)
    except ValueError as exc:
        return _error_response(exc)
    return web.json_response(_redact_paths(result))


async def _validation_history(request: web.Request) -> web.Response:
    service = request.app[STATION_SERVICE_KEY]
    limit = _parse_limit(request, default=12)
    items = await asyncio.to_thread(service.validation_history, limit=limit)
    return web.json_response({"items": items})


async def _workbench_state(request: web.Request) -> web.Response:
    service = request.app[STATION_SERVICE_KEY]
    if request.method == "GET":
        state = await asyncio.to_thread(service.workbench_state)
        return web.json_response({"state": state})

    payload = await _json_payload(request)

    def _save() -> Any:
        return service.save_workbench_state(payload)

    try:
        saved = await asyncio.to_thread(_save)
    except ValueError as exc:
        return _error_response(exc)
    return web.json_response({"state": saved})


async def _monitoring(request: web.Request) -> web.Response:
    service = request.app[STATION_SERVICE_KEY]
    manager = request.app[SESSION_MANAGER_KEY]
    session_snapshot = await manager.snapshot()
    session_id = session_snapshot.get("session_id") if isinstance(session_snapshot, dict) else None
    session_history_payload = await manager.session_history(limit=6)
    session_events_payload = await manager.events(limit=24, session_id=session_id)

    def _snapshot() -> dict[str, object]:
        return service.monitoring_snapshot(
            session_snapshot=session_snapshot,
            session_history=session_history_payload.get("items", []),
            session_events=session_events_payload.get("items", []),
        )

    # REV-008: monitoring_snapshot internally re-scans parquet via overview().
    payload = await asyncio.to_thread(_snapshot)
    return web.json_response(_redact_paths(payload))


async def _execution(request: web.Request) -> web.Response:
    service = request.app[STATION_SERVICE_KEY]
    manager = request.app[SESSION_MANAGER_KEY]
    session_snapshot = await manager.snapshot()
    session_id = session_snapshot.get("session_id") if isinstance(session_snapshot, dict) else None
    session_history_payload = await manager.session_history(limit=6)
    session_events_payload = await manager.events(limit=24, session_id=session_id)

    def _snapshot() -> dict[str, object]:
        return service.execution_snapshot(
            session_snapshot=session_snapshot,
            session_history=session_history_payload.get("items", []),
            session_events=session_events_payload.get("items", []),
        )

    # REV-008: execution_snapshot internally re-scans parquet via overview().
    payload = await asyncio.to_thread(_snapshot)
    return web.json_response(_redact_paths(payload))


async def _session_snapshot(request: web.Request) -> web.Response:
    manager = request.app[SESSION_MANAGER_KEY]
    return web.json_response(await manager.snapshot())


async def _session_events(request: web.Request) -> web.Response:
    manager = request.app[SESSION_MANAGER_KEY]
    limit = _parse_limit(request, default=40)
    session_id = request.query.get("session_id")
    return web.json_response(await manager.events(limit=limit, session_id=session_id))


async def _session_history(request: web.Request) -> web.Response:
    manager = request.app[SESSION_MANAGER_KEY]
    limit = _parse_limit(request, default=12)
    return web.json_response(await manager.session_history(limit=limit))


async def _session_start(request: web.Request) -> web.Response:
    service = request.app[STATION_SERVICE_KEY]
    manager = request.app[SESSION_MANAGER_KEY]
    payload = await _json_payload(request)
    try:
        start_req = SessionStartRequest.model_validate(payload)
        session_snapshot = await manager.snapshot()
        what_if_req = SessionWhatIfRequest(
            mode=start_req.mode,
            strategies=list(start_req.strategies),
            symbol=start_req.symbol,
            timeframe=start_req.timeframe,
            capital=start_req.capital,
        )

        def _run_what_if() -> dict[str, Any]:
            return service.what_if_session(
                what_if_req,
                session_snapshot=session_snapshot,
            )

        precheck = await asyncio.to_thread(_run_what_if)
        if not precheck.get("can_proceed", False):
            blocked = [
                str(item.get("message", ""))
                for item in precheck.get("checks", [])
                if item.get("severity") == "block"
            ]
            reason = "; ".join(m for m in blocked if m) or "pre-start what-if check blocked"
            return web.json_response({"error": reason, "what_if": precheck}, status=409)
        result = await manager.start(start_req)
    except (RuntimeError, ValueError) as exc:
        return _error_response(exc)
    return web.json_response(result)


async def _session_stop(request: web.Request) -> web.Response:
    manager = request.app[SESSION_MANAGER_KEY]
    return web.json_response(await manager.stop())


async def _kill_switch(request: web.Request) -> web.Response:
    manager = request.app[SESSION_MANAGER_KEY]
    payload = await _json_payload(request)
    if not isinstance(payload, dict):
        return web.json_response({"error": "payload must be a JSON object"}, status=400)
    reason = str(payload.get("reason", "station_manual_override"))
    # Bound the reason to avoid unbounded JSONL/telemetry growth.
    reason = reason[:256]
    try:
        result = await manager.trigger_kill_switch(reason)
    except RuntimeError as exc:
        return _error_response(exc)
    # W3-PR4: surface partial/failed emergency shutdowns honestly via HTTP
    # status codes (207 Multi-Status / 503 Service Unavailable) instead of
    # masking them behind HTTP 200.
    kill_status = str(result.get("status", "activated")).lower()
    http_status = 200
    if kill_status == "partial":
        http_status = 207
    elif kill_status == "failed":
        http_status = 503
    return web.json_response(result, status=http_status)


async def _session_what_if(request: web.Request) -> web.Response:
    """W3-PR5: pure side-effect-free RiskEngine + live-gate what-if preview."""
    service = request.app[STATION_SERVICE_KEY]
    manager = request.app[SESSION_MANAGER_KEY]
    try:
        payload = await _json_payload(request)
        req = SessionWhatIfRequest.model_validate(payload)
    except ValueError as exc:
        return _error_response(exc)
    session_snapshot = await manager.snapshot()
    try:
        result = await asyncio.to_thread(
            service.what_if_session,
            req,
            session_snapshot=session_snapshot,
        )
    except ValueError as exc:
        return _error_response(exc)
    return web.json_response(result)


async def _session_override(request: web.Request) -> web.Response:
    """W3-PR5: GET status or POST hash-chained human override governance record."""
    service = request.app[STATION_SERVICE_KEY]
    manager = request.app[SESSION_MANAGER_KEY]
    if request.method == "GET":
        summary = await asyncio.to_thread(service.human_override_status)
        return web.json_response(summary)
    try:
        payload = await _json_payload(request)
        req = HumanOverrideRequest.model_validate(payload)
    except ValueError as exc:
        return _error_response(exc)
    operator_id = manager.current_operator_id()
    try:
        result, status = await asyncio.to_thread(
            service.record_human_override,
            req,
            operator_id=operator_id,
        )
    except ValueError as exc:
        return _error_response(exc, status=409)
    return web.json_response(result, status=status)


async def _monitoring_alerts_webhook(request: web.Request) -> web.Response:
    """Receive Alertmanager webhook POST alerts into Station event history & SSE stream."""
    service = request.app[STATION_SERVICE_KEY]
    manager = request.app[SESSION_MANAGER_KEY]
    try:
        payload = await _json_payload(request)
    except ValueError as exc:
        return _error_response(exc)
    alerts = payload.get("alerts")
    if not isinstance(alerts, list):
        return web.json_response({"error": "alerts field must be a list"}, status=400)
    accepted = 0
    for item in alerts:
        if not isinstance(item, dict):
            continue
        labels_raw = item.get("labels")
        labels: dict[str, Any] = labels_raw if isinstance(labels_raw, dict) else {}
        annotations_raw = item.get("annotations")
        annotations: dict[str, Any] = annotations_raw if isinstance(annotations_raw, dict) else {}
        alert_name = str(labels.get("alertname", "alertmanager"))
        severity = str(labels.get("severity", "warning")).lower()
        level = "critical" if severity == "critical" else "warning"
        summary = str(annotations.get("summary") or alert_name)[:256]
        record = service.history_store.append_session_event(
            {
                "session_id": "alertmanager",
                "event_type": "alertmanager",
                "title": alert_name[:128],
                "level": level,
                "message": summary,
                "data": {"status": str(item.get("status", "firing")), "labels": labels},
            }
        )
        manager.publish_stream_event("alertmanager", record)
        accepted += 1
    return web.json_response({"status": "accepted", "accepted": accepted}, status=202)


async def _session_stream(request: web.Request) -> web.StreamResponse:
    """W3-PR5: single-process aiohttp SSE stream for live session updates."""
    manager = request.app[SESSION_MANAGER_KEY]
    max_events_raw = request.query.get("max_events")
    max_events: int | None = None
    if max_events_raw is not None:
        try:
            max_events = max(1, int(max_events_raw))
        except ValueError:
            return web.json_response({"error": "invalid max_events"}, status=400)
    heartbeat_raw = request.query.get("heartbeat_seconds", "15")
    try:
        heartbeat = min(max(float(heartbeat_raw), 0.05), 60.0)
    except ValueError:
        heartbeat = 15.0

    response = web.StreamResponse(
        status=200,
        headers={
            "Content-Type": "text/event-stream",
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )
    await response.prepare(request)
    queue = manager.subscribe_stream()
    sent = 0
    try:
        initial = await manager.snapshot()
        await response.write(
            f"event: snapshot\ndata: {json.dumps(initial, ensure_ascii=False)}\n\n".encode()
        )
        sent += 1
        while max_events is None or sent < max_events:
            try:
                item = await asyncio.wait_for(queue.get(), timeout=heartbeat)
            except TimeoutError:
                ping = f": heartbeat {datetime.now(UTC).isoformat()}\n\n".encode()
                await response.write(ping)
                sent += 1
                continue
            event_name = str(item.get("event", "session_update"))
            frame = (
                f"event: {event_name}\ndata: {json.dumps(item, ensure_ascii=False)}\n\n"
            ).encode()
            await response.write(frame)
            sent += 1
    except (asyncio.CancelledError, ConnectionResetError):
        pass
    finally:
        manager.unsubscribe_stream(queue)
    return response


async def _cleanup(app: web.Application) -> None:
    manager = app[SESSION_MANAGER_KEY]
    await manager.cleanup()


def create_app(
    *,
    service: StationService | None = None,
    session_manager: StationSessionManager | None = None,
    history_store: StationHistoryStore | None = None,
    rate_limiter: RateLimiter | None = None,
) -> web.Application:
    """Create the QuantFlow Station application.

    SECURITY note (REV-006): this constructor is host-agnostic by design so it
    can be exercised in tests without binding a socket. The non-loopback bind
    guard therefore lives at the bind boundary in :func:`run_station` (the only
    entry point that knows the host) — it cannot be checked here because
    ``host`` is not a parameter. Tests construct the app directly and assume a
    loopback/loopback-equivalent threat model; the guard is enforced when the
    server is actually launched.

    ``rate_limiter`` is injectable so tests can drive a tiny bucket to assert
    429 behavior without flooding the production-sized limiter.
    """
    # ISS-001 (SEC-006/007): rate-limit mutation/compute endpoints (per-IP token
    # bucket) and cap request body size, so a flood of /api/research or
    # /api/data/download requests cannot starve the trading event loop or be
    # used as a memory-amplification vector. Order matters: rate_limit runs
    # before same_origin_guard so an over-limit client is rejected cheapest.
    app = web.Application(
        middlewares=[
            # SEC-REV010-4: hardening headers first (cheapest, applies to all).
            security_headers_guard,
            rate_limit_middleware(rate_limiter),
            _same_origin_guard,
        ],
        client_max_size=MAX_REQUEST_BODY_BYTES,
    )
    # REV-012: history_store is now an explicit parameter rather than reached
    # out of session_manager._history_store (a private attribute). The private
    # getattr fallback is gone; callers pass history_store explicitly, and the
    # service/session_manager both expose it as a public field/param.
    resolved_store = history_store or StationHistoryStore()
    app[STATION_SERVICE_KEY] = service or StationService(history_store=resolved_store)
    app[SESSION_MANAGER_KEY] = session_manager or StationSessionManager(
        history_store=resolved_store
    )
    app.router.add_get("/", _index)
    app.router.add_get("/api/overview", _overview)
    app.router.add_get("/api/strategies", _strategies)
    app.router.add_get("/api/data", _data_snapshot)
    app.router.add_post("/api/analysis/multi-tf", _multi_tf_analysis)
    app.router.add_post("/api/data/download", _data_download)
    app.router.add_post("/api/data/seed-demo", _data_seed_demo)
    app.router.add_post("/api/data/tag-source", _data_tag_source)
    app.router.add_post("/api/research", _research)
    app.router.add_get("/api/research/history", _research_history)
    app.router.add_post("/api/validate", _validate)
    app.router.add_get("/api/validate/history", _validation_history)
    app.router.add_get("/api/workbench/state", _workbench_state)
    app.router.add_post("/api/workbench/state", _workbench_state)
    app.router.add_get("/api/monitoring", _monitoring)
    app.router.add_post("/api/monitoring/alerts", _monitoring_alerts_webhook)
    app.router.add_get("/api/execution", _execution)
    app.router.add_get("/api/session", _session_snapshot)
    app.router.add_get("/api/session/events", _session_events)
    app.router.add_get("/api/session/history", _session_history)
    app.router.add_post("/api/session/start", _session_start)
    app.router.add_post("/api/session/stop", _session_stop)
    app.router.add_post("/api/session/kill-switch", _kill_switch)
    app.router.add_post("/api/session/what-if", _session_what_if)
    app.router.add_get("/api/session/override", _session_override)
    app.router.add_post("/api/session/override", _session_override)
    app.router.add_get("/api/session/stream", _session_stream)
    # New React frontend (Vite build output) — served from /static/dist/
    dist_dir = _dist_dir()
    if dist_dir.exists():
        app.router.add_static("/static/dist/", dist_dir)
    # Primary static assets (favicon)
    app.router.add_static("/static/", _static_dir())
    # SPA fallback: any non-API path returns index.html for client-side routing
    app.router.add_get("/{path:.*}", _spa_fallback)
    app.on_cleanup.append(_cleanup)
    return app


def run_station(host: str = "127.0.0.1", port: int = 8088) -> None:
    """Run the QuantFlow Station web server.

    SECURITY: if ``host`` is not loopback, a shared-secret token
    (QUANTFLOW_STATION_TOKEN) MUST be set — otherwise the 23 endpoints
    (including live-trading controls) would be exposed to the network with no
    authentication. Refuses to start in that case rather than silently
    exposing live-trading controls.
    """
    if not _is_loopback_host(host) and not _station_token():
        raise RuntimeError(
            f"Refusing to bind Station to non-loopback host {host!r} without "
            f"an auth token. Set the {STATION_TOKEN_ENV} environment variable "
            "to a strong secret before exposing the Station on the network."
        )
    # SEC-REV010-1: install the global log-redaction safety net before serving
    # (structlog processor chain); web started outside the CLI must not write
    # raw exception bodies / alert tokens to logs.
    from quantflow.monitoring.logger import setup_logging

    setup_logging(
        level=os.environ.get("LOG_LEVEL", "INFO").upper(),
        json_format=os.environ.get("LOG_FORMAT", "plain") == "json",
    )
    web.run_app(create_app(), host=host, port=port)
