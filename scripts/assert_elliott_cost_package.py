#!/usr/bin/env python3
"""Thin script shell over ``quantflow.trading.elliott_cost_package``."""

from __future__ import annotations

from quantflow.trading.elliott_cost_package import (
    _load_report,
    assert_package_report,
    main,
)

__all__ = ["_load_report", "assert_package_report", "main"]

if __name__ == "__main__":
    raise SystemExit(main())
