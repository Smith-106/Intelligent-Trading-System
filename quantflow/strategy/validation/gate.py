"""GO/NO-GO Decision Gate — unified statistical & benchmark-excess pipeline.

Runs the complete anti-overfitting validation sequence:
1. Optional hash-chained ``TrialLedger`` integrity + honest ``(N_trials, V[{SR_n}])``
2. Segmented CPCV multi-path validation (PBO < 0.5) + optional multi-strategy CSCV-PBO
3. Per-bar DSR statistical correction (DSR > 0.95) & per-bar MinTRL diagnostic/gate
4. Optional Triple-Barrier label quality audit
5. Purged Walk-Forward OOS efficiency (> 50%, rolling & anchored)
6. Optional Model-5 Benchmark Excess gate (net of compute/latency/IS drag > 0)
All enabled checks must pass for GO decision.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

from quantflow.common.trial_ledger import TrialLedger
from quantflow.strategy.research.backtest import BacktestEngine
from quantflow.strategy.research.benchmark_excess import (
    buy_hold_equity_from_close,
    excess_vs_benchmark,
    gate_beats_benchmark,
)
from quantflow.strategy.validation.barriers import (
    minimum_track_record_length,
    summarize_triple_barrier_labels,
    triple_barrier_labels,
)
from quantflow.strategy.validation.cpcv import cpcv_backtest
from quantflow.strategy.validation.dsr import deflated_sharpe_ratio
from quantflow.strategy.validation.pbo import compute_cscv_pbo
from quantflow.strategy.validation.wfo import walk_forward_optimization

logger = logging.getLogger(__name__)
SignalFunction = Callable[..., tuple[pd.Series, pd.Series]]


def _infer_bar_hours(index: pd.Index, annualize_factor: int) -> float:
    """Infer bar duration in hours from a DatetimeIndex or fallback annualize_factor."""
    if isinstance(index, pd.DatetimeIndex) and len(index) >= 2:
        deltas = index.to_series().diff().dropna().dt.total_seconds()
        positive = deltas[deltas > 0.0]
        if not positive.empty:
            return float(positive.median()) / 3600.0
    return 8760.0 / max(float(annualize_factor), 1.0)


def validation_gate(
    close: pd.Series,
    entries: pd.Series,
    exits: pd.Series,
    n_trials: int = 100,
    cpcv_groups: int = 8,
    cpcv_test_groups: int = 2,
    wfo_windows: int = 5,
    initial_capital: float = 10000.0,
    fee: float = 0.001,
    signal_fn: SignalFunction | None = None,
    param_space: dict[str, tuple[Any, ...]] | None = None,
    data: pd.DataFrame | None = None,
    optimize_trials: int = 50,
    optimize_method: str = "bayesian",
    optimize_objective: str = "sharpe",
    win_rate_threshold: float | None = None,
    *,
    trial_ledger: TrialLedger | None = None,
    strategy_id: str | None = None,
    symbol: str | None = None,
    annualize_factor: int = 252,
    label_horizon: int = 0,
    max_warmup: int = 0,
    wfo_purge_bars: int = 0,
    wfo_embargo_bars: int = 0,
    require_min_trl: bool = True,
    strategy_returns_matrix: pd.DataFrame | np.ndarray | None = None,
    cscv_blocks: int = 8,
    cscv_pbo_ceiling: float = 0.25,
    triple_barrier_config: dict[str, Any] | None = None,
    benchmark_close: pd.Series | None = None,
    slippage: float = 0.001,
    funding_rates: pd.Series | None = None,
    assumed_abs_funding_per_8h: float = 0.0001,
    compute_cost_pct: float = 0.0,
    latency_cost_pct: float = 0.0,
    is_drag_pct: float = 0.0,
) -> dict[str, Any]:
    """Run the full GO/NO-GO validation pipeline.

    Returns dict with all validation results and final decision.
    """
    results: dict[str, Any] = {
        "decision": "NO-GO",
        "checks": {},
    }

    effective_n_trials = int(n_trials)
    ledger_sr_var: float | None = None
    if trial_ledger is not None:
        if not trial_ledger.verify_chain():
            results["decision"] = "NO-GO"
            results["reason"] = "TrialLedger integrity check failed (hash chain tampered)"
            results["checks"]["trial_ledger"] = {"passed": False, "chain_valid": False}
            return results
        summary = trial_ledger.query_summary(strategy_id=strategy_id, symbol=symbol)
        effective_n_trials = max(effective_n_trials, summary.n_trials, 1)
        if summary.sr_variance > 0.0:
            ledger_sr_var = summary.sr_variance
        results["checks"]["trial_ledger"] = {
            "passed": True,
            "chain_valid": True,
            "ledger_trials": summary.n_trials,
            "sr_variance": summary.sr_variance,
            "effective_n_trials": effective_n_trials,
        }

    # Step 1: CPCV (segmented OOS, horizon/warmup-coupled purge & embargo)
    logger.info("=== Step 1: CPCV Validation ===")
    cpcv_kwargs: dict[str, Any] = {
        "n_groups": cpcv_groups,
        "n_test_groups": cpcv_test_groups,
        "initial_capital": initial_capital,
        "fee": fee,
        "signal_fn": signal_fn,
        "param_space": param_space,
        "data": data,
        "n_trials": optimize_trials,
        "method": optimize_method,
        "objective": optimize_objective,
    }
    if label_horizon > 0 or max_warmup > 0:
        cpcv_kwargs["label_horizon"] = label_horizon
        cpcv_kwargs["max_warmup"] = max_warmup
    cpcv_result = cpcv_backtest(close, entries, exits, **cpcv_kwargs)
    results["checks"]["cpcv"] = cpcv_result
    if not cpcv_result["passed"]:
        results["decision"] = "NO-GO"
        results["reason"] = str(
            cpcv_result.get("reason") or f"CPCV PBO={cpcv_result['pbo']:.3f} >= 0.5"
        )
        return results

    # Optional Step 1b: Multi-strategy (T x M) CSCV-PBO
    if strategy_returns_matrix is not None:
        cscv_res = compute_cscv_pbo(
            strategy_returns_matrix,
            n_blocks=cscv_blocks,
            annualize_factor=float(annualize_factor),
            pbo_ceiling=cscv_pbo_ceiling,
        )
        results["checks"]["cscv_pbo"] = cscv_res
        if not cscv_res["passed"]:
            results["decision"] = "NO-GO"
            results["reason"] = f"CSCV-PBO={cscv_res['pbo']:.3f} > {cscv_pbo_ceiling:.2f}"
            return results

    # Step 2: Per-bar DSR + MinTRL
    logger.info("=== Step 2: DSR & MinTRL Validation ===")
    oos_sharpes = np.asarray(
        [p.get("oos_sharpe", float("nan")) for p in cpcv_result["path_results"]],
        dtype=float,
    )
    if not np.any(np.isfinite(oos_sharpes)):
        results["decision"] = "NO-GO"
        results["reason"] = "CPCV: all paths failed (no finite OOS Sharpe)"
        results["checks"]["dsr"] = {"passed": False, "reason": "no finite oos_sharpe"}
        return results
    best_oos_sharpe = float(np.nanmax(oos_sharpes))
    bar_hours = _infer_bar_hours(close.index, annualize_factor)
    abs_funding_drag_per_bar = (
        0.0
        if funding_rates is not None or assumed_abs_funding_per_8h <= 0.0
        else float(assumed_abs_funding_per_8h) * (bar_hours / 8.0)
    )
    strategy_bt = BacktestEngine().run_backtest(
        close,
        entries,
        exits,
        initial_capital=initial_capital,
        fee=fee,
        slippage=slippage,
        funding_rates=funding_rates,
        funding_abs_drag_per_bar=abs_funding_drag_per_bar,
    )
    strat_rets = (
        strategy_bt.equity_curve.pct_change()
        .replace([np.inf, -np.inf], np.nan)
        .dropna()
        .to_numpy(dtype=float)
    )
    if strat_rets.size >= 4 and float(np.std(strat_rets, ddof=1)) > 0.0:
        ret_skew = float(stats.skew(strat_rets, bias=False))
        ret_excess_kurtosis = float(stats.kurtosis(strat_rets, fisher=True, bias=False))
    else:
        ret_skew = 0.0
        ret_excess_kurtosis = 0.0

    dsr_kwargs: dict[str, Any] = {
        "observed_sharpe": best_oos_sharpe,
        "n_trials": effective_n_trials,
        "sample_length": len(close),
        "skew": ret_skew,
        "excess_kurtosis": ret_excess_kurtosis,
    }
    if annualize_factor != 252:
        dsr_kwargs["annualize_factor"] = annualize_factor
    if ledger_sr_var is not None:
        dsr_kwargs["sr_variance_trials"] = ledger_sr_var
    dsr_result = deflated_sharpe_ratio(**dsr_kwargs)
    results["checks"]["dsr"] = dsr_result
    if not dsr_result["passed"]:
        results["decision"] = "NO-GO"
        results["reason"] = f"DSR={dsr_result['dsr']:.4f} < 0.95"
        return results

    min_trl_res = minimum_track_record_length(
        best_oos_sharpe,
        skew=ret_skew,
        excess_kurtosis=ret_excess_kurtosis,
        annualize_factor=annualize_factor,
        observed_length=len(close),
    )
    results["checks"]["min_trl"] = min_trl_res
    if require_min_trl and not min_trl_res["passed"]:
        results["decision"] = "NO-GO"
        results["reason"] = f"MinTRL={min_trl_res['min_trl']} exceeds sample_length={len(close)}"
        return results

    # Optional: Triple-Barrier label quality check
    if triple_barrier_config is not None:
        tb_labels = triple_barrier_labels(
            close,
            profit_take_pct=float(triple_barrier_config.get("profit_take_pct", 0.02)),
            stop_loss_pct=float(triple_barrier_config.get("stop_loss_pct", 0.02)),
            max_holding=int(triple_barrier_config.get("max_holding", 20)),
        )
        tb_summary = summarize_triple_barrier_labels(tb_labels)
        results["checks"]["triple_barrier"] = tb_summary
        if not tb_summary["passed"]:
            results["decision"] = "NO-GO"
            results["reason"] = "Triple-barrier produced zero decisive profit/stop events"
            return results

    # Optional: win_rate threshold check
    if win_rate_threshold is not None:
        wrs = np.asarray(
            [p.get("oos_win_rate", float("nan")) for p in cpcv_result["path_results"]],
            dtype=float,
        )
        finite_wrs = wrs[np.isfinite(wrs)]
        avg_wr = float(np.mean(finite_wrs)) if len(finite_wrs) > 0 else 0.0
        if avg_wr < win_rate_threshold:
            results["decision"] = "NO-GO"
            results["reason"] = f"CPCV avg win_rate={avg_wr:.3f} < {win_rate_threshold}"
            results["checks"]["win_rate"] = {
                "avg_win_rate": avg_wr,
                "threshold": win_rate_threshold,
                "passed": False,
            }
            return results
        results["checks"]["win_rate"] = {
            "avg_win_rate": avg_wr,
            "threshold": win_rate_threshold,
            "passed": True,
        }

    # Step 3: Purged Walk-Forward Validation
    logger.info("=== Step 3: Walk-Forward Validation ===")
    wfo_extra: dict[str, Any] = {}
    eff_wfo_purge = max(wfo_purge_bars, label_horizon, max_warmup)
    if eff_wfo_purge > 0:
        wfo_extra["purge_bars"] = eff_wfo_purge
    if wfo_embargo_bars > 0:
        wfo_extra["embargo_bars"] = wfo_embargo_bars

    wfo_rolling = walk_forward_optimization(
        close,
        entries,
        exits,
        n_windows=wfo_windows,
        mode="rolling",
        initial_capital=initial_capital,
        fee=fee,
        signal_fn=signal_fn,
        param_space=param_space,
        data=data,
        n_trials=optimize_trials,
        method=optimize_method,
        objective=optimize_objective,
        **wfo_extra,
    )
    results["checks"]["wfo_rolling"] = wfo_rolling

    wfo_anchored = walk_forward_optimization(
        close,
        entries,
        exits,
        n_windows=wfo_windows,
        mode="anchored",
        initial_capital=initial_capital,
        fee=fee,
        signal_fn=signal_fn,
        param_space=param_space,
        data=data,
        n_trials=optimize_trials,
        method=optimize_method,
        objective=optimize_objective,
        **wfo_extra,
    )
    results["checks"]["wfo_anchored"] = wfo_anchored

    if not wfo_rolling["passed"] or not wfo_anchored["passed"]:
        results["decision"] = "NO-GO"
        results["reason"] = (
            f"WFO rolling eff={wfo_rolling['oos_efficiency']:.3f}, "
            f"anchored eff={wfo_anchored['oos_efficiency']:.3f}"
        )
        return results

    # Step 4 (Optional): Model-5 Benchmark Excess Gate (net of fee/slippage/funding/compute/latency/IS)
    if benchmark_close is not None:
        bh_eq = buy_hold_equity_from_close(benchmark_close)
        excess_rep = excess_vs_benchmark(
            strategy_bt.equity_curve,
            bh_eq,
            label=strategy_id or "strategy",
            benchmark_label="BENCHMARK_HODL",
            bars_per_year=float(annualize_factor),
            compute_cost_pct=compute_cost_pct,
            latency_cost_pct=latency_cost_pct,
            is_drag_pct=is_drag_pct,
        )
        excess_gate = gate_beats_benchmark(excess_rep)
        results["checks"]["benchmark_excess"] = {
            **excess_gate,
            "passed": excess_gate["decision"] == "PASS",
        }
        if excess_gate["decision"] != "PASS":
            results["decision"] = "NO-GO"
            results["reason"] = (
                f"Model-5 benchmark net excess={excess_rep.net_excess_return_pct:.4f}% <= 0"
            )
            return results

    results["decision"] = "GO"
    results["reason"] = "All validation checks passed"
    logger.info("=== VALIDATION GATE: GO ===")
    return results
