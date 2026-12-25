"""Deterministic clock, ID providers, and exchange clock-drift utilities (W1-PR1).

Establishes L0 primitives that eliminate nondeterminism in replay/backtest paths
while remaining zero-overhead in live/paper execution:

- ``Clock`` Protocol (``SystemClock``, ``ReplayClock``, ``FrozenClock``)
- ``IdProvider`` Protocol (``UuidIdProvider``, ``DeterministicIdProvider``)
- ``make_client_order_id`` — deterministic OKX-safe (<=32 alphanumeric) ClOrdID
- ``evaluate_clock_drift`` / ``check_exchange_clock_drift`` — lightweight REST
  clock-drift monitor (>500ms warn, >2000ms CANCEL_ONLY) without PTP hardware.
"""

from __future__ import annotations

import hashlib
import time
import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from typing import Protocol, runtime_checkable


@runtime_checkable
class Clock(Protocol):
    """Abstract time source for live, paper, replay, and test execution."""

    def now_s(self) -> float:
        """Current wall-clock epoch seconds."""
        ...

    def now_ms(self) -> int:
        """Current wall-clock epoch milliseconds."""
        ...

    def monotonic_s(self) -> float:
        """Monotonic elapsed seconds (immune to wall-clock jumps)."""
        ...

    def now_utc(self) -> datetime:
        """Current timezone-aware UTC datetime."""
        ...


class SystemClock:
    """Production wall/monotonic clock backed by the OS time module."""

    def now_s(self) -> float:
        return time.time()

    def now_ms(self) -> int:
        return int(time.time() * 1000)

    def monotonic_s(self) -> float:
        return time.monotonic()

    def now_utc(self) -> datetime:
        return datetime.now(UTC)


class ReplayClock:
    """Deterministic event-driven clock anchored to replayed bar timestamps.

    ``advance_to_ms`` is monotonically non-decreasing so out-of-order or
    same-timestamp multi-symbol bars never move simulated time backwards.
    """

    def __init__(self, start_ms: int = 0) -> None:
        initial = int(start_ms)
        self._origin_ms: int = initial
        self._now_ms: int = initial

    def advance_to_ms(self, ts_ms: int) -> None:
        """Advance simulated clock to ``ts_ms`` if greater than current time."""
        target = int(ts_ms)
        if target > self._now_ms:
            self._now_ms = target

    def now_s(self) -> float:
        return self._now_ms / 1000.0

    def now_ms(self) -> int:
        return self._now_ms

    def monotonic_s(self) -> float:
        return (self._now_ms - self._origin_ms) / 1000.0

    def now_utc(self) -> datetime:
        return datetime.fromtimestamp(self._now_ms / 1000.0, tz=UTC)


class FrozenClock:
    """Controllable clock for deterministic unit tests and chaos simulations."""

    def __init__(self, now_ms: int = 0, monotonic_s: float = 0.0) -> None:
        self._now_ms = int(now_ms)
        self._monotonic_s = float(monotonic_s)

    def advance(self, seconds: float) -> None:
        """Advance both wall and monotonic time by ``seconds``."""
        delta_s = float(seconds)
        self._now_ms += round(delta_s * 1000.0)
        self._monotonic_s += delta_s

    def set_ms(self, now_ms: int) -> None:
        """Set wall-clock milliseconds directly."""
        self._now_ms = int(now_ms)

    def now_s(self) -> float:
        return self._now_ms / 1000.0

    def now_ms(self) -> int:
        return self._now_ms

    def monotonic_s(self) -> float:
        return self._monotonic_s

    def now_utc(self) -> datetime:
        return datetime.fromtimestamp(self._now_ms / 1000.0, tz=UTC)


@runtime_checkable
class IdProvider(Protocol):
    """Abstract identifier generator for orders, traces, and reconciliations."""

    def next_id(self, namespace: str = "") -> str:
        """Return a new identifier, optionally scoped by ``namespace``."""
        ...


class UuidIdProvider:
    """Random UUID4-based ID provider for live/paper sessions."""

    def next_id(self, namespace: str = "") -> str:
        token = uuid.uuid4().hex[:12]
        return f"{namespace}-{token}" if namespace else token


class DeterministicIdProvider:
    """Sequential ID provider guaranteeing bit-for-bit reproducible runs."""

    def __init__(self, prefix: str = "det", start: int = 1) -> None:
        self._prefix = prefix
        self._counter = int(start) - 1

    def next_id(self, namespace: str = "") -> str:
        self._counter += 1
        if namespace:
            return f"{namespace}-{self._prefix}-{self._counter:06d}"
        return f"{self._prefix}-{self._counter:06d}"


def make_client_order_id(session_id: str, seq: int, symbol: str, bar_ts_ms: int) -> str:
    """Build a deterministic, OKX-compliant ``clOrdId`` (<=32 alphanumeric chars).

    OKX accepts ``[A-Za-z0-9]{1,32}`` for ``clOrdId``. Hashing the canonical
    tuple ``(session_id, seq, symbol, bar_ts_ms)`` yields a 26-character
    alphanumeric identifier (``qf`` + 24 hex chars) that is unique across
    retries and identical across deterministic replays.
    """
    payload = f"{session_id}|{int(seq)}|{symbol}|{int(bar_ts_ms)}".encode()
    digest = hashlib.sha256(payload).hexdigest()[:24]
    return f"qf{digest}"


class ClockDriftStatus(StrEnum):
    """Severity band for local-vs-exchange clock skew."""

    OK = "ok"
    WARN = "warn"
    CANCEL_ONLY = "cancel_only"


@dataclass(frozen=True, slots=True)
class ClockDriftResult:
    """Snapshot of a single local-vs-exchange clock skew measurement."""

    local_ms: int
    server_ms: int
    drift_ms: float
    status: ClockDriftStatus


def evaluate_clock_drift(
    local_ms: int,
    server_ms: int,
    *,
    warn_ms: float = 500.0,
    cancel_only_ms: float = 2000.0,
) -> ClockDriftResult:
    """Classify local-vs-server clock drift into OK / WARN / CANCEL_ONLY."""
    drift_ms = abs(float(local_ms) - float(server_ms))
    if drift_ms > cancel_only_ms:
        status = ClockDriftStatus.CANCEL_ONLY
    elif drift_ms > warn_ms:
        status = ClockDriftStatus.WARN
    else:
        status = ClockDriftStatus.OK
    return ClockDriftResult(
        local_ms=int(local_ms),
        server_ms=int(server_ms),
        drift_ms=drift_ms,
        status=status,
    )


async def check_exchange_clock_drift(
    fetch_time_fn: Callable[[], Awaitable[int | float]],
    clock: Clock,
    *,
    warn_ms: float = 500.0,
    cancel_only_ms: float = 2000.0,
) -> ClockDriftResult:
    """Measure RTT-adjusted clock skew against an exchange ``fetch_time`` endpoint."""
    before_ms = clock.now_ms()
    raw_server_ts = await fetch_time_fn()
    after_ms = clock.now_ms()
    local_mid_ms = (before_ms + after_ms) // 2
    server_float = float(raw_server_ts)
    server_ms = round(server_float * 1000.0) if server_float < 1e11 else round(server_float)
    return evaluate_clock_drift(
        local_ms=local_mid_ms,
        server_ms=server_ms,
        warn_ms=warn_ms,
        cancel_only_ms=cancel_only_ms,
    )


__all__ = [
    "Clock",
    "ClockDriftResult",
    "ClockDriftStatus",
    "DeterministicIdProvider",
    "FrozenClock",
    "IdProvider",
    "ReplayClock",
    "SystemClock",
    "UuidIdProvider",
    "check_exchange_clock_drift",
    "evaluate_clock_drift",
    "make_client_order_id",
]
