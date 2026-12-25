"""Elliott Wave trend strategy."""

from __future__ import annotations

from typing import Any

import pandas as pd

from quantflow.common.models import Bar, Direction
from quantflow.indicators.elliott_wave import (
    WaveLabel,
    elliott_wave,
    wave_momentum_divergence,
)
from quantflow.strategy.base import StrategyBase, StrategyContext
from quantflow.strategy.templates._runtime import profit_target_exit


class ElliottWaveStrategy(StrategyBase):
    """Trade impulse and correction structures using Elliott Wave labels."""

    def __init__(self, params: dict[str, Any] | None = None) -> None:
        super().__init__(name="elliott_wave", params=params)
        self.zigzag_threshold = self.params.get("zigzag_threshold", 0.03)
        self.fib_tolerance = self.params.get("fib_tolerance", 0.15)
        self.use_divergence = self.params.get("use_divergence", True)
        self.atr_stop_mult = self.params.get("atr_stop_mult", 1.5)
        self._profit_take_pct: float = self.params.get(
            "take_profit_pct", self.params.get("profit_take_pct", 0.08)
        )
        self._max_holding_bars: int = self.params.get("max_holding_bars", 25)
        self._stop_loss_pct: float = self.params.get("stop_loss_pct", 0.0)
        self._bars: list[Bar] = []
        self._in_position: bool = False
        self._position_direction: Direction | None = None
        self._entry_price: float = 0.0
        self._bars_since_entry: int = 0

    def generate_signals(self, df: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
        if len(df) < 20:
            empty = pd.Series(False, index=df.index)
            return empty, empty

        wave = elliott_wave(
            df,
            zigzag_threshold=self.zigzag_threshold,
            fib_tolerance=self.fib_tolerance,
        )

        entries = pd.Series(False, index=df.index)
        exits = pd.Series(False, index=df.index)
        labels = wave["wave_label"]

        for i in range(1, len(df)):
            lbl = labels.iloc[i]
            if lbl in (int(WaveLabel.W2), int(WaveLabel.W4), int(WaveLabel.WC)):
                entries.iloc[i] = True
            elif lbl == int(WaveLabel.W5):
                exits.iloc[i] = True

        if self.use_divergence and "rsi_14" in df.columns:
            from quantflow.indicators.elliott_wave import zigzag as zz

            pivots = zz(df["high"], df["low"], threshold=self.zigzag_threshold)
            div = wave_momentum_divergence(df["close"], df["rsi_14"], pivots)
            exits = exits | (div == -1)

        # Profit target exit
        close = df["close"]
        profit_exits = profit_target_exit(
            close, entries, self._profit_take_pct, self._max_holding_bars
        )
        exits = exits | profit_exits

        return entries.astype(bool), exits.astype(bool)

    def on_init(self, ctx: StrategyContext) -> None:
        pass

    def on_bar(self, ctx: StrategyContext, bar: Bar) -> None:
        """Event-driven bar handler — delegates to generate_signals with accumulated bars."""
        self._bars.append(bar)
        if len(self._bars) > 300:
            self._bars = self._bars[-300:]

        if len(self._bars) < 20:
            return

        df = self._bars_to_df()
        if df.empty:
            return

        entries, exits = self.generate_signals(df)
        if entries.empty:
            return

        last_idx = len(entries) - 1
        entered_this_bar = False
        if entries.iloc[last_idx] and not self._in_position:
            # Determine direction from the slope leading into the entry
            # (the prior impulse). Always emitting LONG would take the wrong
            # side after a bearish impulse/correction.
            direction = self._entry_direction(df, last_idx)
            ctx.emit_signal(
                bar.symbol, direction, strength=0.7, price=bar.close, strategy_id=self.name
            )
            self._in_position = True
            self._position_direction = direction
            self._entry_price = bar.close
            self._bars_since_entry = 0
            entered_this_bar = True
        elif exits.iloc[last_idx] and self._in_position:
            ctx.emit_signal(
                bar.symbol, Direction.FLAT, strength=0.5, price=bar.close, strategy_id=self.name
            )
            self._in_position = False
            self._position_direction = None

        # on_bar exit mechanisms (never run on the entry bar itself)
        if self._in_position and not entered_this_bar:
            self._check_position_exits(ctx, bar)

    @staticmethod
    def _entry_direction(df: pd.DataFrame, idx: int) -> Direction:
        """Infer the prior-impulse direction from the local close slope.

        Corrections (W2/W4/WC) follow an impulse; trading in the impulse's
        direction avoids systematically buying after bearish corrections.
        """
        close = df["close"]
        lookback = min(10, idx)
        if lookback <= 1:
            return Direction.LONG
        start = float(close.iloc[idx - lookback])
        end = float(close.iloc[idx])
        if end < start:
            return Direction.SHORT
        return Direction.LONG

    def on_tick(self, ctx: StrategyContext, tick: Any) -> None:
        pass

    def _check_position_exits(self, ctx: StrategyContext, bar: Bar) -> None:
        """Check stop-loss, direction-aware profit target, and max holding exits."""
        if not self._in_position:
            return

        self._bars_since_entry += 1
        is_short = self._position_direction == Direction.SHORT

        # Stop-loss exit (direction-aware)
        if self._stop_loss_pct > 0 and self._entry_price > 0:
            stop_hit = (
                bar.close >= self._entry_price * (1.0 + self._stop_loss_pct)
                if is_short
                else bar.close <= self._entry_price * (1.0 - self._stop_loss_pct)
            )
            if stop_hit:
                ctx.emit_signal(
                    bar.symbol, Direction.FLAT, strength=0.5, price=bar.close, strategy_id=self.name
                )
                self._in_position = False
                self._position_direction = None
                return

        # Profit target exit (direction-aware: SHORT targets lower price)
        target_hit = (
            bar.close <= self._entry_price * (1.0 - self._profit_take_pct)
            if is_short
            else bar.close >= self._entry_price * (1.0 + self._profit_take_pct)
        )
        if target_hit:
            ctx.emit_signal(
                bar.symbol, Direction.FLAT, strength=0.5, price=bar.close, strategy_id=self.name
            )
            self._in_position = False
            self._position_direction = None
            return

        # Max holding bars exit
        if self._bars_since_entry >= self._max_holding_bars:
            ctx.emit_signal(
                bar.symbol, Direction.FLAT, strength=0.5, price=bar.close, strategy_id=self.name
            )
            self._in_position = False
            self._position_direction = None

    def _bars_to_df(self) -> pd.DataFrame:
        """Convert accumulated bars to a DataFrame."""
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
