"""QI-W3 Station Signal-Trust UX, SRE Error Budget & Ops Runbook tests (W3-01..W3-11)."""

from __future__ import annotations

import asyncio
import math
import os
import re
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import yaml
from aiohttp.test_utils import TestClient, TestServer

from quantflow.common.event_bus import EVENT_ORDER, EVENT_SIGNAL, Event
from quantflow.common.signal_trust_bridge import (
    OverrideWindowPolicy,
    SignalTrustDTO,
    translate_signal_event_for_station,
)
from quantflow.common.sre_governance import (
    ErrorBudgetPolicy,
    ErrorBudgetSnapshot,
    ErrorBudgetTier,
    RehearsalDrillReceipt,
)
from quantflow.web.app import create_app
from quantflow.web.history import StationHistoryStore
from quantflow.web.rate_limit import RateLimiter
from quantflow.web.service import StationService
from quantflow.web.session_manager import (
    SessionRuntime,
    SessionStartRequest,
    StationSessionManager,
)

REPO_ROOT = Path(__file__).resolve().parents[2]


class TestSignalTrustBridgeAndSessionManager:
    """W3-01 & W3-04: Signal-Trust payload translation and live override_rate_provider wiring."""

    def test_translate_signal_event_for_station_branches(self) -> None:
        dto = SignalTrustDTO(
            confidence_lower=0.55,
            confidence_upper=0.82,
            factor_attributions={"mom": 0.4},
            model_version="v1",
            ai_lane="shadow",
        )
        policy = OverrideWindowPolicy()
        assert dto.confidence_lower == 0.55
        assert policy.window_days == 30

        translated = translate_signal_event_for_station(
            {
                "symbol": "BTC/USDT",
                "confidence_interval": [0.51, 0.87],
                "top_attributions": [
                    {"name": "mom_20", "contribution": 0.42},
                    {"name": "funding_z", "contribution": -0.15},
                    "ignore-non-mapping",
                    {"name": "missing-contrib"},
                ],
            }
        )
        assert translated["confidence_lower"] == pytest.approx(0.51)
        assert translated["confidence_upper"] == pytest.approx(0.87)
        assert translated["factor_attributions"] == {"mom_20": 0.42, "funding_z": -0.15}

        # Existing factor_attributions is preserved; empty/malformed entries do not add key
        unchanged = translate_signal_event_for_station(
            {
                "confidence_interval": [0.5],  # wrong length
                "top_attributions": [{"name": "only-name"}],
            }
        )
        assert "confidence_lower" not in unchanged
        assert "factor_attributions" not in unchanged

        # Malformed / non-finite values are ignored safely without crashing
        malformed = translate_signal_event_for_station(
            {
                "confidence_interval": ["bad", float("nan")],
                "top_attributions": [
                    {"name": "bad_str", "contribution": "oops"},
                    {"name": "nan_val", "contribution": float("nan")},
                ],
            }
        )
        assert "confidence_lower" not in malformed
        assert "factor_attributions" not in malformed

        preserved = translate_signal_event_for_station(
            {
                "confidence_interval": (0.2, 0.8),
                "confidence_lower": 0.3,
                "top_attributions": [{"name": "a", "contribution": 0.5}],
                "factor_attributions": {"existing": 1.0},
            }
        )
        assert preserved["confidence_lower"] == pytest.approx(0.3)
        assert preserved["confidence_upper"] == pytest.approx(0.8)
        assert preserved["factor_attributions"] == {"existing": 1.0}

    @pytest.mark.asyncio
    async def test_session_manager_bridges_signal_events_and_wires_override_provider(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        store = StationHistoryStore(base_dir=tmp_path)
        for _ in range(18):
            store.append_human_override(
                decision="approved", strategy_id="s1", symbol="BTC/USDT", reason="ok"
            )
        for _ in range(2):
            store.append_human_override(
                decision="overridden", strategy_id="s1", symbol="BTC/USDT", reason="trim"
            )

        manager = StationSessionManager(history_store=store)
        monkeypatch.setenv("QUANTFLOW_OPERATOR_ID", "ops-alice")
        assert manager.current_operator_id() == "ops-alice"

        rate, count = manager._override_rate_snapshot()
        assert count == 20
        assert rate == pytest.approx(0.10)

        # Corrupted override ledger fails closed into BLOCK (rate=1.0, n=20)
        corrupt_store = StationHistoryStore(base_dir=tmp_path / "corrupt_mgr")
        (tmp_path / "corrupt_mgr").mkdir(parents=True, exist_ok=True)
        (tmp_path / "corrupt_mgr" / "human_overrides.jsonl").write_text("bad\n", encoding="utf-8")
        corrupt_mgr = StationSessionManager(history_store=corrupt_store)
        assert corrupt_mgr._override_rate_snapshot() == (1.0, 20)

        # Event handler translates EVENT_SIGNAL payloads and leaves non-signal untouched
        dummy_loop = asyncio.create_task(asyncio.sleep(0))
        await dummy_loop
        runtime = SessionRuntime(
            session_id="station-test",
            session=MagicMock(),
            loop_task=dummy_loop,
            request=SessionStartRequest(),
            started_at=datetime.now(UTC).isoformat(),
            operator_id="ops-alice",
        )
        sig_handler = manager._build_event_handler(runtime, EVENT_SIGNAL)
        sig_handler(
            Event(
                type=EVENT_SIGNAL,
                data={
                    "symbol": "BTC/USDT",
                    "direction": "long",
                    "strategy_id": "ai_factor_strategy",
                    "confidence_interval": [0.6, 0.9],
                    "top_attributions": [{"name": "mom", "contribution": 0.5}],
                },
            )
        )
        ord_handler = manager._build_event_handler(runtime, EVENT_ORDER)
        ord_handler(Event(type=EVENT_ORDER, data={"symbol": "BTC/USDT", "order_id": "o1"}))
        assert runtime.pending_events[0]["data"]["confidence_lower"] == pytest.approx(0.6)
        assert runtime.pending_events[0]["data"]["confidence_upper"] == pytest.approx(0.9)
        assert runtime.pending_events[0]["data"]["factor_attributions"] == {"mom": 0.5}
        assert "confidence_lower" not in runtime.pending_events[1]["data"]


class TestHistoryStore30dWindowFsyncAndFailClosed:
    """W3-03: Rolling 30-day override window, os.fsync durability, and fail-closed hash chain."""

    def test_rolling_30d_window_fsync_and_corrupt_chain_fail_closed(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        store = StationHistoryStore(base_dir=tmp_path)

        # Verify os.fsync is called on append
        fsync_calls: list[int] = []
        orig_fsync = os.fsync

        def _track_fsync(fd: int) -> None:
            fsync_calls.append(fd)
            orig_fsync(fd)

        monkeypatch.setattr(os, "fsync", _track_fsync)
        store.append_human_override(
            decision="overridden",
            strategy_id="trend_following",
            symbol="BTC/USDT",
            reason="recent override",
            operator_id="ops-bob",
        )
        assert len(fsync_calls) == 1

        # Test _filter_override_window across old, recent, naive-ts, invalid-ts, non-str-ts
        old_iso = (datetime.now(UTC) - timedelta(days=45)).isoformat()
        recent_iso = (datetime.now(UTC) - timedelta(days=2)).isoformat()
        naive_recent_iso = (datetime.now(UTC) - timedelta(days=1)).replace(tzinfo=None).isoformat()
        sample_records = [
            {"created_at": old_iso, "decision": "overridden"},
            {"created_at": recent_iso, "decision": "approved"},
            {"created_at": naive_recent_iso, "decision": "approved"},
            {"created_at": "not-a-timestamp", "decision": "approved"},
            {"created_at": 12345, "decision": "overridden"},
        ]
        filtered = StationHistoryStore._filter_override_window(
            sample_records, window=10, window_days=30
        )
        assert len(filtered) == 2
        assert [item["created_at"] for item in filtered] == [recent_iso, naive_recent_iso]

        # window_days=0 disables calendar cutoff; window=0 disables tail cap
        unfiltered = StationHistoryStore._filter_override_window(
            sample_records, window=0, window_days=0
        )
        assert len(unfiltered) == 5

        # Corrupt chain -> append_human_override MUST fail closed with ValueError
        ledger_path = tmp_path / "human_overrides.jsonl"
        ledger_path.write_text('{"corrupt": true}\n', encoding="utf-8")
        with pytest.raises(ValueError, match="corrupted"):
            store.append_human_override(
                decision="approved",
                strategy_id="trend_following",
                symbol="BTC/USDT",
                reason="must reject",
            )


class TestWebAppStartPrecheckAndAuthenticatedOperator:
    """W3-05: POST /api/session/start pre-start what_if_session + authenticated operator_id."""

    @pytest.mark.asyncio
    async def test_session_start_blocks_on_what_if_and_override_binds_operator_id(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        store = StationHistoryStore(base_dir=tmp_path)
        service = StationService(history_store=store)
        manager = StationSessionManager(history_store=store)
        app = create_app(
            service=service,
            session_manager=manager,
            rate_limiter=RateLimiter(capacity=100.0, refill_per_sec=100.0),
        )
        monkeypatch.setenv("QUANTFLOW_OPERATOR_ID", "ops-carol")

        async with TestClient(TestServer(app)) as client:
            # 1. Live start with unpromoted AI strategy is blocked BEFORE manager.start() with HTTP 409
            with patch.object(manager, "start", new_callable=AsyncMock) as mock_start:
                resp = await client.post(
                    "/api/session/start",
                    json={
                        "mode": "live",
                        "strategies": ["ai_factor_strategy"],
                        "symbol": "BTC/USDT",
                        "capital": 10000.0,
                    },
                )
                assert resp.status == 409
                body = await resp.json()
                assert "what_if" in body
                assert body["what_if"]["ai_live_blocked"] is True
                mock_start.assert_not_awaited()

            # 2. Fallback reason when what_if returns can_proceed=False with empty checks
            with (
                patch.object(
                    service,
                    "what_if_session",
                    return_value={"can_proceed": False, "checks": []},
                ),
                patch.object(manager, "start", new_callable=AsyncMock) as mock_start,
            ):
                resp_empty = await client.post(
                    "/api/session/start",
                    json={
                        "mode": "paper",
                        "strategies": ["trend_following"],
                        "symbol": "BTC/USDT",
                    },
                )
                assert resp_empty.status == 409
                empty_body = await resp_empty.json()
                assert "pre-start what-if check blocked" in empty_body["error"]
                mock_start.assert_not_awaited()

            # 3. POST /api/session/override binds server-derived operator_id into hash-chained ledger
            ov_resp = await client.post(
                "/api/session/override",
                json={
                    "decision": "approved",
                    "strategy_id": "trend_following",
                    "symbol": "BTC/USDT",
                    "reason": "verified",
                },
            )
            assert ov_resp.status == 200
            saved_records = store.list_human_overrides(limit=5)
            assert len(saved_records) == 1
            assert saved_records[0]["operator_id"] == "ops-carol"

            # 4. Corrupted override ledger returns HTTP 409 on POST /api/session/override
            (tmp_path / "human_overrides.jsonl").write_text("tampered\n", encoding="utf-8")
            corrupt_resp = await client.post(
                "/api/session/override",
                json={"decision": "approved", "reason": "after tamper"},
            )
            assert corrupt_resp.status == 409
            corrupt_body = await corrupt_resp.json()
            assert corrupt_body["chain_valid"] is False
            assert "corrupted" in corrupt_body["error"].lower()

            # 5. POST /api/monitoring/alerts receives Alertmanager webhook payloads (HTTP 202)
            am_resp = await client.post(
                "/api/monitoring/alerts",
                json={
                    "alerts": [
                        "ignore-non-dict",
                        {
                            "status": "firing",
                            "labels": {
                                "alertname": "SessionAvailabilitySlowBurn",
                                "severity": "warning",
                            },
                            "annotations": {"summary": "Slow burn 6x"},
                        },
                        {
                            "status": "firing",
                            "labels": {"alertname": "KillSwitchActivated", "severity": "critical"},
                            "annotations": {},
                        },
                    ]
                },
            )
            assert am_resp.status == 202
            am_body = await am_resp.json()
            assert am_body["accepted"] == 2
            am_events = store.list_session_events(limit=10, session_id="alertmanager")
            assert len(am_events) == 2

            bad_am_list = await client.post("/api/monitoring/alerts", json={"alerts": "not-a-list"})
            assert bad_am_list.status == 400
            bad_am_json = await client.post("/api/monitoring/alerts", data="not-json")
            assert bad_am_json.status == 400


class TestSreGovernanceAndOpsArtifacts:
    """W3-06..W3-11: ErrorBudgetPolicy 3-tier freeze, alert rules, Alertmanager, runbooks, ADR-0001."""

    def test_error_budget_policy_all_tiers_and_edge_cases(self) -> None:
        policy = ErrorBudgetPolicy()

        # >50% remaining -> NORMAL
        normal = policy.evaluate(
            ErrorBudgetSnapshot(downtime_minutes=1.0, single_incident_burn_pct=10.0)
        )
        assert normal.tier == ErrorBudgetTier.NORMAL
        assert normal.feature_releases_allowed is True
        assert normal.postmortem_required is False

        # [25%, 50%] remaining -> DUAL_REVIEW + postmortem at >=20% burn
        dual = policy.evaluate(
            ErrorBudgetSnapshot(downtime_minutes=2.5, single_incident_burn_pct=25.0)
        )
        assert dual.tier == ErrorBudgetTier.DUAL_REVIEW
        assert dual.feature_releases_allowed is True
        assert dual.postmortem_required is True

        # <25% remaining -> FREEZE
        freeze = policy.evaluate(
            ErrorBudgetSnapshot(downtime_minutes=3.8, single_incident_burn_pct=30.0)
        )
        assert freeze.tier == ErrorBudgetTier.FREEZE
        assert freeze.feature_releases_allowed is False
        assert freeze.postmortem_required is True

        # Edge cases: zero budget (slo_target=1.0) and non-finite downtime -> 0.0% FREEZE
        zero_budget = policy.evaluate(ErrorBudgetSnapshot(slo_target=1.0, downtime_minutes=0.0))
        assert zero_budget.remaining_pct == 0.0
        assert zero_budget.tier == ErrorBudgetTier.FREEZE

        nan_snap = ErrorBudgetSnapshot(downtime_minutes=math.nan)
        assert nan_snap.remaining_pct == 0.0

        receipt = RehearsalDrillReceipt(
            drill_type="kill_switch_quarterly",
            executed_at_utc="2026-12-26T00:00:00+00:00",
            operator_id="ops-lead",
            passed=True,
            recovery_seconds=12.5,
            notes="Q4 rehearsal",
        )
        assert receipt.passed is True
        assert receipt.recovery_seconds == 12.5

    def test_alert_rules_alertmanager_runbooks_and_adr_0001_contracts(self) -> None:
        # W3-07: SessionAvailabilitySlowBurn in alert_rules.yml
        rules_yml = yaml.safe_load((REPO_ROOT / "docker/alert_rules.yml").read_text("utf-8"))
        alert_names = {
            r["alert"]
            for grp in rules_yml.get("groups", [])
            for r in grp.get("rules", [])
            if "alert" in r
        }
        assert "SessionAvailabilitySlowBurn" in alert_names
        assert "SessionAvailabilityFastBurn" in alert_names

        # W3-08: Alertmanager configures real webhook_configs receivers
        am_yml = yaml.safe_load((REPO_ROOT / "docker/alertmanager.yml").read_text("utf-8"))
        receivers = am_yml.get("receivers", [])
        assert len(receivers) >= 2
        assert all(bool(r.get("webhook_configs")) for r in receivers)

        # W3-09 & W3-10: ops guide scrubbed + all 14 runbook anchors resolve
        ops_text = (REPO_ROOT / "docs/operations-guide.md").read_text("utf-8")
        assert "RECONCILIATION_SECRET_KEY" not in ops_text
        assert "Redis 服务可用（DQ Monitor 需要）" not in ops_text
        assert "QUANTFLOW_AUDIT_HMAC_KEY" in ops_text

        anchors = sorted(
            {
                m.group(1)
                for rf in (
                    REPO_ROOT / "docker/alert_rules.yml",
                    REPO_ROOT / "docker/alert_rules_ops.yml",
                )
                for m in re.finditer(
                    r"docs/operations-guide\.md#([a-z0-9\-]+)", rf.read_text("utf-8")
                )
            }
        )
        headings = {
            re.sub(r"[\s]+", "-", re.sub(r"[^\w\s-]", "", m.group(1).lower()).strip())
            for line in ops_text.splitlines()
            if (m := re.match(r"^#+\s+(.+)$", line))
        }
        assert len(anchors) >= 14
        assert [a for a in anchors if a not in headings] == []

        # W3-11: ADR-0001 exists with frozen hash lock & DORA/DevEx/SPACE redline
        adr_path = REPO_ROOT / "docs/architecture/ADR-0001-quasi-institutional-north-star.md"
        assert adr_path.is_file()
        adr_text = adr_path.read_text("utf-8")
        assert "82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e" in adr_text
        assert "DORA" in adr_text
        assert "BTC HODL" in adr_text
