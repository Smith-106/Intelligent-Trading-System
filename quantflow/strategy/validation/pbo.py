"""PBO — Probability of Backtest Overfitting & Multi-Strategy CSCV-PBO.

Implements:
- :func:`compute_cscv_pbo`: Bailey, Borwein, López de Prado & Zhu (2015)
  Combinatorially Symmetric Cross-Validation (CSCV) over a ``(T × M)`` matrix
  of candidate strategy/parameter return series (W2-PR3).
- :func:`probability_of_overfitting`: Backward-compatible single-strategy CPCV
  overfitting ratio.
"""

from __future__ import annotations

import logging
import math
from itertools import combinations
from typing import Any

import numpy as np
import numpy.typing as npt
import pandas as pd
from scipy.stats import rankdata

from quantflow.strategy.validation._common import sanitize_metric_array

logger = logging.getLogger(__name__)


def _sanitize_metric_array(values: list[float]) -> npt.NDArray[np.float64]:
    """Normalize validation metrics to finite floats (delegates to _common)."""
    return sanitize_metric_array(values)


def _pbo_failure_result(reason: str) -> dict[str, Any]:
    return {
        "pbo": 1.0,
        "overfit_paths": 0,
        "total_paths": 0,
        "is_return_mean": 0.0,
        "oos_return_mean": 0.0,
        "rank_correlation": 0.0,
        "passed": False,
        "reason": reason,
    }


def _column_sharpes(block_returns: np.ndarray, annualize_factor: float) -> np.ndarray:
    """Compute per-strategy Sharpe ratios for a ``(T_sub, M)`` return array."""
    means = np.mean(block_returns, axis=0)
    stds = np.std(block_returns, axis=0, ddof=1)
    scale = math.sqrt(max(float(annualize_factor), 1.0))
    return np.where(stds > 1e-12, (means / stds) * scale, 0.0)


def compute_cscv_pbo(
    returns_matrix: pd.DataFrame | np.ndarray,
    *,
    n_blocks: int = 8,
    annualize_factor: float = 252.0,
    max_combinations: int | None = None,
    pbo_ceiling: float = 0.25,
) -> dict[str, Any]:
    """Compute Bailey et al. (2015) multi-strategy ``(T × M)`` CSCV-PBO.

    Algorithm:
    1. Partition ``T`` return observations into ``S = n_blocks`` (even) equal blocks.
    2. For each of the ``C(S, S/2)`` symmetric IS/OOS block combinations ``(J, J_bar)``:
       - Select the IS-optimal strategy ``m* = argmax_m SR_IS(m)``.
       - Compute its OOS relative rank ``w_bar = rank_OOS(m*) / (M + 1) in (0, 1)``.
       - Compute logit ``lambda_c = ln(w_bar / (1 - w_bar))``.
    3. ``PBO = mean(lambda_c <= 0)`` — probability that the IS-selected strategy
       underperforms the OOS median across all ``M`` candidates.

    Args:
        returns_matrix: 2D array or DataFrame of shape ``(T, M)`` with ``M >= 2``
            candidate strategies/parameterizations.
        n_blocks: Even number of chronological blocks ``S >= 2`` (default 8 -> 70
            combinations; use 16 for 12,870 combinations).
        annualize_factor: Annualization factor for Sharpe evaluation.
        max_combinations: Optional deterministic cap on combinations when ``S`` is large.

    Returns:
        Dict with ``pbo``, ``logits``, ``relative_ranks``, ``prob_loss``,
        ``n_combinations``, ``n_strategies``, ``n_blocks``, ``passed`` (``pbo < 0.5``).
    """
    arr = np.asarray(returns_matrix, dtype=float)
    if arr.ndim != 2:
        raise ValueError(f"returns_matrix must be 2D (T x M), got ndim={arr.ndim}")
    t_obs, m_strats = arr.shape
    if m_strats < 2:
        raise ValueError(f"CSCV-PBO requires at least 2 strategies (M >= 2), got M={m_strats}")
    if n_blocks < 2 or n_blocks % 2 != 0:
        raise ValueError(f"n_blocks must be an even integer >= 2, got {n_blocks}")
    if t_obs < n_blocks * 2:
        raise ValueError(
            f"CSCV-PBO requires at least 2 observations per block (T >= {n_blocks * 2}), got {t_obs}"
        )
    if not np.all(np.isfinite(arr)):
        arr = np.nan_to_num(arr, nan=0.0, posinf=0.0, neginf=0.0)

    blocks = np.array_split(arr, n_blocks, axis=0)
    half = n_blocks // 2
    all_combos = list(combinations(range(n_blocks), half))
    if max_combinations is not None and max_combinations > 0 and len(all_combos) > max_combinations:
        idxs = np.linspace(0, len(all_combos) - 1, max_combinations, dtype=int)
        combos = [all_combos[int(k)] for k in idxs]
    else:
        combos = all_combos

    logits: list[float] = []
    rel_ranks: list[float] = []
    oos_selected_sharpes: list[float] = []
    is_selected_sharpes: list[float] = []

    all_block_ids = set(range(n_blocks))
    for is_ids in combos:
        oos_ids = sorted(all_block_ids.difference(is_ids))
        is_mat = np.concatenate([blocks[k] for k in is_ids], axis=0)
        oos_mat = np.concatenate([blocks[k] for k in oos_ids], axis=0)

        sr_is = _column_sharpes(is_mat, annualize_factor)
        sr_oos = _column_sharpes(oos_mat, annualize_factor)

        best_m = int(np.argmax(sr_is))
        # 1-based ascending average rank: 1 = worst OOS, M = best OOS
        ranks_oos = rankdata(sr_oos, method="average")
        w_bar = float(ranks_oos[best_m]) / float(m_strats + 1)
        logit = math.log(w_bar / (1.0 - w_bar))

        rel_ranks.append(w_bar)
        logits.append(logit)
        is_selected_sharpes.append(float(sr_is[best_m]))
        oos_selected_sharpes.append(float(sr_oos[best_m]))

    logits_arr = np.asarray(logits, dtype=float)
    oos_arr = np.asarray(oos_selected_sharpes, dtype=float)
    pbo = float(np.mean(logits_arr <= 0.0))
    prob_loss = float(np.mean(oos_arr <= 0.0))

    return {
        "pbo": pbo,
        "prob_loss": prob_loss,
        "n_combinations": len(combos),
        "n_strategies": int(m_strats),
        "n_blocks": int(n_blocks),
        "mean_logit": float(np.mean(logits_arr)),
        "median_logit": float(np.median(logits_arr)),
        "mean_relative_rank": float(np.mean(rel_ranks)),
        "is_selected_sharpe_mean": float(np.mean(is_selected_sharpes)),
        "oos_selected_sharpe_mean": float(np.mean(oos_arr)),
        "logits": logits,
        "relative_ranks": rel_ranks,
        "pbo_ceiling": float(pbo_ceiling),
        "passed": pbo <= float(pbo_ceiling),
    }


def probability_of_overfitting(
    close: pd.Series,
    entries: pd.Series,
    exits: pd.Series,
    n_groups: int = 8,
    n_test_groups: int = 2,
    embargo_pct: float = 0.01,
    initial_capital: float = 10000.0,
    fee: float = 0.001,
) -> dict[str, Any]:
    """Calculate PBO using the CPCV framework (single-strategy legacy interface)."""
    from quantflow.strategy.research.backtest import BacktestEngine
    from quantflow.strategy.validation.cpcv import _eval_segmented_backtest, split_cpcv

    n_bars = len(close)
    try:
        splits = split_cpcv(n_bars, n_groups, n_test_groups, embargo_pct)
    except ValueError as exc:
        logger.warning("PBO skipped: %s", exc)
        return _pbo_failure_result(str(exc))
    engine = BacktestEngine()

    is_returns: list[float] = []
    oos_returns: list[float] = []

    for i, (train_idx, test_idx) in enumerate(splits):
        try:
            _sh, is_ret, _dd, _tr, _wr = _eval_segmented_backtest(
                engine,
                close,
                entries,
                exits,
                train_idx,
                initial_capital=initial_capital,
                fee=fee,
                strategy_id=f"pbo_is_{i}",
            )
            is_returns.append(is_ret)
        except Exception:
            is_returns.append(float("nan"))

        try:
            _sh, oos_ret, _dd, _tr, _wr = _eval_segmented_backtest(
                engine,
                close,
                entries,
                exits,
                test_idx,
                initial_capital=initial_capital,
                fee=fee,
                strategy_id=f"pbo_oos_{i}",
            )
            oos_returns.append(oos_ret)
        except Exception:
            oos_returns.append(float("nan"))

    is_raw = np.asarray(is_returns, dtype=float)
    oos_raw = np.asarray(oos_returns, dtype=float)
    finite = np.isfinite(is_raw) & np.isfinite(oos_raw)
    n_valid_paths = int(finite.sum())

    if n_valid_paths > 0:
        is_positive = is_raw[finite] > 0
        oos_negative = oos_raw[finite] <= 0
        overfit_paths = int(np.sum(is_positive & oos_negative))
        pbo = overfit_paths / n_valid_paths
    else:
        overfit_paths = 0
        pbo = 1.0
    total_paths = len(splits)

    if n_valid_paths > 1 and np.nanstd(is_raw) > 0 and np.nanstd(oos_raw) > 0:
        rank_correlation = float(
            pd.Series(is_raw[finite])
            .rank()
            .corr(pd.Series(oos_raw[finite]).rank(), method="pearson")
        )
    else:
        rank_correlation = 0.0

    result = {
        "pbo": float(pbo),
        "overfit_paths": overfit_paths,
        "total_paths": total_paths,
        "n_valid_paths": n_valid_paths,
        "is_return_mean": float(np.nanmean(is_raw)) if n_valid_paths > 0 else 0.0,
        "oos_return_mean": float(np.nanmean(oos_raw)) if n_valid_paths > 0 else 0.0,
        "rank_correlation": rank_correlation,
        "passed": pbo < 0.5,
    }

    logger.info(
        "PBO: %.3f (%d/%d overfit paths), rank_corr=%.3f, passed=%s",
        pbo,
        overfit_paths,
        total_paths,
        result["rank_correlation"],
        result["passed"],
    )
    return result
