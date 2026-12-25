"""W1-PR2 comprehensive tests: CanonicalFeaturePipeline, PIT invariance, offline/online parity,
multi-source data stores, Bybit/Binance fetchers, MTF async aligner, DQ bar gate & sink.
"""

from __future__ import annotations

import io
import math
import urllib.error
import zipfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

import numpy as np
import pandas as pd
import pytest

from quantflow.common.clock import FrozenClock
from quantflow.common.config import DataConfig
from quantflow.common.exceptions import DataError, GatewayConnectionError
from quantflow.common.feature_protocol import (
    FeatureSpec,
    OpenInterestUnit,
    normalize_open_interest_record,
)
from quantflow.common.models import Bar
from quantflow.common.monitoring_sink import NullMonitoringSink
from quantflow.data.binance_fetcher import (
    BinanceArchiveFetcher,
    _normalize_epoch_ms,
    _to_binance_symbol,
    download_binance_to_store,
)
from quantflow.data.bybit_fetcher import BybitFetcher
from quantflow.data.bybit_meta_fetcher import (
    BybitMetaFetcher,
    _oi_interval_ms,
    _unsupported_oi_interval,
)
from quantflow.data.cleaner import clean_ohlcv
from quantflow.data.dq_monitor import DataQualityMonitor
from quantflow.data.feature_store import FeatureStore
from quantflow.data.mtf_aligner import MTFAligner
from quantflow.data.pit_audit import audit_compute_features_pit, run_pit_audit_suite
from quantflow.data.store import DataStore
from quantflow.data.trades_store import TradesStore, save_cvd_features
from quantflow.indicators.canonical_pipeline import (
    DefaultCanonicalFeaturePipeline,
    evaluate_safe_formula,
)
from quantflow.indicators.meta_features import MetaFeatureEngine, OpenInterestFeatures
from quantflow.monitoring.sink import DefaultMonitoringSink

# ===========================================================================
# Helpers
# ===========================================================================


def _make_ohlcv(
    n: int = 80, start_ms: int = 1_704_067_200_000, step_ms: int = 3_600_000
) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    rets = rng.normal(0.0005, 0.01, size=n)
    close = 40_000.0 * np.exp(np.cumsum(rets))
    open_ = np.r_[close[0], close[:-1]]
    high = np.maximum(open_, close) * (1.0 + rng.uniform(0.0005, 0.005, size=n))
    low = np.minimum(open_, close) * (1.0 - rng.uniform(0.0005, 0.005, size=n))
    volume = rng.uniform(10.0, 200.0, size=n)
    ts = np.arange(n, dtype="int64") * step_ms + start_ms
    return pd.DataFrame(
        {
            "timestamp": ts,
            "open": open_,
            "high": high,
            "low": low,
            "close": close,
            "volume": volume,
            "timeframe": "1h",
        }
    )


def _make_funding(start_ms: int = 1_704_067_200_000, n: int = 15) -> pd.DataFrame:
    ts = np.arange(n, dtype="int64") * (8 * 3_600_000) + start_ms
    rates = np.linspace(0.0001, 0.0004, n)
    return pd.DataFrame(
        {
            "timestamp": ts,
            "funding_rate": rates,
            "realized_rate": rates,
            "funding_time": ts,
        }
    )


def _make_oi(start_ms: int = 1_704_067_200_000, n: int = 80) -> pd.DataFrame:
    ts = np.arange(n, dtype="int64") * 3_600_000 + start_ms
    base = np.linspace(1000.0, 1500.0, n)
    usd = base * 40_000.0
    return pd.DataFrame(
        {
            "timestamp": ts,
            "open_interest": usd,
            "open_interest_ccy": base,
            "open_interest_usd": usd,
        }
    )


def _make_trades(start_ms: int = 1_704_067_200_000, n: int = 160) -> pd.DataFrame:
    ts = np.arange(n, dtype="int64") * 1_800_000 + start_ms
    return pd.DataFrame(
        {
            "timestamp": ts,
            "price": np.linspace(40_000.0, 41_000.0, n),
            "amount": np.full(n, 0.5),
            "side": ["buy" if i % 2 == 0 else "sell" for i in range(n)],
        }
    )


def _zip_bytes(filename: str, content: bytes) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(filename, content)
    return buf.getvalue()


class _FakeHTTPResponse:
    def __init__(self, payload: bytes) -> None:
        self._payload = payload

    def read(self) -> bytes:
        return self._payload

    def __enter__(self) -> _FakeHTTPResponse:
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> Literal[False]:
        return False


# ===========================================================================
# 1. PIT Truncation Invariance & Offline/Online Parity (< 1e-9)
# ===========================================================================


def test_pit_truncation_invariance_end_to_end(tmp_path: Path) -> None:
    """Truncating OHLCV, funding, OI, and trades at cutoff T must yield bit-for-bit
    identical cleaned OHLCV and features for all timestamps <= T.
    """
    ohlcv_full = _make_ohlcv(80)
    funding_full = _make_funding(n=15)
    oi_full = _make_oi(n=80)
    trades_full = _make_trades(n=160)

    pipeline = DefaultCanonicalFeaturePipeline()
    specs = [
        FeatureSpec("ema_12", source="indicator", warmup_bars=12),
        FeatureSpec("rsi_14", source="indicator", warmup_bars=14),
        FeatureSpec("roc_5", source="formula", formula="close.pct_change(5)", warmup_bars=5),
        FeatureSpec("funding_rate", source="meta"),
        FeatureSpec("cvd", source="cvd"),
    ]

    full_clean = clean_ohlcv(ohlcv_full, validate_no_future_leak=False)
    full_ff = pipeline.compute(
        full_clean,
        specs=specs,
        funding=funding_full,
        open_interest=oi_full,
        trades=trades_full,
        timeframe="1h",
    )

    for cutoff_idx in (30, 50, 65):
        cutoff_ms = int(ohlcv_full["timestamp"].iloc[cutoff_idx])
        trunc_clean = clean_ohlcv(
            ohlcv_full.loc[ohlcv_full["timestamp"] <= cutoff_ms].copy(),
            validate_no_future_leak=False,
        )
        pd.testing.assert_frame_equal(
            full_clean.iloc[: cutoff_idx + 1].reset_index(drop=True),
            trunc_clean.reset_index(drop=True),
            check_exact=True,
        )

        trunc_ff = pipeline.compute(
            full_clean,
            specs=specs,
            funding=funding_full,
            open_interest=oi_full,
            trades=trades_full,
            timeframe="1h",
            as_of_ms=cutoff_ms,
        )
        assert trunc_ff.max_source_ts_ms is not None
        assert trunc_ff.max_source_ts_ms <= cutoff_ms
        assert trunc_ff.meta_max_funding_ts is not None
        assert trunc_ff.meta_max_funding_ts <= cutoff_ms
        assert trunc_ff.meta_max_oi_ts is not None
        assert trunc_ff.meta_max_oi_ts <= cutoff_ms

        pd.testing.assert_frame_equal(
            full_ff.df.iloc[: cutoff_idx + 1].reset_index(drop=True),
            trunc_ff.df.reset_index(drop=True),
            check_exact=True,
        )

    # Also verify via DataStore + FeatureStore + PIT audit suite
    raw_store = DataStore(tmp_path / "raw")
    raw_store.save(ohlcv_full, "BTC/USDT")
    raw_store.save_funding_rates(funding_full, "BTC/USDT")
    raw_store.save_open_interest(oi_full, "BTC/USDT")
    fs = FeatureStore(
        tmp_path / "feat",
        indicator_computer=pipeline,
        meta_computer=MetaFeatureEngine(),
    )

    cutoff_ms = int(ohlcv_full["timestamp"].iloc[45])
    audit = run_pit_audit_suite(
        fs,
        symbol="BTC/USDT",
        cutoff_ms=cutoff_ms,
        raw_store=raw_store,
        meta_store=raw_store,
        indicator_names=["rsi_14", "ema_12"],
        timeframe="1h",
        also_load=False,
    )
    assert audit.passed, audit.reasons


@pytest.mark.parametrize("preset", ["ml_ensemble", "ai_factor", "rd_agent_baseline"])
def test_offline_vs_online_feature_drift_below_1e9_presets(preset: str) -> None:
    """Batch compute_preset() vs incremental bar-by-bar compute_bar() drift must be < 1e-9."""
    ohlcv = _make_ohlcv(75)
    pipeline = DefaultCanonicalFeaturePipeline()
    batch = pipeline.compute_preset(ohlcv, preset, timeframe="1h")
    assert batch.pipeline_dag_hash == pipeline.dag_hash(preset=preset, timeframe="1h")

    for idx in (55, 65, 74):
        online_row = pipeline.compute_bar(ohlcv.iloc[: idx + 1], preset=preset, timeframe="1h")
        batch_row = batch.df.iloc[idx]
        for col in batch.feature_columns:
            b_val = float(batch_row[col])
            o_val = float(online_row[col])
            if math.isnan(b_val):
                assert math.isnan(o_val)
            else:
                assert abs(b_val - o_val) < 1e-9


def test_offline_vs_online_feature_drift_below_1e9_full_dag() -> None:
    """Full DAG (indicators + meta + CVD + formula) batch vs bar-by-bar drift < 1e-9."""
    ohlcv = _make_ohlcv(60)
    funding = _make_funding(n=10)
    oi = _make_oi(n=60)
    trades = _make_trades(n=120)
    specs = [
        FeatureSpec("rsi_14", source="indicator"),
        FeatureSpec("atr_14", source="indicator"),
        FeatureSpec("mom", source="formula", formula="close.pct_change(5) + abs(close.diff(1))"),
        FeatureSpec("funding_rate", source="meta"),
        FeatureSpec("cvd", source="cvd"),
    ]
    pipeline = DefaultCanonicalFeaturePipeline()
    batch = pipeline.compute(
        ohlcv,
        specs=specs,
        funding=funding,
        open_interest=oi,
        trades=trades,
        timeframe="1h",
    )
    for idx in (30, 45, 59):
        cutoff_ms = int(ohlcv["timestamp"].iloc[idx])
        online_row = pipeline.compute_bar(
            ohlcv.iloc[: idx + 1],
            specs=specs,
            funding=funding,
            open_interest=oi,
            trades=trades,
            timeframe="1h",
            as_of_ms=cutoff_ms,
        )
        batch_row = batch.df.iloc[idx]
        for col in batch.feature_columns:
            b_val = float(batch_row[col])
            o_val = float(online_row[col])
            if math.isnan(b_val):
                assert math.isnan(o_val)
            else:
                assert abs(b_val - o_val) < 1e-9


# ===========================================================================
# 2. AST Formula Evaluator & CanonicalPipeline Edge Cases
# ===========================================================================


def test_safe_formula_evaluator_all_ops_and_security_rejections() -> None:
    df = _make_ohlcv(40)
    # Allowed ops, unary +/-, binary +-*/**, functions, window methods, scalar result
    assert len(evaluate_safe_formula("+close - (-open) * 1.0 / (volume + 1.0)", df)) == 40
    assert len(evaluate_safe_formula("close ** 1", df)) == 40
    assert len(evaluate_safe_formula("sma(close, 5) + ema(close, 5)", df)) == 40
    assert len(evaluate_safe_formula("rsi(close, 14) + atr(high, low, close, 14)", df)) == 40
    assert len(evaluate_safe_formula("macd_histogram(close, 12, 26, 9)", df)) == 40
    assert len(evaluate_safe_formula("log(close) + abs(close.diff(1))", df)) == 40
    assert len(evaluate_safe_formula("close.shift(1).ewm(span=5).mean()", df)) == 40
    assert len(evaluate_safe_formula("close.expanding().mean()", df)) == 40
    assert len(evaluate_safe_formula("close / 2.0", df)) == 40
    # Scalar constant -> broadcast Series
    scalar_res = evaluate_safe_formula("42.5", df)
    assert (scalar_res == 42.5).all()
    # Zero division on Series -> NaN (no inf)
    zero_df = df.copy()
    zero_df["z"] = 0.0
    assert evaluate_safe_formula("close / z", zero_df).isna().all()
    # Minimal df without close (exercises branch where "close" not in env)
    assert len(evaluate_safe_formula("x + 1", pd.DataFrame({"x": [1.0, 2.0]}))) == 2
    # DataFrame with pre-populated bb_* columns
    df_bb = df.copy()
    df_bb["bb_upper"] = df["close"] + 1.0
    df_bb["bb_middle"] = df["close"]
    df_bb["bb_lower"] = df["close"] - 1.0
    assert len(evaluate_safe_formula("(close - bb_middle) / (bb_upper - bb_lower)", df_bb)) == 40

    # Security & lookahead rejections
    bad_formulas = [
        ("", "Empty feature formula"),
        ("1 +", "Invalid feature formula syntax"),
        ("'hello'", "Unsupported literal"),
        ("unknown_var", "Unknown identifier"),
        ("~close", "Unsupported unary operator"),
        ("close // 2", "Unsupported binary operator"),
        ("close / 0", "Division by zero"),
        ("eval(close)", "not in feature formula allowlist"),
        ("close.__class__()", "Private/dunder attribute"),
        ("close.to_csv()", "Series method"),
        ("close.shift(-1)", "Negative shift"),
        ("close.pct_change(0)", "Non-positive pct_change"),
        ("close.diff(-2)", "Non-positive diff"),
        ("close.rolling(5, center=True).mean()", "Centered rolling window"),
        ("close.rolling(5).quantile(0.5)", "Window method"),
        ("(1).bit_length()", "disallowed target type"),
        ("(close + 1)()", "Unsupported call target"),
        ("[close]", "Disallowed AST node"),
    ]
    for formula, expected in bad_formulas:
        with pytest.raises(ValueError, match=expected):
            evaluate_safe_formula(formula, df)


def test_canonical_pipeline_edge_branches() -> None:
    pipeline = DefaultCanonicalFeaturePipeline()
    # Unknown preset
    with pytest.raises(ValueError, match="Unknown feature preset"):
        pipeline.compute_preset(_make_ohlcv(5), "no_such_preset")
    # Default specs when specs=None
    default_hash = pipeline.dag_hash()
    assert len(default_hash) == 64
    # Empty input: both compute() and compute_preset() and compute_bar()
    empty = pd.DataFrame(columns=["timestamp", "open", "high", "low", "close", "volume"])
    ef1 = pipeline.compute(empty, specs=[FeatureSpec("rsi_14")])
    assert ef1.df.empty and ef1.max_source_ts_ms is None
    ef2 = pipeline.compute_preset(empty, "ai_factor")
    assert ef2.df.empty and list(ef2.df.columns) == ["ret_1", "ret_5", "vol_20", "mom_10"]
    assert pipeline.compute_bar(empty, preset="ai_factor").empty
    # compute_all adapter: empty indicator_names vs non-empty
    ohlcv = _make_ohlcv(30)
    assert not pipeline.compute_all(ohlcv, None).empty
    assert "rsi_14" in pipeline.compute_all(ohlcv, ["rsi_14"]).columns
    # Empty specs tuple -> warmup_mask all False, max_source_ts_ms populated
    ef_no_specs = pipeline.compute(ohlcv, specs=())
    assert not ef_no_specs.warmup_mask.any()
    # No timestamp column & non-numeric timestamp -> _max_ts returns None
    no_ts = pd.DataFrame({"close": [10.0, 11.0], "volume": [1.0, 2.0]})
    ef_no_ts = pipeline.compute(no_ts, specs=[FeatureSpec("cvd", source="cvd")])
    assert ef_no_ts.max_source_ts_ms is None and ef_no_ts.df["cvd_source"].iloc[0] == "proxy"
    nan_ts = pd.DataFrame({"timestamp": ["bad"], "close": [10.0]})
    ef_nan_ts = pipeline.compute(nan_ts, specs=[FeatureSpec("cvd", source="cvd")])
    assert ef_nan_ts.max_source_ts_ms is None and ef_nan_ts.df["cvd_source"].iloc[0] == "empty"
    # Meta with empty funding/OI -> meta_max_* remain None
    ef_empty_meta = pipeline.compute(ohlcv, specs=[FeatureSpec("funding_rate", source="meta")])
    assert ef_empty_meta.meta_max_funding_ts is None
    assert ef_empty_meta.meta_max_oi_ts is None
    # Trades starting AFTER first bar -> idx < 0 -> 0.0 aligned
    late_trades = pd.DataFrame(
        {
            "timestamp": [int(ohlcv["timestamp"].iloc[-1])],
            "price": [40000.0],
            "amount": [2.0],
            "side": ["buy"],
        }
    )
    ef_late = pipeline.compute(ohlcv, specs=[FeatureSpec("cvd", source="cvd")], trades=late_trades)
    assert ef_late.df["cvd"].iloc[0] == 0.0 and ef_late.df["cvd"].iloc[-1] == 2.0
    # Trades supplied without explicit cvd spec -> cvd auto-appended to feature_columns
    ef_auto_cvd = pipeline.compute(ohlcv, specs=[FeatureSpec("rsi_14")], trades=late_trades)
    assert "cvd" in ef_auto_cvd.feature_columns
    # Out-of-tolerance funding & OI -> meta_max_* columns exist but are all-NaN
    ancient_funding = pd.DataFrame(
        {
            "timestamp": [1_000],
            "funding_rate": [0.0001],
            "realized_rate": [0.0001],
            "funding_time": [1_000],
        }
    )
    ancient_oi = pd.DataFrame(
        {
            "timestamp": [1_000],
            "open_interest": [100.0],
            "open_interest_ccy": [1.0],
            "open_interest_usd": [100.0],
        }
    )
    ef_stale_meta = pipeline.compute(
        ohlcv,
        specs=[FeatureSpec("rsi_14")],
        funding=ancient_funding,
        open_interest=ancient_oi,
    )
    assert ef_stale_meta.meta_max_funding_ts is None
    assert ef_stale_meta.meta_max_oi_ts is None


def test_open_interest_record_normalization_and_meta_oi_guard() -> None:
    from quantflow.indicators.meta_features import _asof_merge

    # Contracts + contract_size + mark_price -> derives base & USD
    rec1 = normalize_open_interest_record(
        symbol="BTC/USDT",
        venue="okx",
        timestamp_ms=1000,
        oi_contracts=100.0,
        contract_size=0.01,
        mark_price=50_000.0,
    )
    assert rec1.oi_base_ccy == pytest.approx(1.0)
    assert rec1.oi_usd == pytest.approx(50_000.0)
    assert OpenInterestUnit.CONTRACTS == "contracts"
    row1 = rec1.to_store_row()
    assert row1["open_interest"] == pytest.approx(50_000.0) and row1["oi_venue"] == "okx"

    # Base + contract_size -> derives contracts; USD stays None; open_interest falls back to base
    rec2 = normalize_open_interest_record(
        symbol="BTC/USDT", venue="bybit", timestamp_ms=2000, oi_base_ccy=2.5, contract_size=0.01
    )
    assert rec2.oi_contracts == pytest.approx(250.0)
    assert rec2.oi_usd is None
    assert rec2.to_store_row()["open_interest"] == pytest.approx(2.5)

    # Contracts only -> open_interest falls back to contracts
    rec2b = normalize_open_interest_record(
        symbol="BTC/USDT", venue="okx", timestamp_ms=2500, oi_contracts=12.0
    )
    assert rec2b.to_store_row()["open_interest"] == pytest.approx(12.0)

    # USD + mark_price -> derives base
    rec3 = normalize_open_interest_record(
        symbol="BTC/USDT",
        venue="binance",
        timestamp_ms=3000,
        oi_usd=100_000.0,
        mark_price=50_000.0,
    )
    assert rec3.oi_base_ccy == pytest.approx(2.0)

    # Non-finite / negative values rejected to None
    rec4 = normalize_open_interest_record(
        symbol="BTC/USDT",
        venue="okx",
        timestamp_ms=4000,
        oi_contracts=-5.0,
        oi_base_ccy=float("nan"),
        oi_usd=float("inf"),
        mark_price=0.0,
        contract_size=-1.0,
    )
    assert rec4.oi_contracts is None and rec4.oi_base_ccy is None and rec4.oi_usd is None
    assert math.isnan(rec4.to_store_row()["open_interest"])

    # OpenInterestFeatures guards zero/negative/non-finite denominator in oi_usd_ratio
    oi_eng = OpenInterestFeatures()
    feats = oi_eng.compute(
        pd.DataFrame(
            {
                "timestamp": [1, 2, 3],
                "open_interest": [100.0, 200.0, 300.0],
                "open_interest_ccy": [0.0, -1.0, 2.0],
                "open_interest_usd": [100.0, 200.0, 600.0],
            }
        )
    )
    assert feats["oi_usd_ratio"].iloc[2] == pytest.approx(2.0)
    feats_zero = oi_eng.compute(
        pd.DataFrame(
            {
                "timestamp": [1, 2],
                "open_interest": [0.0, -5.0],
                "open_interest_ccy": [0.0, 0.0],
                "open_interest_usd": [100.0, 200.0],
            }
        )
    )
    assert feats_zero["oi_usd_ratio"].isna().all()

    # MetaFeatureEngine preserves caller index & row order + enforces tolerance_ms
    eng = MetaFeatureEngine(funding_tolerance_ms=3_600_000, oi_tolerance_ms=3_600_000)
    ohlcv = pd.DataFrame(
        {
            "timestamp": [20_000_000, 10_000_000],
            "close": [101.0, 100.0],
        },
        index=[10, 20],
    )
    funding = pd.DataFrame(
        {
            "timestamp": [9_000_000],  # within 1h of 10_000_000, outside 1h of 20_000_000
            "funding_rate": [0.0005],
        }
    )
    merged = eng.compute_meta_features(ohlcv, funding, pd.DataFrame())
    assert list(merged.index) == [10, 20]
    assert pd.isna(merged.loc[10, "funding_rate_ma_3"])
    assert merged.loc[20, "funding_rate_ma_3"] == pytest.approx(0.0005)
    # _asof_merge with source_ts_col=None
    plain = _asof_merge(ohlcv, funding, ("funding_rate",), source_ts_col=None)
    assert "meta_max_funding_ts" not in plain.columns


# ===========================================================================
# 3. DataStore, FeatureStore, TradesStore & Cleaner New Hardening Branches
# ===========================================================================


def test_store_and_feature_store_w1_pr2_hardening(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    store = DataStore(tmp_path / "raw")
    # NaT timestamp rejected on save
    with pytest.raises(DataError, match="NaT timestamp"):
        store.save(
            pd.DataFrame(
                {
                    "timestamp": [pd.NaT],
                    "open": [1.0],
                    "high": [2.0],
                    "low": [0.5],
                    "close": [1.5],
                    "volume": [10.0],
                }
            ),
            "BTC/USDT",
        )

    # Empty dir probes return None without DuckDB glob error
    (store._parquet_dir / "EMPTY_USDT").mkdir(parents=True, exist_ok=True)
    assert store.get_date_range("EMPTY/USDT") is None
    assert store.get_last_timestamp("EMPTY/USDT", "1h") is None
    (store._parquet_dir / "meta_funding_rate" / "EMPTY_USDT").mkdir(parents=True, exist_ok=True)
    assert store.get_last_meta_timestamp("EMPTY/USDT", "funding_rate") is None

    # Suffix fallback on get_last_meta_timestamp
    funding = _make_funding(n=2)
    store.save_funding_rates(funding, "BTC/USDT-OKX")
    assert store.get_last_meta_timestamp("BTC/USDT", "funding_rate") == int(
        funding["timestamp"].max()
    )

    # Multi-timeframe raw store -> FeatureStore.compute_features fails closed when timeframe=None
    store.save(_make_ohlcv(5), "MULTI/USDT")
    ohlcv_4h = _make_ohlcv(5)
    ohlcv_4h["timeframe"] = "4h"
    store.save(ohlcv_4h, "MULTI/USDT")
    fs = FeatureStore(tmp_path / "feat", indicator_computer=DefaultCanonicalFeaturePipeline())
    with pytest.raises(DataError, match="Multiple timeframes"):
        fs.compute_features(
            "MULTI/USDT", int(ohlcv_4h["timestamp"].max()), ["rsi_14"], raw_store=store
        )
    # Explicit timeframe succeeds + single-timeframe raw with timeframe=None succeeds
    computed_1h = fs.compute_features(
        "MULTI/USDT", int(ohlcv_4h["timestamp"].max()), ["rsi_14"], raw_store=store, timeframe="1h"
    )
    assert not computed_1h.empty and (computed_1h["timeframe"] == "1h").all()

    store.save(_make_ohlcv(5), "SINGLE/USDT")
    computed_single = fs.compute_features(
        "SINGLE/USDT", int(ohlcv_4h["timestamp"].max()), ["rsi_14"], raw_store=store
    )
    assert not computed_single.empty

    # Indicator computer dropping timeframe column -> compute_features backfills it (line 119)
    class _DropTfComputer:
        def compute_all(
            self, df: pd.DataFrame, indicator_names: list[str] | None = None
        ) -> pd.DataFrame:
            return df.drop(columns=["timeframe"], errors="ignore").copy()

    fs_drop = FeatureStore(tmp_path / "feat_drop", indicator_computer=_DropTfComputer())
    backfilled = fs_drop.compute_features(
        "SINGLE/USDT", int(ohlcv_4h["timestamp"].max()), ["rsi_14"], raw_store=store, timeframe="1h"
    )
    assert (backfilled["timeframe"] == "1h").all()

    # Invalid feature_group raises ValueError
    with pytest.raises(ValueError, match="Invalid feature_group"):
        fs.save_features(
            "BTC/USDT", pd.DataFrame({"timestamp": [1], "x": [1.0]}), feature_group="../bad"
        )

    # FeatureStore: timeframe partition + feature_group isolation (OHLCV vs CVD)
    f_1h = pd.DataFrame({"timestamp": [1_704_067_200_000], "timeframe": ["1h"], "rsi_14": [55.0]})
    f_4h = pd.DataFrame(
        {
            "timestamp": [1_704_067_200_000],
            "timeframe": ["4h"],
            "rsi_14": [60.0],
            "feature_group": ["default"],
        }
    )
    fs.save_features("BTC/USDT", f_1h, timeframe="1h")
    fs.save_features("BTC/USDT", f_4h, timeframe="4h")
    # Save with timeframe column missing so timeframe kwarg fills it
    fs.save_features(
        "ETH/USDT", pd.DataFrame({"timestamp": [1_704_067_200_000], "x": [1.0]}), timeframe="1h"
    )

    only_1h = fs.load_features("BTC/USDT", timeframe="1h")
    assert only_1h["rsi_14"].tolist() == [55.0]
    only_4h = fs.load_features("BTC/USDT", timeframe="4h")
    assert only_4h["rsi_14"].tolist() == [60.0]

    # Save CVD under feature_group="cvd" -> never overwrites default features!
    save_cvd_features(
        fs,
        "BTC/USDT",
        pd.DataFrame({"timestamp": [1_704_067_200_000], "close": [40000.0], "volume": [10.0]}),
        timeframe="1h",
    )
    cvd_only = fs.load_features("BTC/USDT", timeframe="1h", feature_group="cvd")
    assert "cvd" in cvd_only.columns and len(cvd_only) == 1
    cvd_ranged = fs.load_features(
        "BTC/USDT",
        start=1_704_067_200_000,
        end=1_704_067_200_000,
        timeframe="1h",
        feature_group="cvd",
    )
    assert len(cvd_ranged) == 1
    all_ranged = fs.load_features(
        "BTC/USDT", start=1_704_067_200_000, end=1_704_067_200_000, timeframe="1h"
    )
    assert len(all_ranged) >= 2
    default_only = fs.load_features("BTC/USDT", timeframe="1h", feature_group="default")
    assert default_only["rsi_14"].tolist() == [55.0]
    # Explicit missing group / empty group dir / empty default -> empty
    assert fs.load_features("BTC/USDT", feature_group="missing_group").empty
    (fs._parquet_dir / "BTC_USDT" / "group=emptygrp").mkdir(parents=True, exist_ok=True)
    assert fs.load_features("BTC/USDT", feature_group="emptygrp").empty
    assert fs.load_features("BTC/USDT", start=1, end=2, feature_group="emptygrp").empty
    assert fs.load_features("BTC/USDT", start=1, end=2, feature_group="default").empty
    assert fs.load_features("NOPE/USDT").empty

    # Out-of-bounds timestamp in _timestamp_period -> DataError
    with pytest.raises(DataError, match="feature timestamp out of range"):
        fs.load_features("BTC/USDT", start=10**25)

    # Corrupt parquet on load_features -> DataError
    bad_dir = fs._parquet_dir / "BAD_USDT" / "2024"
    bad_dir.mkdir(parents=True, exist_ok=True)
    (bad_dir / "01.parquet").write_text("not parquet")
    with pytest.raises(DataError, match="load_features failed"):
        fs.load_features("BAD/USDT")

    # FileLockTimeout -> DataError in FeatureStore & TradesStore
    from filelock import Timeout as FileLockTimeout

    class _BoomLock:
        def __init__(self, *a: Any, **kw: Any) -> None:
            pass

        def __enter__(self) -> Any:
            raise FileLockTimeout("locked")

        def __exit__(self, *a: Any) -> Literal[False]:
            return False

    monkeypatch.setattr("quantflow.data.feature_store.FileLock", _BoomLock)
    with pytest.raises(DataError, match="feature partition lock timeout"):
        fs.save_features("BTC/USDT", f_1h, timeframe="1h")

    monkeypatch.setattr("quantflow.data.trades_store.FileLock", _BoomLock)
    tstore = TradesStore(tmp_path / "trades")
    with pytest.raises(DataError, match="trades partition lock timeout"):
        tstore.save_trades(
            "BTC/USDT",
            pd.DataFrame(
                {"timestamp": [1_704_067_200_000], "price": [1.0], "amount": [1.0], "side": ["buy"]}
            ),
        )

    # Cleaner: non-positive / non-finite prices raise DataError; causal MAD catches spike
    with pytest.raises(DataError, match="non-positive or non-finite"):
        clean_ohlcv(
            pd.DataFrame({"timestamp": [1, 2], "close": [100.0, 0.0]}),
            validate_no_future_leak=False,
        )
    # Causal rolling MAD detects an isolated return spike without lookahead
    vals = [100.0, 100.1, 100.2, 100.1, 100.2, 100.1, 100.2, 100.1, 100.2, 500.0, 100.2]
    spiky = pd.DataFrame({"timestamp": list(range(len(vals))), "close": vals})
    cleaned_spiky = clean_ohlcv(
        spiky, remove_outliers=True, outlier_std=3.0, validate_no_future_leak=False
    )
    assert cleaned_spiky["close"].iloc[9] < 200.0


def test_pit_audit_with_timeframe_kwarg() -> None:
    class _TfRaw:
        def query(
            self, symbol: str, start: int | None = None, end: int | None = None, **kw: Any
        ) -> pd.DataFrame:
            return pd.DataFrame({"timestamp": [500]})

    class _TfFS:
        def compute_features(
            self,
            symbol: str,
            timestamp: int,
            indicator_names: list[str],
            raw_store: Any = None,
            meta_store: Any = None,
            **kw: Any,
        ) -> pd.DataFrame:
            return pd.DataFrame({"timestamp": [500], "computed_at": [1_000]})

        def load_features(
            self, symbol: str, start: int | None = None, end: int | None = None, **kw: Any
        ) -> pd.DataFrame:
            return pd.DataFrame({"timestamp": [500]})

    res = run_pit_audit_suite(
        _TfFS(),
        symbol="BTC/USDT",
        cutoff_ms=1_000,
        raw_store=_TfRaw(),
        timeframe="1h",
        also_load=True,
    )
    assert res.passed
    res2 = audit_compute_features_pit(
        _TfFS(), symbol="BTC/USDT", cutoff_ms=1_000, raw_store=_TfRaw(), timeframe="1h"
    )
    assert res2.passed


# ===========================================================================
# 4. MTFAligner Async Fetcher & Shift Semantics
# ===========================================================================


@pytest.mark.asyncio
async def test_mtf_aligner_async_and_sync_guard() -> None:
    idx_1w = pd.date_range("2024-01-01", periods=2, freq="7D", tz="UTC")
    idx_4h = pd.date_range("2024-01-01", periods=4, freq="4h", tz="UTC")
    idx_1h = pd.date_range("2024-01-01", periods=6, freq="1h", tz="UTC")

    def _df(idx: pd.DatetimeIndex) -> pd.DataFrame:
        return pd.DataFrame({"close": list(range(len(idx)))}, index=idx)

    class _AsyncFetcher:
        def __init__(self, fail_1w: bool = False) -> None:
            self.fail_1w = fail_1w
            self.calls: list[str] = []

        async def fetch_ohlcv(
            self, *, symbol: str, timeframe: str, start: str | None, end: str | None
        ) -> pd.DataFrame:
            self.calls.append(timeframe)
            if timeframe == "1w":
                if self.fail_1w:
                    raise RuntimeError("1w boom")
                return _df(idx_1w)
            if timeframe == "4h":
                return _df(idx_4h)
            return _df(idx_1h)

    # Sync align() rejects async fetcher cleanly (closing coroutine without warning)
    sync_aligner = MTFAligner(fetcher=_AsyncFetcher())  # type: ignore[arg-type]
    with pytest.raises(RuntimeError, match="align_async"):
        sync_aligner._fetch_timeframe("BTC/USDT", "1H", None, None)

    # Non-coroutine awaitable (e.g. Future) also raises RuntimeError cleanly
    class _FutureFetcher:
        def fetch_ohlcv(self, **kw: Any) -> Any:
            import asyncio

            fut: asyncio.Future[pd.DataFrame] = asyncio.get_running_loop().create_future()
            fut.set_result(pd.DataFrame())
            return fut

    with pytest.raises(RuntimeError, match="align_async"):
        MTFAligner(fetcher=_FutureFetcher())._fetch_timeframe("BTC/USDT", "1H", None, None)  # type: ignore[arg-type]

    # Async align_async() works end-to-end
    async_aligner = MTFAligner(fetcher=_AsyncFetcher())  # type: ignore[arg-type]
    aligned = await async_aligner.align_async("BTC/USDT", timeframes=["1W", "4H", "1H"])
    assert aligned.minor.iloc[0]["close"] == 0
    assert len(aligned.aligned_index) == 6

    # Validation & fallback branches in align_async
    with pytest.raises(ValueError, match="Need at least 3 timeframes"):
        await async_aligner.align_async("BTC/USDT", timeframes=["1W", "4H"])
    assert await MTFAligner()._fetch_timeframe_async("BTC/USDT", "1H", None, None) is None

    # Sync fetcher also works inside align_async (non-awaitable branch)
    class _SyncFetcher:
        def fetch_ohlcv(
            self, *, symbol: str, timeframe: str, start: str | None, end: str | None
        ) -> pd.DataFrame:
            return pd.DataFrame() if timeframe == "1w" else _df(idx_1h)

    fb = await MTFAligner(fetcher=_SyncFetcher()).align_async(
        "BTC/USDT", timeframes=["1W", "4H", "1H"]
    )  # type: ignore[arg-type]
    assert fb.minor.empty

    # Async fetcher error handled gracefully -> fallback
    fb2 = await MTFAligner(fetcher=_AsyncFetcher(fail_1w=True)).align_async(
        "BTC/USDT", timeframes=["1W", "4H", "1H"]
    )  # type: ignore[arg-type]
    assert fb2.minor.empty


# ===========================================================================
# 5. BybitFetcher, BybitMetaFetcher & BinanceArchiveFetcher Full Coverage
# ===========================================================================


@pytest.mark.asyncio
async def test_bybit_fetcher_full_coverage(monkeypatch: pytest.MonkeyPatch) -> None:
    cfg = DataConfig()

    class _FakeBybitExchange:
        def __init__(self, params: dict[str, Any]) -> None:
            self.options = dict(params.get("options", {}))
            self.markets: dict[str, Any] = {"BTC/USDT": {}}
            self.closed = False
            self.load_should_fail = False
            self.close_should_fail = False
            self.seen_params: list[dict[str, Any] | None] = []

        async def load_markets(self) -> dict[str, Any]:
            if self.load_should_fail:
                raise RuntimeError("option probe 400")
            return self.markets

        async def close(self) -> None:
            if self.close_should_fail:
                raise RuntimeError("close fail")
            self.closed = True

        async def fetch_ohlcv(
            self,
            symbol: str,
            timeframe: str,
            since: int | None = None,
            limit: int = 1000,
            params: dict[str, Any] | None = None,
        ) -> list[list[Any]]:
            self.seen_params.append(params)
            return [[1_704_067_200_000, 40000.0, 40100.0, 39900.0, 40050.0, 12.0]]

    # 1) Normal connect + fetch_ohlcv with default and overridden category (no options mutation!)
    fake = _FakeBybitExchange({"options": {"defaultType": "spot"}})
    monkeypatch.setattr("quantflow.data.bybit_fetcher.ccxt.bybit", lambda params: fake)
    fetcher = BybitFetcher(cfg, category="spot")
    with pytest.raises(GatewayConnectionError):
        await fetcher.fetch_ohlcv("BTC/USDT", "1h")
    await fetcher.connect()
    with pytest.raises(DataError, match="Invalid timeframe"):
        await fetcher.fetch_ohlcv("BTC/USDT", "99m")
    df_spot = await fetcher.fetch_ohlcv("BTC/USDT", "1h", limit=10)
    df_lin = await fetcher.fetch_ohlcv("BTC/USDT", "1h", limit=10, category="linear")
    assert len(df_spot) == 1 and len(df_lin) == 1
    assert fake.seen_params == [{"category": "spot"}, {"category": "linear"}]
    assert fake.options["defaultType"] == "spot"
    await fetcher.disconnect()
    assert fake.closed
    await fetcher.disconnect()  # already None

    # 2) load_markets non-fatal failure + disconnect close failure swallowed
    fake2 = _FakeBybitExchange({"options": {"defaultType": "spot"}})
    fake2.load_should_fail = True
    fake2.close_should_fail = True
    monkeypatch.setattr("quantflow.data.bybit_fetcher.ccxt.bybit", lambda params: fake2)
    f2 = BybitFetcher(cfg)
    await f2.connect()
    await f2.disconnect()

    # 3) Constructor failure (self._exchange is None)
    def _ctor_fail(_params: dict[str, Any]) -> Any:
        raise RuntimeError("ctor boom")

    monkeypatch.setattr("quantflow.data.bybit_fetcher.ccxt.bybit", _ctor_fail)
    with pytest.raises(GatewayConnectionError, match="ctor boom"):
        await BybitFetcher(cfg).connect()

    # 4) Outer connect error after self._exchange assigned -> close ok & close fail
    fake3 = _FakeBybitExchange({"options": {"defaultType": "spot"}})
    fake3.load_should_fail = True
    monkeypatch.setattr("quantflow.data.bybit_fetcher.ccxt.bybit", lambda params: fake3)
    import quantflow.data.bybit_fetcher as bf_mod

    monkeypatch.setattr(
        bf_mod.logger, "warning", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("log boom"))
    )
    with pytest.raises(GatewayConnectionError, match="log boom"):
        await BybitFetcher(cfg).connect()
    assert fake3.closed

    fake4 = _FakeBybitExchange({"options": {"defaultType": "spot"}})
    fake4.load_should_fail = True
    fake4.close_should_fail = True
    monkeypatch.setattr("quantflow.data.bybit_fetcher.ccxt.bybit", lambda params: fake4)
    with pytest.raises(GatewayConnectionError, match="log boom"):
        await BybitFetcher(cfg).connect()


@pytest.mark.asyncio
async def test_bybit_meta_fetcher_full_coverage(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    cfg = DataConfig()

    # Helper error checks
    with pytest.raises(DataError, match="Unsupported Bybit OI timeframe"):
        _unsupported_oi_interval("2h")
    with pytest.raises(DataError, match="Unsupported Bybit meta timeframe"):
        _oi_interval_ms("2h")
    assert _oi_interval_ms("1h") == 3_600_000

    # Direct _retry_call delegation coverage + natural while-False mark-price loop
    from quantflow.common.netretry import RetryableLimiter
    from quantflow.data.bybit_meta_fetcher import _retry_call as real_retry_call

    async def _trivial() -> str:
        return "ok"

    assert await real_retry_call(RetryableLimiter(0.0), _trivial, "test_op") == "ok"

    # Mock retry_call to call factory directly without sleeping
    async def _fast_retry(_limiter: Any, factory: Any, _op: str) -> Any:
        return await factory()

    monkeypatch.setattr("quantflow.data.bybit_meta_fetcher._retry_call", _fast_retry)

    class _FakeExchange:
        def __init__(self, handler: Any | None = None) -> None:
            self.handler = handler
            self.closed = False
            self.load_fail = False
            self.close_fail = False
            self.requests: list[tuple[str, dict[str, Any]]] = []

        async def load_markets(self) -> dict[str, Any]:
            if self.load_fail:
                raise RuntimeError("probe fail")
            return {}

        async def close(self) -> None:
            if self.close_fail:
                raise RuntimeError("close fail")
            self.closed = True

        async def request(self, path: str, api: str, method: str, params: dict[str, Any]) -> Any:
            self.requests.append((path, dict(params)))
            assert self.handler is not None
            return self.handler(path, params)

    # Connect lifecycle: already connected, load ok, load fail, ctor fail, outer fail w/ close ok & fail
    ex_ok = _FakeExchange()
    monkeypatch.setattr("quantflow.data.bybit_meta_fetcher.ccxt.bybit", lambda _p: ex_ok)
    mf = BybitMetaFetcher(cfg)
    with pytest.raises(GatewayConnectionError):
        mf._require_exchange()
    await mf.connect()
    await mf.connect()  # idempotent when already connected
    await mf.disconnect()
    assert ex_ok.closed

    # External exchange not closed by disconnect
    ext = _FakeExchange()
    mf_ext = BybitMetaFetcher(cfg, exchange=ext)
    await mf_ext.disconnect()
    assert not ext.closed

    # load_markets fail + close fail on disconnect
    ex_lfail = _FakeExchange()
    ex_lfail.load_fail = True
    ex_lfail.close_fail = True
    monkeypatch.setattr("quantflow.data.bybit_meta_fetcher.ccxt.bybit", lambda _p: ex_lfail)
    mf2 = BybitMetaFetcher(cfg)
    await mf2.connect()
    await mf2.disconnect()

    # Constructor failure (exchange is None)
    monkeypatch.setattr(
        "quantflow.data.bybit_meta_fetcher.ccxt.bybit",
        lambda _p: (_ for _ in ()).throw(RuntimeError("ctor fail")),
    )
    with pytest.raises(GatewayConnectionError, match="ctor fail"):
        await BybitMetaFetcher(cfg).connect()

    # Outer connect failure with exchange bound -> close ok & close fail
    import quantflow.data.bybit_meta_fetcher as bmf_mod

    ex_outer1 = _FakeExchange()
    ex_outer1.load_fail = True
    ex_outer2 = _FakeExchange()
    ex_outer2.load_fail = True
    ex_outer2.close_fail = True
    orig_warn = bmf_mod.logger.warning
    monkeypatch.setattr(
        bmf_mod.logger, "warning", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("warn fail"))
    )
    monkeypatch.setattr("quantflow.data.bybit_meta_fetcher.ccxt.bybit", lambda _p: ex_outer1)
    with pytest.raises(GatewayConnectionError, match="warn fail"):
        await BybitMetaFetcher(cfg).connect()
    assert ex_outer1.closed
    monkeypatch.setattr("quantflow.data.bybit_meta_fetcher.ccxt.bybit", lambda _p: ex_outer2)
    with pytest.raises(GatewayConnectionError, match="warn fail"):
        await BybitMetaFetcher(cfg).connect()
    monkeypatch.setattr(bmf_mod.logger, "warning", orig_warn)

    # Funding history: list + dict entries, empty, > 500 pages
    now_ms = int(datetime.now(UTC).timestamp() * 1000)

    def _funding_handler(path: str, params: dict[str, Any]) -> Any:
        return {
            "result": {
                "list": [
                    ["0.0001", str(now_ms - 10_000)],
                    {"fundingRate": "0.0002", "fundingRateTimestamp": str(now_ms - 5_000)},
                ]
            }
        }

    mf_f = BybitMetaFetcher(cfg, exchange=_FakeExchange(_funding_handler))
    df_f = await mf_f.fetch_funding_rate_history("BTC/USDT", since_ms=now_ms - 3_600_000)
    assert len(df_f) == 2 and math.isnan(df_f["realized_rate"].iloc[0])

    # Empty funding
    mf_f_empty = BybitMetaFetcher(
        cfg, exchange=_FakeExchange(lambda _p, _q: {"result": {"list": []}})
    )
    assert (await mf_f_empty.fetch_funding_rate_history("BTC/USDT", since_ms=now_ms - 1000)).empty

    # >500 pages funding raises DataError
    with pytest.raises(DataError, match="exceeded 500 pages"):
        await mf_f_empty.fetch_funding_rate_history(
            "BTC/USDT", since_ms=now_ms - 505 * 30 * 86_400_000
        )

    # Mark-price kline: invalid tf, empty, multi-page newest-first backward pagination, >500 pages
    with pytest.raises(DataError, match="Unsupported mark-price timeframe"):
        await mf_f.fetch_mark_price_kline("BTC/USDT", "2h")

    mark_calls = 0

    def _mark_handler(_path: str, params: dict[str, Any]) -> Any:
        nonlocal mark_calls
        mark_calls += 1
        if mark_calls == 1:
            # Newest-first full page of 2 records (limit=2)
            return {"result": {"list": [[str(3000), "50200"], [str(2000), "50100"]]}}
        return {"result": {"list": [[str(1000), "50000"]]}}

    ex_mark = _FakeExchange(_mark_handler)
    mf_m = BybitMetaFetcher(cfg, exchange=ex_mark)
    df_m = await mf_m.fetch_mark_price_kline("BTC/USDT", "1h", since_ms=1000, end_ms=4000, limit=2)
    assert df_m["timestamp"].tolist() == [1000, 2000, 3000]
    assert ex_mark.requests[1][1]["endTime"] == 1999  # backward cursor!

    # Empty mark-price kline (and default since/end, plus since_ms > end_ms while-False exit)
    mf_m_empty = BybitMetaFetcher(cfg, exchange=_FakeExchange(lambda _p, _q: {}))
    assert (await mf_m_empty.fetch_mark_price_kline("BTC/USDT", "1h")).empty
    assert (
        await mf_m_empty.fetch_mark_price_kline("BTC/USDT", "1h", since_ms=5000, end_ms=4000)
    ).empty

    # Mark-price > 500 pages
    mf_m_loop = BybitMetaFetcher(
        cfg,
        exchange=_FakeExchange(lambda _p, q: {"result": {"list": [[str(q["endTime"]), "100"]]}}),
    )
    with pytest.raises(DataError, match="mark-price pagination exceeded 500 pages"):
        await mf_m_loop.fetch_mark_price_kline("BTC/USDT", "1h", since_ms=0, end_ms=10_000, limit=1)

    # Mark-price loop stops when cursor_end < start_ts (natural while exit)
    mf_m_natural = BybitMetaFetcher(
        cfg,
        exchange=_FakeExchange(lambda _p, q: {"result": {"list": [[str(q["endTime"]), "100"]]}}),
    )
    df_nat = await mf_m_natural.fetch_mark_price_kline(
        "BTC/USDT", "1h", since_ms=1000, end_ms=1001, limit=1
    )
    assert df_nat["timestamp"].tolist() == [1000, 1001]

    # OI history: multi-page cursor + frozen window + mark_usd=True (partial & full & empty & fail) & False
    oi_page = 0

    def _oi_handler(path: str, params: dict[str, Any]) -> Any:
        nonlocal oi_page
        if "mark-price-kline" in path:
            # Only return mark for timestamp 1000 so timestamp 10_000_000 stays NaN (partial match)
            return {"result": {"list": [[str(1000), "50000"]]}}
        oi_page += 1
        if oi_page == 1:
            return {
                "result": {
                    "list": [{"timestamp": "1000", "openInterest": "2.0"}],
                    "nextPageCursor": "cur2",
                }
            }
        return {
            "result": {
                "list": [{"timestamp": "10000000", "openInterest": "3.0"}],
                "nextPageCursor": "",
            }
        }

    ex_oi = _FakeExchange(_oi_handler)
    mf_oi = BybitMetaFetcher(cfg, exchange=ex_oi)
    df_oi = await mf_oi.fetch_open_interest_history(
        "BTC/USDT", "1h", since_ms=0, end_ms=20_000_000, limit=1, mark_usd=True
    )
    # Frozen window invariant: both OI calls received identical startTime & endTime
    oi_reqs = [p for path, p in ex_oi.requests if "open-interest" in path]
    assert oi_reqs[0]["startTime"] == oi_reqs[1]["startTime"]
    assert oi_reqs[0]["endTime"] == oi_reqs[1]["endTime"]
    assert oi_reqs[1]["cursor"] == "cur2"
    assert df_oi["open_interest_usd"].iloc[0] == pytest.approx(100_000.0)
    assert pd.isna(df_oi["open_interest_usd"].iloc[1])

    # mark_usd=False + empty OI + >500 pages
    mf_oi_nomark = BybitMetaFetcher(
        cfg,
        exchange=_FakeExchange(
            lambda _p, _q: {"result": {"list": [{"timestamp": "1000", "openInterest": "2.0"}]}}
        ),
    )
    df_nomark = await mf_oi_nomark.fetch_open_interest_history("BTC/USDT", "1h", mark_usd=False)
    assert len(df_nomark) == 1 and pd.isna(df_nomark["open_interest_usd"].iloc[0])

    mf_oi_empty = BybitMetaFetcher(
        cfg, exchange=_FakeExchange(lambda _p, _q: {"result": {"list": []}})
    )
    assert (await mf_oi_empty.fetch_open_interest_history("BTC/USDT", "1h")).empty

    mf_oi_loop = BybitMetaFetcher(
        cfg,
        exchange=_FakeExchange(
            lambda _p, _q: {
                "result": {
                    "list": [{"timestamp": "1000", "openInterest": "2.0"}],
                    "nextPageCursor": "again",
                }
            }
        ),
    )
    with pytest.raises(DataError, match="OI pagination exceeded 500 pages"):
        await mf_oi_loop.fetch_open_interest_history("BTC/USDT", "1h", limit=1)

    # _enrich_oi_usd when mark fetch fails, when mark empty, and when 100% matched
    def _mark_fail_handler(path: str, _q: dict[str, Any]) -> Any:
        if "mark-price-kline" in path:
            raise RuntimeError("mark down")
        return {"result": {"list": [{"timestamp": "1000", "openInterest": "2.0"}]}}

    df_mfail = await BybitMetaFetcher(
        cfg, exchange=_FakeExchange(_mark_fail_handler)
    ).fetch_open_interest_history("BTC/USDT", "1h", mark_usd=True)
    assert pd.isna(df_mfail["open_interest_usd"].iloc[0])

    def _mark_empty_handler(path: str, _q: dict[str, Any]) -> Any:
        if "mark-price-kline" in path:
            return {"result": {"list": []}}
        return {"result": {"list": [{"timestamp": "1000", "openInterest": "2.0"}]}}

    df_mempty = await BybitMetaFetcher(
        cfg, exchange=_FakeExchange(_mark_empty_handler)
    ).fetch_open_interest_history("BTC/USDT", "1h", mark_usd=True)
    assert pd.isna(df_mempty["open_interest_usd"].iloc[0])

    def _mark_full_handler(path: str, _q: dict[str, Any]) -> Any:
        if "mark-price-kline" in path:
            return {"result": {"list": [[str(1000), "50000"]]}}
        return {"result": {"list": [{"timestamp": "1000", "openInterest": "2.0"}]}}

    df_mfull = await BybitMetaFetcher(
        cfg, exchange=_FakeExchange(_mark_full_handler)
    ).fetch_open_interest_history("BTC/USDT", "1h", mark_usd=True)
    assert df_mfull["open_interest_usd"].iloc[0] == pytest.approx(100_000.0)

    # save_funding & save_open_interest (empty + non-empty)
    store = DataStore(tmp_path / "bybit_store")
    mf_oi.save_funding(store, pd.DataFrame(), "BTC/USDT")
    mf_oi.save_funding(store, df_f, "BTC/USDT")
    mf_oi.save_open_interest(store, pd.DataFrame(), "BTC/USDT")
    mf_oi.save_open_interest(store, df_mfull, "BTC/USDT")
    assert not store.query_funding_rates("BTC/USDT-BYBIT").empty
    assert not store.query_open_interest("BTC/USDT-BYBIT").empty


def test_binance_archive_fetcher_full_coverage(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert _to_binance_symbol("BTC/USDT") == "BTCUSDT"
    with pytest.raises(DataError, match="Invalid symbol"):
        _to_binance_symbol("BTC/../USDT")
    norm = _normalize_epoch_ms([1_704_067_200_000, 1_704_067_200_000_000])
    assert norm.tolist() == [1_704_067_200_000, 1_704_067_200_000]

    fetcher = BinanceArchiveFetcher(timeout=5.0)
    with pytest.raises(DataError, match="Invalid Binance interval"):
        fetcher.fetch_monthly_klines("BTC/USDT", "99m", 2024, 1)
    with pytest.raises(DataError, match="Invalid market"):
        fetcher._archive_url("options", "klines", "BTCUSDT", "1h", 2024, 1)
    with pytest.raises(DataError, match="only exist on the futures"):
        fetcher._funding_url("spot", "BTCUSDT", 2024, 1)

    # Headerless & headered kline CSVs, futures URL, cross-year fetch_range
    headerless_csv = (
        b"1704067200000,40000,40100,39900,40050,10,1704070799999,400500,50,5,200000,0\n"
    )
    headered_csv = (
        b"open_time,open,high,low,close,volume,close_time,quote_volume,count,taker_buy_volume,taker_buy_quote_volume,ignore\n"
        b"1704067200000000,41000,41100,40900,41050,12,1704070799999000,492600,60,6,246000,0\n"
    )
    responses: dict[str, bytes | Exception] = {
        "2023-12": _zip_bytes("BTCUSDT-1h-2023-12.csv", headerless_csv),
        "2024-01": _zip_bytes("BTCUSDT-1h-2024-01.csv", headered_csv),
        "2024-02": urllib.error.HTTPError("u", 404, "not found", None, None),  # type: ignore[arg-type]
        "2024-03": urllib.error.HTTPError("u", 500, "srv err", None, None),  # type: ignore[arg-type]
        "2024-04": OSError("dns fail"),
        "2024-05": _zip_bytes("readme.txt", b"no csv here"),
        "2024-06": b"not a zip at all",
    }

    def _fake_urlopen(url: str, timeout: float = 10.0) -> _FakeHTTPResponse:
        for key, val in responses.items():
            if key in url:
                if isinstance(val, Exception):
                    raise val
                return _FakeHTTPResponse(val)
        raise urllib.error.HTTPError(url, 404, "miss", None, None)  # type: ignore[arg-type]

    monkeypatch.setattr("quantflow.data.binance_fetcher.urllib.request.urlopen", _fake_urlopen)

    df_range = fetcher.fetch_range("BTC/USDT", "1h", "2023-12", "2024-02", market="futures")
    assert len(df_range) == 2
    assert df_range["close"].tolist() == [40050.0, 41050.0]

    # Empty range
    assert fetcher.fetch_range("BTC/USDT", "1h", "2020-01", "2020-01").empty
    # 500 -> DataError, OSError -> DataError, no-csv zip -> empty, BadZipFile -> DataError
    with pytest.raises(DataError, match="HTTP 500"):
        fetcher.fetch_monthly_klines("BTC/USDT", "1h", 2024, 3)
    with pytest.raises(DataError, match="download failed"):
        fetcher.fetch_monthly_klines("BTC/USDT", "1h", 2024, 4)
    assert fetcher.fetch_monthly_klines("BTC/USDT", "1h", 2024, 5).empty
    with pytest.raises(DataError, match="corrupt/non-zip"):
        fetcher.fetch_monthly_klines("BTC/USDT", "1h", 2024, 6)

    # Funding CSVs: legacy fundingTime/fundingRate, new calc_time/last_funding_rate, miss, bad schema
    funding_responses: dict[str, bytes | Exception] = {
        "2024-01": _zip_bytes("f.csv", b"fundingTime,fundingRate\n1704067200000,0.0001\n"),
        "2024-02": _zip_bytes(
            "f.csv", b"calc_time,funding_interval_hours,last_funding_rate\n1706745600000,8,0.0002\n"
        ),
        "2024-03": _zip_bytes("f.csv", b"bad_a,bad_b\n1,2\n"),
    }

    def _fake_funding_open(url: str, timeout: float = 10.0) -> _FakeHTTPResponse:
        for key, val in funding_responses.items():
            if key in url:
                assert isinstance(val, bytes)
                return _FakeHTTPResponse(val)
        raise urllib.error.HTTPError(url, 404, "miss", None, None)  # type: ignore[arg-type]

    monkeypatch.setattr("quantflow.data.binance_fetcher.urllib.request.urlopen", _fake_funding_open)
    f1 = fetcher.fetch_monthly_funding("BTC/USDT", 2024, 1)
    assert list(f1.columns) == ["timestamp", "funding_rate", "realized_rate", "funding_time"]
    f2 = fetcher.fetch_monthly_funding("BTC/USDT", 2024, 2)
    assert f2["funding_rate"].iloc[0] == pytest.approx(0.0002)
    assert fetcher.fetch_monthly_funding("BTC/USDT", 2024, 9).empty
    with pytest.raises(DataError, match="Unexpected Binance funding CSV columns"):
        fetcher.fetch_monthly_funding("BTC/USDT", 2024, 3)

    # download_binance_to_store: empty + exchange_suffix=True + exchange_suffix=False
    monkeypatch.setattr("quantflow.data.binance_fetcher.urllib.request.urlopen", _fake_urlopen)
    store = DataStore(tmp_path / "binance_store")
    assert download_binance_to_store(fetcher, store, "BTC/USDT", "1h", "2020-01", "2020-01").empty
    saved1 = download_binance_to_store(
        fetcher, store, "BTC/USDT", "1h", "2023-12", "2023-12", exchange_suffix=True
    )
    saved2 = download_binance_to_store(
        fetcher, store, "BTC/USDT", "1h", "2023-12", "2023-12", exchange_suffix=False
    )
    assert len(saved1) == 1 and len(saved2) == 1
    assert not store.query("BTC/USDT-BINANCE").empty
    assert not store.query("BTC/USDT").empty


# ===========================================================================
# 6. TradingSession DQ Bar Gate + MonitoringSink DQ Methods
# ===========================================================================


@pytest.mark.asyncio
async def test_trading_session_dq_bar_gate_and_monitoring_sink() -> None:
    from quantflow.common.config import AppConfig
    from quantflow.common.event_bus import Event
    from quantflow.trading.session import EVENT_RISK, TradingSession

    # DefaultMonitoringSink + NullMonitoringSink DQ methods
    null_sink = NullMonitoringSink()
    null_sink.record_dq_violation("staleness", "BTC/USDT")
    null_sink.record_dq_staleness("BTC/USDT", 12.5)
    null_sink.record_dq_score("BTC/USDT", 0.95)

    default_sink = DefaultMonitoringSink()
    default_sink.record_dq_violation("staleness", "BTC/USDT")
    default_sink.record_dq_staleness("BTC/USDT", 12.5)
    default_sink.record_dq_score("BTC/USDT", 0.95)

    # TradingSession with dq_bar_gate=True rejects stale bar and emits EVENT_RISK
    T0 = 1_704_067_200_000
    clock = FrozenClock(T0)

    class _DummyStrat:
        name = "dummy"
        required_regime = None

        def __init__(self) -> None:
            self.bars_seen: list[Bar] = []

        def on_init(self, ctx: Any) -> None:
            return None

        def on_bar(self, ctx: Any, bar: Bar) -> None:
            self.bars_seen.append(bar)

    strat = _DummyStrat()
    session = TradingSession(
        config=AppConfig(),
        strategies=[strat],  # type: ignore[list-item]
        monitoring_sink=default_sink,
        clock=clock,
        deterministic_replay=True,
        dq_monitor=DataQualityMonitor(monitoring_sink=default_sink, clock=clock),
        dq_bar_gate=True,
    )
    risk_events: list[Event] = []
    session._event_bus.subscribe(EVENT_RISK, lambda ev: risk_events.append(ev))
    await session.start(mode="paper")
    try:
        # Stale bar (120s old) -> rejected before strategy.on_bar
        stale_bar = Bar(
            symbol="BTC/USDT",
            timestamp=T0 - 120_000,
            open=40000.0,
            high=40100.0,
            low=39900.0,
            close=40050.0,
            volume=10.0,
        )
        await session.on_bar(stale_bar)
        assert session._dq_rejected_bars == 1
        assert len(strat.bars_seen) == 0
        assert any(ev.data.get("type") == "dq_bar_rejected" for ev in risk_events)

        # Fresh bar at T0 -> passes gate and reaches strategy.on_bar
        fresh_bar = Bar(
            symbol="ETH/USDT",
            timestamp=T0,
            open=2000.0,
            high=2010.0,
            low=1990.0,
            close=2005.0,
            volume=10.0,
        )
        await session.on_bar(fresh_bar)
        assert len(strat.bars_seen) == 1
    finally:
        await session.stop()
