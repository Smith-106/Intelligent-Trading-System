"""W1-PR4 dual 100% (line + branch) coverage closure across remaining modules."""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import duckdb
import pandas as pd
import pytest
import typer
from aiohttp.test_utils import make_mocked_request
from filelock import Timeout as FileLockTimeout
from typer.testing import CliRunner

from quantflow.cli.main import _date_to_ms, _resolve_stored_symbol, app
from quantflow.common.config import AppConfig
from quantflow.common.exceptions import DataError
from quantflow.common.netretry import RetryableLimiter, retry_call
from quantflow.data.store import DataStore
from quantflow.strategy.rd_agent import DiscoveredFactor, materialize_factor_frame
from quantflow.strategy.sentiment import SentimentAnalyzer
from quantflow.trading.session import TradingSession
from quantflow.web import app as web_app
from quantflow.web import rate_limit as rl_mod
from quantflow.web.cache import TTLCache
from quantflow.web.history import StationHistoryStore
from quantflow.web.multi_tf import (
    MultiTfRequest,
    _analyze_symbol_frames,
    _to_epoch_ms,
    multi_tf_analysis,
)
from quantflow.web.security import _is_loopback_host
from quantflow.web.service import (
    DataDownloadRequest,
    ResearchRequest,
    StationService,
    ValidationRequest,
)

runner = CliRunner()


# ---------------------------------------------------------------------------
# 1. common/netretry.py
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_netretry_retryable_without_logger_and_exhausted(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("asyncio.sleep", AsyncMock())
    limiter = RetryableLimiter(0.0)

    async def always_timeout() -> None:
        raise TimeoutError("temporary network timeout")

    with pytest.raises(DataError, match="failed after"):
        await retry_call(limiter, always_timeout, "test_op", logger_=None)


# ---------------------------------------------------------------------------
# 2. strategy/rd_agent.py & strategy/sentiment.py & trading/session.py
# ---------------------------------------------------------------------------


def test_rd_agent_materialize_skips_empty_formula() -> None:
    df = pd.DataFrame(
        {
            "open": [100.0, 101.0],
            "high": [102.0, 103.0],
            "low": [99.0, 100.0],
            "close": [101.0, 102.0],
            "volume": [10.0, 12.0],
        }
    )
    factors = [
        DiscoveredFactor(
            name="unmaterializable_empty",
            formula="",
            ic=0.1,
            rank_ic=0.1,
            selected=True,
        ),
        DiscoveredFactor(
            name="spread_hl",
            formula="high - low",
            ic=0.2,
            rank_ic=0.2,
            selected=True,
        ),
    ]
    out = materialize_factor_frame(df, factors, selected_only=True)
    assert list(out.columns) == ["spread_hl"]
    assert list(out["spread_hl"]) == pytest.approx([3.0, 3.0])


def test_sentiment_generative_unparseable_returns_sentinel() -> None:
    analyzer = SentimentAnalyzer()
    analyzer._is_generative = True
    analyzer._loaded = True
    fake_input_ids = MagicMock()
    fake_input_ids.shape = (1, 2)
    analyzer._tokenizer = MagicMock(return_value={"input_ids": fake_input_ids})
    analyzer._tokenizer.decode.return_value = "unrelated gibberish output"
    fake_model = MagicMock()
    fake_model.device = "cpu"
    fake_model.generate.return_value = [[1, 2, 3, 4]]
    analyzer._model = fake_model

    import sys

    fake_torch = MagicMock()
    fake_torch.no_grad.return_value.__enter__ = lambda s: None
    fake_torch.no_grad.return_value.__exit__ = lambda s, *a: False
    with patch.dict(sys.modules, {"torch": fake_torch}):
        res = analyzer._analyze_generative("btc news")
    assert all(pd.isna(v) for v in res.values())


@pytest.mark.asyncio
async def test_trading_session_stop_drains_background_tasks() -> None:
    session = TradingSession(AppConfig(), [])

    async def sleepy() -> None:
        await asyncio.sleep(60)

    task = asyncio.create_task(sleepy())
    session._background_tasks.add(task)
    with patch.object(session._execution, "stop", new_callable=AsyncMock):
        await session.stop()
    assert not session._background_tasks
    assert task.cancelled()

    # Best-effort strategy_pnl push swallows sink exceptions (session.py:1194-1196)
    broken_pos = MagicMock(strategy_id="s1", unrealized_pnl=10.0)
    session._portfolio._positions = {"BTC/USDT": broken_pos}
    with patch.object(session._sink, "record_strategy_pnl", side_effect=RuntimeError("sink down")):
        session._update_portfolio_observability()

    # CLI _resolve_stored_symbol covers both unchanged and remapped branches
    fake_store = MagicMock()
    fake_store.resolve_symbol.side_effect = ["BTC/USDT", "BTC/USDT-OKX"]
    assert _resolve_stored_symbol(fake_store, "BTC/USDT") == "BTC/USDT"
    assert _resolve_stored_symbol(fake_store, "BTC/USDT") == "BTC/USDT-OKX"


# ---------------------------------------------------------------------------
# 3. web/cache.py, web/rate_limit.py, web/security.py
# ---------------------------------------------------------------------------


def test_ttl_cache_expiry_and_clear(monkeypatch: pytest.MonkeyPatch) -> None:
    now = [100.0]
    monkeypatch.setattr("quantflow.web.cache.time.monotonic", lambda: now[0])
    cache = TTLCache(ttl_seconds=10.0)
    cache.set("k1", "v1")
    assert cache.get("k1") == "v1"
    now[0] = 120.0
    assert cache.get("k1") is None  # expired entry deleted
    cache.set("k2", "v2")
    cache.clear()
    assert cache.get("k2") is None


@pytest.mark.asyncio
async def test_rate_limiter_eviction_and_trusted_proxy(monkeypatch: pytest.MonkeyPatch) -> None:
    now = [1000.0]
    limiter = rl_mod.RateLimiter(capacity=5, refill_per_sec=1.0)
    monkeypatch.setattr(limiter, "_now", lambda: now[0])
    for i in range(66):
        await limiter.acquire(f"stale-{i}")
    now[0] = 5000.0
    assert await limiter.acquire("fresh-client") is True
    assert "stale-0" not in limiter._buckets

    # Trusted proxy honors X-Forwarded-For first hop
    monkeypatch.setattr(rl_mod, "_TRUSTED_PROXIES", frozenset({"10.0.0.1"}))
    transport = MagicMock()
    transport.get_extra_info.return_value = ("10.0.0.1", 54321)
    req = make_mocked_request(
        "GET",
        "/api/overview",
        headers={"X-Forwarded-For": "203.0.113.5, 10.0.0.1"},
        transport=transport,
    )
    assert rl_mod._client_key(req) == "203.0.113.5"


def test_security_bracketed_ipv6_with_port() -> None:
    assert _is_loopback_host("[::1]:8088") is True


# ---------------------------------------------------------------------------
# 4. web/app.py & web/multi_tf.py
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_web_app_json_payload_spa_404_and_multi_tf() -> None:
    bad_req = make_mocked_request("POST", "/api/analysis/multi-tf")
    bad_req.json = AsyncMock(side_effect=ValueError("bad json"))  # type: ignore[method-assign]
    with pytest.raises(ValueError, match="Request body must be valid JSON"):
        await web_app._json_payload(bad_req)

    api_404 = await web_app._spa_fallback(make_mocked_request("GET", "/api/does-not-exist"))
    assert api_404.status == 404

    fake_service = MagicMock()
    app_dict: dict[Any, Any] = {web_app.STATION_SERVICE_KEY: fake_service}

    # _multi_tf_analysis error branch (invalid payload -> 400)
    req_bad = make_mocked_request("POST", "/api/analysis/multi-tf", app=app_dict)
    req_bad.json = AsyncMock(return_value={"symbols": []})  # type: ignore[method-assign]
    resp_bad = await web_app._multi_tf_analysis(req_bad)
    assert resp_bad.status == 400

    # _multi_tf_analysis happy branch
    req_ok = make_mocked_request("POST", "/api/analysis/multi-tf", app=app_dict)
    req_ok.json = AsyncMock(return_value={"symbols": ["BTC/USDT"], "timeframes": ["1h"]})  # type: ignore[method-assign]
    with patch(
        "quantflow.web.app.multi_tf_analysis",
        new_callable=AsyncMock,
        return_value={"partial": False, "warnings": [], "results": []},
    ):
        resp_ok = await web_app._multi_tf_analysis(req_ok)
    assert resp_ok.status == 200


@pytest.mark.asyncio
async def test_multi_tf_helpers_and_fanout() -> None:
    assert _to_epoch_ms(None) is None
    assert _to_epoch_ms(12345.0) == 12345
    assert _to_epoch_ms("   ") is None
    assert _to_epoch_ms("1704067200000") == 1704067200000
    assert _to_epoch_ms("2024-01-01T00:00:00") == 1704067200000
    assert _to_epoch_ms("2024-01-01T00:00:00Z") == 1704067200000

    base_df = pd.DataFrame(
        {
            "timestamp": [1704067200000, 1704070800000],
            "open": [100.0, 101.0],
            "high": [102.0, 103.0],
            "low": [99.0, 100.0],
            "close": [101.0, 102.0],
            "volume": [10.0, 15.0],
        }
    )
    fake_store = MagicMock()
    fake_store.query.return_value = base_df

    # 1) include_candles=True + invalid tf warning + empty derived branch
    with (
        patch(
            "quantflow.web.multi_tf.base_timeframe_for",
            side_effect=lambda tf: (
                (_ for _ in ()).throw(ValueError("bad tf")) if tf == "4h" else "1h"
            ),
        ),
        patch("quantflow.web.multi_tf.resample_ohlcv", side_effect=[base_df, pd.DataFrame()]),
    ):
        out = _analyze_symbol_frames(
            fake_store,
            "BTC/USDT",
            ["1h", "2h", "4h"],
            None,
            None,
            include_candles=True,
        )
    assert out["partial"] is True
    assert any(item.get("candles") for item in out["timeframes"])
    assert any(item.get("insufficient_data") for item in out["timeframes"])

    # 1b) include_candles=False branch on non-empty derived frames (clean CI checkout)
    with (
        patch("quantflow.web.multi_tf.base_timeframe_for", return_value="1h"),
        patch("quantflow.web.multi_tf.resample_ohlcv", return_value=base_df),
    ):
        out_no_candles = _analyze_symbol_frames(
            fake_store,
            "BTC/USDT",
            ["1h"],
            None,
            None,
            include_candles=False,
        )
    assert out_no_candles["partial"] is False
    assert "candles" not in out_no_candles["timeframes"][0]

    # 2) multi_tf_analysis success + exception branches
    req = MultiTfRequest({"symbols": ["BTC/USDT", "ETH/USDT"], "timeframes": ["1h"]})
    fake_service = MagicMock()

    def _side(
        svc: Any, sym: str, tfs: Any, start: Any, end: Any, include_candles: bool
    ) -> dict[str, Any]:
        if sym == "ETH/USDT":
            raise RuntimeError("boom")
        return {"symbol": sym, "partial": False, "warnings": [], "timeframes": []}

    with patch("quantflow.web.multi_tf._analyze_symbol", side_effect=_side):
        fanout = await multi_tf_analysis(fake_service, req)
    assert fanout["partial"] is True
    assert len(fanout["results"]) == 2
    assert any("boom" in w for w in fanout["warnings"])


# ---------------------------------------------------------------------------
# 5. web/service.py
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_web_service_uncovered_branches(tmp_path: Path) -> None:
    service = StationService(history_store=StationHistoryStore(tmp_path / "hist.jsonl"))

    # overview(): rows=0 skip + DataError skip
    fake_store = MagicMock()
    fake_store.list_symbols.return_value = ["EMPTY_USDT", "BROKEN_USDT"]
    fake_store.symbol_summary.side_effect = [
        {"rows": 0, "date_range": None, "breakdown": {}},
        DataError("corrupt parquet"),
    ]
    fake_store.close = MagicMock()
    with patch("quantflow.web.service._open_station_store", return_value=fake_store):
        ov = service.overview()
    assert ov["data"]["symbols"] == []

    # strategies() cache hit on second call
    s1 = service.strategies()
    s2 = service.strategies()
    assert s1 == s2

    # download_data() strips existing -OKX suffix
    df_clean = pd.DataFrame(
        {
            "timestamp": [1704067200000],
            "open": [100.0],
            "high": [101.0],
            "low": [99.0],
            "close": [100.5],
            "volume": [10.0],
        }
    )
    fake_fetcher = MagicMock()
    fake_fetcher.connect = AsyncMock()
    fake_fetcher.fetch_ohlcv = AsyncMock(return_value=df_clean)
    fake_fetcher.disconnect = AsyncMock()
    dl_store = MagicMock()
    dl_store.get_date_range.return_value = (1704067200000, 1704067200000)
    with (
        patch("quantflow.data.fetcher.DataFetcher", return_value=fake_fetcher),
        patch("quantflow.web.service._open_station_store", return_value=dl_store),
        patch("quantflow.data.cleaner.clean_ohlcv", return_value=df_clean),
    ):
        res = await service.download_data(
            DataDownloadRequest(
                symbol="BTC/USDT-OKX",
                timeframe="1h",
                start="2024-01-01",
                end="2024-01-02",
            )
        )
    assert res["rows_saved"] == 1
    assert dl_store.save.call_args.args[1] == "BTC/USDT-OKX"

    # research() and validate() unknown strategy -> ValueError
    with pytest.raises(ValueError, match="Unknown strategy"):
        service.research(ResearchRequest(strategy="no_such_strategy", symbol="BTC/USDT"))
    with pytest.raises(ValueError, match="Unknown strategy"):
        service.validate(ValidationRequest(strategy="no_such_strategy", symbol="BTC/USDT"))


# ---------------------------------------------------------------------------
# 6. data/store.py
# ---------------------------------------------------------------------------


def test_data_store_uncovered_branches(tmp_path: Path) -> None:
    store = DataStore(tmp_path / "pq", ":memory:")
    try:
        # 1) NaT datetime raises DataError
        bad_dt = pd.DataFrame({"datetime": ["not-a-date"], "close": [100.0]})
        with pytest.raises(DataError, match="NaT datetime"):
            store.save(bad_dt, "BTC/USDT")

        # 2) FileLockTimeout -> DataError
        good_df = pd.DataFrame(
            {
                "datetime": [pd.Timestamp("2024-01-01T00:00:00Z")],
                "close": [100.0],
            }
        )
        with (
            patch(
                "quantflow.data.store.FileLock",
                side_effect=FileLockTimeout("lock.file"),
            ),
            pytest.raises(DataError, match="partition lock timeout"),
        ):
            store.save(good_df, "BTC/USDT")

        # 3) _merge_write_partition with datetime-only frame (no timestamp column)
        store.save(good_df, "DT_ONLY")

        # 4) get_last_meta_timestamp & resolve_symbol with near-20-char symbol (suffix fails validation)
        long_sym = "ABCDEFGHIJKLMNOPQRS"  # 19 chars -> + "-OKX" > 20 chars -> ValueError skipped
        assert store.get_last_meta_timestamp(long_sym, "funding_rate") is None
        assert store.resolve_symbol(long_sym) == long_sym

        # 4b) resolve_symbol with coexisting partitions triggers priority warning (L478)
        (tmp_path / "pq" / "COEXIST_USDT-OKX").mkdir(parents=True)
        (tmp_path / "pq" / "COEXIST_USDT").mkdir(parents=True)
        assert store.resolve_symbol("COEXIST/USDT") == "COEXIST_USDT-OKX"

        # 5) symbol_summary empty dir (exists, 0 parquet files)
        (tmp_path / "pq" / "EMPTY_SYM").mkdir(parents=True)
        assert store.symbol_summary("EMPTY_SYM") == {"rows": 0, "date_range": None, "breakdown": {}}

        # 6) symbol_summary fallback query error, row[0]==0, AND row[0]>0 (L532)
        store.save(
            pd.DataFrame({"timestamp": [1704067200000], "close": [100.0]}),
            "FALLBACK_SYM",
        )
        fake_db = MagicMock()
        fake_db.execute.side_effect = [
            duckdb.InvalidInputException("no data_source"),
            duckdb.IOException("corrupt file"),
        ]
        orig_db = store._db
        store._db = fake_db
        with pytest.raises(DataError, match="Failed to summarise"):
            store.symbol_summary("FALLBACK_SYM")

        fake_db_zero = MagicMock()
        fake_db_zero.execute.side_effect = [
            duckdb.InvalidInputException("no data_source"),
            MagicMock(fetchone=MagicMock(return_value=(0, None, None))),
        ]
        store._db = fake_db_zero
        assert store.symbol_summary("FALLBACK_SYM") == {
            "rows": 0,
            "date_range": None,
            "breakdown": {},
        }

        fake_db_nonzero = MagicMock()
        fake_db_nonzero.execute.side_effect = [
            duckdb.InvalidInputException("no data_source"),
            MagicMock(fetchone=MagicMock(return_value=(3, 1704067200000, 1704074400000))),
        ]
        store._db = fake_db_nonzero
        assert store.symbol_summary("FALLBACK_SYM") == {
            "rows": 3,
            "date_range": (1704067200000, 1704074400000),
            "breakdown": {"unknown": 3},
        }
        store._db = orig_db

        # 7) _timestamp_period out-of-range -> DataError
        with pytest.raises(DataError, match="timestamp out of range"):
            DataStore._timestamp_period(10**30, lower_bound=True)
    finally:
        store.close()

    # 8) close() when _db is None
    store._db = None  # type: ignore[assignment]
    store.close()


# ---------------------------------------------------------------------------
# 7. cli/main.py
# ---------------------------------------------------------------------------


def test_cli_main_uncovered_branches(tmp_path: Path) -> None:
    # 1) _date_to_ms invalid date -> typer.BadParameter
    with pytest.raises(typer.BadParameter):
        _date_to_ms("2024/01/01")

    # 2) download concurrency=2 with one failing symbol
    fake_fetcher = MagicMock()
    fake_fetcher.connect = AsyncMock()
    fake_fetcher.disconnect = AsyncMock()
    fake_fetcher.fetch_ohlcv = AsyncMock(side_effect=RuntimeError("fetch err"))
    fake_store = MagicMock()
    fake_store.close = MagicMock()
    with (
        patch("quantflow.data.fetcher.DataFetcher", return_value=fake_fetcher),
        patch("quantflow.data.store.DataStore", return_value=fake_store),
    ):
        r_dl = runner.invoke(
            app,
            ["download", "--symbols", "BTC/USDT,ETH/USDT", "--concurrency", "2"],
        )
    assert r_dl.exit_code == 1

    # 3) download_binance: invalid market, empty df, happy path, exception
    r_b_bad = runner.invoke(app, ["download-binance", "--market", "options"])
    assert r_b_bad.exit_code != 0

    df_sample = pd.DataFrame(
        {
            "timestamp": [1704067200000, 1704153600000],
            "open": [100.0, 101.0],
            "high": [102.0, 103.0],
            "low": [99.0, 100.0],
            "close": [101.0, 102.0],
            "volume": [10.0, 11.0],
        }
    )
    b_store = MagicMock()
    b_store.get_date_range.return_value = (1704067200000, 1704153600000)
    b_store.close = MagicMock()
    with (
        patch("quantflow.data.store.DataStore", return_value=b_store),
        patch(
            "quantflow.data.binance_fetcher.download_binance_to_store", return_value=pd.DataFrame()
        ),
    ):
        assert runner.invoke(app, ["download-binance"]).exit_code == 0

    with (
        patch("quantflow.data.store.DataStore", return_value=b_store),
        patch("quantflow.data.binance_fetcher.download_binance_to_store", return_value=df_sample),
    ):
        assert runner.invoke(app, ["download-binance"]).exit_code == 0

    b_store.get_date_range.return_value = None
    with (
        patch("quantflow.data.store.DataStore", return_value=b_store),
        patch("quantflow.data.binance_fetcher.download_binance_to_store", return_value=df_sample),
    ):
        assert runner.invoke(app, ["download-binance"]).exit_code == 0

    with (
        patch("quantflow.data.store.DataStore", return_value=b_store),
        patch(
            "quantflow.data.binance_fetcher.download_binance_to_store",
            side_effect=RuntimeError("archive error"),
        ),
    ):
        assert runner.invoke(app, ["download-binance"]).exit_code == 1

    # 4) download_bybit: invalid category, delivery mismatch, empty df, happy path (with & without range), exception
    assert runner.invoke(app, ["download-bybit", "--category", "bad"]).exit_code != 0
    assert (
        runner.invoke(
            app, ["download-bybit", "--symbol", "BTC/USDT:USDT", "--category", "spot"]
        ).exit_code
        != 0
    )

    bybit_fetcher = MagicMock()
    bybit_fetcher.connect = AsyncMock()
    bybit_fetcher.disconnect = AsyncMock()
    bybit_fetcher.fetch_ohlcv = AsyncMock(return_value=pd.DataFrame())
    bybit_store = MagicMock()
    bybit_store.get_date_range.return_value = (1704067200000, 1704153600000)
    bybit_store.close = MagicMock()
    with (
        patch("quantflow.data.bybit_fetcher.BybitFetcher", return_value=bybit_fetcher),
        patch("quantflow.data.store.DataStore", return_value=bybit_store),
    ):
        assert runner.invoke(app, ["download-bybit"]).exit_code == 0

    bybit_fetcher.fetch_ohlcv = AsyncMock(return_value=df_sample)
    with (
        patch("quantflow.data.bybit_fetcher.BybitFetcher", return_value=bybit_fetcher),
        patch("quantflow.data.store.DataStore", return_value=bybit_store),
        patch("quantflow.data.cleaner.clean_ohlcv", return_value=df_sample),
    ):
        assert runner.invoke(app, ["download-bybit"]).exit_code == 0

    bybit_store.get_date_range.return_value = None
    with (
        patch("quantflow.data.bybit_fetcher.BybitFetcher", return_value=bybit_fetcher),
        patch("quantflow.data.store.DataStore", return_value=bybit_store),
        patch("quantflow.data.cleaner.clean_ohlcv", return_value=df_sample),
    ):
        assert runner.invoke(app, ["download-bybit"]).exit_code == 0

    bybit_fetcher.connect = AsyncMock(side_effect=RuntimeError("bybit down"))
    with (
        patch("quantflow.data.bybit_fetcher.BybitFetcher", return_value=bybit_fetcher),
        patch("quantflow.data.store.DataStore", return_value=bybit_store),
    ):
        assert runner.invoke(app, ["download-bybit"]).exit_code == 1

    # 5) download_bybit_funding & download_bybit_oi
    meta_fetcher = MagicMock()
    meta_fetcher.connect = AsyncMock()
    meta_fetcher.disconnect = AsyncMock()
    meta_fetcher.fetch_funding_rate_history = AsyncMock(return_value=df_sample)
    meta_fetcher.fetch_open_interest_history = AsyncMock(return_value=df_sample)
    meta_fetcher.save_funding = MagicMock()
    meta_fetcher.save_open_interest = MagicMock()
    meta_store = MagicMock()
    meta_store.get_last_meta_timestamp.return_value = 1704153600000
    meta_store.close = MagicMock()
    with (
        patch("quantflow.data.bybit_meta_fetcher.BybitMetaFetcher", return_value=meta_fetcher),
        patch("quantflow.data.store.DataStore", return_value=meta_store),
    ):
        assert runner.invoke(app, ["download-bybit-funding"]).exit_code == 0
        assert runner.invoke(app, ["download-bybit-oi", "--period", "1d"]).exit_code == 0
        assert runner.invoke(app, ["download-bybit-oi", "--period", "bad"]).exit_code != 0

    # 6) resolved != symbol branches in research, optimize, ai rdagent, ai train, ai bypass
    res_store = MagicMock()
    res_store.resolve_symbol.return_value = "BTC/USDT-OKX"
    res_store.query.return_value = pd.DataFrame()
    res_store.close = MagicMock()
    with patch("quantflow.data.store.DataStore", return_value=res_store):
        assert runner.invoke(app, ["research", "--symbol", "BTC/USDT"]).exit_code == 0
        assert runner.invoke(app, ["optimize", "--symbol", "BTC/USDT"]).exit_code == 0
        assert runner.invoke(app, ["ai", "rdagent", "--symbol", "BTC/USDT"]).exit_code == 0
        assert runner.invoke(app, ["ai", "train", "--symbol", "BTC/USDT"]).exit_code == 0
        assert runner.invoke(app, ["ai", "bypass", "--symbol", "BTC/USDT"]).exit_code == 0
