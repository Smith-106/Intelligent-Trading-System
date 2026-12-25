"""Event bus — deterministic, immutable publish-subscribe event system (W1-PR1)."""

from __future__ import annotations

import asyncio
import functools
import inspect
import logging
from collections import defaultdict
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType
from typing import Any, NewType

from quantflow.common.clock import Clock, SystemClock
from quantflow.common.models import (
    EVENT_BAR,
    EVENT_FILL,
    EVENT_ORDER,
    EVENT_RISK,
    EVENT_SIGNAL,
    EVENT_TICK,
)
from quantflow.common.redaction import redact_secrets
from quantflow.common.tracing import get_correlation_id

logger = logging.getLogger(__name__)

CorrelationId = NewType("CorrelationId", str)
ClientOrderId = NewType("ClientOrderId", str)


class EventType(StrEnum):
    """Canonical event types dispatched through the EventBus."""

    BAR = EVENT_BAR
    TICK = EVENT_TICK
    SIGNAL = EVENT_SIGNAL
    ORDER = EVENT_ORDER
    FILL = EVENT_FILL
    RISK = EVENT_RISK


__all__ = [
    "EVENT_BAR",
    "EVENT_FILL",
    "EVENT_ORDER",
    "EVENT_RISK",
    "EVENT_SIGNAL",
    "EVENT_TICK",
    "ClientOrderId",
    "CorrelationId",
    "Event",
    "EventBus",
    "EventType",
]


def _is_async_callable(handler: Callable[[Event], Any]) -> bool:
    """Detect async functions, async bound methods, partials, and async callables."""
    if inspect.iscoroutinefunction(handler):
        return True
    call_method: Any = object.__getattribute__(handler, "__call__")
    return inspect.iscoroutinefunction(call_method)


@dataclass(frozen=True, slots=True)
class Event:
    """Immutable event object passed through the bus.

    Mapping payloads are shallow-frozen into ``MappingProxyType`` so downstream
    subscribers cannot silently mutate shared event data.
    """

    type: str
    data: Any = None
    seq_id: int = 0
    timestamp_ms: int = 0
    correlation_id: str | None = None

    def __post_init__(self) -> None:
        if isinstance(self.data, Mapping) and not isinstance(self.data, MappingProxyType):
            object.__setattr__(self, "data", MappingProxyType(dict(self.data)))

    def __repr__(self) -> str:
        return f"Event({str(self.type)!r})"


@dataclass(frozen=True, slots=True)
class _HandlerRegistration:
    handler: Callable[[Event], Any]
    is_async: bool


class EventBus:
    """Publish-subscribe event bus with sync, async, and deterministic replay modes.

    Key guarantees (W1-PR1):
    - Every published event receives a monotonic ``seq_id``, clock-driven
      ``timestamp_ms``, and active ``correlation_id`` when not already set.
    - Detects async functions AND async callable objects (``async def __call__``).
    - Bounded background task set (``max_pending_tasks``) with redacted
      exception retrieval in ``done_callback`` so tasks never fail silently.
    - ``deterministic_replay=True`` forbids fire-and-forget async scheduling in
      ``publish()``; callers must use ``await publish_async()`` for strict order.
    - ``await drain(timeout)`` cleanly flushes pending background tasks.
    """

    def __init__(
        self,
        *,
        max_pending_tasks: int = 256,
        deterministic_replay: bool = False,
        on_handler_error: Callable[[Event, Exception], None] | None = None,
        clock: Clock | None = None,
    ) -> None:
        self._handlers: dict[str, list[_HandlerRegistration]] = defaultdict(list)
        self._background_tasks: set[asyncio.Task[Any]] = set()
        self._seq_counter: int = 0
        self._max_pending_tasks: int = max(1, int(max_pending_tasks))
        self._deterministic_replay: bool = bool(deterministic_replay)
        self._on_handler_error = on_handler_error
        self._clock: Clock = clock or SystemClock()

    @property
    def deterministic_replay(self) -> bool:
        """Whether fire-and-forget async dispatch in ``publish()`` is forbidden."""
        return self._deterministic_replay

    @property
    def pending_task_count(self) -> int:
        """Number of in-flight background async handler tasks."""
        return len(self._background_tasks)

    def subscribe(
        self,
        event_type: str,
        handler: Callable[[Event], Any],
        *,
        dedup: bool = False,
    ) -> None:
        """Register a handler for an event type."""
        handlers = self._handlers[event_type]
        if dedup and any(reg.handler == handler for reg in handlers):
            return
        handlers.append(_HandlerRegistration(handler=handler, is_async=_is_async_callable(handler)))

    def unsubscribe(self, event_type: str, handler: Callable[[Event], Any]) -> None:
        """Remove a handler for an event type."""
        handlers = self._handlers.get(event_type, [])
        for registered in tuple(
            handlers
        ):  # REV-019-M3: snapshot — handlers may mutate during dispatch
            if registered.handler == handler:
                handlers.remove(registered)
                break

    def _enrich(self, event: Event) -> Event:
        """Attach monotonic sequence number, clock timestamp, and correlation ID."""
        self._seq_counter += 1
        seq_id = event.seq_id if event.seq_id > 0 else self._seq_counter
        timestamp_ms = event.timestamp_ms if event.timestamp_ms > 0 else self._clock.now_ms()
        correlation_id = (
            event.correlation_id if event.correlation_id is not None else get_correlation_id()
        )
        return Event(
            type=event.type,
            data=event.data,
            seq_id=seq_id,
            timestamp_ms=timestamp_ms,
            correlation_id=correlation_id,
        )

    def _report_handler_error(self, event: Event, exc: Exception) -> None:
        logger.error("Event handler error [%s]: %s", event.type, redact_secrets(str(exc)))
        if self._on_handler_error is not None:
            try:
                self._on_handler_error(event, exc)
            except Exception as cb_exc:
                logger.error(
                    "EventBus on_handler_error callback failed: %s",
                    redact_secrets(str(cb_exc)),
                )

    def _on_task_done(self, event: Event, task: asyncio.Task[Any]) -> None:
        self._background_tasks.discard(task)
        if task.cancelled():
            return
        exc = task.exception()
        if exc is not None:
            if isinstance(exc, Exception):
                self._report_handler_error(event, exc)
            else:
                logger.error("Async event handler fatal error [%s]: %s", event.type, exc)

    def publish(self, event: Event) -> None:
        """Publish an event to all registered handlers (sync).

        Async handlers are scheduled as bounded background tasks (unless
        ``deterministic_replay=True``, which raises ``RuntimeError`` to enforce
        ordered ``publish_async``).
        """
        enriched = self._enrich(event)
        handlers = self._handlers.get(enriched.type, [])
        for registered in tuple(
            handlers
        ):  # REV-019-M3: snapshot — handlers may mutate during dispatch
            if registered.is_async:
                if self._deterministic_replay:
                    raise RuntimeError(
                        "EventBus.publish() cannot schedule async handlers in "
                        "deterministic_replay mode; use await publish_async()"
                    )
                if len(self._background_tasks) >= self._max_pending_tasks:
                    logger.warning(
                        "EventBus background task queue full (max=%d) — dropping async event [%s]",
                        self._max_pending_tasks,
                        enriched.type,
                    )
                    continue
                try:
                    loop = asyncio.get_running_loop()
                    task = loop.create_task(registered.handler(enriched))
                    self._background_tasks.add(task)
                    task.add_done_callback(functools.partial(self._on_task_done, enriched))
                except Exception as exc:
                    self._report_handler_error(enriched, exc)
            else:
                try:
                    registered.handler(enriched)
                except Exception as exc:
                    self._report_handler_error(enriched, exc)

    async def publish_async(self, event: Event) -> None:
        """Publish an event, awaiting both sync and async handlers sequentially."""
        enriched = self._enrich(event)
        handlers = self._handlers.get(enriched.type, [])
        for registered in tuple(
            handlers
        ):  # REV-019-M3: snapshot — handlers may mutate during dispatch
            try:
                if registered.is_async:
                    await registered.handler(enriched)
                else:
                    registered.handler(enriched)
            except Exception as exc:
                self._report_handler_error(enriched, exc)

    async def drain(self, timeout: float = 5.0) -> int:
        """Await all pending background tasks up to ``timeout`` seconds.

        Tasks that do not complete before ``timeout`` are cancelled so teardown
        never leaks orphan coroutines. Returns the number of tasks drained.
        """
        if not self._background_tasks:
            return 0
        pending = list(self._background_tasks)
        done, still_pending = await asyncio.wait(pending, timeout=timeout)
        if still_pending:
            logger.warning(
                "EventBus.drain() timed out after %.2fs; cancelling %d pending tasks",
                timeout,
                len(still_pending),
            )
            for task in still_pending:
                task.cancel()
            await asyncio.gather(*still_pending, return_exceptions=True)
        return len(done) + len(still_pending)

    def clear(self) -> None:
        """Remove all handlers and cancel any pending background tasks."""
        for task in list(self._background_tasks):
            if not task.done():
                task.cancel()
        self._background_tasks.clear()
        self._handlers.clear()

    def handler_count(self, event_type: str) -> int:
        """Return number of handlers for an event type."""
        return len(self._handlers.get(event_type, []))
