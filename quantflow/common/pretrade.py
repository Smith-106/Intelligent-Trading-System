"""L0 pre-trade hard-guard & 4-tier degradation contracts (W1-PR3).

Layer: L0 (``quantflow.common``) — pure stdlib dataclasses / enums / Protocol.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum
from typing import Protocol, runtime_checkable

__all__ = [
    "DegradationTier",
    "HardRiskLimits",
    "PreTradeCheckRequest",
    "PreTradeDecision",
    "PreTradeHardGuard",
]


class DegradationTier(IntEnum):
    """4-tier graceful degradation ladder (personal-edition SRE posture).

    Ordered by severity so effective tier across multiple active fault sources
    is simply ``max(active_tiers)``:
    - ``TIER_0_NORMAL`` (0): full trading + auxiliary/UI/AI features active.
    - ``TIER_1_SHED_AUX`` (1): shed non-critical auxiliary/AI/dashboard tasks;
      core signal -> risk -> execution pipeline stays active.
    - ``TIER_2_CANCEL_ONLY`` (2): block all new risk-increasing entries while
      keeping cancellations and ``reduce_only`` risk-reducing closes allowed.
    - ``TIER_3_HARD_STOP`` (3): block all routed orders (emergency KillSwitch).
    """

    TIER_0_NORMAL = 0
    TIER_1_SHED_AUX = 1
    TIER_2_CANCEL_ONLY = 2
    TIER_3_HARD_STOP = 3


@dataclass(frozen=True, slots=True)
class HardRiskLimits:
    """Gateway-level hard risk limits independent of strategy/L4 logic."""

    enabled: bool = True
    max_order_notional: float = 50_000.0
    max_gross_notional: float = 200_000.0
    price_collar_pct: float = 0.05
    daily_loss_limit: float = -0.05
    max_drawdown: float = -0.15
    max_orders_per_minute: int = 30


@dataclass(frozen=True, slots=True)
class PreTradeCheckRequest:
    """Immutable snapshot evaluated by :class:`PreTradeHardGuard`."""

    symbol: str
    side: str
    quantity: float
    price: float
    reference_price: float | None = None
    reduce_only: bool = False
    strategy_id: str = ""
    client_order_id: str = ""
    correlation_id: str = ""
    current_gross_notional: float = 0.0
    current_daily_pnl_pct: float = 0.0
    current_drawdown_pct: float = 0.0


@dataclass(frozen=True, slots=True)
class PreTradeDecision:
    """Outcome of a single L5 pre-trade hard-guard evaluation."""

    allowed: bool
    code: str = "ok"
    reason: str = ""
    tier: DegradationTier = DegradationTier.TIER_0_NORMAL


@runtime_checkable
class PreTradeHardGuard(Protocol):
    """Unbypassable L5 gateway pre-trade risk check contract."""

    def check(self, request: PreTradeCheckRequest) -> PreTradeDecision:
        """Evaluate ``request`` against hard gateway limits and return decision."""
        ...
