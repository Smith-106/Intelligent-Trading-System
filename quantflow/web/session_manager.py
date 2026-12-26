"""Background trading-session management for QuantFlow Station."""

from __future__ import annotations

import asyncio
import hashlib
import logging
import os
import secrets
from collections import Counter
from collections.abc import Callable
from contextlib import suppress
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator

from quantflow.common.config import load_config, resolve_config_path_safe
from quantflow.common.event_bus import Event, EventBus
from quantflow.common.models import EVENT_FILL, EVENT_ORDER, EVENT_RISK, EVENT_SIGNAL
from quantflow.common.numeric import safe_number
from quantflow.common.promotion_governance import (
    BlueGreenHandoverPlan,
    HysteresisRollbackPolicy,
)
from quantflow.common.redaction import redact_secrets
from quantflow.common.signal_trust_bridge import translate_signal_event_for_station
from quantflow.common.validators import validate_symbol
from quantflow.monitoring.metrics import update_portfolio_metrics
from quantflow.monitoring.sink import create_default_sink
from quantflow.strategy.catalog import get_strategy_factories
from quantflow.trading.session import TradingSession
from quantflow.web.history import StationHistoryStore
from quantflow.web.security import _station_token

logger = logging.getLogger(__name__)

DEFAULT_CONFIG_PATH = "quantflow/config/default.yaml"
MAX_TELEMETRY_POINTS = 240
MIN_TELEMETRY_INTERVAL_SECONDS = 4
EVENT_SUMMARY_LIMIT = 80
EVENT_FLUSH_INTERVAL_SECONDS = 1.0


def _gateway_config_from_env(mode: str, sandbox: bool) -> dict[str, str | bool]:
    gateway_config: dict[str, str | bool] = {"sandbox": sandbox}
    if mode == "paper":
        return gateway_config

    required = {
        "OKX_API_KEY": "api_key",
        "OKX_SECRET": "secret",
        "OKX_PASSPHRASE": "passphrase",
    }
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        missing_text = ", ".join(missing)
        raise ValueError(f"Missing required environment variables for {mode} mode: {missing_text}")

    for env_name, config_key in required.items():
        gateway_config[config_key] = os.environ[env_name]
    return gateway_config


class SessionStartRequest(BaseModel):
    mode: Literal["paper", "sandbox", "live"] = "paper"
    strategies: list[str] = Field(default_factory=lambda: ["trend_following"])
    symbol: str = "BTC/USDT"
    timeframe: str = "1h"
    # DEF-REV011-D: gt=0 — a zero interval would busy-loop the data loop.
    interval_seconds: int = Field(60, gt=0)
    capital: float = 100000.0
    config_path: str = DEFAULT_CONFIG_PATH

    @field_validator("symbol")
    @classmethod
    def _validate_symbol(cls, value: str) -> str:
        # SEC-REV010-5 + W3-PR2: validate symbol syntax at the web boundary
        # WITHOUT mutating "/" into "_" (CCXT/live loops require "BTC/USDT").
        validate_symbol(value)
        return value


@dataclass
class SessionRuntime:
    session_id: str
    session: TradingSession
    loop_task: asyncio.Task[None]
    request: SessionStartRequest
    started_at: str
    last_error: str | None = None
    # ISS-021 (SEC-021): non-secret operator id for audit/repudiation. None in
    # loopback single-operator mode with no token/operator env set.
    operator_id: str | None = None
    event_handlers: list[tuple[str, Any]] = field(default_factory=list)
    # Buffered event persistence: handlers push dicts here and a background
    # flush task drains them to disk, so the per-bar hot loop does not block
    # on a synchronous file write for every SIGNAL/ORDER/FILL/RISK event.
    pending_events: list[dict[str, Any]] = field(default_factory=list)
    flush_task: asyncio.Task[None] | None = None
    telemetry_points: list[dict[str, Any]] = field(default_factory=list)
    _crash_log_count: int = 0


def _safe_number(value: Any) -> Any:
    """Coerce a value to a JSON-safe number, dropping non-finite floats.

    Delegates to the single source of truth in ``common.numeric.safe_number``
    (odyssey-review ARCH+SEC finding). Previously this inlined a 3-branch
    version (bool/int/float) using ``math.isfinite`` while the sibling
    ``web/service._safe_number`` carried 5 branches incl. ``np.floating`` —
    a ``np.float64`` NaN fell through here to ``json.dumps`` and emitted a
    bare ``NaN`` token into the persisted JSONL audit trail. Both coercers
    now share one NaN/inf policy via the centralized primitive.
    """
    return safe_number(value)


def _redact_secrets(text: str) -> str:
    """Redact secret values from a string (thin wrapper over common.redaction).

    Exception messages and error logs can embed OKX API credentials, alert
    channel tokens (Telegram/LINE), the Station auth token, or Redis URLs
    with passwords. Delegate to the centralized scrubber so the secret set
    has a single source of truth in ``quantflow.common.redaction`` (ISS-002).

    Kept as a module-level name for back-compat (tests import the underscored
    form); new call sites should import ``redact_secrets`` directly.
    """
    return redact_secrets(text)


def _jsonable(value: Any) -> Any:
    """Recursively coerce ``value`` to JSON-safe form (ISS-041).

    Thin wrapper over ``quantflow.common.jsonable.to_jsonable`` so the
    serialization policy has a single owner. The prior 4-branch local copy
    lacked ``np.generic`` / ``pd.Series`` / ``pd.Timestamp`` handling, so a
    pandas value reaching the JSONL persistence path (e.g. a metric that
    was a numpy scalar at construction) leaked as a non-JSON-safe repr.
    """
    from quantflow.common.jsonable import to_jsonable

    return to_jsonable(value)


def _now_utc() -> datetime:
    return datetime.now(UTC)


def _format_duration(total_seconds: int) -> str:
    total_seconds = max(0, total_seconds)
    hours, remainder = divmod(total_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    if hours > 0:
        return f"{hours}h {minutes:02d}m"
    if minutes > 0:
        return f"{minutes}m {seconds:02d}s"
    return f"{seconds}s"


class StationSessionManager:
    """Own the single active web-managed trading session."""

    def __init__(
        self,
        config_path: str = DEFAULT_CONFIG_PATH,
        history_store: StationHistoryStore | None = None,
    ) -> None:
        self._config_path = config_path
        self._history_store = history_store or StationHistoryStore()
        self._runtime: SessionRuntime | None = None
        self._lock = asyncio.Lock()
        # W3-PR5: single-process SSE subscriber fan-out (bounded queues).
        self._stream_subscribers: set[asyncio.Queue[dict[str, Any]]] = set()

    def subscribe_stream(self, *, maxsize: int = 64) -> asyncio.Queue[dict[str, Any]]:
        """Register a bounded queue for single-process SSE event streaming."""
        queue: asyncio.Queue[dict[str, Any]] = asyncio.Queue(maxsize=max(1, maxsize))
        self._stream_subscribers.add(queue)
        return queue

    def unsubscribe_stream(self, queue: asyncio.Queue[dict[str, Any]]) -> None:
        """Remove a disconnected SSE subscriber queue."""
        self._stream_subscribers.discard(queue)

    def publish_stream_event(self, event_type: str, data: dict[str, Any]) -> None:
        """Broadcast an SSE event to all active subscribers without blocking."""
        if not self._stream_subscribers:
            return
        envelope = {
            "event": event_type,
            "data": _jsonable(data),
            "server_time_utc": _now_utc().isoformat(),
        }
        for queue in list(self._stream_subscribers):
            if queue.full():
                with suppress(asyncio.QueueEmpty):
                    queue.get_nowait()
            with suppress(asyncio.QueueFull):
                queue.put_nowait(envelope)

    async def start(self, request: SessionStartRequest) -> dict[str, Any]:
        async with self._lock:
            if self._runtime and not self._runtime.loop_task.done():
                raise RuntimeError("A trading session is already running.")

            config = load_config(
                resolve_config_path_safe(request.config_path or self._config_path),
                cli_overrides={"execution": {"mode": request.mode}},
            )
            # CLAUDE.md mandates live/sandbox mode must have the kill switch
            # enabled. Enforce it at session start rather than only checking
            # for a kill switch object at trigger time.
            if request.mode in ("live", "sandbox") and not config.risk.kill_switch_enabled:
                raise ValueError(f"Kill switch must be enabled for {request.mode} mode.")
            strategy_factories = get_strategy_factories()
            strategies = []
            for strategy_name in request.strategies:
                factory = strategy_factories.get(strategy_name)
                if factory is None:
                    raise ValueError(f"Unknown strategy: {strategy_name}")
                strategies.append(factory(None))

            session_id = self._build_session_id()
            prev_session_id = self._runtime.session_id if self._runtime else "shadow-baseline"
            session = TradingSession(
                config,
                strategies,
                monitoring_sink=create_default_sink(),
                override_rate_provider=self._override_rate_snapshot,
            )
            if hasattr(session, "configure_canary_governance"):
                session.configure_canary_governance(
                    rollback_policy=HysteresisRollbackPolicy(),
                    handover_plan=BlueGreenHandoverPlan(
                        blue_session_id=prev_session_id,
                        green_session_id=session_id,
                        symbol_scope=(request.symbol,),
                        notional_cap_usd=float(request.capital),
                        reconciled_before_cutover=(request.mode != "live"),
                    ),
                )
            session.adjust_capital(request.capital)
            gateway_config = _gateway_config_from_env(
                request.mode,
                sandbox=(request.mode == "sandbox"),
            )
            await session.start(mode=request.mode, gateway_config=gateway_config)

            loop_task = asyncio.create_task(
                session.run_data_loop(
                    symbol=request.symbol,
                    timeframe=request.timeframe,
                    interval_seconds=request.interval_seconds,
                ),
                name="quantflow-station-data-loop",
            )
            runtime = SessionRuntime(
                session_id=session_id,
                session=session,
                loop_task=loop_task,
                request=request,
                started_at=datetime.now(UTC).isoformat(),
                operator_id=self._operator_id(),
            )
            self._attach_event_observers(runtime)
            self._record_lifecycle_event(
                runtime,
                event_type="session_started",
                title="Session started",
                level="info",
                message=(
                    f"{request.mode} {request.symbol} {request.timeframe} "
                    f"with {', '.join(request.strategies)}"
                ),
                data={"operator_id": runtime.operator_id},
            )
            loop_task.add_done_callback(lambda task: self._capture_task_outcome(task, runtime))
            self._runtime = runtime
            snapshot = self._build_snapshot(runtime)
            self._history_store.append_session_snapshot(snapshot)
            return snapshot

    def _capture_task_outcome(self, task: asyncio.Task[None], runtime: SessionRuntime) -> None:
        try:
            task.result()
        except asyncio.CancelledError:
            runtime.last_error = None
        except Exception as exc:
            # Redact values from environment-known secrets (OKX credentials,
            # tokens) before storing/exposing — exception text from gateway /
            # config layers can otherwise leak them into the dashboard and
            # the persisted session_events log.
            runtime.last_error = _redact_secrets(str(exc))
            # REV-024-LOG2: a crashed trading loop previously left ZERO trace
            # in the server log (dashboard/JSONL only). Log it where ops
            # actually look first.
            # REV-025: crash-restart loops must not flood the log with full
            # tracebacks — first 3 get exc_info, repeats degrade to warning.
            crash_count = getattr(runtime, "_crash_log_count", 0) + 1
            runtime._crash_log_count = crash_count
            if crash_count <= 3:
                logger.error(
                    "session data loop crashed (#%d): session_id=%s err=%s",
                    crash_count,
                    runtime.session_id,
                    _redact_secrets(str(exc)),
                    exc_info=exc,
                )
            else:
                logger.warning(
                    "session data loop crashed (repeated #%d): session_id=%s err=%s",
                    crash_count,
                    runtime.session_id,
                    _redact_secrets(str(exc)),
                )
            self._record_lifecycle_event(
                runtime,
                event_type="session_error",
                title="Session error",
                level="error",
                message=_redact_secrets(str(exc)),
                data={"source": "data_loop"},
            )

    async def stop(self) -> dict[str, Any]:
        async with self._lock:
            if self._runtime is None:
                return self._empty_snapshot()

            runtime = self._runtime
            if not runtime.loop_task.done():
                runtime.loop_task.cancel()
                with suppress(asyncio.CancelledError):
                    await runtime.loop_task
            await runtime.session.stop()
            self._record_lifecycle_event(
                runtime,
                event_type="session_stopped",
                title="Session stopped",
                level="info",
                message="Trading session stopped by operator.",
            )
            snapshot = self._build_snapshot(runtime, running_override=False)
            self._history_store.append_session_snapshot(snapshot)
            self._detach_event_observers(runtime)
            # Cancel the background flush task and let it finish draining.
            flush_task = runtime.flush_task
            if flush_task is not None and not flush_task.done():
                flush_task.cancel()
                with suppress(asyncio.CancelledError):
                    await flush_task
            runtime.flush_task = None
            self._runtime = None
            return snapshot

    async def trigger_kill_switch(self, reason: str) -> dict[str, Any]:
        async with self._lock:
            if self._runtime is None:
                raise RuntimeError("No active session kill switch is available.")
            # Route through the session facade rather than touching the L5
            # KillSwitch object directly from the presentation layer.
            result = dict(await self._runtime.session.activate_kill_switch(reason))
            result.setdefault("server_time_utc", _now_utc().isoformat())
            self._record_lifecycle_event(
                self._runtime,
                event_type="kill_switch",
                title="Kill switch activated",
                level="critical",
                message=f"Kill switch activated: {reason}",
                data={"reason": reason, "status": result.get("status", "activated")},
            )
            return result

    async def events(self, limit: int = 40, session_id: str | None = None) -> dict[str, Any]:
        async with self._lock:
            # Flush any buffered events first so callers that publish then
            # immediately query see up-to-date results.
            if self._runtime is not None:
                self._flush_pending_events(self._runtime)
            active_session_id = (
                self._runtime.session_id
                if session_id is None and self._runtime is not None
                else session_id
            )
        return {
            "items": self._history_store.list_session_events(
                limit=limit,
                session_id=active_session_id,
            )
        }

    async def session_history(self, limit: int = 12) -> dict[str, Any]:
        async with self._lock:
            live_session_id = (
                self._runtime.session_id
                if self._runtime is not None and not self._runtime.loop_task.done()
                else None
            )
        items = [
            self._present_session_snapshot(item, live_session_id=live_session_id)
            for item in self._history_store.list_session_snapshots(limit=limit)
        ]
        return {"items": items}

    async def snapshot(self) -> dict[str, Any]:
        # Acquire the lock so concurrent stop()/teardown cannot mutate
        # self._runtime or session internals while we read them. Without this,
        # polling handlers race with stop() and can observe half-torn-down
        # state (wrong positions/equity) or raise mid-snapshot.
        async with self._lock:
            runtime = self._runtime
            if runtime is None:
                return self._empty_snapshot()
            return self._build_snapshot(runtime)

    def _build_snapshot(
        self,
        runtime: SessionRuntime,
        *,
        running_override: bool | None = None,
    ) -> dict[str, Any]:
        captured_at = _now_utc()
        running = running_override
        if running is None:
            running = not runtime.loop_task.done()

        # Drain buffered events so the snapshot's recent_events/event_summary
        # reflect everything published up to this moment.
        self._flush_pending_events(runtime)

        # Pull live state through the session facade instead of reaching into
        # L5 execution.position_manager / order_manager directly.
        state = runtime.session.snapshot_state()
        health = state["health"]
        portfolio = state["portfolio"]
        update_portfolio_metrics(
            total_value=float(portfolio["total_value"]),
            cash=float(portfolio["cash"]),
            drawdown=float(portfolio.get("drawdown", 0.0) or 0.0),
            n_positions=int(portfolio.get("positions", 0) or 0),
        )
        positions = [
            {
                "symbol": position["symbol"],
                "quantity": position["quantity"],
                "side": "long"
                if position["quantity"] > 0
                else "short"
                if position["quantity"] < 0
                else "flat",
                "entry_price": position["entry_price"],
                "current_price": position["current_price"],
                "market_value": position["market_value"],
                "unrealized_pnl": position["unrealized_pnl"],
                "pnl_pct": (
                    position["unrealized_pnl"] / abs(position["entry_price"] * position["quantity"])
                    if position["entry_price"] and position["quantity"]
                    else 0.0
                ),
            }
            for position in state["positions"]
        ]
        open_orders = [
            {
                "order_id": order["order_id"],
                "symbol": order["symbol"],
                "side": order["side"],
                "order_type": order["order_type"],
                "status": order["status"],
                "quantity": order["quantity"],
                "price": order["price"],
                "notional": order["quantity"] * order["price"]
                if order["price"] is not None
                else None,
                "strategy_id": order["strategy_id"],
            }
            for order in state["open_orders"]
        ]
        recent_events = self._history_store.list_session_events(
            limit=40,
            session_id=runtime.session_id,
        )
        kill_switch_state = state["kill_switch"]
        if kill_switch_state is None:
            kill_switch_state = {"active": False, "reason": None}
        snapshot = {
            "session_id": runtime.session_id,
            "running": running and health.get("running", False),
            "started_at": runtime.started_at,
            "updated_at": captured_at.isoformat(),
            "server_time_utc": captured_at.isoformat(),
            # ISS-021: non-secret operator id for audit (who started this session).
            "operator_id": runtime.operator_id,
            "request": runtime.request.model_dump(),
            "health": health,
            "portfolio": portfolio,
            "positions": positions,
            "open_orders": open_orders,
            "kill_switch": kill_switch_state,
            # ISS-002/009: redact at the single snapshot sink. The fallback
            # reads TradingSession.last_error directly (set unredacted in
            # engine.py) — CCXT errors echo apiKey / Redis URLs with creds, so
            # scrub both branches before the snapshot is persisted/exposed.
            "last_error": redact_secrets(
                runtime.last_error or getattr(runtime.session, "last_error", "") or ""
            ),
            "recent_events": recent_events[:12],
        }
        self._record_telemetry_point(runtime, snapshot, captured_at)
        snapshot["telemetry"] = self._telemetry_payload(runtime)
        snapshot["event_summary"] = self._event_summary(recent_events)
        snapshot["dashboard"] = self._dashboard_payload(runtime, snapshot, recent_events)
        return snapshot

    @staticmethod
    def _present_session_snapshot(
        snapshot: dict[str, Any],
        *,
        live_session_id: str | None = None,
    ) -> dict[str, Any]:
        record = dict(snapshot)
        recorded_running = bool(record.get("running"))
        is_live = bool(live_session_id) and record.get("session_id") == live_session_id
        effective_running = recorded_running and is_live

        record["recorded_running"] = recorded_running
        record["is_live"] = is_live
        record["running"] = effective_running

        health = dict(record.get("health") or {})
        if health:
            health["running"] = effective_running
            record["health"] = health

        dashboard = dict(record.get("dashboard") or {})
        if dashboard:
            if not effective_running and dashboard.get("status_label") == "Running":
                dashboard["status_label"] = "Stopped"
            if not effective_running and dashboard.get("status_tone") == "accent":
                dashboard["status_tone"] = "muted"
            record["dashboard"] = dashboard

        return record

    async def cleanup(self) -> None:
        await self.stop()

    @staticmethod
    def _build_session_id() -> str:
        # ISS-022 (SEC-022): use a cryptographically-random, URL-safe suffix
        # (secrets.token_urlsafe) instead of uuid4().hex[:6] (24 bits, enumerable).
        # token_urlsafe(16) yields ~128 bits of entropy — not a credential, but
        # no longer guessable by an attacker scanning session ids. The leading
        # timestamp is kept for operator readability/diagnostics only.
        stamp = datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
        return f"station-{stamp}-{secrets.token_urlsafe(16)}"

    def current_operator_id(self) -> str | None:
        """Return the authenticated non-secret operator identifier for audit records."""
        return self._operator_id()

    def _override_rate_snapshot(self) -> tuple[float, int]:
        """Supply live rolling 30d human-override governance stats to RiskEngine (W3-04)."""
        summary = self._history_store.human_override_summary()
        if not summary["chain_valid"]:
            # Fail-closed into BLOCK (>15%, n>=20) if the audit chain is tampered.
            return 1.0, 20
        return float(summary["override_rate"]), int(summary["sample_count"])

    @staticmethod
    def _operator_id() -> str | None:
        """A non-secret identifier for the operator who started the session.

        ISS-021 (SEC-021): record WHO started a live session for audit/
        repudiation. Derived from QUANTFLOW_OPERATOR_ID if set; otherwise a
        short stable hash of the configured Station token (the token itself is
        never stored — only an 8-char SHA-256 prefix). Returns None when
        neither is configured (loopback, no-token single-operator mode).
        """
        explicit = os.environ.get("QUANTFLOW_OPERATOR_ID", "").strip()
        if explicit:
            return explicit[:64]
        token = _station_token()
        if not token:
            return None
        digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
        return f"token:{digest[:8]}"

    def _attach_event_observers(self, runtime: SessionRuntime) -> None:
        # ISS-20260723-017: read the public ``event_bus`` property instead of
        # poking the private ``_event_bus`` attribute (getattr-default keeps a
        # degraded fallback for any session object that lacks the property).
        event_bus = getattr(runtime.session, "event_bus", None)
        if not isinstance(event_bus, EventBus):
            return

        for event_type in (EVENT_SIGNAL, EVENT_ORDER, EVENT_FILL, EVENT_RISK):
            handler = self._build_event_handler(runtime, event_type)
            event_bus.subscribe(event_type, handler)
            runtime.event_handlers.append((event_type, handler))
        runtime.flush_task = asyncio.create_task(
            self._flush_events(runtime), name="quantflow-station-event-flush"
        )

    def _detach_event_observers(self, runtime: SessionRuntime) -> None:
        # ISS-20260723-017: public ``event_bus`` property (was private _event_bus).
        event_bus = getattr(runtime.session, "event_bus", None)
        if not isinstance(event_bus, EventBus):
            return
        for event_type, handler in runtime.event_handlers:
            event_bus.unsubscribe(event_type, handler)
        runtime.event_handlers.clear()
        # Drain any buffered events before tearing down. The flush_task itself
        # is cancelled by stop() (which is async) to avoid await-in-sync.
        self._flush_pending_events(runtime)

    async def _flush_events(self, runtime: SessionRuntime) -> None:
        """Background drain of buffered session events to disk.

        Keeps the per-bar hot loop off the disk: handlers only append to an
        in-memory list; this task flushes periodically.
        """
        try:
            while True:
                self._flush_pending_events(runtime)
                await asyncio.sleep(EVENT_FLUSH_INTERVAL_SECONDS)
        except asyncio.CancelledError:
            self._flush_pending_events(runtime)
            raise

    def _flush_pending_events(self, runtime: SessionRuntime) -> None:
        if not runtime.pending_events:
            return
        events = runtime.pending_events
        runtime.pending_events = []
        store = self._history_store
        for event in events:
            store.append_session_event(event)

    def _build_event_handler(
        self, runtime: SessionRuntime, event_type: str
    ) -> Callable[[Event], None]:
        def handler(event: Event) -> None:
            payload = _jsonable(event.data or {})
            if event_type == EVENT_SIGNAL:
                # SEAM-QI-06: normalize confidence_lower/confidence_upper and
                # factor_attributions for Station DecisionTrustDrawer.
                payload = translate_signal_event_for_station(payload)
            title, level, message = self._describe_event(event_type, payload)
            # Buffer instead of writing synchronously on the bar loop.
            runtime.pending_events.append(
                {
                    "session_id": runtime.session_id,
                    "event_type": event_type,
                    "title": title,
                    "level": level,
                    "message": message,
                    "data": payload,
                }
            )

        return handler

    def _record_lifecycle_event(
        self,
        runtime: SessionRuntime,
        *,
        event_type: str,
        title: str,
        level: str,
        message: str,
        data: dict[str, Any] | None = None,
    ) -> None:
        record = self._history_store.append_session_event(
            {
                "session_id": runtime.session_id,
                "event_type": event_type,
                "title": title,
                "level": level,
                "message": message,
                "data": _jsonable(data or {}),
            }
        )
        self.publish_stream_event(event_type, record)

    def _empty_snapshot(self) -> dict[str, Any]:
        return {
            "session_id": None,
            "running": False,
            "started_at": None,
            "updated_at": None,
            "server_time_utc": _now_utc().isoformat(),
            "operator_id": None,
            "request": None,
            "health": {
                "running": False,
                "drawdown_ok": True,
                "pending_orders": 0,
                "open_positions": 0,
            },
            "portfolio": {
                "cash": 0.0,
                "market_value": 0.0,
                "equity": 0.0,
                "total_value": 0.0,
                "positions": 0,
                "drawdown": 0.0,
                "peak_equity": 0.0,
            },
            "positions": [],
            "open_orders": [],
            "kill_switch": {"active": False, "reason": None},
            "last_error": None,
            "recent_events": [],
            "telemetry": {
                "labels": [],
                "equity": [],
                "cash": [],
                "market_value": [],
                "drawdown": [],
                "open_positions": [],
                "pending_orders": [],
            },
            "event_summary": {"total": 0, "by_type": {}, "by_level": {}},
            "dashboard": {
                "mode": "paper",
                "symbol": "N/A",
                "timeframe": "N/A",
                "strategies": [],
                "strategy_count": 0,
                "uptime_seconds": 0,
                "uptime_label": "0s",
                "status_label": "Stopped",
                "status_tone": "muted",
                "exposure_pct": 0.0,
                "exposure_ratio": 0.0,
                "gross_exposure_pct": 0.0,
                "gross_exposure_value": 0.0,
                "net_exposure_value": 0.0,
                "recent_event_count": 0,
                "warning_event_count": 0,
                "error_event_count": 0,
                "signal_count": 0,
                "fill_count": 0,
                "risk_count": 0,
                "open_positions": 0,
                "pending_orders": 0,
            },
        }

    def _record_telemetry_point(
        self,
        runtime: SessionRuntime,
        snapshot: dict[str, Any],
        captured_at: datetime,
    ) -> None:
        portfolio = snapshot["portfolio"]
        health = snapshot["health"]
        point = {
            "timestamp": captured_at.isoformat(),
            "running": snapshot["running"],
            "equity": _safe_number(portfolio.get("equity", 0.0)),
            "cash": _safe_number(portfolio.get("cash", 0.0)),
            "market_value": _safe_number(portfolio.get("market_value", 0.0)),
            "drawdown": _safe_number(portfolio.get("drawdown", 0.0)),
            "open_positions": int(health.get("open_positions", len(snapshot["positions"]))),
            "pending_orders": int(health.get("pending_orders", len(snapshot["open_orders"]))),
        }

        if runtime.telemetry_points:
            last_point = runtime.telemetry_points[-1]
            last_at = datetime.fromisoformat(str(last_point["timestamp"]))
            same_state = (
                last_point.get("running") == point["running"]
                and last_point.get("equity") == point["equity"]
                and last_point.get("market_value") == point["market_value"]
                and last_point.get("drawdown") == point["drawdown"]
                and last_point.get("open_positions") == point["open_positions"]
                and last_point.get("pending_orders") == point["pending_orders"]
            )
            if (
                captured_at - last_at
            ).total_seconds() < MIN_TELEMETRY_INTERVAL_SECONDS and same_state:
                runtime.telemetry_points[-1] = point
            else:
                runtime.telemetry_points.append(point)
        else:
            runtime.telemetry_points.append(point)

        if len(runtime.telemetry_points) > MAX_TELEMETRY_POINTS:
            runtime.telemetry_points = runtime.telemetry_points[-MAX_TELEMETRY_POINTS:]

    @staticmethod
    def _telemetry_payload(runtime: SessionRuntime) -> dict[str, list[Any]]:
        points = runtime.telemetry_points[-MAX_TELEMETRY_POINTS:]
        return {
            "labels": [point["timestamp"] for point in points],
            "equity": [point["equity"] for point in points],
            "cash": [point["cash"] for point in points],
            "market_value": [point["market_value"] for point in points],
            "drawdown": [point["drawdown"] for point in points],
            "open_positions": [point["open_positions"] for point in points],
            "pending_orders": [point["pending_orders"] for point in points],
        }

    @staticmethod
    def _event_summary(events: list[dict[str, Any]]) -> dict[str, Any]:
        limited = events[:EVENT_SUMMARY_LIMIT]
        by_type = Counter(str(item.get("event_type", "unknown")) for item in limited)
        by_level = Counter(str(item.get("level", "info")) for item in limited)
        return {
            "total": len(limited),
            "by_type": dict(by_type),
            "by_level": dict(by_level),
        }

    def _dashboard_payload(
        self,
        runtime: SessionRuntime,
        snapshot: dict[str, Any],
        events: list[dict[str, Any]],
    ) -> dict[str, Any]:
        portfolio = snapshot["portfolio"]
        health = snapshot["health"]
        kill_switch = snapshot["kill_switch"]
        event_summary = self._event_summary(events)
        now = _now_utc()
        started_at = datetime.fromisoformat(runtime.started_at)
        uptime_seconds = int((now - started_at).total_seconds())
        equity = float(portfolio.get("equity", 0.0) or 0.0)
        market_value = float(portfolio.get("market_value", 0.0) or 0.0)
        gross_exposure_value = sum(
            abs(float(item.get("market_value", 0.0) or 0.0)) for item in snapshot["positions"]
        )
        exposure_pct = market_value / equity if equity > 0 else 0.0

        status_label = "Stopped"
        status_tone = "muted"
        if kill_switch.get("active"):
            status_label = "Kill Switch"
            status_tone = "danger"
        elif snapshot["last_error"]:
            status_label = "Degraded"
            status_tone = "warning"
        elif snapshot["running"]:
            status_label = "Running"
            status_tone = "accent"

        return {
            "mode": runtime.request.mode,
            "symbol": runtime.request.symbol,
            "timeframe": runtime.request.timeframe,
            "strategies": list(runtime.request.strategies),
            "strategy_count": len(runtime.request.strategies),
            "uptime_seconds": uptime_seconds,
            "uptime_label": _format_duration(uptime_seconds),
            "status_label": status_label,
            "status_tone": status_tone,
            "exposure_pct": exposure_pct,
            "exposure_ratio": exposure_pct,
            "gross_exposure_pct": gross_exposure_value / equity if equity > 0 else 0.0,
            "gross_exposure_value": gross_exposure_value,
            "net_exposure_value": market_value,
            "recent_event_count": event_summary["total"],
            "warning_event_count": event_summary["by_level"].get("warning", 0),
            "error_event_count": event_summary["by_level"].get("error", 0)
            + event_summary["by_level"].get("critical", 0),
            "signal_count": event_summary["by_type"].get(EVENT_SIGNAL, 0),
            "fill_count": event_summary["by_type"].get(EVENT_FILL, 0),
            "risk_count": event_summary["by_type"].get(EVENT_RISK, 0),
            "open_positions": int(health.get("open_positions", len(snapshot["positions"]))),
            "pending_orders": int(health.get("pending_orders", len(snapshot["open_orders"]))),
        }

    @staticmethod
    def _describe_event(event_type: str, payload: dict[str, Any]) -> tuple[str, str, str]:
        if event_type == EVENT_SIGNAL:
            strategy = payload.get("strategy_id", "unknown")
            direction = payload.get("direction", "n/a")
            symbol = payload.get("symbol", "n/a")
            strength = payload.get("strength", "n/a")
            return (
                "Signal generated",
                "info",
                f"{strategy} emitted {direction} on {symbol} (strength={strength}).",
            )
        if event_type == EVENT_ORDER:
            status = str(payload.get("status", "submitted")).lower()
            side = payload.get("side", "n/a")
            symbol = payload.get("symbol", "n/a")
            if status == "filled":
                return (
                    "Order filled",
                    "success",
                    f"{side} order for {symbol} is filled.",
                )
            if status == "rejected":
                return (
                    "Order rejected",
                    "error",
                    f"{side} order for {symbol} is rejected.",
                )
            if status == "cancelled":
                return (
                    "Order cancelled",
                    "warning",
                    f"{side} order for {symbol} is cancelled.",
                )
            return (
                "Order submitted",
                "info",
                f"{side} order for {symbol} is {status}.",
            )
        if event_type == EVENT_FILL:
            return (
                "Order filled",
                "success",
                f"{payload.get('side', 'n/a')} {payload.get('quantity', 'n/a')} "
                f"{payload.get('symbol', 'n/a')} @ {payload.get('price', 'n/a')}.",
            )
        risk_type = payload.get("type", "risk_event")
        return (
            "Risk event",
            "warning",
            f"{risk_type}: {payload.get('reason', 'risk constraint triggered')}.",
        )
