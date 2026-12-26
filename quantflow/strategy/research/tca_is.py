"""Perold (1988) 4-component Implementation Shortfall attribution engine (W2-PR1).

Exact decomposition for each order with side sign ``s`` (+1 BUY, -1 SELL),
target quantity ``Q``, filled quantity ``q`` (``0 <= q <= Q``), decision price
``P_d``, arrival price ``P_0``, execution VWAP ``P_exec``, benchmark close
``P_T``, and explicit fee ``F``:

    IS = R_paper - R_realized
       = F                                  (explicit cost)
       + s * q * (P_0 - P_d)                (delay cost)
       + s * q * (P_exec - P_0)             (market impact)
       + s * (Q - q) * (P_T - P_d)          (opportunity / missed-trade cost)

All four components are normalized to basis points of total target decision
notional ``sum(Q_i * P_{d,i})``.
"""

from __future__ import annotations

import math
from collections.abc import Sequence

from quantflow.common.monitoring_sink import MonitoringSink
from quantflow.common.tca_models import (
    ImplementationShortfallReport,
    ISDiagnosticBand,
    OrderExecutionSample,
)

IS_EXCELLENT_MAX_SHARE = 0.25
IS_TUNE_MAX_SHARE = 0.50


def classify_is_band(is_share_of_alpha: float) -> ISDiagnosticBand:
    """Map IS-to-alpha ratio into the Perold operational diagnostic band."""
    if is_share_of_alpha < IS_EXCELLENT_MAX_SHARE:
        return ISDiagnosticBand.EXCELLENT
    if is_share_of_alpha <= IS_TUNE_MAX_SHARE:
        return ISDiagnosticBand.TUNE_EXECUTION
    return ISDiagnosticBand.STOP_SIGNAL_RESEARCH


def _side_sign(side: str) -> float:
    norm = side.strip().lower()
    if norm in ("buy", "long"):
        return 1.0
    if norm in ("sell", "short"):
        return -1.0
    raise ValueError(f"Unsupported side for IS attribution: {side!r}")


def _validate_sample(sample: OrderExecutionSample) -> float:
    sign = _side_sign(sample.side)
    for name, val in (
        ("decision_price", sample.decision_price),
        ("arrival_price", sample.arrival_price),
        ("benchmark_close_price", sample.benchmark_close_price),
    ):
        if not math.isfinite(val) or val <= 0.0:
            raise ValueError(f"{name} must be finite and positive, got {val!r}")
    if not math.isfinite(sample.target_qty) or sample.target_qty <= 0.0:
        raise ValueError(f"target_qty must be finite and positive, got {sample.target_qty!r}")
    if not math.isfinite(sample.filled_qty) or sample.filled_qty < 0.0:
        raise ValueError(f"filled_qty must be finite and >= 0, got {sample.filled_qty!r}")
    if sample.filled_qty > sample.target_qty + 1e-12:
        raise ValueError(
            f"filled_qty ({sample.filled_qty}) cannot exceed target_qty ({sample.target_qty})"
        )
    if sample.filled_qty > 0.0 and (not math.isfinite(sample.exec_price) or sample.exec_price <= 0):
        raise ValueError("exec_price must be finite and positive when filled_qty > 0")
    if not math.isfinite(sample.explicit_fee) or sample.explicit_fee < 0.0:
        raise ValueError(f"explicit_fee must be finite and >= 0, got {sample.explicit_fee!r}")
    return sign


def compute_implementation_shortfall(
    samples: Sequence[OrderExecutionSample],
    *,
    symbol: str = "PORTFOLIO",
    paper_alpha_bps: float | None = None,
    monitoring_sink: MonitoringSink | None = None,
) -> ImplementationShortfallReport:
    """Compute Perold 4-component Implementation Shortfall across order samples.

    Optionally pushes the resulting component bps to ``monitoring_sink.record_is_bps``.
    """
    if not samples:
        report = ImplementationShortfallReport(
            symbol=symbol,
            n_orders=0,
            total_target_notional=0.0,
            total_filled_notional=0.0,
            fill_rate=0.0,
            explicit_cost_bps=0.0,
            delay_cost_bps=0.0,
            market_impact_bps=0.0,
            opportunity_cost_bps=0.0,
            total_is_bps=0.0,
            paper_alpha_bps=0.0 if paper_alpha_bps is None else float(paper_alpha_bps),
            is_share_of_alpha=0.0,
            diagnostic_band=ISDiagnosticBand.INSUFFICIENT_SAMPLE,
            blocks_live_promotion=True,
        )
        if monitoring_sink is not None:
            monitoring_sink.record_is_bps(
                symbol=symbol,
                total_is_bps=0.0,
                explicit_bps=0.0,
                delay_bps=0.0,
                impact_bps=0.0,
                opportunity_bps=0.0,
            )
        return report

    total_target_notional = 0.0
    total_filled_notional = 0.0
    explicit_sum = 0.0
    delay_sum = 0.0
    impact_sum = 0.0
    opportunity_sum = 0.0
    paper_pnl_sum = 0.0

    for sample in samples:
        sign = _validate_sample(sample)
        q_target = float(sample.target_qty)
        q_filled = min(float(sample.filled_qty), q_target)
        q_missed = max(0.0, q_target - q_filled)

        p_d = float(sample.decision_price)
        p_0 = float(sample.arrival_price)
        p_exec = float(sample.exec_price) if q_filled > 0.0 else p_0
        p_t = float(sample.benchmark_close_price)

        total_target_notional += q_target * p_d
        total_filled_notional += q_filled * p_d

        explicit_sum += float(sample.explicit_fee)
        delay_sum += sign * q_filled * (p_0 - p_d)
        impact_sum += sign * q_filled * (p_exec - p_0)
        opportunity_sum += sign * q_missed * (p_t - p_d)
        paper_pnl_sum += sign * q_target * (p_t - p_d)

    scale = 10_000.0 / total_target_notional
    explicit_bps = explicit_sum * scale
    delay_bps = delay_sum * scale
    impact_bps = impact_sum * scale
    opportunity_bps = opportunity_sum * scale
    total_is_bps = explicit_bps + delay_bps + impact_bps + opportunity_bps
    fill_rate = total_filled_notional / total_target_notional

    resolved_alpha_bps = (
        float(paper_alpha_bps) if paper_alpha_bps is not None else paper_pnl_sum * scale
    )
    if resolved_alpha_bps > 0.0:
        is_share = total_is_bps / resolved_alpha_bps
    elif total_is_bps > 0.0:
        is_share = 1.0
    else:
        is_share = 0.0

    if total_filled_notional <= 0.0:
        band = ISDiagnosticBand.INSUFFICIENT_SAMPLE
        blocks_live = True
    else:
        band = classify_is_band(is_share)
        blocks_live = band == ISDiagnosticBand.STOP_SIGNAL_RESEARCH
    report = ImplementationShortfallReport(
        symbol=symbol,
        n_orders=len(samples),
        total_target_notional=total_target_notional,
        total_filled_notional=total_filled_notional,
        fill_rate=fill_rate,
        explicit_cost_bps=explicit_bps,
        delay_cost_bps=delay_bps,
        market_impact_bps=impact_bps,
        opportunity_cost_bps=opportunity_bps,
        total_is_bps=total_is_bps,
        paper_alpha_bps=resolved_alpha_bps,
        is_share_of_alpha=is_share,
        diagnostic_band=band,
        blocks_live_promotion=blocks_live,
    )
    if monitoring_sink is not None:
        monitoring_sink.record_is_bps(
            symbol=symbol,
            total_is_bps=total_is_bps,
            explicit_bps=explicit_bps,
            delay_bps=delay_bps,
            impact_bps=impact_bps,
            opportunity_bps=opportunity_bps,
        )
    return report
