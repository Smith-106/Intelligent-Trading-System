"""Canonical feature pipeline contracts and multi-source OI normalization (SEAM-01 / SEAM-02).

Layer: L0 (``quantflow.common``) — depends only on stdlib + pandas.

Defines:
- :class:`FeatureSpec`: declarative, hashable specification for one feature
  node in the canonical DAG (indicator, meta, cvd, formula, or preset).
- :class:`FeatureFrame`: immutable output envelope carrying the computed
  DataFrame, deterministic ``pipeline_dag_hash``, ``max_source_ts_ms``,
  ``warmup_mask``, and meta as-of watermarks.
- :class:`CanonicalFeaturePipeline`: Protocol implemented in L2
  (``quantflow.indicators.canonical_pipeline``) so L1/L3 callers never
  hand-roll divergent feature calculators.
- :class:`OpenInterestRecord` & :func:`normalize_open_interest_record`:
  explicit three-unit schema (``oi_contracts``, ``oi_base_ccy``, ``oi_usd``)
  eliminating silent mixing of OKX contracts, Bybit base asset, and USD.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any, Protocol, runtime_checkable

import pandas as pd

__all__ = [
    "CanonicalFeaturePipeline",
    "FeatureFrame",
    "FeatureSpec",
    "OpenInterestRecord",
    "OpenInterestUnit",
    "normalize_open_interest_record",
]


@dataclass(frozen=True, slots=True)
class FeatureSpec:
    """Declarative specification for a single feature node in the canonical DAG."""

    name: str
    source: str = "indicator"  # indicator | meta | cvd | formula | preset
    params: tuple[tuple[str, Any], ...] = ()
    formula: str = ""
    warmup_bars: int = 0

    def to_dict(self) -> dict[str, Any]:
        """Serialize into a deterministic JSON-compatible mapping."""
        return {
            "name": self.name,
            "source": self.source,
            "params": [[k, v] for k, v in sorted(self.params)],
            "formula": self.formula,
            "warmup_bars": int(self.warmup_bars),
        }


@dataclass(frozen=True, slots=True)
class FeatureFrame:
    """Computed feature matrix with DAG provenance and PIT watermarks."""

    df: pd.DataFrame
    pipeline_dag_hash: str
    max_source_ts_ms: int | None
    warmup_mask: pd.Series
    feature_columns: tuple[str, ...] = field(default_factory=tuple)
    timeframe: str | None = None
    meta_max_funding_ts: int | None = None
    meta_max_oi_ts: int | None = None


@runtime_checkable
class CanonicalFeaturePipeline(Protocol):
    """Single-DAG feature pipeline contract shared across offline and online paths."""

    def dag_hash(
        self,
        specs: Sequence[FeatureSpec] | None = None,
        *,
        timeframe: str | None = None,
        preset: str | None = None,
    ) -> str:
        """Compute deterministic SHA-256 fingerprint of the feature DAG."""
        ...

    def compute(
        self,
        ohlcv: pd.DataFrame,
        *,
        specs: Sequence[FeatureSpec] | None = None,
        funding: pd.DataFrame | None = None,
        open_interest: pd.DataFrame | None = None,
        trades: pd.DataFrame | None = None,
        timeframe: str | None = None,
        as_of_ms: int | None = None,
    ) -> FeatureFrame:
        """Execute the canonical feature DAG up to ``as_of_ms`` (PIT-safe)."""
        ...

    def compute_preset(
        self,
        ohlcv: pd.DataFrame,
        preset: str,
        *,
        timeframe: str | None = None,
        as_of_ms: int | None = None,
    ) -> FeatureFrame:
        """Compute a named canonical feature preset (e.g. ml_ensemble, ai_factor)."""
        ...


class OpenInterestUnit(StrEnum):
    """Physical unit for raw exchange open-interest fields."""

    CONTRACTS = "contracts"
    BASE_CCY = "base_ccy"
    USD = "usd"


def _finite_non_neg(value: float | int | None) -> float | None:
    """Return float if finite and >= 0, else None (fail-closed against NaN/inf/neg)."""
    if value is None:
        return None
    fval = float(value)
    if not math.isfinite(fval) or fval < 0.0:
        return None
    return fval


def _finite_pos(value: float | int | None) -> float | None:
    """Return float if finite and strictly > 0, else None."""
    if value is None:
        return None
    fval = float(value)
    if not math.isfinite(fval) or fval <= 0.0:
        return None
    return fval


@dataclass(frozen=True, slots=True)
class OpenInterestRecord:
    """Canonical multi-venue open interest record with explicit physical units."""

    symbol: str
    venue: str
    timestamp_ms: int
    oi_contracts: float | None = None
    oi_base_ccy: float | None = None
    oi_usd: float | None = None
    mark_price: float | None = None
    contract_size: float | None = None

    def to_store_row(self) -> dict[str, Any]:
        """Convert to DataStore open_interest schema preserving all physical units.

        Legacy columns ``open_interest`` / ``open_interest_ccy`` /
        ``open_interest_usd`` remain populated for backward compatibility while
        ``oi_contracts`` / ``oi_base_ccy`` / ``oi_usd`` / ``oi_venue`` carry
        unambiguous physical semantics.
        """
        canonical_primary = (
            self.oi_usd
            if self.oi_usd is not None
            else (
                self.oi_base_ccy
                if self.oi_base_ccy is not None
                else (self.oi_contracts if self.oi_contracts is not None else float("nan"))
            )
        )
        return {
            "timestamp": int(self.timestamp_ms),
            "open_interest": float(canonical_primary),
            "open_interest_ccy": (
                float(self.oi_base_ccy) if self.oi_base_ccy is not None else float("nan")
            ),
            "open_interest_usd": float(self.oi_usd) if self.oi_usd is not None else float("nan"),
            "oi_contracts": (
                float(self.oi_contracts) if self.oi_contracts is not None else float("nan")
            ),
            "oi_base_ccy": (
                float(self.oi_base_ccy) if self.oi_base_ccy is not None else float("nan")
            ),
            "oi_usd": float(self.oi_usd) if self.oi_usd is not None else float("nan"),
            "oi_venue": self.venue,
        }


def normalize_open_interest_record(
    *,
    symbol: str,
    venue: str,
    timestamp_ms: int,
    oi_contracts: float | None = None,
    oi_base_ccy: float | None = None,
    oi_usd: float | None = None,
    mark_price: float | None = None,
    contract_size: float | None = None,
) -> OpenInterestRecord:
    """Normalize multi-venue OI into explicit contracts / base_ccy / USD units.

    Cross-derives missing fields only when strictly positive finite conversion
    factors (``contract_size``, ``mark_price``) are supplied — never guesses
    units or coerces NaN to 0.0.
    """
    contracts = _finite_non_neg(oi_contracts)
    base_ccy = _finite_non_neg(oi_base_ccy)
    usd = _finite_non_neg(oi_usd)
    price = _finite_pos(mark_price)
    csize = _finite_pos(contract_size)

    if base_ccy is None and contracts is not None and csize is not None:
        base_ccy = contracts * csize
    if usd is None and base_ccy is not None and price is not None:
        usd = base_ccy * price
    if base_ccy is None and usd is not None and price is not None:
        base_ccy = usd / price
    if contracts is None and base_ccy is not None and csize is not None:
        contracts = base_ccy / csize

    return OpenInterestRecord(
        symbol=symbol,
        venue=venue.lower(),
        timestamp_ms=int(timestamp_ms),
        oi_contracts=contracts,
        oi_base_ccy=base_ccy,
        oi_usd=usd,
        mark_price=price,
        contract_size=csize,
    )
