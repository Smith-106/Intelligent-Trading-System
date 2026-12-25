"""CPCV — Combinatorial Purged Cross-Validation (W2-PR3).

Implements Bailey & López de Prado's CPCV with:
- Purge and embargo coupled to ``max(label_horizon, max_warmup)``
- Independent evaluation of contiguous OOS/IS segments (never concatenating
  discontinuous months into a single synthetic price path)
- Optional in-fold fitting hook (``fold_fit_fn``) so feature pruning / parameter
  selection happens strictly inside each training fold.
"""

from __future__ import annotations

import logging
import math
from collections.abc import Callable
from itertools import combinations
from typing import Any

import numpy as np
import numpy.typing as npt
import pandas as pd

from quantflow.strategy.validation._common import sanitize_metric_array
from quantflow.strategy.validation.signal_quality import (
    aggregate_signal_quality,
    signal_quality_metrics,
)

logger = logging.getLogger(__name__)
SignalFunction = Callable[..., tuple[pd.Series, pd.Series]]
FoldFitFunction = Callable[[pd.DataFrame], dict[str, Any]]


def _sanitize_metric_array(values: list[float]) -> npt.NDArray[np.float64]:
    """Normalize validation metrics to finite floats (delegates to _common)."""
    return sanitize_metric_array(values)


def _contiguous_segments(indices: np.ndarray) -> list[np.ndarray]:
    """Split a sorted integer index array into contiguous runs (no gap stitching)."""
    if len(indices) == 0:
        return []
    ordered = np.sort(indices)
    breaks = np.where(np.diff(ordered) > 1)[0] + 1
    return [seg for seg in np.split(ordered, breaks) if len(seg) > 0]


def _cpcv_failure_result(
    reason: str,
    *,
    optimized: bool = False,
    oos_recomputed: bool = False,
) -> dict[str, Any]:
    return {
        "n_paths": 0,
        "pbo": 1.0,
        "oos_efficiency": 0.0,
        "is_sharpe_mean": 0.0,
        "is_sharpe_std": 0.0,
        "oos_sharpe_mean": 0.0,
        "oos_sharpe_std": 0.0,
        "oos_sharpe_min": 0.0,
        "path_results": [],
        "optimized": optimized,
        "oos_recomputed": oos_recomputed,
        "signal_quality": aggregate_signal_quality([]),
        "passed": False,
        "reason": reason,
    }


def split_cpcv(
    n_bars: int,
    n_groups: int = 8,
    n_test_groups: int = 2,
    embargo_pct: float = 0.01,
    *,
    label_horizon: int = 0,
    max_warmup: int = 0,
    purge_bars: int | None = None,
    embargo_bars: int | None = None,
) -> list[tuple[np.ndarray, np.ndarray]]:
    """Generate CPCV train/test index splits with horizon/warmup-coupled purge & embargo.

    Returns list of ``(train_indices, test_indices)`` for each combination of
    test groups. With ``n_groups=8, n_test_groups=2`` -> ``C(8,2)=28`` paths.
    """
    if n_bars < 2:
        raise ValueError("CPCV requires at least 2 bars.")
    if n_groups < 2:
        raise ValueError("CPCV requires at least 2 groups.")
    if n_test_groups < 1:
        raise ValueError("CPCV requires at least 1 test group.")
    if n_test_groups >= n_groups:
        raise ValueError("CPCV test groups must be fewer than total groups.")
    if n_bars < n_groups:
        raise ValueError(f"CPCV requires at least {n_groups} bars, got {n_bars}.")

    groups = [arr for arr in np.array_split(np.arange(n_bars), n_groups)]

    horizon_warmup_floor = max(int(label_horizon), int(max_warmup), 0)
    pct_embargo = max(1, int(n_bars * embargo_pct)) if embargo_pct > 0.0 else 0
    eff_embargo = (
        max(0, int(embargo_bars))
        if embargo_bars is not None
        else max(horizon_warmup_floor, pct_embargo)
    )
    eff_purge = max(0, int(purge_bars)) if purge_bars is not None else horizon_warmup_floor
    pre_gap = max(eff_purge, eff_embargo)
    post_gap = eff_embargo

    splits: list[tuple[np.ndarray, np.ndarray]] = []
    for test_combo in combinations(range(n_groups), n_test_groups):
        test_idx = np.concatenate([groups[i] for i in test_combo])
        train_idx = np.concatenate([groups[i] for i in range(n_groups) if i not in test_combo])

        # Apply asymmetric purge (before each test segment) and embargo (after each test segment).
        excluded = np.zeros(len(train_idx), dtype=bool)
        for seg in _contiguous_segments(test_idx):
            seg_start = int(seg[0])
            seg_end = int(seg[-1])
            if pre_gap > 0:
                excluded |= (train_idx >= seg_start - pre_gap) & (train_idx < seg_start)
            if post_gap > 0:
                excluded |= (train_idx > seg_end) & (train_idx <= seg_end + post_gap)
        train_idx = train_idx[~excluded]
        splits.append((train_idx, test_idx))

    logger.info(
        "CPCV: %d groups × %d test = %d paths (purge=%d, embargo=%d bars)",
        n_groups,
        n_test_groups,
        len(splits),
        pre_gap,
        post_gap,
    )
    return splits


def _eval_segmented_backtest(
    engine: Any,
    close: pd.Series,
    entries: pd.Series,
    exits: pd.Series,
    indices: np.ndarray,
    *,
    initial_capital: float,
    fee: float,
    strategy_id: str,
) -> tuple[float, float, float, int, float]:
    """Evaluate contiguous segments independently without stitching price gaps.

    Returns ``(weighted_sharpe, compounded_return, max_dd, total_trades, weighted_win_rate)``.
    """
    segments = _contiguous_segments(indices)
    if not segments:
        return float("nan"), float("nan"), float("nan"), 0, float("nan")

    seg_weights: list[float] = []
    seg_sharpes: list[float] = []
    compounded = 1.0
    max_dd = 0.0
    total_trades = 0
    weighted_wins = 0.0

    for seg_i, seg in enumerate(segments):
        seg_close = close.iloc[seg]
        seg_entries = entries.iloc[seg]
        seg_exits = exits.iloc[seg]
        res = engine.run_backtest(
            seg_close,
            seg_entries,
            seg_exits,
            initial_capital=initial_capital,
            fee=fee,
            strategy_id=f"{strategy_id}_seg{seg_i}",
        )
        seg_weights.append(float(len(seg)))
        seg_sharpes.append(float(res.sharpe_ratio))
        compounded *= 1.0 + float(res.total_return)
        max_dd = max(max_dd, float(res.max_drawdown))
        trades = int(res.num_trades)
        total_trades += trades
        weighted_wins += float(res.win_rate) * trades

    if len(segments) == 1:
        win_rate = float(res.win_rate)
        sharpe = seg_sharpes[0]
        total_return = float(res.total_return)
    else:
        w = np.asarray(seg_weights, dtype=float)
        sh = np.asarray(seg_sharpes, dtype=float)
        sharpe = float(np.sum(w * sh) / np.sum(w))
        total_return = compounded - 1.0
        win_rate = (weighted_wins / total_trades) if total_trades > 0 else 0.0
    return sharpe, total_return, max_dd, total_trades, win_rate


def cpcv_backtest(
    close: pd.Series,
    entries: pd.Series,
    exits: pd.Series,
    n_groups: int = 8,
    n_test_groups: int = 2,
    embargo_pct: float = 0.01,
    initial_capital: float = 10000.0,
    fee: float = 0.001,
    signal_fn: SignalFunction | None = None,
    param_space: dict[str, tuple[Any, ...]] | None = None,
    data: pd.DataFrame | None = None,
    n_trials: int = 50,
    method: str = "bayesian",
    objective: str = "sharpe",
    *,
    label_horizon: int = 0,
    max_warmup: int = 0,
    purge_bars: int | None = None,
    embargo_bars: int | None = None,
    fold_fit_fn: FoldFitFunction | None = None,
) -> dict[str, Any]:
    """Run CPCV validation with segmented OOS evaluation (zero cross-gap stitching)."""
    from quantflow.strategy.research.backtest import BacktestEngine
    from quantflow.strategy.research.optimizer import StrategyOptimizer

    n_bars = len(close)
    optimized = signal_fn is not None and param_space is not None
    try:
        splits = split_cpcv(
            n_bars,
            n_groups,
            n_test_groups,
            embargo_pct,
            label_horizon=label_horizon,
            max_warmup=max_warmup,
            purge_bars=purge_bars,
            embargo_bars=embargo_bars,
        )
    except ValueError as exc:
        logger.warning("CPCV skipped: %s", exc)
        return _cpcv_failure_result(
            str(exc),
            optimized=optimized,
            oos_recomputed=signal_fn is not None,
        )

    oos_sharpes: list[float] = []
    is_sharpes: list[float] = []
    path_results = []
    quality_rows: list[dict[str, Any]] = []

    engine = BacktestEngine()
    source_data = data if data is not None else pd.DataFrame({"close": close}, index=close.index)
    uses_oos_signal_generation = signal_fn is not None

    for i, (train_idx, test_idx) in enumerate(splits):
        train_close = close.iloc[train_idx]
        test_close = close.iloc[test_idx]
        train_frame = source_data.iloc[train_idx]
        best_params: dict[str, Any] = {}

        if fold_fit_fn is not None:
            best_params.update(fold_fit_fn(train_frame))

        if signal_fn is not None and param_space is not None:
            optimized_signal_fn = signal_fn
            optimized_param_space = param_space
            optimizer = StrategyOptimizer(engine=engine)
            fixed_fold_params = dict(best_params)

            def _train_signal_fn(
                train_close_slice: pd.Series,
                train_data: pd.DataFrame = train_frame,
                train_signal_fn: SignalFunction = optimized_signal_fn,
                base_params: dict[str, Any] = fixed_fold_params,
                **params: Any,
            ) -> tuple[pd.Series, pd.Series]:
                train_slice = train_data.copy()
                if "close" in train_slice.columns:
                    train_slice["close"] = train_close_slice.to_numpy()
                merged = {**base_params, **params}
                generated_entries, generated_exits = train_signal_fn(train_slice, **merged)
                return (
                    generated_entries.reindex(train_slice.index).fillna(False).astype(bool),
                    generated_exits.reindex(train_slice.index).fillna(False).astype(bool),
                )

            try:
                optimization = optimizer.optimize(
                    train_close,
                    _train_signal_fn,
                    optimized_param_space,
                    n_trials=n_trials,
                    method=method,
                    initial_capital=initial_capital,
                    fee=fee,
                    objective=objective,
                )
                best_params.update(dict(optimization.get("best_params", {})))
            except Exception as exc:
                logger.warning("CPCV path %d train optimization failed: %s", i, exc)

        # Build aligned full-length or segment-local entries/exits cleanly.
        if signal_fn is not None:
            full_entries = pd.Series(False, index=close.index)
            full_exits = pd.Series(False, index=close.index)
            try:
                for seg in _contiguous_segments(train_idx):
                    seg_frame = source_data.iloc[seg]
                    se, sx = signal_fn(seg_frame, **best_params)
                    full_entries.iloc[seg] = (
                        se.reindex(seg_frame.index).fillna(False).astype(bool).to_numpy()
                    )
                    full_exits.iloc[seg] = (
                        sx.reindex(seg_frame.index).fillna(False).astype(bool).to_numpy()
                    )
            except Exception as exc:
                logger.warning("CPCV path %d train signal generation failed: %s", i, exc)
            try:
                for seg in _contiguous_segments(test_idx):
                    seg_frame = source_data.iloc[seg]
                    se, sx = signal_fn(seg_frame, **best_params)
                    full_entries.iloc[seg] = (
                        se.reindex(seg_frame.index).fillna(False).astype(bool).to_numpy()
                    )
                    full_exits.iloc[seg] = (
                        sx.reindex(seg_frame.index).fillna(False).astype(bool).to_numpy()
                    )
            except Exception as exc:
                logger.warning("CPCV path %d OOS signal generation failed: %s", i, exc)
            eval_entries = full_entries
            eval_exits = full_exits
        else:
            eval_entries = entries
            eval_exits = exits

        # In-sample segmented backtest (no gap stitching)
        try:
            is_sh, _is_ret, _is_dd, _is_tr, _is_wr = _eval_segmented_backtest(
                engine,
                close,
                eval_entries,
                eval_exits,
                train_idx,
                initial_capital=initial_capital,
                fee=fee,
                strategy_id=f"cpcv_is_{i}",
            )
            is_sharpes.append(is_sh)
        except Exception:
            is_sharpes.append(float("nan"))

        # Out-of-sample segmented backtest (each contiguous OOS block evaluated independently)
        test_entries = eval_entries.iloc[test_idx]
        test_exits = eval_exits.iloc[test_idx]
        try:
            oos_sh, oos_ret, oos_dd, oos_trades, oos_wr = _eval_segmented_backtest(
                engine,
                close,
                eval_entries,
                eval_exits,
                test_idx,
                initial_capital=initial_capital,
                fee=fee,
                strategy_id=f"cpcv_oos_{i}",
            )
            oos_sharpes.append(oos_sh)
            signal_quality = signal_quality_metrics(
                test_close,
                test_entries,
                test_exits,
                oos_sharpe=oos_sh,
            )
            quality_rows.append(signal_quality)
            path_results.append(
                {
                    "path": i,
                    "oos_sharpe": oos_sh,
                    "oos_return": oos_ret,
                    "oos_max_dd": oos_dd,
                    "oos_trades": oos_trades,
                    "oos_win_rate": oos_wr,
                    "n_oos_segments": len(_contiguous_segments(test_idx)),
                    "best_params": best_params,
                    "optimized": optimized,
                    "oos_recomputed": uses_oos_signal_generation,
                    "signal_quality": signal_quality,
                    "failed": not math.isfinite(oos_sh),
                }
            )
        except Exception:
            oos_sharpes.append(float("nan"))
            signal_quality = signal_quality_metrics(
                test_close, test_entries, test_exits, oos_sharpe=float("nan")
            )
            quality_rows.append(signal_quality)
            path_results.append(
                {
                    "path": i,
                    "oos_sharpe": float("nan"),
                    "oos_return": float("nan"),
                    "oos_max_dd": float("nan"),
                    "oos_trades": 0,
                    "oos_win_rate": float("nan"),
                    "n_oos_segments": len(_contiguous_segments(test_idx)),
                    "best_params": best_params,
                    "optimized": optimized,
                    "oos_recomputed": uses_oos_signal_generation,
                    "signal_quality": signal_quality,
                    "failed": True,
                }
            )

    is_raw = np.asarray(is_sharpes, dtype=float)
    oos_raw = np.asarray(oos_sharpes, dtype=float)
    finite = np.isfinite(is_raw) & np.isfinite(oos_raw)
    n_valid_paths = int(finite.sum())

    pbo = float(np.mean(is_raw[finite] > oos_raw[finite])) if n_valid_paths > 0 else 1.0
    if n_valid_paths > 0:
        oos_efficiency = float(np.mean(oos_raw[finite]) / max(float(np.mean(is_raw[finite])), 1e-6))
    else:
        oos_efficiency = 0.0

    result = {
        "n_paths": len(splits),
        "n_valid_paths": n_valid_paths,
        "pbo": pbo,
        "oos_efficiency": oos_efficiency,
        "is_sharpe_mean": float(np.nanmean(is_raw)) if n_valid_paths > 0 else 0.0,
        "is_sharpe_std": float(np.nanstd(is_raw)) if n_valid_paths > 0 else 0.0,
        "oos_sharpe_mean": float(np.nanmean(oos_raw)) if n_valid_paths > 0 else 0.0,
        "oos_sharpe_std": float(np.nanstd(oos_raw)) if n_valid_paths > 0 else 0.0,
        "oos_sharpe_min": float(np.nanmin(oos_raw)) if n_valid_paths > 0 else 0.0,
        "path_results": path_results,
        "optimized": optimized,
        "oos_recomputed": uses_oos_signal_generation,
        "signal_quality": aggregate_signal_quality(quality_rows),
        "passed": pbo < 0.5,
    }

    logger.info(
        "CPCV result: PBO=%.3f, OOS eff=%.3f, OOS Sharpe mean=%.3f±%.3f, passed=%s",
        pbo,
        oos_efficiency,
        result["oos_sharpe_mean"],
        result["oos_sharpe_std"],
        result["passed"],
    )
    return result
