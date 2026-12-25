#!/usr/bin/env python3
"""Thin script shell over ``quantflow.cli.services.btc_overlay_eval``."""

from __future__ import annotations

from quantflow.cli.services.btc_overlay_eval import main
from quantflow.strategy.research.beta_overlay import (
    _dual_ma_long_flat,
    _simulate_beta_overlay,
)

__all__ = ["_dual_ma_long_flat", "_simulate_beta_overlay", "main"]

if __name__ == "__main__":
    raise SystemExit(main())
