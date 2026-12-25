#!/usr/bin/env python3
"""Thin script shell over ``quantflow.strategy.kol_signals.cli_service``."""

from __future__ import annotations

from quantflow.strategy.kol_signals.cli_service import main

__all__ = ["main"]

if __name__ == "__main__":
    raise SystemExit(main())
