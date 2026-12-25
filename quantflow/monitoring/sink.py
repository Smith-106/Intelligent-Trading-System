"""Default MonitoringSink — L6 implementation of the common/ seam (ISS-019).

This is the concrete sink: it wires Prometheus metrics + AlertManager. It
lives in ``monitoring/`` (L6 owns L6 logic) and is injected into lower layers
by the caller (cli / session_manager) — lower layers depend only on the
``common.monitoring_sink.MonitoringSink`` Protocol, never on this module.

Extracted from ``strategy/engine.py`` which previously imported
``monitoring.metrics`` + ``monitoring.alerts`` directly (ISS-019 L3->L6
coupling). The metrics-push and alert-send calls move here verbatim; only the
call site changes (TradingSession calls ``self._sink.record_*`` /
``await self._sink.send_alert`` instead of the module-level functions).
"""

from __future__ import annotations

import logging
from typing import Any

from quantflow.monitoring.alerts import AlertCategory, AlertLevel, AlertManager, AlertPriority
from quantflow.monitoring.metrics import (
    ALERTS_SENT,
    ALERTS_SUPPRESSED,
    BAR_PROCESSING_LATENCY,
    DEGRADATION_TIER,
    DQ_DATA_STALENESS,
    DQ_QUALITY_SCORE,
    DQ_VIOLATIONS,
    GATEWAY_CONNECTED,
    GATEWAY_DISCONNECTS,
    GATEWAY_RECONNECTS,
    KILL_SWITCH_ACTIVATIONS,
    KILL_SWITCH_ACTIVE,
    KILL_SWITCH_STEP_FAILURES,
    ORDER_LATENCY,
    ORDERS_FILLED,
    ORDERS_TIMED_OUT,
    ORDERS_TOTAL,
    PORTFOLIO_ALLOCATION,
    RISK_EVENTS,
    SIGNAL_PROCESSING_LATENCY,
    SIGNALS_GENERATED,
    STRATEGY_BUDGET_UTILIZATION,
    STRATEGY_PNL,
    start_metrics_server,
    update_drift_metrics,
    update_implementation_shortfall_metrics,
    update_override_metrics,
    update_portfolio_metrics,
    update_reconciliation_metrics,
    update_research_go_panel_metrics,
    update_session_health,
)

logger = logging.getLogger(__name__)

# Map the Protocol's plain-string level to the AlertLevel enum the AlertManager
# consumes. Kept here (not in common/) so the Protocol stays free of L6 types.
_LEVEL_MAP = {
    "info": AlertLevel.INFO,
    "warning": AlertLevel.WARNING,
    "critical": AlertLevel.CRITICAL,
}

_LEVEL_PRIORITY_MAP = {
    "critical": AlertPriority.P0_EMERGENCY,
    "warning": AlertPriority.P2_MEDIUM,
    "info": AlertPriority.P3_LOW,
}


def _resolve_alert_category(extra: dict[str, Any] | None) -> AlertCategory:
    """Resolve AlertCategory from extra['category'], defaulting to SYSTEM_HEALTH."""
    raw = (extra or {}).get("category")
    if isinstance(raw, str):
        try:
            return AlertCategory(raw)
        except ValueError:
            pass
    return AlertCategory.SYSTEM_HEALTH


def _resolve_alert_priority(level: str, extra: dict[str, Any] | None) -> AlertPriority:
    """Resolve AlertPriority from extra['priority'] or fallback to level mapping."""
    raw = (extra or {}).get("priority")
    if isinstance(raw, str):
        try:
            return AlertPriority(raw)
        except ValueError:
            pass
    return _LEVEL_PRIORITY_MAP.get(level, AlertPriority.P2_MEDIUM)


class DefaultMonitoringSink:
    """Concrete sink: Prometheus metrics + AlertManager alerts.

    Constructed by ``create_default_sink`` from the app config; injected into
    TradingSession. Holds the AlertManager instance (it needs telegram token/
    chat_id from config) so TradingSession no longer owns alert-channel wiring.
    """

    def __init__(self) -> None:
        self._alert_mgr: AlertManager | None = None

    def start(self, config: Any) -> None:
        """Start the metrics server once per process + wire alert channels.

        start_metrics_server is idempotent per port (ISS-019: moved the
        attempt-set dedup into metrics.py), so repeat calls are safe.
        """
        start_metrics_server(config.monitoring.prometheus_port)
        channels = config.monitoring.alert_channels
        if channels:
            ch = channels[0]
            token, chat_id = ch.token, ch.chat_id
        else:
            token, chat_id = "", ""
        # REV-024-TOP1: YAML deliberately carries no tokens (they would land
        # in git history). The documented ENV path is the real source — fall
        # back to it when the (usually empty) YAML section has no values.
        import os

        token = token or os.environ.get("TELEGRAM_BOT_TOKEN", "")
        chat_id = chat_id or os.environ.get("TELEGRAM_CHAT_ID", "")
        if token and chat_id:
            self._alert_mgr = AlertManager(
                telegram_token=token,
                telegram_chat_id=chat_id,
            )

    def record_signal(self, strategy_id: str, direction: str) -> None:
        SIGNALS_GENERATED.labels(
            strategy_id=strategy_id,
            direction=direction,
        ).inc()

    def record_bar_latency(self, symbol: str, duration_seconds: float) -> None:
        BAR_PROCESSING_LATENCY.labels(symbol=symbol).observe(duration_seconds)

    def record_signal_latency(self, strategy_id: str, duration_seconds: float) -> None:
        SIGNAL_PROCESSING_LATENCY.labels(strategy_id=strategy_id).observe(duration_seconds)

    def record_portfolio(
        self,
        total_value: float,
        cash: float,
        drawdown: float,
        n_positions: int,
    ) -> None:
        update_portfolio_metrics(
            total_value=total_value,
            cash=cash,
            drawdown=drawdown,
            n_positions=n_positions,
        )

    def record_risk_event(self, event_type: str, severity: str) -> None:
        # L4 risk_engine seam (ISS-20260724-044): replaced the in-function
        # `from quantflow.monitoring.metrics import RISK_EVENTS` lazy-import.
        RISK_EVENTS.labels(event_type=event_type, severity=severity).inc()

    def record_kill_switch_activation(self, reason: str) -> None:
        # L5 kill_switch seam (ISS-20260724-044): replaced the top-level
        # KILL_SWITCH_ACTIVATIONS import.
        KILL_SWITCH_ACTIVATIONS.labels(reason=reason).inc()

    def record_kill_switch_step_failure(self, step: str) -> None:
        # L5 kill_switch seam (ISS-20260724-044): per-step failure counter.
        KILL_SWITCH_STEP_FAILURES.labels(step=step).inc()

    def record_order_total(self, symbol: str, side: str, strategy_id: str) -> None:
        # L5 execution/engine seam (ISS-20260724-044): replaced the top-level
        # ORDERS_TOTAL import.
        ORDERS_TOTAL.labels(symbol=symbol, side=side, strategy_id=strategy_id).inc()

    def record_order_filled(self, symbol: str, side: str, strategy_id: str) -> None:
        # L5 execution/engine seam (ISS-20260724-044): replaced ORDERS_FILLED.
        ORDERS_FILLED.labels(symbol=symbol, side=side, strategy_id=strategy_id).inc()

    def record_order_latency(self, symbol: str, duration_seconds: float) -> None:
        # L5 execution/engine seam (ISS-20260724-044): replaced ORDER_LATENCY.
        ORDER_LATENCY.labels(symbol=symbol).observe(duration_seconds)

    def record_gateway_connected(self, exchange: str, connected: bool) -> None:
        # L5 okx_gateway seam (ISS-20260723-011 OBS-M): liveness gauge — set
        # (not inc) so it reflects current state, not a cumulative tally.
        GATEWAY_CONNECTED.labels(exchange=exchange).set(1 if connected else 0)

    def record_gateway_disconnect(self, exchange: str, reason: str) -> None:
        # L5 okx_gateway seam (ISS-20260723-011 OBS-M): disconnect counter by
        # trigger reason (timeout/error/shutdown).
        GATEWAY_DISCONNECTS.labels(exchange=exchange, reason=reason).inc()

    def record_gateway_reconnect(self, exchange: str, success: bool) -> None:
        # L5 okx_gateway seam (ISS-20260723-011 OBS-M): reconnect counter by
        # outcome — repeated success=False alerts on a flapping exchange.
        GATEWAY_RECONNECTS.labels(exchange=exchange, success="true" if success else "false").inc()

    def record_order_timed_out(self, symbol: str, side: str) -> None:
        # L5 order_manager seam (ISS-20260723-011 OBS-M): stale-order churn
        # counter — orders that exceeded the watchdog window and were cancelled.
        ORDERS_TIMED_OUT.labels(symbol=symbol, side=side).inc()

    def record_strategy_pnl(
        self, strategy_id: str, pnl: float, budget_utilization: float | None = None
    ) -> None:
        # s4 (T-s4-05): strategy-level PnL attribution + budget utilization.
        # Strategy granularity matches the strategy_id labels on signal/order
        # metrics, so a single Grafana strategy panel can join them.
        STRATEGY_PNL.labels(strategy_id=strategy_id).set(float(pnl))
        if budget_utilization is not None:
            STRATEGY_BUDGET_UTILIZATION.labels(strategy_id=strategy_id).set(
                float(budget_utilization)
            )

    def record_portfolio_allocation(self, weights: dict[str, float]) -> None:
        # s5 follow-up: per-strategy allocation weight gauge, updated after
        # each rebalance. Best-effort — a sink must never raise.
        for strategy_id, w in weights.items():
            PORTFOLIO_ALLOCATION.labels(strategy_id=strategy_id).set(float(w))

    def record_research_go_panel(self, snapshot: Any) -> None:
        """Best-effort push of the sealed research GO panel into gauges.

        L6 research GO export (off hot path): delegates to
        ``update_research_go_panel_metrics`` which no-ops on None. A sink
        must never raise into callers — any unexpected failure is logged.
        """
        try:
            update_research_go_panel_metrics(snapshot)
        except Exception:
            logger.exception("record_research_go_panel failed (fail-soft)")

    def record_dq_violation(self, violation_type: str, symbol: str) -> None:
        DQ_VIOLATIONS.labels(violation_type=violation_type, symbol=symbol).inc()

    def record_dq_staleness(self, symbol: str, seconds: float) -> None:
        DQ_DATA_STALENESS.labels(symbol=symbol).set(float(seconds))

    def record_dq_score(self, symbol: str, score: float) -> None:
        DQ_QUALITY_SCORE.labels(symbol=symbol).observe(float(score))

    def record_reconciliation_run(
        self,
        *,
        drift_bps: float,
        orphan_symbols: list[str],
        timestamp_seconds: float,
        ok: bool,
    ) -> None:
        update_reconciliation_metrics(
            drift_bps=drift_bps,
            orphan_symbols=orphan_symbols,
            timestamp_seconds=timestamp_seconds,
            ok=ok,
        )

    def record_kill_switch_active(self, active: bool) -> None:
        KILL_SWITCH_ACTIVE.set(1.0 if active else 0.0)

    def record_degradation_tier(self, tier_level: int) -> None:
        DEGRADATION_TIER.set(float(tier_level))

    def record_session_health(
        self,
        *,
        mode: str,
        strategy_id: str = "default",
        up: bool = True,
        bars_processed: int = 0,
        last_bar_age_seconds: float = 0.0,
        open_orders: int = 0,
    ) -> None:
        update_session_health(
            mode=mode,
            strategy_id=strategy_id,
            up=up,
            bars_processed=bars_processed,
            last_bar_age_seconds=last_bar_age_seconds,
            open_orders=open_orders,
        )

    def record_is_bps(
        self,
        *,
        symbol: str,
        total_is_bps: float,
        explicit_bps: float,
        delay_bps: float,
        impact_bps: float,
        opportunity_bps: float,
    ) -> None:
        update_implementation_shortfall_metrics(
            symbol=symbol,
            total_is_bps=total_is_bps,
            explicit_bps=explicit_bps,
            delay_bps=delay_bps,
            impact_bps=impact_bps,
            opportunity_bps=opportunity_bps,
        )

    def record_drift(
        self,
        *,
        model_id: str,
        max_psi: float,
        severity: str,
        action: str,
        concept_brier_delta: float = 0.0,
    ) -> None:
        update_drift_metrics(
            model_id=model_id,
            max_psi=max_psi,
            severity=severity,
            action=action,
            concept_brier_delta=concept_brier_delta,
        )

    def record_human_override(
        self,
        *,
        decision: str,
        override_rate: float,
        governance_state: str,
    ) -> None:
        update_override_metrics(
            decision=decision,
            override_rate=override_rate,
            governance_state=governance_state,
        )

    async def send_alert(
        self,
        message: str,
        level: str = "warning",
        extra: dict[str, Any] | None = None,
    ) -> dict[str, bool]:
        if self._alert_mgr is None:
            return {}
        category = _resolve_alert_category(extra)
        priority = _resolve_alert_priority(level, extra)
        symbol = str((extra or {}).get("symbol", ""))
        alert_level = _LEVEL_MAP.get(level, AlertLevel.WARNING)
        suppressed_before = self._alert_mgr.deduplicator.suppressed_count
        results = await self._alert_mgr.send_routed(
            message,
            category=category,
            priority=priority,
            symbol=symbol,
            level=alert_level,
            extra=extra,
        )
        if self._alert_mgr.deduplicator.suppressed_count > suppressed_before:
            ALERTS_SUPPRESSED.labels(category=category.value).inc()
        else:
            for channel, delivered in results.items():
                if delivered:
                    ALERTS_SENT.labels(channel=channel, category=category.value).inc()
        return results


def create_default_sink() -> DefaultMonitoringSink:
    """Factory for the concrete sink — callers inject this into TradingSession.

    Kept as a function (not ``DefaultMonitoringSink()`` inline) so tests can
    monkeypatch the factory if needed.
    """
    return DefaultMonitoringSink()
