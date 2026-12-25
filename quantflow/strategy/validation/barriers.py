"""Triple-Barrier labeling & per-bar Minimum Track Record Length (MinTRL).

Based on Marcos López de Prado (2018), *Advances in Financial Machine Learning*,
and Bailey & López de Prado (2012), *The Sharpe Ratio Efficient Frontier*.
"""

from __future__ import annotations

import logging
import math
from typing import Any

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


def triple_barrier_labels(
    close: pd.Series,
    profit_take_pct: float = 0.02,
    stop_loss_pct: float = 0.02,
    max_holding: int = 20,
) -> pd.DataFrame:
    """Generate triple-barrier labels for price series.

    Returns DataFrame with columns:
    - label: 1 (profit hit first), -1 (stop hit first), 0 (time barrier)
    - barrier_hit: which barrier was touched first
    - holding_period: number of bars until barrier hit
    """
    labels = []
    n = len(close)

    for i in range(n):
        entry_price = close.iloc[i]
        profit_target = entry_price * (1 + profit_take_pct)
        stop_target = entry_price * (1 - stop_loss_pct)
        end_bar = min(i + max_holding, n)

        label = 0
        barrier = "time"
        hold = end_bar - i

        for j in range(i + 1, end_bar):
            price = close.iloc[j]
            if price >= profit_target:
                label = 1
                barrier = "profit"
                hold = j - i
                break
            elif price <= stop_target:
                label = -1
                barrier = "stop"
                hold = j - i
                break

        labels.append(
            {
                "label": label,
                "barrier_hit": barrier,
                "holding_period": hold,
            }
        )

    return pd.DataFrame(labels, index=close.index)


def summarize_triple_barrier_labels(labels: pd.DataFrame) -> dict[str, Any]:
    """Summarize triple-barrier label balance and holding horizon for gate diagnostics."""
    n = len(labels)
    if n == 0:
        return {
            "n_obs": 0,
            "profit_count": 0,
            "stop_count": 0,
            "time_count": 0,
            "profit_ratio": 0.0,
            "stop_ratio": 0.0,
            "mean_holding_bars": 0.0,
            "passed": False,
        }
    lbl = labels["label"]
    profit_n = int((lbl == 1).sum())
    stop_n = int((lbl == -1).sum())
    time_n = int((lbl == 0).sum())
    mean_hold = float(labels["holding_period"].mean())
    decisive = profit_n + stop_n
    return {
        "n_obs": n,
        "profit_count": profit_n,
        "stop_count": stop_n,
        "time_count": time_n,
        "profit_ratio": profit_n / n,
        "stop_ratio": stop_n / n,
        "mean_holding_bars": mean_hold,
        "passed": decisive > 0,
    }


def minimum_track_record_length(
    sharpe: float,
    skew: float = 0.0,
    kurtosis: float = 3.0,
    confidence: float = 0.95,
    *,
    excess_kurtosis: float | None = None,
    annualize_factor: int = 252,
    is_annualized: bool = True,
    sr_benchmark: float = 0.0,
    observed_length: int | None = None,
) -> dict[str, Any]:
    """Calculate per-bar Minimum Track Record Length (Bailey & López de Prado, 2012).

    Formula (per-bar scale ``sr_bar = sr_ann / sqrt(A)``):
        ``MinTRL = 1 + (1 - skew*sr_bar + (gamma4_excess + 2)/4 * sr_bar^2) * (Z_a / (sr_bar - sr_bench))^2``
    """
    from scipy import stats

    if sharpe <= sr_benchmark:
        return {"min_trl": float("inf"), "passed": False, "reason": "non_positive_sharpe"}

    ann_factor = max(int(annualize_factor), 1)
    scale = math.sqrt(ann_factor)
    sr_bar = float(sharpe) / scale if is_annualized else float(sharpe)
    bench_bar = float(sr_benchmark) / scale if is_annualized else float(sr_benchmark)
    gamma4_excess = float(excess_kurtosis) if excess_kurtosis is not None else float(kurtosis) - 3.0

    z_alpha = float(stats.norm.ppf(confidence))
    adj_factor = 1.0 - float(skew) * sr_bar + ((gamma4_excess + 2.0) / 4.0) * (sr_bar**2)
    min_trl_float = 1.0 + max(adj_factor, 1e-10) * (z_alpha / (sr_bar - bench_bar)) ** 2
    min_trl = int(np.ceil(min_trl_float))

    out: dict[str, Any] = {
        "min_trl": min_trl,
        "min_trl_years": min_trl / float(ann_factor),
        "sharpe": float(sharpe),
        "sharpe_per_bar": sr_bar,
        "confidence": float(confidence),
        "adjusted_factor": adj_factor,
        "excess_kurtosis": gamma4_excess,
        "annualize_factor": ann_factor,
    }
    if observed_length is not None:
        out["observed_length"] = int(observed_length)
        out["passed"] = int(observed_length) >= min_trl
    return out
