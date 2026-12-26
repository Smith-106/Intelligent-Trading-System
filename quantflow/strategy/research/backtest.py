"""Pure pandas/numpy vectorized backtest engine (independent research path).

Replaces VectorBT dependency which is incompatible with Python 3.14+ (requires numba).
W2-PR1 fidelity upgrades:
- Bar-by-bar Mark-to-Market (MtM) equity curve while positions are open
- Periodic funding rate accrual (LONG pays positive rate; SHORT receives)
- Explicit fill timing enum (``FillTiming.NEXT_OPEN`` / ``FillTiming.SAME_CLOSE``)
- Adversarial slippage + optional volume participation rate cap
- Short liquidation floor at ``0.0`` (equity never goes negative)
- Neutral ``direction == 0`` produces no trade; negative numeric entries never coerce to LONG
- Sign-preserving Calmar ratio + target-downside-deviation Sortino ratio
- Deterministic SHA-256 parameter sweep keys + optional Perold 4-component IS attribution
"""

from __future__ import annotations

import hashlib
import json
import logging
import warnings
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

import numpy as np
import pandas as pd

from quantflow.common.tca_models import ImplementationShortfallReport, OrderExecutionSample
from quantflow.strategy.research.tca_is import compute_implementation_shortfall

logger = logging.getLogger(__name__)


class FillTiming(StrEnum):
    """Execution fill timing semantics for BacktestEngine."""

    NEXT_OPEN = "next_open"
    SAME_CLOSE = "same_close"


def _coerce_signal_mask(series: pd.Series, index: pd.Index) -> np.ndarray:
    """Align a signal series to ``index`` without coercing negative values to True."""
    aligned = series.reindex(index)
    if pd.api.types.is_bool_dtype(aligned):
        return np.asarray(aligned.fillna(False).to_numpy(dtype=bool, copy=False), dtype=bool)
    numeric = pd.to_numeric(aligned, errors="coerce").fillna(0.0)
    return np.asarray((numeric > 0.0).to_numpy(dtype=bool, copy=False), dtype=bool)


def _mtm_equity(
    *,
    entry_dir: float,
    reserved_cash: float,
    alloc_notional: float,
    units: float,
    eff_entry: float,
    mark_price: float,
    accrued_funding: float,
) -> float:
    """Compute mark-to-market equity for an open long or short position."""
    if entry_dir > 0:
        return reserved_cash + units * mark_price + accrued_funding
    return reserved_cash + alloc_notional + units * (eff_entry - mark_price) + accrued_funding


@dataclass
class BacktestResult:
    """Standardized backtest result."""

    strategy_id: str
    symbol: str
    start_date: str
    end_date: str
    initial_capital: float
    final_capital: float
    total_return: float
    annual_return: float
    sharpe_ratio: float
    sortino_ratio: float
    calmar_ratio: float
    max_drawdown: float
    win_rate: float
    profit_factor: float
    num_trades: int
    equity_curve: pd.Series = field(default_factory=pd.Series)
    drawdown_curve: pd.Series = field(default_factory=pd.Series)
    # Per-closed-trade realized returns (fractions), in chronological order.
    # Empty list when no trades closed. Used by the Monte Carlo path-level
    # stress test (validation/monte_carlo.py) to permute trade ordering.
    trade_returns: list[float] = field(default_factory=list)
    total_funding_pnl: float = 0.0
    is_report: ImplementationShortfallReport | None = None

    def summary(self) -> str:
        return (
            f"=== Backtest: {self.strategy_id} / {self.symbol} ===\n"
            f"Period:     {self.start_date} -> {self.end_date}\n"
            f"Capital:    {self.initial_capital:,.0f} -> {self.final_capital:,.0f}\n"
            f"Return:     {self.total_return:.2%} (annual: {self.annual_return:.2%})\n"
            f"Sharpe:     {self.sharpe_ratio:.3f}\n"
            f"Sortino:    {self.sortino_ratio:.3f}\n"
            f"Calmar:     {self.calmar_ratio:.3f}\n"
            f"Max DD:     {self.max_drawdown:.2%}\n"
            f"Win Rate:   {self.win_rate:.2%}\n"
            f"Profit Fac: {self.profit_factor:.3f}\n"
            f"Trades:     {self.num_trades}"
        )


class BacktestEngine:
    """Vectorized backtest engine using pure pandas/numpy.

    Supports both LONG and SHORT positions via the ``direction`` parameter,
    bar-by-bar Mark-to-Market equity, periodic funding accrual, fill timing
    selection, participation-rate caps, short liquidation floor, and optional
    Perold 4-component Implementation Shortfall attribution.
    """

    def run_backtest(
        self,
        close: pd.Series,
        entries: pd.Series,
        exits: pd.Series,
        initial_capital: float = 10000.0,
        fee: float = 0.001,
        strategy_id: str = "strategy",
        symbol: str = "BTC/USDT",
        direction: pd.Series | int = 1,
        *,
        open_prices: pd.Series | None = None,
        fill_timing: FillTiming | str = FillTiming.NEXT_OPEN,
        slippage: float = 0.0,
        funding_rates: pd.Series | None = None,
        funding_abs_drag_per_bar: float = 0.0,
        volumes: pd.Series | None = None,
        max_participation_rate: float | None = None,
        compute_is: bool = False,
    ) -> BacktestResult:
        """Run vectorized backtest with entry/exit signals."""
        timing = FillTiming(fill_timing)
        if max_participation_rate is not None and not (0.0 < float(max_participation_rate) <= 1.0):
            raise ValueError("max_participation_rate must be in (0, 1]")

        n = len(close)
        if n == 0:
            empty_curve = pd.Series(dtype=float)
            return BacktestResult(
                strategy_id=strategy_id,
                symbol=symbol,
                start_date="",
                end_date="",
                initial_capital=initial_capital,
                final_capital=initial_capital,
                total_return=0.0,
                annual_return=0.0,
                sharpe_ratio=0.0,
                sortino_ratio=0.0,
                calmar_ratio=0.0,
                max_drawdown=0.0,
                win_rate=0.0,
                profit_factor=0.0,
                num_trades=0,
                equity_curve=empty_curve,
                drawdown_curve=empty_curve,
                total_funding_pnl=0.0,
                is_report=(
                    compute_implementation_shortfall([], symbol=symbol) if compute_is else None
                ),
            )

        entry_values = _coerce_signal_mask(entries, close.index)
        exit_values = _coerce_signal_mask(exits, close.index)

        # Resolve direction: scalar → uniform array, or align Series (missing -> 0 = flat)
        if isinstance(direction, (int, float)) and not isinstance(direction, bool):
            dir_values = np.full(n, float(direction), dtype=float)
        else:
            dir_series = pd.to_numeric(direction.reindex(close.index), errors="coerce").fillna(0.0)
            dir_values = dir_series.to_numpy(dtype=float, copy=False)

        close_values = close.to_numpy(dtype=float, copy=False)
        if timing == FillTiming.NEXT_OPEN and open_prices is not None:
            exec_series = pd.to_numeric(open_prices.reindex(close.index), errors="coerce")
            exec_values = exec_series.combine_first(close).to_numpy(dtype=float, copy=False)
        else:
            exec_values = close_values

        funding_values: np.ndarray | None = None
        if funding_rates is not None:
            funding_values = (
                pd.to_numeric(funding_rates.reindex(close.index), errors="coerce")
                .fillna(0.0)
                .to_numpy(dtype=float, copy=False)
            )

        vol_values: np.ndarray | None = None
        if volumes is not None and max_participation_rate is not None:
            vol_values = (
                pd.to_numeric(volumes.reindex(close.index), errors="coerce")
                .fillna(0.0)
                .to_numpy(dtype=float, copy=False)
            )

        fee_rate = max(0.0, float(fee))
        slip_rate = max(0.0, float(slippage))
        abs_funding_drag = max(0.0, float(funding_abs_drag_per_bar))
        cost_rate = fee_rate + slip_rate

        equity = np.full(n, initial_capital, dtype=float)
        cash = float(initial_capital)
        in_position = False
        units = 0.0
        eff_entry = 0.0
        entry_dir = 1.0
        alloc_notional = 0.0
        reserved_cash = 0.0
        entry_equity = float(initial_capital)
        accrued_funding = 0.0
        total_funding_pnl = 0.0
        trade_pnls: list[float] = []
        is_samples: list[OrderExecutionSample] = []
        bench_close = float(close_values[-1]) if close_values[-1] > 0 else 1.0

        for i in range(n):
            sig_idx = i - 1 if timing == FillTiming.NEXT_OPEN else i
            if in_position:
                if sig_idx >= 0 and exit_values[sig_idx]:
                    exec_px = float(exec_values[i])
                    if entry_dir > 0:
                        eff_exit = exec_px * (1.0 - cost_rate)
                        pos_val = units * eff_exit
                    else:
                        eff_exit = exec_px * (1.0 + cost_rate)
                        pos_val = alloc_notional + units * (eff_entry - eff_exit)
                    if compute_is and exec_px > 0 and close_values[sig_idx] > 0:
                        side = "sell" if entry_dir > 0 else "buy"
                        slip_px = exec_px * (1.0 - slip_rate if entry_dir > 0 else 1.0 + slip_rate)
                        is_samples.append(
                            OrderExecutionSample(
                                symbol=symbol,
                                side=side,
                                decision_price=float(close_values[sig_idx]),
                                arrival_price=exec_px,
                                exec_price=slip_px,
                                benchmark_close_price=bench_close,
                                target_qty=units,
                                filled_qty=units,
                                explicit_fee=units * exec_px * fee_rate,
                            )
                        )
                    new_cash = max(0.0, reserved_cash + pos_val + accrued_funding)
                    trade_ret = (new_cash - entry_equity) / entry_equity
                    trade_pnls.append(trade_ret)
                    cash = new_cash
                    equity[i] = cash
                    in_position = False
                    units = 0.0
                    eff_entry = 0.0
                    alloc_notional = 0.0
                    reserved_cash = 0.0
                    accrued_funding = 0.0
                else:
                    if funding_values is not None and funding_values[i] != 0.0:
                        f_delta = (
                            -entry_dir * (units * float(close_values[i])) * float(funding_values[i])
                        )
                        accrued_funding += f_delta
                        total_funding_pnl += f_delta
                    if abs_funding_drag > 0.0:
                        drag_delta = -(units * float(close_values[i])) * abs_funding_drag
                        accrued_funding += drag_delta
                        total_funding_pnl += drag_delta
                    mtm = _mtm_equity(
                        entry_dir=entry_dir,
                        reserved_cash=reserved_cash,
                        alloc_notional=alloc_notional,
                        units=units,
                        eff_entry=eff_entry,
                        mark_price=float(close_values[i]),
                        accrued_funding=accrued_funding,
                    )
                    if mtm <= 0.0:
                        trade_pnls.append(-1.0)
                        cash = 0.0
                        equity[i] = 0.0
                        in_position = False
                        units = 0.0
                        eff_entry = 0.0
                        alloc_notional = 0.0
                        reserved_cash = 0.0
                        accrued_funding = 0.0
                    else:
                        equity[i] = mtm
            else:
                if (
                    sig_idx >= 0
                    and entry_values[sig_idx]
                    and cash > 0.0
                    and dir_values[sig_idx] != 0.0
                    and exec_values[i] > 0.0
                ):
                    exec_px = float(exec_values[i])
                    target_alloc = cash
                    alloc = target_alloc
                    if vol_values is not None and max_participation_rate is not None:
                        cap = max(
                            0.0, float(vol_values[i]) * exec_px * float(max_participation_rate)
                        )
                        alloc = min(alloc, cap)
                    if alloc > 0.0:
                        entry_dir = 1.0 if dir_values[sig_idx] > 0.0 else -1.0
                        eff_entry = exec_px * (
                            1.0 + cost_rate if entry_dir > 0 else 1.0 - cost_rate
                        )
                        units = alloc / eff_entry
                        alloc_notional = alloc
                        reserved_cash = cash - alloc
                        entry_equity = cash
                        accrued_funding = 0.0
                        in_position = True
                        if compute_is and close_values[sig_idx] > 0:
                            side = "buy" if entry_dir > 0 else "sell"
                            slip_px = exec_px * (
                                1.0 + slip_rate if entry_dir > 0 else 1.0 - slip_rate
                            )
                            target_qty = target_alloc / exec_px
                            filled_qty = alloc / exec_px
                            is_samples.append(
                                OrderExecutionSample(
                                    symbol=symbol,
                                    side=side,
                                    decision_price=float(close_values[sig_idx]),
                                    arrival_price=exec_px,
                                    exec_price=slip_px,
                                    benchmark_close_price=bench_close,
                                    target_qty=target_qty,
                                    filled_qty=filled_qty,
                                    explicit_fee=filled_qty * exec_px * fee_rate,
                                )
                            )
                        mtm = _mtm_equity(
                            entry_dir=entry_dir,
                            reserved_cash=reserved_cash,
                            alloc_notional=alloc_notional,
                            units=units,
                            eff_entry=eff_entry,
                            mark_price=float(close_values[i]),
                            accrued_funding=0.0,
                        )
                        equity[i] = max(0.0, mtm)
                    else:
                        equity[i] = cash
                else:
                    equity[i] = cash

        # Close any open position at last bar
        if in_position:
            last_px = float(close_values[-1])
            if entry_dir > 0:
                eff_exit = last_px * (1.0 - cost_rate)
                pos_val = units * eff_exit
            else:
                eff_exit = last_px * (1.0 + cost_rate)
                pos_val = alloc_notional + units * (eff_entry - eff_exit)
            new_cash = max(0.0, reserved_cash + pos_val + accrued_funding)
            trade_ret = (new_cash - entry_equity) / entry_equity
            trade_pnls.append(trade_ret)
            equity[-1] = new_cash

        equity_series = pd.Series(equity, index=close.index)
        returns = equity_series.pct_change().replace([np.inf, -np.inf], np.nan).fillna(0.0)

        # Drawdown
        peak = equity_series.cummax()
        dd = ((equity_series - peak) / peak.replace(0.0, np.nan)).fillna(0.0)
        max_dd = float(dd.min())

        # Trade stats — direction-aware P&L
        num_trades = len(trade_pnls)
        wins = [p for p in trade_pnls if p > 0]
        losses = [p for p in trade_pnls if p < 0]
        win_rate = len(wins) / num_trades if num_trades > 0 else 0.0
        gross_profit = sum(wins) if wins else 0.0
        gross_loss = abs(sum(losses)) if losses else 1.0
        profit_factor = gross_profit / gross_loss

        # Ratios
        total_return = (float(equity[-1]) / initial_capital) - 1.0
        periods_per_year = self._periods_per_year(close.index)
        n_years = n / periods_per_year
        if total_return <= -1.0:
            annual_return = -1.0
        elif not np.isfinite(total_return):
            annual_return = float("inf")
        else:
            log_growth = np.log1p(total_return) / max(n_years, 1e-12)
            annual_return = float(np.expm1(log_growth)) if log_growth < 700 else float("inf")
        sharpe = self._calc_sharpe(returns, periods_per_year=periods_per_year)
        sortino = self._calc_sortino(returns, periods_per_year=periods_per_year)
        # W2-PR1: sign-preserving Calmar ratio (negative return -> negative Calmar).
        calmar = annual_return / abs(max_dd) if max_dd != 0.0 else 0.0

        is_report = (
            compute_implementation_shortfall(is_samples, symbol=symbol) if compute_is else None
        )

        return BacktestResult(
            strategy_id=strategy_id,
            symbol=symbol,
            start_date=str(close.index[0]),
            end_date=str(close.index[-1]),
            initial_capital=initial_capital,
            final_capital=float(equity[-1]),
            total_return=total_return,
            annual_return=annual_return,
            sharpe_ratio=sharpe,
            sortino_ratio=sortino,
            calmar_ratio=calmar,
            max_drawdown=max_dd,
            win_rate=win_rate,
            profit_factor=profit_factor,
            num_trades=num_trades,
            equity_curve=equity_series,
            drawdown_curve=dd,
            trade_returns=trade_pnls,
            total_funding_pnl=total_funding_pnl,
            is_report=is_report,
        )

    def parameter_sweep(
        self,
        close: pd.Series,
        param_combos: list[dict[str, Any]],
        signal_fn: Callable[..., tuple[pd.Series, pd.Series]],
        initial_capital: float = 10000.0,
        fee: float = 0.001,
    ) -> list[BacktestResult]:
        """Run backtest across multiple parameter combinations with SHA-256 keys."""
        results = []
        for params in param_combos:
            entries, exits = signal_fn(close, **params)
            payload = json.dumps(params, sort_keys=True, default=str).encode("utf-8")
            key = hashlib.sha256(payload).hexdigest()[:12]
            result = self.run_backtest(
                close,
                entries,
                exits,
                initial_capital=initial_capital,
                fee=fee,
                strategy_id=f"sweep_{key}",
            )
            results.append(result)
        return sorted(results, key=lambda r: r.sharpe_ratio, reverse=True)

    @staticmethod
    def _periods_per_year(index: pd.Index) -> float:
        """Infer the number of bars per year from the index frequency."""
        inferred = None
        try:
            inferred = pd.infer_freq(index)
        except (TypeError, ValueError):
            inferred = None
        if inferred:
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", RuntimeWarning)
                    offset = pd.tseries.frequencies.to_offset(inferred)
                if offset is not None and offset.nanos > 0:
                    return float(365 * 24 * 3600 * 1_000_000_000 / offset.nanos)
            except (TypeError, ValueError, AttributeError):
                pass
        try:
            if len(index) >= 2:
                deltas = pd.Series(index).diff().dropna()
                if len(deltas) > 0:
                    median_delta = deltas.median()
                    if pd.notna(median_delta) and median_delta > pd.Timedelta(0):
                        return float(pd.Timedelta(days=365) / median_delta)
        except (TypeError, ValueError):
            pass
        logger.warning(
            "Could not infer bar frequency from index (len=%d, type=%s); "
            "defaulting periods_per_year=365 (daily). If bars are intraday, "
            "annualized Sharpe/return will be understated.",
            len(index),
            type(index).__name__,
        )
        return 365.0

    @staticmethod
    def _calc_sharpe(
        returns: pd.Series, risk_free: float = 0.0, periods_per_year: float = 365.0
    ) -> float:
        r = returns.replace([np.inf, -np.inf], np.nan).dropna()
        if len(r) < 2 or r.std() == 0:
            return 0.0
        ann = max(periods_per_year, 1.0)
        return float((r.mean() - risk_free / ann) / r.std() * np.sqrt(ann))

    @staticmethod
    def _calc_sortino(
        returns: pd.Series, risk_free: float = 0.0, periods_per_year: float = 365.0
    ) -> float:
        """Compute annualized Sortino ratio using target-downside deviation."""
        r = returns.replace([np.inf, -np.inf], np.nan).dropna()
        if len(r) < 2:
            return 0.0
        ann = max(periods_per_year, 1.0)
        target = risk_free / ann
        downside_diff = np.minimum(r.to_numpy(dtype=float) - target, 0.0)
        downside_dev = float(np.sqrt(np.mean(downside_diff**2)))
        if downside_dev == 0.0:
            return 0.0
        return float((r.mean() - target) / downside_dev * np.sqrt(ann))
