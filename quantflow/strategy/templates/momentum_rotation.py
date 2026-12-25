"""Momentum rotation strategy — cross-sectional momentum ranking for multi-symbol rotation."""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd

from quantflow.common.models import Bar, Direction
from quantflow.strategy.base import StrategyBase, StrategyContext
from quantflow.strategy.templates._runtime import profit_target_exit

logger = logging.getLogger(__name__)


class MomentumRotationStrategy(StrategyBase):
    """Cross-sectional momentum rotation strategy.

    Ranks multiple symbols by momentum score and rotates into
    top-N performers. Crypto-specific: short lookback for fast regime shifts.

    Entry: symbol enters top-N momentum rank
    Exit: symbol drops out of top-N rank, or stop-loss triggered

    Note: generate_signals operates on a single symbol's DataFrame.
    For multi-symbol rotation, use generate_cross_sectional_signals()
    which accepts a dict of symbol → DataFrame.
    """

    def __init__(self, params: dict[str, Any] | None = None) -> None:
        super().__init__(name="momentum_rotation", params=params)
        p = self._params
        self._lookback = p.get("lookback", 20)
        self._top_n = p.get("top_n", 3)
        self._exit_rank_threshold = p.get("exit_rank_threshold", 5)
        self._stop_loss_pct = p.get("stop_loss_pct", 0.03)
        self._volume_period = p.get("volume_period", 20)
        self._rebalance_interval = p.get("rebalance_interval", 4)
        self._profit_take_pct: float = p.get("take_profit_pct", p.get("profit_take_pct", 0.04))
        self._max_holding_bars: int = p.get("max_holding_bars", 12)

        self._bars: list[Bar] = []
        self._max_bars = self._lookback + 50
        self._bar_count = 0
        self._current_positions: dict[str, float] = {}
        # Position tracking for on_bar exit mechanisms
        self._in_position: bool = False
        self._entry_price: float = 0.0
        self._bars_since_entry: int = 0

    def on_init(self, ctx: StrategyContext) -> None:
        ctx.params = self._params

    def on_bar(self, ctx: StrategyContext, bar: Bar) -> None:
        self._bars.append(bar)
        self._bar_count += 1
        if len(self._bars) > self._max_bars:
            self._bars = self._bars[-self._max_bars :]

        if len(self._bars) < self._lookback:
            return

        if self._bar_count % self._rebalance_interval != 0:
            if self._in_position:
                self._check_position_exits(ctx, bar)
            return

        df = self._bars_to_df()
        if df.empty:
            return

        entries, exits = self.generate_signals(df)
        if entries.empty:
            return

        last_idx = len(entries) - 1
        symbol = bar.symbol
        entered_this_bar = False

        if entries.iloc[last_idx] and not self._in_position:
            ctx.emit_signal(
                symbol, Direction.LONG, strength=0.7, price=bar.close, strategy_id=self.name
            )
            self._current_positions[symbol] = bar.close
            self._in_position = True
            self._entry_price = bar.close
            self._bars_since_entry = 0
            entered_this_bar = True
        elif exits.iloc[last_idx] and self._in_position:
            ctx.emit_signal(
                symbol, Direction.FLAT, strength=0.5, price=bar.close, strategy_id=self.name
            )
            self._current_positions.pop(symbol, None)
            self._in_position = False

        # on_bar exit mechanisms (skip on the entry bar itself)
        if self._in_position and not entered_this_bar:
            self._check_position_exits(ctx, bar)

    def generate_signals(self, df: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
        if len(df) < self._lookback:
            empty = pd.Series(False, index=df.index)
            return empty, empty

        close = df["close"]
        volume = df.get("volume", pd.Series(1.0, index=df.index))

        # Momentum score: rate of change over lookback
        momentum = close.pct_change(self._lookback)

        # Volume-weighted momentum
        vol_ma = volume.rolling(self._volume_period).mean()
        vol_weight = (volume / vol_ma.replace(0, 1e-10)).clip(0.5, 2.0)
        weighted_momentum = momentum * vol_weight

        # Simple entry: positive momentum above a threshold
        # (full ranking done in generate_cross_sectional_signals)
        entry_threshold = 0.02
        entries = weighted_momentum > entry_threshold

        # Exit: momentum turns negative or stop-loss
        momentum_negative = momentum < -0.01
        if self._stop_loss_pct > 0:
            peak = close.expanding().max()
            drawdown = (close - peak) / peak
            stop_hit = drawdown < -self._stop_loss_pct
        else:
            stop_hit = pd.Series(False, index=df.index)
        exits = momentum_negative | stop_hit

        # Profit target exit
        profit_exits = profit_target_exit(
            close, entries, self._profit_take_pct, self._max_holding_bars
        )
        exits = exits | profit_exits

        return entries.fillna(False), exits.fillna(False)

    def generate_cross_sectional_signals(
        self,
        data: dict[str, pd.DataFrame],
    ) -> dict[str, tuple[pd.Series, pd.Series]]:
        """Generate rotation signals across multiple symbols.

        Parameters
        ----------
        data : dict[str, pd.DataFrame]
            Symbol → OHLCV DataFrame mapping.

        Returns
        -------
        dict[str, tuple[pd.Series, pd.Series]]
            Symbol → (entries, exits) boolean Series.
        """
        # Compute momentum scores for each symbol
        scores: dict[str, pd.Series] = {}
        for symbol, df in data.items():
            if len(df) < self._lookback:
                continue
            close = df["close"]
            momentum = close.pct_change(self._lookback)
            scores[symbol] = momentum

        if not scores:
            return {}

        # Build a per-bar ranked frame so that, at each timestamp, ranking is
        # computed from momentum available up to that bar only (no look-ahead).
        # Using the latest (end-of-sample) momentum to rank and then emitting
        # entries at the start of the sample would leak future information.
        aligned = pd.DataFrame({symbol: series for symbol, series in scores.items()})
        results: dict[str, tuple[pd.Series, pd.Series]] = {}
        if aligned.empty:
            return {
                symbol: (
                    pd.Series(False, index=df.index, dtype=bool),
                    pd.Series(False, index=df.index, dtype=bool),
                )
                for symbol, df in data.items()
            }

        rank_df = aligned.rank(axis=1, method="min", ascending=False)

        for symbol, df in data.items():
            if symbol not in aligned.columns:
                results[symbol] = (
                    pd.Series(False, index=df.index, dtype=bool),
                    pd.Series(False, index=df.index, dtype=bool),
                )
                continue
            idx = df.index
            col_rank = rank_df[symbol].reindex(idx)
            entries = col_rank <= self._top_n
            exits = col_rank > self._exit_rank_threshold
            results[symbol] = (
                entries.fillna(False).astype(bool),
                exits.fillna(False).astype(bool),
            )

        return results

    def _check_position_exits(self, ctx: StrategyContext, bar: Bar) -> None:
        """Check profit target, stop-loss, and max holding exits in on_bar path."""
        if not self._in_position:
            return

        self._bars_since_entry += 1

        # Stop-loss exit
        if self._stop_loss_pct > 0 and self._entry_price > 0:
            drawdown = (bar.close - self._entry_price) / self._entry_price
            if drawdown < -self._stop_loss_pct:
                ctx.emit_signal(
                    bar.symbol, Direction.FLAT, strength=0.5, price=bar.close, strategy_id=self.name
                )
                self._current_positions.pop(bar.symbol, None)
                self._in_position = False
                return

        # Profit target exit (LONG only — momentum_rotation entries are LONG)
        target_price = self._entry_price * (1.0 + self._profit_take_pct)
        if bar.close >= target_price:
            ctx.emit_signal(
                bar.symbol, Direction.FLAT, strength=0.5, price=bar.close, strategy_id=self.name
            )
            self._current_positions.pop(bar.symbol, None)
            self._in_position = False
            return

        # Max holding bars exit
        if self._bars_since_entry >= self._max_holding_bars:
            ctx.emit_signal(
                bar.symbol, Direction.FLAT, strength=0.5, price=bar.close, strategy_id=self.name
            )
            self._current_positions.pop(bar.symbol, None)
            self._in_position = False

    def _bars_to_df(self) -> pd.DataFrame:
        if not self._bars:
            return pd.DataFrame()
        data = {
            "timestamp": [b.timestamp for b in self._bars],
            "open": [b.open for b in self._bars],
            "high": [b.high for b in self._bars],
            "low": [b.low for b in self._bars],
            "close": [b.close for b in self._bars],
            "volume": [b.volume for b in self._bars],
        }
        df = pd.DataFrame(data)
        df["symbol"] = self._bars[0].symbol
        return df

    def get_required_indicators(self) -> list[dict[str, Any]]:
        return [
            {"name": "momentum", "params": {"lookback": self._lookback}},
            {"name": "volume", "params": {"period": self._volume_period}},
        ]
