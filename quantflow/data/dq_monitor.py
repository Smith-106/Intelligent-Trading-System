"""Real-time data quality monitor — prevent stale/corrupt data feeds.

G4 / W1-PR2 Implementation:
- Real-time bar validation before publishing (freshness, price continuity, volume)
- Wall-clock + inter-bar freshness via injected ``Clock`` (handles epoch ms & s)
- Zero L1->L6 coupling: ALL telemetry routes through ``MonitoringSink``
  (no ``prometheus_client`` imports anywhere in L1 ``quantflow/data/``)
- Fail-closed funding-rate & open-interest freshness validators
"""

from __future__ import annotations

import logging
import math
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

from quantflow.common.clock import Clock, SystemClock
from quantflow.common.monitoring_sink import MonitoringSink, NullMonitoringSink
from quantflow.data.market_meta_fetcher import FUNDING_MAX_AGE_FACTOR, OI_MAX_AGE_S

logger = logging.getLogger(__name__)


def _to_epoch_seconds(ts: float | int) -> float:
    """Normalize an epoch timestamp (seconds or milliseconds) to float seconds."""
    val = float(ts)
    if abs(val) >= 1e11:
        return val / 1000.0
    return val


@dataclass
class DataQualityScore:
    """Composite data quality score (0-1 scale)."""

    freshness_score: float = 1.0  # 0-1 based on staleness
    continuity_score: float = 1.0  # 0-1 based on gap/spike detection
    anomaly_score: float = 1.0  # 0-1 (inverted) based on volume spike detection
    overall_score: float = 1.0  # weighted average

    def __post_init__(self) -> None:
        """Calculate overall score as weighted average."""
        self.overall_score = (
            self.freshness_score * 0.4 + self.continuity_score * 0.3 + self.anomaly_score * 0.3
        )

    @property
    def is_acceptable(self) -> bool:
        """Check if quality score meets minimum threshold."""
        return self.overall_score >= 0.7


@dataclass
class ValidationResult:
    """Result of bar or meta-feed validation."""

    valid: bool
    violations: list[dict[str, Any]] = field(default_factory=list)
    score: DataQualityScore = field(default_factory=DataQualityScore)
    validated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "valid": self.valid,
            "violations": self.violations,
            "score": {
                "freshness": self.score.freshness_score,
                "continuity": self.score.continuity_score,
                "anomaly": self.score.anomaly_score,
                "overall": self.score.overall_score,
            },
            "validated_at": self.validated_at.isoformat(),
        }


class InMemoryStateStore:
    """In-memory state store for per-symbol DQ tracking."""

    def __init__(self) -> None:
        self._store: dict[str, str] = {}

    async def get(self, key: str) -> str | None:
        """Get value by key (returns None if not found)."""
        return self._store.get(key)

    async def set(self, key: str, value: Any) -> None:
        """Set key-value pair."""
        self._store[key] = str(value)

    def clear(self) -> None:
        """Clear all stored state."""
        self._store.clear()

    @property
    def key_count(self) -> int:
        """Number of keys currently stored."""
        return len(self._store)


class DataQualityMonitor:
    """Real-time data quality monitoring and validation (L1, sink-only metrics)."""

    MAX_STALENESS_SECONDS = 60.0  # 1 minute max staleness
    MAX_FUTURE_DRIFT_SECONDS = 300.0  # Reject timestamps >5 min in the future
    PRICE_SPIKE_THRESHOLD = 0.05  # 5% price change threshold
    VOLUME_MULTIPLIER = 10.0  # 10x average volume threshold
    MIN_QUALITY_SCORE = 0.7  # 70% minimum quality

    def __init__(
        self,
        redis_cache: Any | None = None,
        enable_prometheus: bool = True,
        use_in_memory_fallback: bool = True,
        monitoring_sink: MonitoringSink | None = None,
        *,
        clock: Clock | None = None,
    ) -> None:
        """Initialize data quality monitor.

        ``enable_prometheus`` is retained only for call-site backward
        compatibility; all telemetry is routed through ``monitoring_sink`` so
        L1 ``data/`` never imports ``prometheus_client``.
        """
        self._redis: Any | None = redis_cache
        self._enable_prometheus = bool(enable_prometheus)
        self._use_in_memory_fallback = use_in_memory_fallback
        self._fallback_store = InMemoryStateStore() if use_in_memory_fallback else None
        self._redis_available = redis_cache is not None
        self._degraded_mode = False
        self._sink: MonitoringSink = monitoring_sink or NullMonitoringSink()
        self._clock: Clock = clock or SystemClock()

    def _emit_dq_violation(self, violation_type: str, symbol: str) -> None:
        try:
            self._sink.record_dq_violation(violation_type, symbol)
        except Exception as exc:
            logger.debug("dq sink record_dq_violation failed: %s", exc)

    def _emit_dq_staleness(self, symbol: str, seconds: float) -> None:
        try:
            self._sink.record_dq_staleness(symbol, seconds)
        except Exception as exc:
            logger.debug("dq sink record_dq_staleness failed: %s", exc)

    def _emit_dq_score(self, symbol: str, score: float) -> None:
        try:
            self._sink.record_dq_score(symbol, score)
        except Exception as exc:
            logger.debug("dq sink record_dq_score failed: %s", exc)

    async def validate_bar(self, bar: Any) -> ValidationResult:
        """Validate incoming bar before publishing."""
        violations: list[dict[str, Any]] = []

        # 1. Freshness check (wall clock + inter-bar gap)
        freshness_score = await self._check_freshness(bar)
        if freshness_score < 0.5:
            violations.append(
                {
                    "type": "staleness_exceeded",
                    "symbol": bar.symbol,
                    "severity": "HIGH",
                    "details": {
                        "freshness_score": freshness_score,
                        "threshold": 0.5,
                    },
                }
            )
            self._emit_dq_violation("staleness", bar.symbol)

        # 2. Price continuity check
        continuity_score = await self._check_price_continuity(bar)
        if continuity_score < 0.5:
            violations.append(
                {
                    "type": "price_spike_anomaly",
                    "symbol": bar.symbol,
                    "severity": "MEDIUM",
                    "details": {
                        "continuity_score": continuity_score,
                        "threshold": 0.5,
                    },
                }
            )
            self._emit_dq_violation("price_spike", bar.symbol)

        # 3. Volume sanity check
        anomaly_score = await self._check_volume_anomaly(bar)
        if anomaly_score < 0.5:
            violations.append(
                {
                    "type": "volume_anomaly",
                    "symbol": bar.symbol,
                    "severity": "LOW",
                    "details": {
                        "anomaly_score": anomaly_score,
                        "threshold": 0.5,
                    },
                }
            )
            self._emit_dq_violation("volume_anomaly", bar.symbol)

        score = DataQualityScore(
            freshness_score=freshness_score,
            continuity_score=continuity_score,
            anomaly_score=anomaly_score,
        )
        self._emit_dq_score(bar.symbol, score.overall_score)

        valid = len(violations) == 0 and score.is_acceptable
        result = ValidationResult(
            valid=valid,
            violations=violations,
            score=score,
            validated_at=datetime.fromtimestamp(self._clock.now_s(), tz=UTC),
        )

        if not valid:
            logger.warning(
                "Bar validation failed for %s: %d violations, score=%.2f",
                bar.symbol,
                len(violations),
                score.overall_score,
            )

        return result

    async def _state_get(self, key: str) -> str | None:
        """Get state value with optional external cache + in-memory fallback."""
        if self._redis_available and not self._degraded_mode and self._redis is not None:
            try:
                raw_val = await self._redis.get(key)
                return None if raw_val is None else str(raw_val)
            except Exception as e:
                self._enter_degraded_mode(f"Redis GET failed: {e}")

        if self._fallback_store is not None:
            return await self._fallback_store.get(key)
        return None

    async def _state_set(self, key: str, value: Any) -> None:
        """Set state value with optional external cache + in-memory fallback."""
        if self._redis_available and not self._degraded_mode and self._redis is not None:
            try:
                await self._redis.set(key, value)
                return
            except Exception as e:
                self._enter_degraded_mode(f"Redis SET failed: {e}")

        if self._fallback_store is not None:
            await self._fallback_store.set(key, value)

    def _enter_degraded_mode(self, reason: str) -> None:
        """Switch to degraded (in-memory) mode and log once."""
        if not self._degraded_mode:
            self._degraded_mode = True
            logger.warning(
                "DataQualityMonitor entering DEGRADED MODE (in-memory fallback): %s. "
                "Cross-process state consistency is NOT guaranteed.",
                reason,
            )

    @property
    def is_degraded(self) -> bool:
        """Whether monitor is operating in degraded (in-memory) mode."""
        return self._degraded_mode

    async def _check_freshness(self, bar: Any) -> float:
        """Check wall-clock and inter-bar freshness (seconds, ms/s normalized)."""
        try:
            last_bar_key = f"dq:last_bar:{bar.symbol}"
            last_timestamp = await self._state_get(last_bar_key)

            now_s = self._clock.now_s()
            raw_ts = bar.timestamp if hasattr(bar, "timestamp") else now_s
            current_ts_s = _to_epoch_seconds(raw_ts)
            if not math.isfinite(current_ts_s):
                return 0.0

            # Future timestamp guard (clock skew / lookahead corruption)
            if current_ts_s - now_s > self.MAX_FUTURE_DRIFT_SECONDS:
                self._emit_dq_staleness(bar.symbol, current_ts_s - now_s)
                return 0.0

            wall_age_s = max(0.0, now_s - current_ts_s)
            if last_timestamp is None:
                await self._state_set(last_bar_key, current_ts_s)
                self._emit_dq_staleness(bar.symbol, wall_age_s)
                if wall_age_s <= 0.0:
                    return 1.0
                if wall_age_s <= self.MAX_STALENESS_SECONDS:
                    return 1.0 - (wall_age_s / self.MAX_STALENESS_SECONDS)
                return 0.0

            last_ts_s = _to_epoch_seconds(float(last_timestamp))
            gap_s = max(0.0, current_ts_s - last_ts_s)
            staleness = max(wall_age_s, gap_s)
            self._emit_dq_staleness(bar.symbol, staleness)

            if staleness <= 0.0:
                freshness = 1.0
            elif staleness <= self.MAX_STALENESS_SECONDS:
                freshness = 1.0 - (staleness / self.MAX_STALENESS_SECONDS)
            else:
                freshness = 0.0

            await self._state_set(last_bar_key, current_ts_s)
            return freshness

        except Exception as e:
            logger.error("Freshness check failed: %s", e)
            return 0.5

    async def _check_price_continuity(self, bar: Any) -> float:
        """Check price continuity (spike and non-finite/non-positive guard)."""
        try:
            close_val = float(bar.close)
            if not math.isfinite(close_val) or close_val <= 0.0:
                return 0.0

            last_close_key = f"dq:last_close:{bar.symbol}"
            last_close_raw = await self._state_get(last_close_key)

            if last_close_raw is None:
                await self._state_set(last_close_key, close_val)
                return 1.0

            last_close_val = float(last_close_raw)
            if not math.isfinite(last_close_val) or last_close_val <= 0.0:
                return 0.0

            price_change_pct = abs(close_val - last_close_val) / last_close_val
            await self._state_set(last_close_key, close_val)

            if price_change_pct <= self.PRICE_SPIKE_THRESHOLD:
                return 1.0
            if price_change_pct <= self.PRICE_SPIKE_THRESHOLD * 2:
                return 1.0 - (
                    (price_change_pct - self.PRICE_SPIKE_THRESHOLD) / self.PRICE_SPIKE_THRESHOLD
                )
            return 0.0

        except Exception as e:
            logger.error("Price continuity check failed: %s", e)
            return 0.5

    async def _check_volume_anomaly(self, bar: Any) -> float:
        """Check volume anomaly (unusual volume and non-finite/negative guard)."""
        try:
            vol_val = float(bar.volume)
            if not math.isfinite(vol_val) or vol_val < 0.0:
                return 0.0

            avg_volume_key = f"dq:avg_volume:{bar.symbol}"
            avg_volume_raw = await self._state_get(avg_volume_key)

            if avg_volume_raw is None:
                await self._state_set(avg_volume_key, vol_val)
                return 1.0

            avg_volume_val = float(avg_volume_raw)
            if avg_volume_val == 0.0:
                return 1.0 if vol_val == 0.0 else 0.0

            volume_ratio = vol_val / avg_volume_val
            alpha = 0.05
            new_avg = avg_volume_val * (1.0 - alpha) + vol_val * alpha
            await self._state_set(avg_volume_key, new_avg)

            if volume_ratio <= self.VOLUME_MULTIPLIER:
                return 1.0
            if volume_ratio <= self.VOLUME_MULTIPLIER * 2:
                return 1.0 - ((volume_ratio - self.VOLUME_MULTIPLIER) / self.VOLUME_MULTIPLIER)
            return 0.0

        except Exception as e:
            logger.error("Volume anomaly check failed: %s", e)
            return 0.5

    def validate_funding_rate(self, snapshot: dict[str, Any]) -> ValidationResult:
        """Validate a funding-rate snapshot for freshness and finiteness."""
        violations: list[dict[str, Any]] = []
        symbol = str(snapshot.get("symbol", ""))
        fetched_at = snapshot.get("fetched_at_ms")
        interval = snapshot.get("settled_interval_ms")
        raw_rate = snapshot.get("funding_rate")
        try:
            fetched_at_ms = float(fetched_at) if fetched_at is not None else float("nan")
            interval_ms = float(interval) if interval is not None else float("nan")
            rate_ok = raw_rate is None or math.isfinite(float(raw_rate))
        except (TypeError, ValueError):
            fetched_at_ms = float("nan")
            interval_ms = float("nan")
            rate_ok = False

        if (
            not math.isfinite(fetched_at_ms)
            or not math.isfinite(interval_ms)
            or interval_ms <= 0.0
            or not rate_ok
        ):
            violations.append(
                {
                    "type": "stale_funding",
                    "symbol": symbol,
                    "severity": "HIGH",
                    "details": {"reason": "missing_or_invalid_fields"},
                }
            )
        else:
            age_ms = self._clock.now_s() * 1000.0 - fetched_at_ms
            max_age_ms = FUNDING_MAX_AGE_FACTOR * interval_ms
            if age_ms > max_age_ms or age_ms < -self.MAX_FUTURE_DRIFT_SECONDS * 1000.0:
                violations.append(
                    {
                        "type": "stale_funding",
                        "symbol": symbol,
                        "severity": "HIGH",
                        "details": {"age_ms": age_ms, "max_age_ms": max_age_ms},
                    }
                )

        return self._finish_meta_validation(violations, "stale_funding", symbol)

    def validate_open_interest(self, snapshot: dict[str, Any]) -> ValidationResult:
        """Validate an open-interest snapshot for freshness and finiteness."""
        violations: list[dict[str, Any]] = []
        symbol = str(snapshot.get("symbol", ""))
        fetched_at = snapshot.get("fetched_at_ms")
        raw_oi = snapshot.get("open_interest")
        try:
            fetched_at_ms = float(fetched_at) if fetched_at is not None else float("nan")
            oi_ok = raw_oi is None or (math.isfinite(float(raw_oi)) and float(raw_oi) >= 0.0)
        except (TypeError, ValueError):
            fetched_at_ms = float("nan")
            oi_ok = False

        if not math.isfinite(fetched_at_ms) or not oi_ok:
            violations.append(
                {
                    "type": "stale_oi",
                    "symbol": symbol,
                    "severity": "HIGH",
                    "details": {"reason": "missing_or_invalid_fields"},
                }
            )
        else:
            age_s = (self._clock.now_s() * 1000.0 - fetched_at_ms) / 1000.0
            if age_s > OI_MAX_AGE_S or age_s < -self.MAX_FUTURE_DRIFT_SECONDS:
                violations.append(
                    {
                        "type": "stale_oi",
                        "symbol": symbol,
                        "severity": "HIGH",
                        "details": {"age_s": age_s, "max_age_s": OI_MAX_AGE_S},
                    }
                )

        return self._finish_meta_validation(violations, "stale_oi", symbol)

    def _finish_meta_validation(
        self, violations: list[dict[str, Any]], violation_type: str, symbol: str
    ) -> ValidationResult:
        """Emit violations through MonitoringSink (never raises)."""
        if violations:
            self._emit_dq_violation(violation_type, symbol)
            try:
                self._sink.record_risk_event(f"dq_{violation_type}", "warning")
            except Exception as e:
                logger.debug("dq sink record_risk_event failed: %s", e)
            logger.warning(
                "Meta feed DQ violation (%s) for %s: %s",
                violation_type,
                symbol,
                violations[0].get("details"),
            )
        return ValidationResult(
            valid=not violations,
            violations=violations,
            validated_at=datetime.fromtimestamp(self._clock.now_s(), tz=UTC),
        )

    async def get_quality_report(self, symbol: str) -> dict[str, Any]:
        """Get current data quality report for a symbol."""
        try:
            last_bar = await self._state_get(f"dq:last_bar:{symbol}")
            last_close = await self._state_get(f"dq:last_close:{symbol}")
            avg_volume = await self._state_get(f"dq:avg_volume:{symbol}")

            return {
                "symbol": symbol,
                "last_bar_timestamp": last_bar,
                "last_close_price": last_close,
                "average_volume": avg_volume,
                "degraded_mode": self._degraded_mode,
                "report_generated_at": datetime.fromtimestamp(
                    self._clock.now_s(), tz=UTC
                ).isoformat(),
            }
        except Exception as e:
            logger.error("Failed to get quality report: %s", e)
            return {"error": str(e), "degraded_mode": self._degraded_mode}
