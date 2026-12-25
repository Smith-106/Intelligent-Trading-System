#!/usr/bin/env python3
"""Thin script shell over ``quantflow.strategy.validation.b4_freeze``."""

from __future__ import annotations

from quantflow.strategy.validation.b4_freeze import _refuse_b3, freeze, main

__all__ = ["_refuse_b3", "freeze", "main"]

if __name__ == "__main__":
    raise SystemExit(main())
