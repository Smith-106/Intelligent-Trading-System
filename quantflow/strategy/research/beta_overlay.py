"""BTC beta + dual-MA long/flat overlay research simulator (W0-PR5).

Pure L3 research module decoupled from ``scripts/run_btc_beta_overlay_eval.py``
so wheel installs and ``multi_symbol_dual_path`` never import from ``scripts.*``.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


def dual_ma_long_flat(close: pd.Series, fast: int = 48, slow: int = 200) -> pd.Series:
    """Return 1.0 when fast MA > slow MA else 0.0 (shifted by 1 bar: no look-ahead)."""
    fast_ma = close.astype(float).rolling(fast, min_periods=fast).mean()
    slow_ma = close.astype(float).rolling(slow, min_periods=slow).mean()
    sig = (fast_ma > slow_ma).astype(float)
    return sig.shift(1).fillna(0.0)


def simulate_beta_overlay(
    close: pd.Series,
    *,
    overlay_weight: float = 0.15,
    fee: float = 0.001,
    slip: float = 0.001,
    fast: int = 48,
    slow: int = 200,
    mode: str = "add_on",
) -> tuple[pd.Series, dict[str, Any]]:
    """Simulate equity path with BTC beta sleeve plus capped dual-MA overlay.

    Modes:
      - ``add_on``: exposure = 1 + w * signal
      - ``reduce_off``: exposure = (1 - w) + w * signal
    """
    if mode not in {"add_on", "reduce_off"}:
        raise ValueError(f"unknown mode {mode!r}")
    c = close.astype(float).to_numpy()
    n = len(c)
    if n < slow + 5:
        raise ValueError(f"need more bars than slow={slow}, got {n}")
    sig = dual_ma_long_flat(close.astype(float), fast=fast, slow=slow).to_numpy()
    eq = np.ones(n, dtype=float)
    overlay_pos = 0.0
    cost_rate = fee + slip
    turnover = 0.0
    for i in range(1, n):
        r = c[i] / c[i - 1] - 1.0
        target = float(sig[i])
        if target != overlay_pos:
            delta = abs(target - overlay_pos)
            eq[i - 1] *= 1.0 - delta * overlay_weight * cost_rate
            turnover += delta * overlay_weight
            overlay_pos = target
        if mode == "add_on":
            exposure = 1.0 + overlay_weight * overlay_pos
        else:
            exposure = (1.0 - overlay_weight) + overlay_weight * overlay_pos
        eq[i] = eq[i - 1] * (1.0 + exposure * r)
    equity = pd.Series(eq)
    if mode == "add_on":
        mean_exp = float(np.mean(1.0 + overlay_weight * sig))
    else:
        mean_exp = float(np.mean((1.0 - overlay_weight) + overlay_weight * sig))
    meta: dict[str, Any] = {
        "mode": mode,
        "overlay_weight": overlay_weight,
        "fee": fee,
        "slip": slip,
        "fast": fast,
        "slow": slow,
        "overlay_turnover_units": round(float(turnover), 6),
        "final_overlay_pos": overlay_pos,
        "mean_exposure": round(mean_exp, 6),
    }
    return equity, meta


_dual_ma_long_flat = dual_ma_long_flat
_simulate_beta_overlay = simulate_beta_overlay
