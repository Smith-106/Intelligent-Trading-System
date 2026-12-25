"""IAF correlation prune → CPCV research pipeline (never hard-bind entry).

W2-PR3 anti-leakage upgrade:
- Feature correlation pruning (``prune_correlated_factors``) is executed
  strictly INSIDE each CPCV training fold via ``fold_fit_fn`` so no OOS
  correlation information ever leaks into feature selection.
- Always sets ``hard_bind_entry=False`` and ``promotion_eligible=False``.
"""

from __future__ import annotations

from math import comb
from typing import Any

import numpy as np
import pandas as pd

from quantflow.strategy.research.iaf_prune import (
    IAF_FACTOR_NAMES,
    PruneConfig,
    PruneResult,
    prune_correlated_factors,
)
from quantflow.strategy.research.n_trials_budget import TrialsBreakdown, account_n_trials
from quantflow.strategy.validation.cpcv import cpcv_backtest


def _compute_iaf_frame(df: pd.DataFrame) -> pd.DataFrame:
    from quantflow.indicators.engine import IndicatorEngine

    eng = IndicatorEngine()
    factors = eng.batch_calculate(df)
    cols = [c for c in IAF_FACTOR_NAMES if c in factors.columns]
    if not cols:
        raise ValueError("no IAF factor columns available (fail-closed)")
    return factors[cols].copy()


def research_signal_from_kept_factors(
    factor_frame: pd.DataFrame,
    kept: list[str],
    *,
    lag: int = 1,
) -> tuple[pd.Series, pd.Series]:
    """Lagged majority z-score long/flat signal (research only).

    Causal: factors are shifted by ``lag`` (>=1) before decision.
    """
    if lag < 1:
        raise ValueError("lag must be >= 1 (no look-ahead)")
    if not kept:
        raise ValueError("kept factors empty (fail-closed)")
    use = [c for c in kept if c in factor_frame.columns]
    if not use:
        raise ValueError("kept factors not present in frame")

    z = factor_frame[use].astype(float)
    mu = z.rolling(100, min_periods=30).mean()
    sd = z.rolling(100, min_periods=30).std().replace(0.0, np.nan)
    zz = (z - mu) / sd
    score = zz.mean(axis=1)
    score_lag = score.shift(lag)
    long = (score_lag > 0).fillna(False).astype(bool)
    prev = long.shift(1).fillna(False).astype(bool)
    entries = long & ~prev
    exits = (~long) & prev
    return entries.astype(bool), exits.astype(bool)


def run_iaf_prune_cpcv(
    df: pd.DataFrame,
    *,
    threshold: float = 0.7,
    method: str = "spearman",
    cpcv_groups: int = 6,
    cpcv_test_groups: int = 2,
    fee: float = 0.001,
    lag: int = 1,
) -> dict[str, Any]:
    """Run in-fold IAF feature pruning inside CPCV — never bind entry."""
    if df is None or df.empty or "close" not in df.columns:
        raise ValueError("df with close required (fail-closed)")

    frame = _compute_iaf_frame(df)
    close = df["close"].astype(float)
    aligned_frame = frame.reindex(close.index)
    factor_cols = list(aligned_frame.columns)
    prune_cfg = PruneConfig(threshold=threshold, method=method)

    # W2-PR3: feature pruning runs strictly inside each CPCV training fold.
    fold_prunes: list[PruneResult] = []

    def _fit_fold(train_frame: pd.DataFrame) -> dict[str, Any]:
        rep = prune_correlated_factors(
            train_frame[factor_cols],
            columns=factor_cols,
            config=prune_cfg,
        )
        fold_prunes.append(rep)
        return {"kept": list(rep.kept)}

    def _signal_fold(slice_frame: pd.DataFrame, **params: Any) -> tuple[pd.Series, pd.Series]:
        kept_cols = list(params.get("kept") or factor_cols)
        return research_signal_from_kept_factors(slice_frame[factor_cols], kept_cols, lag=lag)

    cpcv_paths = comb(cpcv_groups, cpcv_test_groups) if cpcv_groups >= cpcv_test_groups else 0
    breakdown = TrialsBreakdown(
        barrier_grid=0,
        optimize_trials=0,
        cpcv_paths=int(cpcv_paths),
        wfo_windows=0,
        manual_sweeps=1,
        other=0,
    )
    acc = account_n_trials(breakdown)

    # Placeholder boolean arrays — real signals are generated per fold via signal_fn + fold_fit_fn.
    empty_sig = pd.Series(False, index=close.index)
    data_with_close = aligned_frame.copy()
    data_with_close["close"] = close.to_numpy()

    cpcv = cpcv_backtest(
        close,
        empty_sig,
        empty_sig,
        n_groups=cpcv_groups,
        n_test_groups=cpcv_test_groups,
        fee=fee,
        signal_fn=_signal_fold,
        data=data_with_close,
        fold_fit_fn=_fit_fold,
    )

    if fold_prunes:
        summary_prune = fold_prunes[0]
        per_fold_kept = [list(r.kept) for r in fold_prunes]
    else:
        # Mocked cpcv_backtest fallback: summarize on first 70% train slice only (never full sample).
        train_cut = max(30, int(len(aligned_frame) * 0.7))
        summary_prune = prune_correlated_factors(
            aligned_frame.iloc[:train_cut],
            columns=factor_cols,
            config=prune_cfg,
        )
        per_fold_kept = [list(summary_prune.kept)]

    ref_entries, ref_exits = research_signal_from_kept_factors(
        aligned_frame, summary_prune.kept, lag=lag
    )

    pbo = float(cpcv.get("pbo", 1.0) or 1.0)
    cpcv_pass = bool(cpcv.get("passed", pbo < 0.5))

    return {
        "promotion_eligible": False,
        "hard_bind_entry": False,
        "research_only": True,
        "in_fold_pruning": True,
        "note": (
            "IAF prune→CPCV is research evidence only; "
            "do NOT hard-bind kept factors into live/paper entry defaults or freeze contracts"
        ),
        "prune": {
            **summary_prune.to_dict(),
            "in_fold_pruning": True,
            "per_fold_kept": per_fold_kept,
        },
        "signal": {
            "type": "lagged_majority_zscore",
            "lag": lag,
            "kept": list(summary_prune.kept),
            "n_entries": int(ref_entries.sum()),
            "n_exits": int(ref_exits.sum()),
        },
        "n_trials_accounted": acc.n_trials_accounted,
        "n_trials_breakdown": acc.breakdown,
        "underreported": acc.underreported,
        "cpcv": {
            "passed": cpcv_pass,
            "pbo": pbo,
            "decision": "PASS" if cpcv_pass else "NO-GO",
            "raw": {
                k: cpcv.get(k)
                for k in (
                    "pbo",
                    "passed",
                    "n_paths",
                    "oos_sharpe_mean",
                    "is_sharpe_mean",
                    "optimized",
                )
                if k in cpcv
            },
        },
        "research_go": "GO_DISCUSS" if cpcv_pass and not acc.underreported else "NO-GO",
    }
