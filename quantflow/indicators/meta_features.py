"""Meta-market feature computation — funding rate / open interest derived features.

s3-ai-research-pipeline (wave2, T-s3-02): FeatureStore gains funding-rate and
open-interest feature sources on top of OHLCV indicators. To respect the
six-layer one-way dependency (L1 data/ must not import L2 indicators/), this
module lives in L2 (indicators/) and is *injected* into FeatureStore via the
``IndicatorComputer`` Protocol seam — exactly like ``IndicatorEngine``.

Point-in-time safety: every computation here only uses rows ``<= timestamp``
of the meta frame passed in (FeatureStore queries meta sources with
``end=timestamp`` before calling), and no negative ``shift()`` is used
(negative shift would pull future values into the present — forbidden).
"""

from __future__ import annotations

import logging
from typing import Protocol, runtime_checkable

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

#: Feature column names emitted by the funding-rate computer.
FUNDING_FEATURE_COLUMNS = ("funding_rate_ma_3", "funding_rate_abs_ma_3", "funding_skew_8h")
#: Feature column names emitted by the open-interest computer.
OI_FEATURE_COLUMNS = ("oi_change_1", "oi_change_3", "oi_usd_ratio")

#: Default as-of join staleness tolerances (ms): 2×8h for funding, 2h for OI.
DEFAULT_FUNDING_TOLERANCE_MS = 16 * 3_600_000
DEFAULT_OI_TOLERANCE_MS = 2 * 3_600_000


@runtime_checkable
class MetaFeatureComputer(Protocol):
    """Contract for meta-market feature computation (L2 seam for FeatureStore).

    Mirrors :class:`quantflow.common.indicator_protocol.IndicatorComputer`: a
    concrete L2 implementation is injected into FeatureStore; L1 never
    imports L2 directly.
    """

    def compute_meta_features(
        self,
        features: pd.DataFrame,
        funding: pd.DataFrame,
        open_interest: pd.DataFrame,
    ) -> pd.DataFrame:
        """Return ``features`` with meta feature columns appended.

        ``funding`` / ``open_interest`` are already truncated to the
        evaluation timestamp (point-in-time); implementations must never
        shift with negative periods (lookahead).
        """
        ...


class FundingRateFeatures:
    """Compute funding-rate derived features (funding_rate_ma_3 etc.).

    Columns (as-is from ``quantflow.data.store`` meta parquet)::
        timestamp, funding_rate, realized_rate, funding_time
    """

    def compute(self, funding: pd.DataFrame) -> pd.DataFrame:
        if funding.empty:
            return pd.DataFrame()
        df = funding[["timestamp", "funding_rate"]].copy()
        df = df.sort_values("timestamp").reset_index(drop=True)
        df["funding_rate_ma_3"] = df["funding_rate"].rolling(3, min_periods=1).mean()
        df["funding_rate_abs_ma_3"] = df["funding_rate"].abs().rolling(3, min_periods=1).mean()
        # 8h skew: latest funding vs the 3-period mean (crowding signal).
        df["funding_skew_8h"] = df["funding_rate"] - df["funding_rate_ma_3"]
        return df


class OpenInterestFeatures:
    """Compute open-interest derived features (oi_change_1/3, oi_usd_ratio).

    Columns (as-is from ``quantflow.data.store`` meta parquet)::
        timestamp, open_interest, open_interest_ccy, open_interest_usd
    """

    def compute(self, oi: pd.DataFrame) -> pd.DataFrame:
        if oi.empty or ("oi_usd" not in oi.columns and "open_interest_usd" not in oi.columns):
            return pd.DataFrame()
        cols = [
            c
            for c in ("timestamp", "oi_usd", "open_interest_usd", "open_interest")
            if c in oi.columns
        ]
        df = oi[cols].copy()
        df = df.sort_values("timestamp").reset_index(drop=True)
        # Single physical unit (USD notional): never mix contract/coin/USD units.
        usd_col = "oi_usd" if "oi_usd" in df.columns else "open_interest_usd"
        canonical_usd = pd.to_numeric(df[usd_col], errors="coerce").astype("float64")
        # pct_change(1/3) are causal (current vs past) — no future data.
        df["oi_change_1"] = canonical_usd.pct_change(1).replace([np.inf, -np.inf], np.nan)
        df["oi_change_3"] = canonical_usd.pct_change(3).replace([np.inf, -np.inf], np.nan)
        if "open_interest" in df.columns:
            oi_num = pd.to_numeric(df["open_interest"], errors="coerce").astype("float64")
            valid_denom = oi_num.where(np.isfinite(oi_num) & (oi_num > 0.0))
            df["oi_usd_ratio"] = canonical_usd / valid_denom
        else:
            df["oi_usd_ratio"] = np.nan
        return df


class MetaFeatureEngine:
    """Default L2 implementation of :class:`MetaFeatureComputer`.

    Aligns meta features to the OHLCV feature frame index (feature timestamps
    in ms), merging on the nearest past funding/OI record — the standard
    as-of join that keeps everything point-in-time.
    """

    def __init__(
        self,
        *,
        funding_tolerance_ms: int | None = DEFAULT_FUNDING_TOLERANCE_MS,
        oi_tolerance_ms: int | None = DEFAULT_OI_TOLERANCE_MS,
    ) -> None:
        self._funding = FundingRateFeatures()
        self._oi = OpenInterestFeatures()
        self._funding_tolerance_ms = funding_tolerance_ms
        self._oi_tolerance_ms = oi_tolerance_ms

    def compute_meta_features(
        self,
        features: pd.DataFrame,
        funding: pd.DataFrame,
        open_interest: pd.DataFrame,
    ) -> pd.DataFrame:
        if features.empty:
            return features
        out = features.copy()
        if "timestamp" not in out.columns:
            logger.warning("MetaFeatureEngine: features frame lacks 'timestamp'; skip")
            return out

        fdf = self._funding.compute(funding)
        if not fdf.empty:
            out = _asof_merge(
                out,
                fdf,
                FUNDING_FEATURE_COLUMNS,
                tolerance_ms=self._funding_tolerance_ms,
                source_ts_col="meta_max_funding_ts",
            )

        oidf = self._oi.compute(open_interest)
        if not oidf.empty:
            out = _asof_merge(
                out,
                oidf,
                OI_FEATURE_COLUMNS,
                tolerance_ms=self._oi_tolerance_ms,
                source_ts_col="meta_max_oi_ts",
            )
        return out


def timestamp_series_to_ms(series: pd.Series) -> pd.Series:
    """Normalize epoch-ms numeric or datetime64 (any unit/tz) Series to epoch ms."""
    if pd.api.types.is_datetime64_any_dtype(series):
        ms = series.dt.as_unit("ms").astype("int64")
        return ms.where(series.notna(), np.nan)
    return pd.to_numeric(series, errors="coerce")


def _asof_merge(
    features: pd.DataFrame,
    meta_df: pd.DataFrame,
    cols: tuple[str, ...],
    *,
    tolerance_ms: int | None = None,
    source_ts_col: str | None = None,
) -> pd.DataFrame:
    """As-of join preserving original index/order with staleness tolerance and PIT watermark."""
    out = features.copy()
    orig_index = out.index
    left = out.copy()
    left["_qf_orig_pos"] = np.arange(len(left), dtype="int64")
    left["_qf_ts_key"] = timestamp_series_to_ms(left["timestamp"]).astype("int64")
    left_sorted = left.sort_values("_qf_ts_key", kind="mergesort")

    right = meta_df[["timestamp", *cols]].copy()
    right["_qf_ts_key"] = timestamp_series_to_ms(right["timestamp"]).astype("int64")
    right = right.sort_values("_qf_ts_key", kind="mergesort")
    right_cols = ["_qf_ts_key", *cols]
    if source_ts_col is not None:
        right[source_ts_col] = right["_qf_ts_key"].astype("float64")
        right_cols.append(source_ts_col)

    joined = pd.merge_asof(
        left_sorted,
        right[right_cols],
        on="_qf_ts_key",
        direction="backward",
        allow_exact_matches=True,
        tolerance=tolerance_ms,
    )
    joined = joined.sort_values("_qf_orig_pos", kind="mergesort")
    joined.index = orig_index

    extra_cols = [c for c in cols if c not in out.columns]
    if source_ts_col is not None and source_ts_col not in out.columns:
        extra_cols.append(source_ts_col)
    return joined[list(out.columns) + extra_cols]
