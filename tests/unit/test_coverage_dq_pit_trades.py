"""Coverage closure: dq_monitor.py + pit_audit.py + trades_ingest.py."""

from __future__ import annotations

from typing import Any

import pandas as pd
import pytest

from quantflow.common.clock import FrozenClock
from quantflow.data.dq_monitor import (
    DataQualityMonitor,
    DataQualityScore,
    InMemoryStateStore,
    ValidationResult,
)
from quantflow.data.pit_audit import (
    PITAuditError,
    audit_compute_features_pit,
    audit_frame_no_future,
    max_timestamp_ms,
    run_pit_audit_suite,
)
from quantflow.data.trades_ingest import (
    TradesIngestLoop,
    attach_watch_trades,
    make_fetcher_adapter,
)
from quantflow.data.trades_store import TradesStore

# ===========================================================================
# dq_monitor.py
# ===========================================================================


class _Bar:
    def __init__(self, symbol: str, timestamp: int, close: float, volume: float) -> None:
        self.symbol = symbol
        self.timestamp = timestamp
        self.close = close
        self.volume = volume


def test_dq_dataclass_helpers() -> None:
    res = ValidationResult(valid=True)
    d = res.to_dict()
    assert d["valid"] is True
    assert d["score"]["overall"] == 1.0
    assert "validated_at" in d
    assert (
        ValidationResult(valid=False, score=DataQualityScore(0.5, 0.5, 0.5)).score.overall_score
        == 0.5
    )
    assert not ValidationResult(
        valid=True, score=DataQualityScore(0.4, 0.4, 0.4)
    ).score.is_acceptable
    store = InMemoryStateStore()
    assert store.key_count == 0
    store.clear()  # 123
    assert store.key_count == 0


@pytest.mark.asyncio
async def test_dq_monitor_prometheus_violation_paths() -> None:
    """Sink-routed DQ monitor: all bar violation + meta counter paths with FrozenClock."""

    class _RecordingSink:
        def __init__(self) -> None:
            self.violations: list[tuple[str, str]] = []
            self.staleness: list[tuple[str, float]] = []
            self.scores: list[tuple[str, float]] = []
            self.risk_events: list[tuple[str, str]] = []

        def record_dq_violation(self, violation_type: str, symbol: str) -> None:
            self.violations.append((violation_type, symbol))

        def record_dq_staleness(self, symbol: str, staleness_seconds: float) -> None:
            self.staleness.append((symbol, staleness_seconds))

        def record_dq_score(self, symbol: str, score: float) -> None:
            self.scores.append((symbol, score))

        def record_risk_event(self, event_type: str, severity: str) -> None:
            self.risk_events.append((event_type, severity))

    T0 = 1_700_000_000_000
    clock = FrozenClock(T0)
    sink = _RecordingSink()
    mon = DataQualityMonitor(enable_prometheus=True, monitoring_sink=sink, clock=clock)

    # First bar at T0 (ms): fresh / continuous / normal -> valid.
    r1 = await mon.validate_bar(_Bar("BTC/USDT", T0, 100.0, 10.0))
    assert r1.valid
    assert sink.staleness[-1] == ("BTC/USDT", 0.0)

    # Advance wall clock by 120s and deliver bar at T0 + 120s -> inter-bar gap 120s > 60s -> stale.
    clock.advance(120.0)
    r2 = await mon.validate_bar(_Bar("BTC/USDT", T0 + 120_000, 100.0, 10.0))
    assert not r2.valid
    assert any(v["type"] == "staleness_exceeded" for v in r2.violations)
    assert ("staleness", "BTC/USDT") in sink.violations

    # Same timestamp (gap == 0s, wall_age == 0s) -> freshness 1.0.
    r3 = await mon.validate_bar(_Bar("BTC/USDT", T0 + 120_000, 100.0, 10.0))
    assert r3.valid

    # Price spike in the mid range (0.05, 0.10] -> continuity 0.4.
    # Gap 30s -> freshness 0.5 -> not a staleness violation.
    clock.advance(30.0)
    r4 = await mon.validate_bar(_Bar("BTC/USDT", T0 + 150_000, 108.0, 10.0))
    assert any(v["type"] == "price_spike_anomaly" for v in r4.violations)

    # Volume ratio in (10, 20] -> anomaly 0.5, no volume violation.
    clock.advance(30.0)
    r5 = await mon.validate_bar(_Bar("BTC/USDT", T0 + 180_000, 108.0, 150.0))
    assert not any(v["type"] == "volume_anomaly" for v in r5.violations)

    # Volume ratio > 20 -> anomaly 0.0, violation + sink emission.
    clock.advance(30.0)
    r6 = await mon.validate_bar(_Bar("BTC/USDT", T0 + 210_000, 108.0, 500.0))
    assert any(v["type"] == "volume_anomaly" for v in r6.violations)
    assert ("volume_anomaly", "BTC/USDT") in sink.violations

    # last_close == 0 -> continuity 0.0.
    await mon._state_set("dq:last_close:BTC/USDT", 0)
    clock.advance(30.0)
    r7 = await mon.validate_bar(_Bar("BTC/USDT", T0 + 240_000, 100.0, 10.0))
    assert any(v["type"] == "price_spike_anomaly" for v in r7.violations)
    await mon._state_set("dq:last_close:BTC/USDT", 100)

    # avg_volume == 0 with zero volume -> anomaly 1.0.
    await mon._state_set("dq:avg_volume:BTC/USDT", 0)
    clock.advance(30.0)
    r8 = await mon.validate_bar(_Bar("BTC/USDT", T0 + 270_000, 100.0, 0.0))
    assert r8.valid

    # avg_volume == 0 with non-zero volume -> anomaly 0.0.
    clock.advance(30.0)
    r9 = await mon.validate_bar(_Bar("BTC/USDT", T0 + 300_000, 100.0, 5.0))
    assert any(v["type"] == "volume_anomaly" for v in r9.violations)

    # Non-finite / non-positive close and negative volume -> fail closed.
    clock.advance(1.0)
    r10 = await mon.validate_bar(_Bar("BTC/USDT", T0 + 301_000, float("nan"), -1.0))
    assert not r10.valid
    assert any(v["type"] == "price_spike_anomaly" for v in r10.violations)
    assert any(v["type"] == "volume_anomaly" for v in r10.violations)

    # Future timestamp (> MAX_FUTURE_DRIFT_SECONDS) -> freshness 0.0.
    r11 = await mon.validate_bar(_Bar("BTC/USDT", T0 + 900_000, 100.0, 1.0))
    assert not r11.valid
    assert any(v["type"] == "staleness_exceeded" for v in r11.violations)

    # Non-finite timestamp -> freshness 0.0.
    r12 = await mon.validate_bar(_Bar("BTC/USDT", float("nan"), 100.0, 1.0))  # type: ignore[arg-type]
    assert not r12.valid
    assert any(v["type"] == "staleness_exceeded" for v in r12.violations)

    # First-bar wall-clock freshness branches (0 < wall_age <= 60s and > 60s).
    mon_wall = DataQualityMonitor(clock=FrozenClock(T0 + 30_000))
    r_mid = await mon_wall.validate_bar(_Bar("ETH/USDT", T0, 2000.0, 10.0))
    assert r_mid.score.freshness_score == pytest.approx(0.5)
    r_old = await mon_wall.validate_bar(_Bar("SOL/USDT", T0 - 120_000, 100.0, 10.0))
    assert not r_old.valid and r_old.score.freshness_score == 0.0

    # Meta-feed violation -> sink emits violation + risk event.
    stale = mon.validate_funding_rate(
        {
            "symbol": "BTC/USDT",
            "fetched_at_ms": clock.now_ms() - 100 * 3600 * 1000,
            "settled_interval_ms": 8 * 3600 * 1000,
        }
    )
    assert not stale.valid
    assert ("stale_funding", "BTC/USDT") in sink.violations
    assert ("dq_stale_funding", "warning") in sink.risk_events


@pytest.mark.asyncio
async def test_dq_monitor_redis_set_failure_degrades() -> None:
    class _SetBrokenRedis:
        async def get(self, key: str) -> None:
            return None

        async def set(self, key: str, value: Any) -> None:
            raise ConnectionError("redis SET down")

    t0 = 1_700_000_000_000
    clock = FrozenClock(t0)
    mon = DataQualityMonitor(redis_cache=_SetBrokenRedis(), enable_prometheus=False, clock=clock)
    assert not mon.is_degraded
    res = await mon.validate_bar(_Bar("BTC/USDT", t0, 100.0, 10.0))
    assert res.valid  # first bar path via fallback after SET failure
    assert mon.is_degraded
    # Second degradation call -> already-degraded guard.
    mon._enter_degraded_mode("again")
    assert mon.is_degraded


@pytest.mark.asyncio
async def test_dq_monitor_check_exception_paths() -> None:
    mon = DataQualityMonitor(enable_prometheus=False)
    await mon._state_set("dq:last_bar:S", "garbage")
    assert await mon._check_freshness(_Bar("S", 1_000, 10.0, 1.0)) == 0.5  # 399-401
    await mon._state_set("dq:last_close:S", "garbage")
    assert await mon._check_price_continuity(_Bar("S", 1_000, 10.0, 1.0)) == 0.5  # 445-447
    await mon._state_set("dq:avg_volume:S", "garbage")
    assert await mon._check_volume_anomaly(_Bar("S", 1_000, 10.0, 1.0)) == 0.5  # 493-495


@pytest.mark.asyncio
async def test_dq_monitor_redis_success_and_get_failure_paths() -> None:
    class _OkRedis:
        async def get(self, key: str) -> None:
            return None

        async def set(self, key: str, value: Any) -> None:
            return None

    t0 = 1_700_000_000_000
    clock = FrozenClock(t0)
    mon = DataQualityMonitor(redis_cache=_OkRedis(), enable_prometheus=False, clock=clock)
    res = await mon.validate_bar(_Bar("BTC/USDT", t0, 100.0, 10.0))
    assert res.valid  # redis set success return

    class _BrokenRedis:
        async def get(self, key: str) -> str:
            raise ConnectionError("get down")

        async def set(self, key: str, value: Any) -> None:
            raise ConnectionError("set down")

    # No in-memory fallback -> GET failure degrades then returns None.
    mon2 = DataQualityMonitor(
        redis_cache=_BrokenRedis(),
        enable_prometheus=False,
        use_in_memory_fallback=False,
        clock=clock,
    )
    res2 = await mon2.validate_bar(_Bar("BTC/USDT", t0, 100.0, 10.0))
    assert res2.valid  # fallback is None
    assert mon2.is_degraded


@pytest.mark.asyncio
async def test_dq_monitor_violations_without_prometheus() -> None:
    """All three violation blocks with prometheus disabled (238->242 etc.)."""
    mon = DataQualityMonitor(enable_prometheus=False)
    T0 = 1_700_000_000_000
    await mon.validate_bar(_Bar("BTC/USDT", T0, 100.0, 10.0))
    res = await mon.validate_bar(_Bar("BTC/USDT", T0 + 120_000, 130.0, 500.0))
    types = [v["type"] for v in res.violations]
    assert types == ["staleness_exceeded", "price_spike_anomaly", "volume_anomaly"]
    # Fresh OI snapshot -> no violation (583->593, 599->612).
    import time

    fresh = mon.validate_open_interest({"symbol": "X", "fetched_at_ms": time.time() * 1000.0})
    assert fresh.valid
    # Fresh funding snapshot -> age <= max_age (542->552).
    fresh_funding = mon.validate_funding_rate(
        {
            "symbol": "X",
            "fetched_at_ms": time.time() * 1000.0,
            "settled_interval_ms": 8 * 3600 * 1000,
        }
    )
    assert fresh_funding.valid
    report = await mon.get_quality_report("BTC/USDT")
    assert report["symbol"] == "BTC/USDT"  # 626-629 success path


@pytest.mark.asyncio
async def test_dq_monitor_no_prometheus_import_and_sink_swallows_errors(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """W1-PR2: L1 dq_monitor never imports prometheus_client and swallows sink exceptions."""
    import sys

    monkeypatch.setitem(sys.modules, "prometheus_client", None)

    class _AllFailingSink:
        def record_dq_violation(self, violation_type: str, symbol: str) -> None:
            raise RuntimeError("violation boom")

        def record_dq_staleness(self, symbol: str, staleness_seconds: float) -> None:
            raise RuntimeError("staleness boom")

        def record_dq_score(self, symbol: str, score: float) -> None:
            raise RuntimeError("score boom")

        def record_risk_event(self, event_type: str, severity: str) -> None:
            raise RuntimeError("risk boom")

    T0 = 1_700_000_000_000
    clock = FrozenClock(T0)
    mon = DataQualityMonitor(enable_prometheus=True, monitoring_sink=_AllFailingSink(), clock=clock)
    # Works cleanly even with prometheus_client blocked and every sink call raising.
    res = await mon.validate_bar(_Bar("BTC/USDT", T0 - 120_000, 100.0, 10.0))
    assert not res.valid
    # Epoch seconds (< 1e11) normalization and bar without timestamp attribute also work.
    res_sec = await mon.validate_bar(_Bar("ETH/USDT", int(T0 // 1000), 100.0, 10.0))
    assert res_sec.valid

    class _NoTsBar:
        symbol = "SOL/USDT"
        close = 50.0
        volume = 1.0

    res_nots = await mon.validate_bar(_NoTsBar())
    assert res_nots.valid


@pytest.mark.asyncio
async def test_dq_monitor_quality_report_error_path() -> None:
    mon = DataQualityMonitor(enable_prometheus=False)

    class _RaisingStore:
        async def get(self, key: str) -> str:
            raise RuntimeError("state store down")

    mon._fallback_store = _RaisingStore()
    report = await mon.get_quality_report("BTC/USDT")
    assert "error" in report and report["degraded_mode"] is False  # 637-639


def test_dq_monitor_meta_invalid_fields_exception_paths() -> None:
    mon = DataQualityMonitor(enable_prometheus=False)
    res = mon.validate_funding_rate(
        {"symbol": "X", "fetched_at_ms": "oops", "settled_interval_ms": "oops"}
    )
    assert not res.valid  # 522-524 -> NaN guard -> violation
    res2 = mon.validate_open_interest({"symbol": "X", "fetched_at_ms": "oops"})
    assert not res2.valid  # 569-570


def test_dq_monitor_sink_failure_is_silent() -> None:
    class _RaisingSink:
        def record_risk_event(self, event_type: str, severity: str) -> None:
            raise RuntimeError("sink exploded")

    mon = DataQualityMonitor(enable_prometheus=False, monitoring_sink=_RaisingSink())
    res = mon.validate_open_interest({"symbol": "X", "fetched_at_ms": 1.0})
    assert not res.valid  # stale_oi -> sink raises -> 604-605 swallowed


# ===========================================================================
# pit_audit.py
# ===========================================================================


class _FakeRawStore:
    def __init__(self, frame: pd.DataFrame) -> None:
        self.frame = frame

    def query(self, symbol: str, start: int | None = None, end: int | None = None) -> pd.DataFrame:
        return self.frame


class _FakeFeatureStore:
    def __init__(self, features: pd.DataFrame) -> None:
        self.features = features

    def compute_features(
        self,
        symbol: str,
        timestamp: int,
        indicator_names: list[str],
        raw_store: Any = None,
        meta_store: Any = None,
    ) -> pd.DataFrame:
        return self.features


def test_pit_audit_max_timestamp_and_empty_frames() -> None:
    assert max_timestamp_ms(None) is None
    assert max_timestamp_ms(pd.DataFrame()) is None
    assert max_timestamp_ms(pd.DataFrame({"a": [1]})) is None
    # String column -> astype("int64") raises -> datetime fallback (52-53).
    df = pd.DataFrame({"timestamp": ["2024-01-01", "2024-01-02"]})
    assert max_timestamp_ms(df) is not None


def test_audit_frame_empty_and_missing_column() -> None:
    assert audit_frame_no_future(None, cutoff_ms=100).passed
    res = audit_frame_no_future(pd.DataFrame(), cutoff_ms=100)
    assert res.passed and res.details.get("empty") is True  # 70-76
    res2 = audit_frame_no_future(pd.DataFrame({"close": [1.0]}), cutoff_ms=100)
    assert not res2.passed  # 78-79 missing timestamp column
    with pytest.raises(PITAuditError):
        audit_frame_no_future(pd.DataFrame({"close": [1.0]}), cutoff_ms=100).raise_if_failed()


def test_audit_compute_features_raw_future_and_empty_output() -> None:
    future_raw = _FakeRawStore(pd.DataFrame({"timestamp": [2_000]}))
    res = audit_compute_features_pit(
        _FakeFeatureStore(pd.DataFrame()),
        symbol="S",
        cutoff_ms=1_000,
        raw_store=future_raw,
    )
    assert not res.passed  # raw audit failed (124); empty features (141->150, 150->162)
    assert any("raw_ohlcv" in r for r in res.reasons)


def test_audit_compute_features_output_failures() -> None:
    honest_raw = _FakeRawStore(pd.DataFrame({"timestamp": [500]}))
    # Future output rows -> feat_audit fails (138).
    future_feat = _FakeFeatureStore(pd.DataFrame({"timestamp": [2_000], "computed_at": [2_000]}))
    res = audit_compute_features_pit(future_feat, symbol="S", cutoff_ms=1_000, raw_store=honest_raw)
    assert not res.passed
    assert any("features_output" in r for r in res.reasons)
    # computed_at != cutoff (144-147).
    bad_computed = _FakeFeatureStore(pd.DataFrame({"timestamp": [500], "computed_at": [999]}))
    res2 = audit_compute_features_pit(
        bad_computed, symbol="S", cutoff_ms=1_000, raw_store=honest_raw
    )
    assert not res2.passed
    assert "bad_computed_at" in res2.details
    # meta as-of future (157 True) + in-range column (157 False).
    meta_feat = _FakeFeatureStore(
        pd.DataFrame(
            {
                "timestamp": [500],
                "computed_at": [1_000],
                "meta_max_funding_ts": [2_000],
                "meta_max_oi_ts": [500],
            }
        )
    )
    res3 = audit_compute_features_pit(meta_feat, symbol="S", cutoff_ms=1_000, raw_store=honest_raw)
    assert not res3.passed
    assert any("meta_max_funding_ts" in r for r in res3.reasons)
    assert res3.details["meta_max_oi_ts"] == 500

    # All-NaN meta column -> dropna empty -> 154->151 edge, no violation.
    nan_meta = _FakeFeatureStore(
        pd.DataFrame(
            {
                "timestamp": [500],
                "computed_at": [1_000],
                "meta_max_funding_ts": [float("nan")],
                "meta_max_oi_ts": [float("nan")],
            }
        )
    )
    res4 = audit_compute_features_pit(nan_meta, symbol="S", cutoff_ms=1_000, raw_store=honest_raw)
    assert res4.passed
    assert "meta_max_funding_ts" not in res4.details


def test_pit_audit_suite_compute_and_load_failures() -> None:
    honest_raw = _FakeRawStore(pd.DataFrame({"timestamp": [500]}))

    leaky_compute = _FakeFeatureStore(pd.DataFrame({"timestamp": [2_000], "computed_at": [2_000]}))
    r1 = run_pit_audit_suite(
        leaky_compute, symbol="S", cutoff_ms=1_000, raw_store=honest_raw, also_load=False
    )
    assert not r1.passed  # 211

    class _LeakyLoadFS:
        def compute_features(
            self,
            symbol: str,
            timestamp: int,
            indicator_names: list[str],
            raw_store: Any = None,
            meta_store: Any = None,
        ) -> pd.DataFrame:
            return pd.DataFrame({"timestamp": [500], "computed_at": [1_000]})

        def load_features(
            self, symbol: str, start: int | None = None, end: int | None = None
        ) -> pd.DataFrame:
            return pd.DataFrame({"timestamp": [2_000]})

    r2 = run_pit_audit_suite(
        _LeakyLoadFS(), symbol="S", cutoff_ms=1_000, raw_store=honest_raw, also_load=True
    )
    assert not r2.passed  # 179-185 audit_load_features_pit + 214-219
    assert "load" in r2.details


def test_pit_audit_suite_pass_with_load() -> None:
    class _CleanFS:
        def compute_features(
            self,
            symbol: str,
            timestamp: int,
            indicator_names: list[str],
            raw_store: Any = None,
            meta_store: Any = None,
        ) -> pd.DataFrame:
            return pd.DataFrame({"timestamp": [500], "computed_at": [1_000]})

        def load_features(
            self, symbol: str, start: int | None = None, end: int | None = None
        ) -> pd.DataFrame:
            return pd.DataFrame({"timestamp": [500]})

    res = run_pit_audit_suite(
        _CleanFS(),
        symbol="S",
        cutoff_ms=1_000,
        raw_store=_FakeRawStore(pd.DataFrame({"timestamp": [500]})),
        also_load=True,
    )
    assert res.passed


# ===========================================================================
# trades_ingest.py
# ===========================================================================


@pytest.mark.asyncio
async def test_trades_ingest_poll_error_paths(tmp_path) -> None:
    store = TradesStore(str(tmp_path / "trades"))

    async def retryable(symbol: str, **kw: Any) -> pd.DataFrame:
        if kw:  # called with limit=... -> TypeError, then plain call succeeds
            raise TypeError("kw unsupported")
        return pd.DataFrame({"timestamp": [5], "price": [6.0], "amount": [7.0], "side": ["sell"]})

    loop1 = TradesIngestLoop(store, fetch_trades=retryable, symbols=["BTC/USDT"])
    assert await loop1.poll_once() == 1  # 82-85 TypeError -> plain success

    async def retryable_fail(symbol: str, **kw: Any) -> pd.DataFrame:
        if kw:
            raise TypeError("kw unsupported")
        raise RuntimeError("plain also fails")

    loop2 = TradesIngestLoop(store, fetch_trades=retryable_fail, symbols=["BTC/USDT"])
    assert await loop2.poll_once() == 0  # 82-89
    assert loop2.last_error == "plain also fails"

    async def generic_fail(symbol: str, limit: int = 100) -> pd.DataFrame:
        raise OSError("network down")

    loop3 = TradesIngestLoop(store, fetch_trades=generic_fail, symbols=["BTC/USDT"])
    assert await loop3.poll_once() == 0  # 90-93
    assert loop3.last_error == "network down"

    async def empties(symbol: str, limit: int = 100) -> pd.DataFrame:
        return pd.DataFrame()

    loop4 = TradesIngestLoop(store, fetch_trades=empties, symbols=["BTC/USDT"])
    assert await loop4.poll_once() == 0  # 95

    loop5 = TradesIngestLoop(store, fetch_trades=retryable, symbols=[])
    assert await loop5.poll_once() == 0  # 77


@pytest.mark.asyncio
async def test_trades_ingest_push_trades(tmp_path) -> None:
    store = TradesStore(str(tmp_path / "trades"))
    seen: list[tuple[str, int]] = []

    async def fetch(symbol: str, limit: int = 100) -> pd.DataFrame:
        return pd.DataFrame()

    loop = TradesIngestLoop(
        store,
        fetch_trades=fetch,
        symbols=["BTC/USDT"],
        on_batch=lambda s, df: seen.append((s, len(df))),
    )
    assert await loop.push_trades("BTC/USDT", pd.DataFrame()) == 0  # 107
    assert await loop.push_trades("BTC/USDT", None) == 0  # 107
    n = await loop.push_trades(
        "BTC/USDT",
        pd.DataFrame({"timestamp": [9], "price": [1.0], "amount": [1.0], "side": ["buy"]}),
    )
    assert n == 1 and loop.batches_written == 1 and seen == [("BTC/USDT", 1)]  # 112


@pytest.mark.asyncio
async def test_trades_ingest_start_stop_lifecycle(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import quantflow.data.trades_ingest as ingest_module

    async def no_sleep(_: float) -> None:
        return None

    monkeypatch.setattr(ingest_module.asyncio, "sleep", no_sleep)

    async def ok_fetch(symbol: str, limit: int = 100) -> pd.DataFrame:
        return pd.DataFrame({"timestamp": [1], "price": [2.0], "amount": [3.0], "side": ["buy"]})

    store = TradesStore(str(tmp_path / "trades"))
    loop = TradesIngestLoop(store, fetch_trades=ok_fetch, symbols=["BTC/USDT"], interval_s=1.0)
    t1 = loop.start()
    t2 = loop.start()  # 58-59 already running -> same task
    assert t1 is t2 and loop.is_running
    await loop.stop()
    assert not loop.is_running

    loop2 = TradesIngestLoop(store, fetch_trades=ok_fetch, symbols=["BTC/USDT"])
    await loop2.stop()  # 66->72 task is None -> skip cancel


@pytest.mark.asyncio
async def test_trades_ingest_loop_cycle_error_and_natural_exit(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import quantflow.data.trades_ingest as ingest_module

    store = TradesStore(str(tmp_path / "trades"))

    async def ok_fetch(symbol: str, limit: int = 100) -> pd.DataFrame:
        return pd.DataFrame({"timestamp": [1], "price": [2.0], "amount": [3.0], "side": ["buy"]})

    def raising_batch(symbol: str, df: pd.DataFrame) -> None:
        raise RuntimeError("callback boom")

    loop = TradesIngestLoop(
        store, fetch_trades=ok_fetch, symbols=["X"], interval_s=1.0, on_batch=raising_batch
    )

    async def stop_on_sleep(_: float) -> None:
        loop._running = False

    monkeypatch.setattr(ingest_module.asyncio, "sleep", stop_on_sleep)
    task = loop.start()
    await task  # on_batch raises -> cycle except (120-122) -> natural while exit (117->128)
    assert loop.last_error == "callback boom"
    assert not loop.is_running


@pytest.mark.asyncio
async def test_trades_ingest_adapter_and_attach(tmp_path) -> None:
    store = TradesStore(str(tmp_path / "trades"))

    class _Fetcher:
        def __init__(self) -> None:
            self.calls: list[tuple[Any, ...]] = []

        async def fetch_trades(self, symbol: str, limit: int = 100) -> pd.DataFrame:
            self.calls.append(("fetch", symbol, limit))
            return pd.DataFrame(
                {"timestamp": [1], "price": [2.0], "amount": [3.0], "side": ["buy"]}
            )

        async def watch_trades(
            self, symbol: str, callback: Any, *, poll_fallback_interval_s: float = 5.0
        ) -> None:
            self.calls.append(("watch", symbol))
            await callback(
                pd.DataFrame({"timestamp": [2], "price": [4.0], "amount": [5.0], "side": ["sell"]})
            )

    df = _Fetcher()
    adapter = make_fetcher_adapter(df)
    out = await adapter("BTC/USDT", limit=7)  # 134-137
    assert not out.empty and df.calls == [("fetch", "BTC/USDT", 7)]

    loop = TradesIngestLoop(store, fetch_trades=adapter, symbols=["BTC/USDT"])
    await attach_watch_trades(loop, df, "BTC/USDT")
    assert loop.batches_written == 1  # _on_batch -> push_trades
