"""Kill Switch — emergency stop for all trading activity."""

from __future__ import annotations

import logging
from enum import StrEnum
from typing import Any

from quantflow.common.audit import DecisionAuditSink, NullDecisionAuditSink
from quantflow.common.models import Order, OrderSide
from quantflow.common.monitoring_sink import MonitoringSink, NullMonitoringSink
from quantflow.common.pause_reasons import PauseReasonSet
from quantflow.common.pretrade import DegradationTier
from quantflow.common.redaction import redact_secrets
from quantflow.common.validators import validate_quantity
from quantflow.execution.degradation import DegradationController
from quantflow.execution.gateway_base import GatewayBase
from quantflow.execution.wal import SqliteOrderWal

logger = logging.getLogger(__name__)


class KillSwitchState(StrEnum):
    """Lifecycle states of the emergency KillSwitch (W0-PR2).

    ``ACTIVE_PARTIAL`` and ``ACTIVE_FAILED`` remain active (blocking new
    orders) while still allowing ``activate()`` retries to flatten residual
    positions once the exchange recovers.
    """

    IDLE = "idle"
    ACTIVATING = "activating"
    ACTIVE_COMPLETE = "active_complete"
    ACTIVE_PARTIAL = "active_partial"
    ACTIVE_FAILED = "active_failed"


# reduceOnly is CCXT's canonical camelCase param (SIG spec S-20260722-z4dr).
# Setting it on every flatten order prevents a SELL sized to a stale long
# quantity from opening a new short on the live exchange (odyssey-improve
# SEC-H2). PaperGateway and OKXGateway both honor order.params["reduceOnly"]
# (ISS-021 / ISS-20260803-005 closed): paper caps/rejects; live forwards to CCXT.
_REDUCE_ONLY_PARAMS = {"reduceOnly": True}


class KillSwitch:
    """Emergency kill switch to halt all trading and close positions.

    When activated:
    1. Cancel all pending orders
    2. Close all open positions with market orders (reduceOnly)
    3. Block any new order submissions

    Fail-closed posture (odyssey-improve SEC-H5/REL-H8): if query_positions
    raises ``GatewayError`` we do NOT report success with an empty close list
    — the emergency stop reports ``status="failed"`` so the operator knows
    real positions may still be open and must intervene manually.
    """

    def __init__(
        self,
        gateway: GatewayBase,
        monitoring_sink: MonitoringSink | None = None,
        *,
        wal: SqliteOrderWal | None = None,
        audit_sink: DecisionAuditSink | None = None,
        degradation: DegradationController | None = None,
    ) -> None:
        self._gateway = gateway
        # L5→L6 seam (ISS-20260724-044): KillSwitch depends on the MonitoringSink
        # Protocol only; the concrete sink is injected by TradingSession
        # (shared with ExecutionEngine/RiskEngine). Default Null = no-op.
        # Removed the top-level KILL_SWITCH_ACTIVATIONS/STEP_FAILURES import.
        self._sink: MonitoringSink = monitoring_sink or NullMonitoringSink()
        self._wal: SqliteOrderWal | None = wal
        self._audit: DecisionAuditSink = audit_sink or NullDecisionAuditSink()
        self._degradation: DegradationController | None = degradation
        self._active = False
        self._state: KillSwitchState = KillSwitchState.IDLE
        self._reason: str | None = None
        # OSS uplift: multi-reason pause set (kill_switch is one source).
        self.pause_reasons = PauseReasonSet()
        if self._wal is not None:
            persisted = self._wal.load_kill_switch_state()
            if persisted is not None and persisted["active"]:
                self.restore_state(
                    active=True,
                    state=str(persisted["state"]),
                    reason=persisted["reason"],
                )

    def _persist_state(self, event_reason: str) -> None:
        if self._wal is not None:
            self._wal.save_kill_switch_state(
                active=self._active,
                state=self._state.value,
                reason=self._reason,
            )
        self._audit.record(
            decision="KILL_SWITCH",
            reason=event_reason,
            payload={
                "active": self._active,
                "state": self._state.value,
                "reason": self._reason,
            },
        )

    def _sync_degradation(self, reason: str) -> None:
        if self._degradation is not None:
            if self._active:
                self._degradation.set_condition(
                    "kill_switch",
                    DegradationTier.TIER_3_HARD_STOP,
                    reason or "kill_switch",
                )
            else:
                self._degradation.clear_condition("kill_switch", reason=reason)

    def restore_state(self, *, active: bool, state: str, reason: str | None) -> None:
        """Restore KillSwitch durability state after process restart."""
        self._active = bool(active)
        self._state = KillSwitchState(state)
        self._reason = reason
        if self._active:
            self.pause_reasons.add("kill_switch")
            if self._reason:
                self.pause_reasons.add(self._reason)
        self._sync_degradation(self._reason or "kill_switch_restored")

    @property
    def is_active(self) -> bool:
        return self._active

    @property
    def state(self) -> KillSwitchState:
        return self._state

    @property
    def reason(self) -> str | None:
        return self._reason

    async def activate(self, reason: str) -> dict[str, Any]:
        """Activate kill switch — cancel orders, close positions.

        State machine (W0-PR2):
        - ``IDLE`` -> ``ACTIVATING`` -> ``ACTIVE_COMPLETE`` | ``ACTIVE_PARTIAL`` | ``ACTIVE_FAILED``
        - ``ACTIVE_PARTIAL`` / ``ACTIVE_FAILED`` allow retry of cancel + flatten
          without requiring deactivation (which would momentarily allow new orders).
        - ``ACTIVE_COMPLETE`` / ``ACTIVATING`` return ``already_active``.
        """
        if self._state in (KillSwitchState.ACTIVE_COMPLETE, KillSwitchState.ACTIVATING):
            logger.warning("Kill switch already active (%s): %s", self._state.value, self._reason)
            self.pause_reasons.add(reason or "kill_switch")
            return {
                "status": "already_active",
                "reason": self._reason,
                "state": self._state.value,
            }

        prev_state = self._state
        self._active = True
        self._state = KillSwitchState.ACTIVATING
        if prev_state == KillSwitchState.IDLE or reason:
            self._reason = reason
        self.pause_reasons.add("kill_switch")
        if reason:
            self.pause_reasons.add(reason)
        self._sink.record_kill_switch_activation(reason)
        self._sink.record_kill_switch_active(True)
        self._persist_state(f"activating:{reason}")
        self._sync_degradation(reason or "kill_switch")
        logger.critical("KILL SWITCH ACTIVATED (prev=%s): %s", prev_state.value, reason)

        results: dict[str, Any] = {
            "status": "activated",
            "state": KillSwitchState.ACTIVE_COMPLETE.value,
            "reason": self._reason,
            "cancelled_orders": [],
            "closed_positions": [],
            "errors": [],
        }

        # Step 1: Cancel all pending orders
        try:
            cancelled = await self._gateway.cancel_all_orders()
            results["cancelled_orders"] = cancelled
            logger.info("Cancelled %d orders", len(cancelled))
        except Exception as e:
            self._sink.record_kill_switch_step_failure("cancel_orders")
            # odyssey-review RP2 (SEC, CWE-532): the gateway re-raises raw CCXT
            # exceptions whose message may embed OKX apiKey/URL. This errors
            # list is returned through web/app.py json_response(result) to the
            # HTTP client, so scrub before it reaches log AND response.
            results["errors"].append(f"cancel_orders: {redact_secrets(str(e))}")
            logger.error("Failed to cancel orders: %s", redact_secrets(str(e)))

        # Step 2: Close all open positions with market orders.
        # Fail-closed (odyssey-improve SEC-H5): a failure from query_positions
        # means we CANNOT enumerate positions to close — report failure rather
        # than falsely reporting closed_positions=[]. Any exception (GatewayError
        # from a typed failure, or a legacy RuntimeError from a mock/test
        # gateway) is treated as "cannot verify positions" — the safe posture.
        positions: list[Any] = []
        try:
            positions = await self._gateway.query_positions()
        except Exception as e:
            self._sink.record_kill_switch_step_failure("query_positions")
            results["errors"].append(f"query_positions: {redact_secrets(str(e))}")
            self._state = KillSwitchState.ACTIVE_FAILED
            self._persist_state("active_failed")
            results["status"] = "failed"
            results["state"] = self._state.value
            logger.error(
                "Kill switch query_positions failed — positions may still be "
                "open; manual intervention required: %s",
                redact_secrets(str(e)),
            )
            return results

        for pos in positions:
            if pos.quantity != 0:
                try:
                    side = OrderSide.SELL if pos.quantity > 0 else OrderSide.BUY
                    close_qty = validate_quantity(abs(pos.quantity))
                    order = Order(
                        order_id="",
                        symbol=pos.symbol,
                        side=side,
                        order_type="market",
                        quantity=close_qty,
                        params=dict(_REDUCE_ONLY_PARAMS),
                    )
                    order_id = await self._gateway.send_order(order)
                    results["closed_positions"].append(
                        {
                            "symbol": pos.symbol,
                            "quantity": close_qty,
                            "order_id": order_id,
                        }
                    )
                    logger.info("Closing %s %s: order %s", pos.symbol, close_qty, order_id)
                except Exception as e:
                    self._sink.record_kill_switch_step_failure(f"close_{pos.symbol}")
                    results["errors"].append(f"close_{pos.symbol}: {redact_secrets(str(e))}")
                    logger.error("Failed to close %s: %s", pos.symbol, redact_secrets(str(e)))

        # If any cancel/close failed, the system is in a partial/half-state —
        # stay active (blocking new orders) while permitting activate() retries.
        if results["errors"]:
            self._state = KillSwitchState.ACTIVE_PARTIAL
            results["status"] = "partial"
            results["state"] = self._state.value
            logger.error(
                "Kill switch activated with %d error(s) — residual positions "
                "may remain open; manual intervention required",
                len(results["errors"]),
            )
        else:
            self._state = KillSwitchState.ACTIVE_COMPLETE
            results["state"] = self._state.value

        self._persist_state(self._state.value)
        return results

    def deactivate(self) -> None:
        """Deactivate kill switch — clear pause reasons and allow trading to resume."""
        self._active = False
        self._state = KillSwitchState.IDLE
        self._reason = None
        self.pause_reasons.clear()
        self._persist_state("deactivated")
        self._sink.record_kill_switch_active(False)
        self._sync_degradation("kill_switch_deactivated")
        logger.info("Kill switch deactivated — trading may resume")

    def check(self) -> dict[str, Any]:
        """Return current kill switch status."""
        return {
            "active": self._active,
            "reason": self._reason,
        }
