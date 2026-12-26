"""L0 Transaction Cost Analysis (TCA) data contracts — Perold 4-component IS.

Defines pure, immutable models for Perold (1988) Implementation Shortfall
attribution so L3 research, L5 execution/replay, and L6 monitoring share one
canonical contract without cross-layer upward imports (W2-PR1 / SEAM-04).
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class ISDiagnosticBand(StrEnum):
    """Perold IS diagnostic bands relative to gross paper alpha.

    - ``EXCELLENT``: IS consumes < 25% of gross paper alpha.
    - ``TUNE_EXECUTION``: IS consumes 25%–50% of gross paper alpha (tune execution).
    - ``STOP_SIGNAL_RESEARCH``: IS consumes > 50% of gross paper alpha (blocks live promotion).
    - ``INSUFFICIENT_SAMPLE``: 0 orders or 0 filled notional (fail-closed, blocks live promotion).
    """

    EXCELLENT = "excellent"
    TUNE_EXECUTION = "tune_execution"
    STOP_SIGNAL_RESEARCH = "stop_signal_research"
    INSUFFICIENT_SAMPLE = "insufficient_sample"


@dataclass(frozen=True, slots=True)
class OrderExecutionSample:
    """Single order execution record for Perold 4-component IS attribution.

    Parameters
    ----------
    symbol:
        Instrument identifier (e.g. ``"BTC/USDT"``).
    side:
        ``"buy"`` or ``"sell"``.
    decision_price:
        Benchmark price when the trading decision was made (:math:`P_d`).
    arrival_price:
        Market price when the order arrived at the venue (:math:`P_0`).
    exec_price:
        Volume-weighted average fill price (:math:`P_{\\text{exec}}`). Ignored
        when ``filled_qty == 0``.
    benchmark_close_price:
        Period-end / reference close price (:math:`P_T`) used to value unfilled
        opportunity cost and gross paper alpha.
    target_qty:
        Desired order quantity (:math:`Q > 0`).
    filled_qty:
        Executed quantity (:math:`0 \\le q \\le Q`).
    explicit_fee:
        Explicit commissions and exchange fees paid in quote currency (:math:`\\ge 0`).
    """

    symbol: str
    side: str
    decision_price: float
    arrival_price: float
    exec_price: float
    benchmark_close_price: float
    target_qty: float
    filled_qty: float
    explicit_fee: float = 0.0


@dataclass(frozen=True, slots=True)
class ImplementationShortfallReport:
    """Perold 4-component Implementation Shortfall attribution summary.

    Invariant:
        ``total_is_bps == explicit_cost_bps + delay_cost_bps
        + market_impact_bps + opportunity_cost_bps``
    """

    symbol: str
    n_orders: int
    total_target_notional: float
    total_filled_notional: float
    fill_rate: float
    explicit_cost_bps: float
    delay_cost_bps: float
    market_impact_bps: float
    opportunity_cost_bps: float
    total_is_bps: float
    paper_alpha_bps: float
    is_share_of_alpha: float
    diagnostic_band: ISDiagnosticBand
    blocks_live_promotion: bool

    def to_dict(self) -> dict[str, Any]:
        """Serialize to a JSON-safe dictionary."""
        return {
            "symbol": self.symbol,
            "n_orders": self.n_orders,
            "total_target_notional": self.total_target_notional,
            "total_filled_notional": self.total_filled_notional,
            "fill_rate": self.fill_rate,
            "explicit_cost_bps": self.explicit_cost_bps,
            "delay_cost_bps": self.delay_cost_bps,
            "market_impact_bps": self.market_impact_bps,
            "opportunity_cost_bps": self.opportunity_cost_bps,
            "total_is_bps": self.total_is_bps,
            "paper_alpha_bps": self.paper_alpha_bps,
            "is_share_of_alpha": self.is_share_of_alpha,
            "diagnostic_band": self.diagnostic_band.value,
            "blocks_live_promotion": self.blocks_live_promotion,
        }
