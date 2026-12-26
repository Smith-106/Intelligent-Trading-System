"""L3 quantitative rigor & TCA validation contracts (SEAM-QI-03)."""

from __future__ import annotations

import math
from dataclasses import dataclass

from quantflow.common.feature_protocol import OpenInterestUnit
from quantflow.common.tca_models import ImplementationShortfallReport


@dataclass(frozen=True, slots=True)
class NonGaussianDSRInput:
    """Per-bar return moments required for Lo (2002) / Bailey-Lopez de Prado DSR."""

    observed_sharpe: float
    n_trials: int
    sample_length: int
    annualize_factor: int
    skew: float
    excess_kurtosis: float
    sr_variance_trials: float | None = None

    def is_valid(self) -> bool:
        return (
            self.n_trials >= 1
            and self.sample_length >= 30
            and self.annualize_factor >= 1
            and all(
                math.isfinite(v) for v in (self.observed_sharpe, self.skew, self.excess_kurtosis)
            )
        )


@dataclass(frozen=True, slots=True)
class Model5CostDragSpec:
    """Full net-cost specification for Model-5 simple-baseline excess gate."""

    taker_fee: float = 0.001
    slippage: float = 0.001
    assumed_abs_funding_per_8h: float = 0.0001
    compute_cost_pct: float = 0.05
    latency_cost_pct: float = 0.05
    is_drag_pct: float = 0.10


@dataclass(frozen=True, slots=True)
class CanonicalOIUnitPolicy:
    """Enforces single physical unit in MetaFeatureEngine (bans mixed-unit fallback)."""

    required_unit: OpenInterestUnit = OpenInterestUnit.USD
    forbid_mixed_unit_fallback: bool = True


def assert_nonzero_fill_is_report(report: ImplementationShortfallReport) -> None:
    """Fail-closed guard preventing 0-fill ImplementationShortfall fake passes."""
    if (
        report.n_orders <= 0
        or not math.isfinite(report.total_filled_notional)
        or report.total_filled_notional <= 0.0
    ):
        raise ValueError("INSUFFICIENT_SAMPLE: 0-fill IS report blocks live promotion")
    if report.blocks_live_promotion:
        raise ValueError(f"IS blocks promotion: band={report.diagnostic_band.value}")
