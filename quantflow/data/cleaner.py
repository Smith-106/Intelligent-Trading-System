"""Data cleaner — OHLCV data cleaning, outlier detection, and validation."""

from __future__ import annotations

import logging

import numpy as np
import pandas as pd

from quantflow.common.exceptions import DataError

logger = logging.getLogger(__name__)


def clean_ohlcv(
    df: pd.DataFrame,
    remove_outliers: bool = True,
    outlier_std: float = 5.0,
    fill_method: str = "ffill",
    validate_no_future_leak: bool = True,
    *,
    strict_prices: bool = True,
) -> pd.DataFrame:
    """Clean OHLCV data: causal outlier detection, bounded gap fill, integrity check.

    Args:
        df: DataFrame with columns [timestamp, open, high, low, close, volume].
        remove_outliers: Whether to detect and mark outlier prices (causal rolling MAD).
        outlier_std: Number of robust MAD sigmas for outlier detection.
        fill_method: Method for filling missing values ('ffill', 'interpolate').
        validate_no_future_leak: Validate that timestamps are not from the future.
        strict_prices: When True (default, fail-closed), raise :class:`DataError`
            if any residual NaN/non-finite/non-positive price remains after fill.

    Returns:
        Cleaned DataFrame with additional 'is_outlier' column if remove_outliers=True.
    """
    if fill_method == "interpolate":
        raise DataError(
            "Non-causal fill_method='interpolate' is forbidden (PIT lookahead leak); use 'ffill'"
        )
    if df.empty:
        return df

    df = df.copy()

    # Ensure timestamp column is datetime. CCXT returns epoch-MILLISECOND ints;
    # without unit="ms" pandas interprets them as nanoseconds (values collapse
    # into 1970). The stored 1d partitions keep int64 ms timestamps; the 1h
    # download path goes through this conversion, so the unit matters.
    if "timestamp" in df.columns and not pd.api.types.is_datetime64_any_dtype(df["timestamp"]):
        df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
    if "datetime" in df.columns and not pd.api.types.is_datetime64_any_dtype(df["datetime"]):
        df["datetime"] = pd.to_datetime(df["datetime"], utc=True)

    # Sort by timestamp
    sort_col = "timestamp" if "timestamp" in df.columns else "datetime"
    if sort_col in df.columns:
        df = df.sort_values(sort_col).reset_index(drop=True)

    # Validate no future leak
    if validate_no_future_leak:
        _validate_no_future_leak(df, sort_col)

    # Remove duplicates
    before = len(df)
    if sort_col in df.columns:
        df = df.drop_duplicates(subset=[sort_col], keep="last")
    after = len(df)
    if before != after:
        logger.info("Removed %d duplicate rows", before - after)

    # Fill missing values (log pre-fill NaN count before mutating column)
    price_cols = [c for c in ["open", "high", "low", "close"] if c in df.columns]
    for col in price_cols:
        missing_before = int(df[col].isna().sum())
        if missing_before > 0:
            if fill_method == "ffill":
                df[col] = df[col].ffill()
            filled = missing_before - int(df[col].isna().sum())
            logger.info("Filled %d/%d missing values in %s", filled, missing_before, col)

    # Volume: fill NaN with 0
    if "volume" in df.columns and df["volume"].isna().any():
        df["volume"] = df["volume"].fillna(0)

    # Fail-closed validation on non-positive / non-finite / residual NaN prices
    for col in price_cols:
        vals = pd.to_numeric(df[col], errors="coerce")
        non_pos_or_inf = vals.notna() & (~np.isfinite(vals) | (vals <= 0.0))
        if non_pos_or_inf.any():
            raise DataError(
                f"Invalid non-positive or non-finite prices in {col!r}: "
                f"{int(non_pos_or_inf.sum())} row(s)"
            )
        if strict_prices and vals.isna().any():
            raise DataError(
                f"Residual NaN prices in {col!r} after {fill_method!r} fill: "
                f"{int(vals.isna().sum())} row(s)"
            )

    # Outlier detection (causal rolling MAD — zero future leakage)
    if remove_outliers and "close" in df.columns:
        df["is_outlier"] = _detect_outliers(df, outlier_std)
        n_outliers = int(df["is_outlier"].sum())
        if n_outliers > 0:
            logger.warning("Detected %d outlier rows (>%s robust sigma)", n_outliers, outlier_std)
            # Replace outlier prices with previous valid value (causal ffill)
            for col in price_cols:
                df.loc[df["is_outlier"], col] = np.nan
                df[col] = df[col].ffill()

    # Validate OHLC relationships
    if all(c in df.columns for c in ["open", "high", "low", "close"]):
        invalid_ohlc = (
            (df["high"] < df["low"])
            | (df["high"] < df["open"])
            | (df["high"] < df["close"])
            | (df["low"] > df["open"])
            | (df["low"] > df["close"])
        )
        n_invalid = invalid_ohlc.sum()
        if n_invalid > 0:
            logger.warning("Found %d rows with invalid OHLC relationships", n_invalid)
            # Fix: adjust high/low to encompass open/close
            df.loc[invalid_ohlc, "high"] = df.loc[
                invalid_ohlc, ["open", "high", "low", "close"]
            ].max(axis=1)
            df.loc[invalid_ohlc, "low"] = df.loc[
                invalid_ohlc, ["open", "high", "low", "close"]
            ].min(axis=1)

    return df


def validate_no_future_leak(df: pd.DataFrame, cutoff_timestamp: int | None = None) -> bool:
    """Validate that no data beyond cutoff_timestamp exists (for backtest safety).

    Args:
        df: DataFrame to check.
        cutoff_timestamp: Maximum allowed timestamp. If None, uses current time.

    Returns:
        True if no future data leak detected, False otherwise.
    """
    import time

    if cutoff_timestamp is None:
        cutoff_timestamp = int(time.time() * 1000)

    for col in ["timestamp", "datetime"]:
        if col not in df.columns:
            continue

        ts = df[col]
        if col == "datetime" and pd.api.types.is_datetime64_any_dtype(ts):
            # Convert datetime to ms timestamp for comparison
            ts_ms = ts.map(
                lambda value: int(value.timestamp() * 1000) if pd.notna(value) else pd.NA
            )
            if ts_ms.max() > cutoff_timestamp:
                logger.error(
                    "Future data leak in datetime column: max=%d > cutoff=%d",
                    ts_ms.max(),
                    cutoff_timestamp,
                )
                return False
        elif col == "timestamp":
            max_ts = ts.max()
            if max_ts > cutoff_timestamp:
                logger.error(
                    "Future data leak in timestamp column: max=%d > cutoff=%d",
                    max_ts,
                    cutoff_timestamp,
                )
                return False

    return True


def _validate_no_future_leak(df: pd.DataFrame, sort_col: str) -> None:
    """Validate that no timestamps are from the future."""
    if sort_col not in df.columns:
        return

    ts = df[sort_col]
    if not pd.api.types.is_datetime64_any_dtype(ts):
        return

    now = pd.Timestamp.now(tz="UTC")
    future_mask = ts > now
    n_future = future_mask.sum()
    if n_future > 0:
        logger.warning("Found %d rows with future timestamps — possible data leak!", n_future)
        raise ValueError(
            f"Future data detected: {n_future} rows have timestamps after {now}. "
            "This may indicate a data leak. Set validate_no_future_leak=False to skip."
        )


def _detect_outliers(
    df: pd.DataFrame,
    n_std: float,
    *,
    window: int = 100,
    min_periods: int = 3,
) -> pd.Series:
    """Detect outlier rows using strictly causal rolling MAD on past returns.

    At bar ``t``, median and MAD are computed exclusively over ``returns[:t]``
    (via ``returns.shift(1).rolling(window, min_periods)``), guaranteeing
    bit-for-bit PIT truncation invariance when the DataFrame is cut at any ``T``.
    """
    if "close" not in df.columns or len(df) < min_periods:
        return pd.Series(False, index=df.index, dtype=bool)

    returns = df["close"].pct_change()
    past = returns.shift(1)
    rolling_med = past.rolling(window=window, min_periods=min_periods).median()

    def _mad(arr: np.ndarray) -> float:
        med = float(np.median(arr))
        return float(np.median(np.abs(arr - med)))

    rolling_mad = past.rolling(window=window, min_periods=min_periods).apply(_mad, raw=True)
    robust_sigma = 1.4826 * rolling_mad
    rolling_std = past.rolling(window=window, min_periods=min_periods).std()
    scale = robust_sigma.where(robust_sigma > 0.0, rolling_std)
    valid = scale.notna() & (scale > 0.0) & returns.notna() & rolling_med.notna()
    z_scores = (returns - rolling_med).abs() / scale.where(valid)
    return (valid & (z_scores > n_std)).fillna(False).astype(bool)
