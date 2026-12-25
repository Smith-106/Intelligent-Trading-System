"""4-tier graceful degradation controller (W1-PR3).

Layer: L5 (``quantflow.execution``) — depends only on L0 contracts.

Tracks independent fault conditions by source key so clearing one non-critical
condition (e.g. dashboard/AI shedding) can never accidentally unmask a higher
severity gate (e.g. post-reconnect ``CANCEL_ONLY`` or ``KillSwitch`` hard stop).
"""

from __future__ import annotations

import logging
import threading
from dataclasses import dataclass
from typing import Any

from quantflow.common.audit import DecisionAuditSink, NullDecisionAuditSink
from quantflow.common.clock import Clock, SystemClock
from quantflow.common.event_bus import EVENT_RISK, Event, EventBus
from quantflow.common.monitoring_sink import MonitoringSink, NullMonitoringSink
from quantflow.common.pretrade import DegradationTier

logger = logging.getLogger(__name__)

__all__ = [
    "DegradationCondition",
    "DegradationController",
]


@dataclass(frozen=True, slots=True)
class DegradationCondition:
    """Single active degradation trigger keyed by ``source``."""

    source: str
    tier: DegradationTier
    reason: str
    set_at_ms: int


class DegradationController:
    """Multi-source 4-tier degradation state machine."""

    def __init__(
        self,
        *,
        clock: Clock | None = None,
        monitoring_sink: MonitoringSink | None = None,
        audit_sink: DecisionAuditSink | None = None,
        event_bus: EventBus | None = None,
    ) -> None:
        self._clock: Clock = clock or SystemClock()
        self._sink: MonitoringSink = monitoring_sink or NullMonitoringSink()
        self._audit: DecisionAuditSink = audit_sink or NullDecisionAuditSink(clock=self._clock)
        self._event_bus = event_bus
        self._lock = threading.RLock()
        self._conditions: dict[str, DegradationCondition] = {}
        self._current_tier: DegradationTier = DegradationTier.TIER_0_NORMAL

    @property
    def tier(self) -> DegradationTier:
        with self._lock:
            return self._current_tier

    @property
    def active_conditions(self) -> dict[str, DegradationCondition]:
        with self._lock:
            return dict(self._conditions)

    @property
    def allows_aux_features(self) -> bool:
        """True only in TIER_0_NORMAL (auxiliary AI/panel tasks run normally)."""
        return self.tier == DegradationTier.TIER_0_NORMAL

    @property
    def allows_new_entries(self) -> bool:
        """True in TIER_0_NORMAL and TIER_1_SHED_AUX; False in CANCEL_ONLY / HARD_STOP."""
        return self.tier <= DegradationTier.TIER_1_SHED_AUX

    @property
    def allows_reduce_only(self) -> bool:
        """True up through TIER_2_CANCEL_ONLY; False only in TIER_3_HARD_STOP."""
        return self.tier <= DegradationTier.TIER_2_CANCEL_ONLY

    @property
    def is_hard_stopped(self) -> bool:
        return self.tier == DegradationTier.TIER_3_HARD_STOP

    def set_condition(
        self,
        source: str,
        tier: DegradationTier,
        reason: str = "",
        *,
        correlation_id: str = "",
    ) -> DegradationTier:
        """Register or update a fault condition and recompute the active tier."""
        if tier == DegradationTier.TIER_0_NORMAL:
            return self.clear_condition(source, reason=reason, correlation_id=correlation_id)

        with self._lock:
            prev_tier = self._current_tier
            self._conditions[source] = DegradationCondition(
                source=source,
                tier=tier,
                reason=reason or source,
                set_at_ms=self._clock.now_ms(),
            )
            new_tier = max(c.tier for c in self._conditions.values())
            self._current_tier = new_tier
            if new_tier != prev_tier:
                self._emit_transition(prev_tier, new_tier, source, reason or source, correlation_id)
            return new_tier

    def clear_condition(
        self,
        source: str,
        *,
        reason: str = "",
        correlation_id: str = "",
    ) -> DegradationTier:
        """Remove a fault condition and relax the active tier if no stronger fault remains."""
        with self._lock:
            if source not in self._conditions:
                return self._current_tier
            prev_tier = self._current_tier
            del self._conditions[source]
            new_tier = (
                max(c.tier for c in self._conditions.values())
                if self._conditions
                else DegradationTier.TIER_0_NORMAL
            )
            self._current_tier = new_tier
            if new_tier != prev_tier:
                self._emit_transition(
                    prev_tier,
                    new_tier,
                    source,
                    reason or f"cleared:{source}",
                    correlation_id,
                )
            return new_tier

    def snapshot(self) -> dict[str, Any]:
        """Return a JSON-serializable degradation status summary."""
        with self._lock:
            return {
                "tier": self._current_tier.name,
                "tier_level": int(self._current_tier),
                "allows_aux_features": self._current_tier == DegradationTier.TIER_0_NORMAL,
                "allows_new_entries": self._current_tier <= DegradationTier.TIER_1_SHED_AUX,
                "allows_reduce_only": self._current_tier <= DegradationTier.TIER_2_CANCEL_ONLY,
                "conditions": {
                    k: {
                        "tier": c.tier.name,
                        "reason": c.reason,
                        "set_at_ms": c.set_at_ms,
                    }
                    for k, c in self._conditions.items()
                },
            }

    def _emit_transition(
        self,
        prev_tier: DegradationTier,
        new_tier: DegradationTier,
        source: str,
        reason: str,
        correlation_id: str,
    ) -> None:
        severity = (
            "critical"
            if new_tier >= DegradationTier.TIER_2_CANCEL_ONLY
            else ("warning" if new_tier == DegradationTier.TIER_1_SHED_AUX else "info")
        )
        logger.warning(
            "Degradation transition %s -> %s (source=%s, reason=%s)",
            prev_tier.name,
            new_tier.name,
            source,
            reason,
        )
        self._sink.record_risk_event(f"degradation_{new_tier.name.lower()}", severity)
        self._sink.record_degradation_tier(int(new_tier))
        self._audit.record(
            decision="DEGRADATION_TRANSITION",
            reason=f"{prev_tier.name}->{new_tier.name}: {reason}",
            correlation_id=correlation_id,
            payload={
                "source": source,
                "prev_tier": prev_tier.name,
                "new_tier": new_tier.name,
                "reason": reason,
            },
        )
        if self._event_bus is not None:
            self._event_bus.publish(
                Event(
                    type=EVENT_RISK,
                    data={
                        "type": "degradation_transition",
                        "source": source,
                        "prev_tier": prev_tier.name,
                        "new_tier": new_tier.name,
                        "reason": reason,
                        "severity": severity,
                    },
                )
            )
