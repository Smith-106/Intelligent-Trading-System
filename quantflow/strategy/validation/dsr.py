"""DSR — Deflated Sharpe Ratio (Bailey & López de Prado, 2014).

W2-PR3 mathematical fixes:
- Computes DSR strictly on the per-bar Sharpe scale (``sr_bar = sr_ann / sqrt(A)``),
  guaranteeing scale invariance across 1d vs 1h frequencies.
- Uses Fisher excess kurtosis ``gamma4_excess`` with Lo (2002) non-normal variance
  ``(1 - skew * sr_bar + (gamma4_excess + 2) / 4 * sr_bar**2) / (T - 1)``.
- Reads honest ``(N_trials, V[{SR_n}])`` directly from a hash-chained
  :class:`TrialLedger` when provided (fail-closed if tampered).
- Degenerates cleanly to Probabilistic Sharpe Ratio (PSR) when ``N_trials == 1``.
"""

from __future__ import annotations

import logging
import math
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

from quantflow.common.trial_ledger import TrialLedger

logger = logging.getLogger(__name__)

EULER_MASCHERONI = 0.5772156649015329


def deflated_sharpe_ratio(
    observed_sharpe: float,
    n_trials: int,
    skew: float = 0.0,
    kurtosis: float = 3.0,
    sample_length: int = 252,
    annualize_factor: int = 252,
    *,
    excess_kurtosis: float | None = None,
    is_annualized: bool = True,
    sr_benchmark: float = 0.0,
    sr_variance_trials: float | None = None,
    trial_ledger: TrialLedger | None = None,
    strategy_id: str | None = None,
    symbol: str | None = None,
    returns: pd.Series | np.ndarray | None = None,
) -> dict[str, Any]:
    """Calculate the per-bar Deflated Sharpe Ratio (or PSR when ``n_trials == 1``).

    Args:
        observed_sharpe: Best observed Sharpe ratio across trials (annualized
            by default when ``is_annualized=True``).
        n_trials: Number of independent strategy/parameter trials tested.
        skew: Sample skewness of per-bar returns.
        kurtosis: Pearson kurtosis of per-bar returns (3.0 for normal). Ignored
            when ``excess_kurtosis`` is explicitly provided.
        sample_length: Number of return observations ``T``.
        annualize_factor: Bars per year (e.g., 252 daily, 8760 hourly).
        excess_kurtosis: Fisher excess kurtosis (0.0 for normal). Preferred over
            ``kurtosis`` to avoid Pearson/Fisher confusion.
        is_annualized: Whether ``observed_sharpe``, ``sr_benchmark``, and
            ``sr_variance_trials`` are expressed on the annualized scale.
        sr_benchmark: Null benchmark Sharpe (used for PSR when ``n_trials == 1``
            or as floor for ``SR*``).
        sr_variance_trials: Cross-trial Sharpe variance ``V[{SR_n}]`` (same scale
            as ``observed_sharpe``). When ``None``, read from ``trial_ledger`` or
            defaulted to the independent null per-bar variance ``1 / (T - 1)``.
        trial_ledger: Optional tamper-evident :class:`TrialLedger` providing
            honest ``(N_trials, V[{SR_n}])``.
        strategy_id: Optional strategy filter when querying ``trial_ledger``.
        symbol: Optional symbol filter when querying ``trial_ledger``.
        returns: Optional 1D per-bar return series; when provided, computes
            per-bar SR, skewness, Fisher excess kurtosis, and ``T`` directly.

    Returns:
        Dict containing ``dsr``, ``passed``, per-bar and annualized diagnostics.
    """
    ann_factor = max(int(annualize_factor), 1)
    scale = math.sqrt(ann_factor)

    effective_n = int(n_trials)
    ledger_sr_var: float | None = None
    if trial_ledger is not None:
        if not trial_ledger.verify_chain():
            return {
                "dsr": 0.0,
                "passed": False,
                "reason": "trial_ledger_tampered",
            }
        summary = trial_ledger.query_summary(strategy_id=strategy_id, symbol=symbol)
        effective_n = max(effective_n, summary.n_trials)
        if summary.sr_variance > 0.0:
            ledger_sr_var = summary.sr_variance

    if effective_n < 1:
        return {"dsr": 0.0, "passed": False, "reason": "no_trials"}

    if returns is not None:
        arr = np.asarray(returns, dtype=float)
        arr = arr[np.isfinite(arr)]
        sample_length = len(arr)
        std = float(np.std(arr, ddof=1)) if sample_length >= 2 else 0.0
        sr_bar = float(np.mean(arr) / std) if std > 0.0 else 0.0
        observed_out = sr_bar * scale if is_annualized else sr_bar
        skew_val = float(stats.skew(arr, bias=False)) if sample_length >= 3 and std > 0.0 else 0.0
        gamma4_excess = (
            float(stats.kurtosis(arr, fisher=True, bias=False))
            if sample_length >= 4 and std > 0.0
            else 0.0
        )
    else:
        observed_out = float(observed_sharpe)
        sr_bar = observed_out / scale if is_annualized else observed_out
        skew_val = float(skew)
        gamma4_excess = (
            float(excess_kurtosis) if excess_kurtosis is not None else float(kurtosis) - 3.0
        )

    bench_bar = float(sr_benchmark) / scale if is_annualized else float(sr_benchmark)
    denom_t = max(int(sample_length) - 1, 1)

    if effective_n == 1:
        # Single pre-specified trial: DSR degenerates identically to PSR.
        expected_max_bar = bench_bar
        sr_star_bar = bench_bar
    else:
        raw_v = sr_variance_trials if sr_variance_trials is not None else ledger_sr_var
        if raw_v is not None and raw_v > 0.0:
            v_trials_bar = float(raw_v) / float(ann_factor) if is_annualized else float(raw_v)
        else:
            v_trials_bar = 1.0 / float(denom_t)
        z_max = _expected_max_sharpe(effective_n)
        if math.isinf(z_max):
            expected_max_bar = float("inf")
            sr_star_bar = float("inf")
        else:
            expected_max_bar = math.sqrt(v_trials_bar) * z_max
            sr_star_bar = max(expected_max_bar, bench_bar)

    # Bailey & López de Prado (2014) per-bar non-normal Sharpe variance:
    # Var(SR_bar) = (1 - gamma3 * SR_bar + (gamma4_excess + 2) / 4 * SR_bar^2) / (T - 1)
    sr_var_bar = (1.0 - skew_val * sr_bar + ((gamma4_excess + 2.0) / 4.0) * (sr_bar**2)) / float(
        denom_t
    )
    sr_std_bar = math.sqrt(max(sr_var_bar, 1e-12))

    if math.isinf(sr_star_bar):
        dsr = 0.0
        expected_max_out = float("inf")
    else:
        dsr = float(stats.norm.cdf((sr_bar - sr_star_bar) / sr_std_bar))
        expected_max_out = expected_max_bar * scale if is_annualized else expected_max_bar

    result: dict[str, Any] = {
        "dsr": dsr,
        "observed_sharpe": observed_out,
        "observed_sharpe_per_bar": sr_bar,
        "expected_max_sharpe": expected_max_out,
        "expected_max_sharpe_per_bar": expected_max_bar,
        "n_trials": effective_n,
        "sr_variance": sr_var_bar,
        "sr_variance_per_bar": sr_var_bar,
        "excess_kurtosis": gamma4_excess,
        "skew": skew_val,
        "sample_length": int(sample_length),
        "annualize_factor": ann_factor,
        "is_psr": effective_n == 1,
        "passed": dsr >= 0.95,
    }

    logger.info(
        "DSR: %.4f (observed=%.3f, sr_bar=%.4f, expected_max=%.3f, N=%d, psr=%s, passed=%s)",
        dsr,
        observed_out,
        sr_bar,
        expected_max_out,
        effective_n,
        result["is_psr"],
        result["passed"],
    )
    return result


def _expected_max_sharpe(n_trials: int) -> float:
    """Expected maximum of ``n_trials`` standard-normal trials (false-strategy theorem).

    - ``n_trials < 1``: invalid/empty trial set -> ``+inf`` (fail-closed).
    - ``n_trials == 1``: no multiple-testing selection bias -> ``0.0`` (PSR).
    - ``n_trials >= 2``: ``(1 - gamma) * Z^{-1}(1 - 1/N) + gamma * Z^{-1}(1 - 1/(N*e))``.
    """
    if n_trials < 1:
        return float("inf")
    if n_trials == 1:
        return 0.0
    try:
        z1 = float(stats.norm.ppf(1.0 - 1.0 / n_trials))
        z2 = float(stats.norm.ppf(1.0 - 1.0 / (n_trials * math.e)))
        return (1.0 - EULER_MASCHERONI) * z1 + EULER_MASCHERONI * z2
    except (ValueError, OverflowError) as e:
        logger.warning(
            "_expected_max_sharpe numerical failure for n_trials=%d: %s — "
            "returning +inf (DSR will fail-closed to 0.0)",
            n_trials,
            e,
        )
        return float("inf")
