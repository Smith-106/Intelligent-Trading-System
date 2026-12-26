"""Unbypassable L5 PreTradeHardGuard enforcing gateway-level hard limits (W1-PR3).

Layer: L5 (``quantflow.execution``) — depends only on L0 + L5 ``degradation``.

Enforced directly inside :meth:`OrderRouter.route` immediately before
``gateway.send_order`` so NO strategy, web endpoint, or replay helper can
bypass hard safety rails:
- Hard stop (``TIER_3_HARD_STOP``) & active ``KillSwitch`` gate
- ``TIER_2_CANCEL_ONLY`` gate (blocks new entries, permits ``reduce_only`` closes)
- Finite positive quantity/price validation
- Price collar (``|price - reference_price| / reference_price <= price_collar_pct``)
- Single-order notional cap & cross-symbol gross notional cap
- Hard daily loss limit & hard max drawdown limit
- Deterministic ``Clock``-backed sliding 60s order rate limit
"""

from __future__ import annotations

import logging
import math
import threading
from collections import deque
from collections.abc import Callable

from quantflow.common.audit import DecisionAuditSink, NullDecisionAuditSink
from quantflow.common.clock import Clock, SystemClock
from quantflow.common.monitoring_sink import MonitoringSink, NullMonitoringSink
from quantflow.common.pretrade import (
    DegradationTier,
    HardRiskLimits,
    PreTradeCheckRequest,
    PreTradeDecision,
)
from quantflow.execution.degradation import DegradationController
from quantflow.execution.gateway_base import GatewayError

logger = logging.getLogger(__name__)

__all__ = [
    "GatewayPreTradeGuard",
    "PreTradeRejectedError",
]


class PreTradeRejectedError(GatewayError):
    """Raised by :class:`OrderRouter` when L5 ``PreTradeHardGuard`` rejects an order."""

    def __init__(self, decision: PreTradeDecision) -> None:
        self.decision = decision
        super().__init__(f"Pre-trade hard guard rejected ({decision.code}): {decision.reason}")


class GatewayPreTradeGuard:
    """Concrete L5 implementation of :class:`PreTradeHardGuard`."""

    def __init__(
        self,
        limits: HardRiskLimits | None = None,
        *,
        clock: Clock | None = None,
        degradation: DegradationController | None = None,
        kill_switch_active_fn: Callable[[], bool] | None = None,
        audit_sink: DecisionAuditSink | None = None,
        monitoring_sink: MonitoringSink | None = None,
    ) -> None:
        self._limits = limits or HardRiskLimits()
        self._clock: Clock = clock or SystemClock()
        self._degradation = degradation
        self._kill_switch_active_fn = kill_switch_active_fn
        self._audit: DecisionAuditSink = audit_sink or NullDecisionAuditSink(clock=self._clock)
        self._sink: MonitoringSink = monitoring_sink or NullMonitoringSink()
        self._lock = threading.RLock()
        self._order_timestamps_s: deque[float] = deque()

    @property
    def limits(self) -> HardRiskLimits:
        return self._limits

    def check(self, request: PreTradeCheckRequest) -> PreTradeDecision:
        """Evaluate ``request`` against all gateway hard rails (fail-closed)."""
        with self._lock:
            tier = (
                self._degradation.tier
                if self._degradation is not None
                else DegradationTier.TIER_0_NORMAL
            )
            if not self._limits.enabled:
                return self._finalize(
                    request, PreTradeDecision(allowed=True, code="disabled", tier=tier)
                )

            # 1. Hard stop blocks everything routed through OrderRouter.
            if tier >= DegradationTier.TIER_3_HARD_STOP:
                return self._finalize(
                    request,
                    PreTradeDecision(
                        allowed=False,
                        code="hard_stop_active",
                        reason="Degradation tier TIER_3_HARD_STOP active",
                        tier=tier,
                    ),
                )

            # 2. Numeric sanity (quantity must be finite positive).
            if not math.isfinite(request.quantity) or request.quantity <= 0.0:
                return self._finalize(
                    request,
                    PreTradeDecision(
                        allowed=False,
                        code="invalid_quantity",
                        reason=f"Non-positive or non-finite quantity: {request.quantity!r}",
                        tier=tier,
                    ),
                )

            # 3. KillSwitch check (blocks non-reduce-only orders; reduce-only
            # closes must still be allowed when KillSwitch itself is not active,
            # and when KillSwitch IS active, all routed orders are blocked).
            if self._kill_switch_active_fn is not None and self._kill_switch_active_fn():
                return self._finalize(
                    request,
                    PreTradeDecision(
                        allowed=False,
                        code="kill_switch_active",
                        reason="Kill switch is active — all routed orders blocked",
                        tier=tier,
                    ),
                )

            # 4. CANCEL_ONLY degradation blocks new risk-increasing entries while
            # explicitly permitting reduce_only risk-reducing exits.
            if tier == DegradationTier.TIER_2_CANCEL_ONLY and not request.reduce_only:
                return self._finalize(
                    request,
                    PreTradeDecision(
                        allowed=False,
                        code="cancel_only_mode",
                        reason="Degradation tier TIER_2_CANCEL_ONLY blocks new entries",
                        tier=tier,
                    ),
                )

            # 5. Resolve effective price & validate finiteness (enforced even for reduce_only).
            ref_px = request.reference_price
            eff_px = (
                request.price if request.price > 0.0 else (ref_px if ref_px is not None else 0.0)
            )
            if not math.isfinite(request.price) or not math.isfinite(eff_px) or eff_px <= 0.0:
                return self._finalize(
                    request,
                    PreTradeDecision(
                        allowed=False,
                        code="invalid_price",
                        reason=f"Missing or non-finite positive price (price={request.price!r}, ref={ref_px!r})",
                        tier=tier,
                    ),
                )

            # 6. Price collar against reference mark price (enforced even for reduce_only).
            if (
                ref_px is not None
                and math.isfinite(ref_px)
                and ref_px > 0.0
                and request.price > 0.0
            ):
                deviation = abs(request.price - ref_px) / ref_px
                if deviation > self._limits.price_collar_pct:
                    return self._finalize(
                        request,
                        PreTradeDecision(
                            allowed=False,
                            code="price_collar_breach",
                            reason=(
                                f"Order price {request.price:.6g} deviates "
                                f"{deviation * 100:.2f}% from ref {ref_px:.6g} "
                                f"(collar {self._limits.price_collar_pct * 100:.2f}%)"
                            ),
                            tier=tier,
                        ),
                    )

            # 7. Reduce-only orders are exempt from entry risk caps & rate-limits
            # so risk reduction can never be deadlocked by exposure/PnL breaches.
            if request.reduce_only:
                return self._finalize(
                    request,
                    PreTradeDecision(allowed=True, code="ok_reduce_only", tier=tier),
                )

            # 8. Single-order notional cap.
            order_notional = request.quantity * eff_px
            if order_notional > self._limits.max_order_notional:
                return self._finalize(
                    request,
                    PreTradeDecision(
                        allowed=False,
                        code="max_order_notional",
                        reason=(
                            f"Order notional {order_notional:.2f} exceeds hard cap "
                            f"{self._limits.max_order_notional:.2f}"
                        ),
                        tier=tier,
                    ),
                )

            # 9. Cross-symbol gross notional cap.
            if (
                not math.isfinite(request.current_gross_notional)
                or request.current_gross_notional < 0.0
                or request.current_gross_notional + order_notional > self._limits.max_gross_notional
            ):
                return self._finalize(
                    request,
                    PreTradeDecision(
                        allowed=False,
                        code="max_gross_notional",
                        reason=(
                            f"Projected gross notional "
                            f"{request.current_gross_notional + order_notional:.2f} "
                            f"exceeds hard cap {self._limits.max_gross_notional:.2f}"
                        ),
                        tier=tier,
                    ),
                )

            # 10. Hard daily loss limit.
            if (
                not math.isfinite(request.current_daily_pnl_pct)
                or request.current_daily_pnl_pct <= self._limits.daily_loss_limit
            ):
                return self._finalize(
                    request,
                    PreTradeDecision(
                        allowed=False,
                        code="daily_loss_hard_limit",
                        reason=(
                            f"Daily PnL {request.current_daily_pnl_pct:.4f} <= hard limit "
                            f"{self._limits.daily_loss_limit:.4f}"
                        ),
                        tier=tier,
                    ),
                )

            # 11. Hard drawdown limit.
            if (
                not math.isfinite(request.current_drawdown_pct)
                or request.current_drawdown_pct <= self._limits.max_drawdown
            ):
                return self._finalize(
                    request,
                    PreTradeDecision(
                        allowed=False,
                        code="max_drawdown_hard_limit",
                        reason=(
                            f"Drawdown {request.current_drawdown_pct:.4f} <= hard limit "
                            f"{self._limits.max_drawdown:.4f}"
                        ),
                        tier=tier,
                    ),
                )

            # 12. Sliding 60-second order rate limit via injected monotonic Clock.
            now_mono = self._clock.monotonic_s()
            cutoff = now_mono - 60.0
            while self._order_timestamps_s and self._order_timestamps_s[0] <= cutoff:
                self._order_timestamps_s.popleft()
            if len(self._order_timestamps_s) >= self._limits.max_orders_per_minute:
                return self._finalize(
                    request,
                    PreTradeDecision(
                        allowed=False,
                        code="rate_limit_exceeded",
                        reason=(
                            f"Order rate {len(self._order_timestamps_s)}/min reached "
                            f"hard limit {self._limits.max_orders_per_minute}/min"
                        ),
                        tier=tier,
                    ),
                )
            self._order_timestamps_s.append(now_mono)
            return self._finalize(
                request,
                PreTradeDecision(allowed=True, code="ok", tier=tier),
            )

    def _finalize(
        self,
        request: PreTradeCheckRequest,
        decision: PreTradeDecision,
    ) -> PreTradeDecision:
        if not decision.allowed:
            logger.warning(
                "PreTradeHardGuard REJECTED [%s] %s %s qty=%.6g: %s",
                decision.code,
                request.symbol,
                request.side,
                request.quantity,
                decision.reason,
            )
            self._sink.record_risk_event(f"pretrade_{decision.code}", "warning")
        self._audit.record(
            decision="PRETRADE_ALLOW" if decision.allowed else "PRETRADE_REJECT",
            reason=decision.reason or decision.code,
            symbol=request.symbol,
            strategy_id=request.strategy_id,
            correlation_id=request.correlation_id,
            payload={
                "code": decision.code,
                "side": request.side,
                "quantity": request.quantity,
                "price": request.price,
                "reference_price": request.reference_price,
                "reduce_only": request.reduce_only,
                "client_order_id": request.client_order_id,
                "tier": decision.tier.name,
            },
        )
        return decision
