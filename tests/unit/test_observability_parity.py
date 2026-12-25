"""W1-PR5 observability parity, ISA-18.2 alarm rationalization, and Redis retirement tests.

Acceptance gates verified here:
1. 1:1 static PromQL ↔ live prometheus_client.REGISTRY metric name parity across
   docker/alert_rules.yml, docker/alert_rules_ops.yml, and every Grafana dashboard JSON.
2. Zero Grafana dashboard JSONs with the broken outer ``{"dashboard": ...}`` wrapper
   and zero Prometheus alert YAML files left under Grafana's dashboards directory.
3. ISA-18.2 alarm rationalization: zero ``severity: info`` alerts, ``for: 0s`` on
   CriticalDrawdown / KillSwitchActivated, required runbook_url & operator_action
   annotations, 24x7 99.99% multi-window burn-rate SLO rules, loopback Alertmanager.
4. Retired dead Redis container tax & deleted quantflow/data/redis_cache.py.
5. Runtime L6 DefaultMonitoringSink + NullMonitoringSink + ReconciliationEngine +
   KillSwitch + DegradationController + TradingSession metric emission coverage.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest
import yaml
from prometheus_client import REGISTRY

from quantflow.common.config import AppConfig
from quantflow.common.monitoring_sink import NullMonitoringSink
from quantflow.common.pretrade import DegradationTier
from quantflow.execution.degradation import DegradationController
from quantflow.execution.kill_switch import KillSwitch
from quantflow.monitoring import metrics as metrics_mod
from quantflow.monitoring.sink import DefaultMonitoringSink
from quantflow.reconciliation.engine import ReconciliationEngine
from quantflow.reconciliation.models import Discrepancy, DiscrepancySet, DiscrepancyType
from quantflow.trading.session import TradingSession

_REPO_ROOT = Path(__file__).resolve().parents[2]
_DOCKER_DIR = _REPO_ROOT / "docker"
_DASHBOARDS_DIR = _DOCKER_DIR / "grafana" / "provisioning" / "dashboards"

# Matches any quantflow_* metric token or legacy unprefixed metric token
# that used to drift between PromQL and metrics.py.
_METRIC_TOKEN_RE = re.compile(
    r"\b("
    r"quantflow_[a-z0-9_]+"
    r"|reconciliation_[a-z0-9_]+"
    r"|dq_[a-z0-9_]+"
    r"|orders_[a-z0-9_]+"
    r"|order_manager_[a-z0-9_]+"
    r"|gateway_[a-z0-9_]+"
    r"|kill_switch_[a-z0-9_]+"
    r"|alerts_[a-z0-9_]+"
    r")\b"
)


def _registered_prometheus_series_names() -> set[str]:
    """Collect every valid PromQL series name registered in prometheus_client.REGISTRY.

    Includes base family names plus standard Prometheus exposition suffixes
    (``_total``, ``_bucket``, ``_sum``, ``_count``, ``_created``) derived from
    each collector's type so unlabeled Counters/Histograms are matched accurately.
    """
    names: set[str] = set()
    for family in REGISTRY.collect():
        names.add(family.name)
        if family.type == "counter":
            names.add(f"{family.name}_total")
            names.add(f"{family.name}_created")
        elif family.type == "histogram":
            names.add(f"{family.name}_bucket")
            names.add(f"{family.name}_sum")
            names.add(f"{family.name}_count")
            names.add(f"{family.name}_created")
        elif family.type == "summary":
            names.add(f"{family.name}_sum")
            names.add(f"{family.name}_count")
            names.add(f"{family.name}_created")
        for sample in family.samples:
            names.add(sample.name)
    return names


def _extract_promql_expressions() -> list[tuple[str, str]]:
    """Return ``(source_ref, expr)`` for all alert rules and Grafana dashboard panels."""
    exprs: list[tuple[str, str]] = []

    for rule_file in (_DOCKER_DIR / "alert_rules.yml", _DOCKER_DIR / "alert_rules_ops.yml"):
        doc = yaml.safe_load(rule_file.read_text(encoding="utf-8"))
        for group in doc.get("groups", []):
            for rule in group.get("rules", []):
                expr = rule.get("expr")
                if isinstance(expr, str):
                    exprs.append((f"{rule_file.name}:{rule.get('alert', '<unnamed>')}", expr))

    for dash_file in sorted(_DASHBOARDS_DIR.glob("*.json")):
        doc = json.loads(dash_file.read_text(encoding="utf-8"))
        for panel in doc.get("panels", []):
            for target in panel.get("targets", []):
                expr = target.get("expr")
                if isinstance(expr, str):
                    exprs.append((f"{dash_file.name}:{panel.get('title', '<panel>')}", expr))

    return exprs


# ---------------------------------------------------------------------------
# 1. Static PromQL ↔ Live REGISTRY 1:1 Parity Gate
# ---------------------------------------------------------------------------


def test_promql_metrics_match_registry_one_to_one() -> None:
    """Every metric referenced in Prometheus rules & Grafana dashboards exists in REGISTRY."""
    registered = _registered_prometheus_series_names()
    quantflow_families = {f.name for f in REGISTRY.collect() if f.name.startswith("quantflow_")}
    assert len(quantflow_families) >= 34, (
        f"Expected >= 34 canonical quantflow_* metric families, found {len(quantflow_families)}"
    )

    exprs = _extract_promql_expressions()
    assert len(exprs) >= 20

    missing: list[str] = []
    unprefixed: list[str] = []
    for source_ref, expr in exprs:
        tokens = set(_METRIC_TOKEN_RE.findall(expr))
        assert tokens, f"No metric token parsed in {source_ref}: {expr!r}"
        for token in sorted(tokens):
            if not token.startswith("quantflow_"):
                unprefixed.append(f"{source_ref}: {token}")
            elif token not in registered:
                missing.append(f"{source_ref}: {token}")

    assert unprefixed == [], f"Unprefixed legacy metric names in PromQL: {unprefixed}"
    assert missing == [], f"PromQL metrics missing from live REGISTRY: {missing}"


# ---------------------------------------------------------------------------
# 2. Grafana Dashboard Provisioning & Alert Rules Placement
# ---------------------------------------------------------------------------


def test_grafana_dashboards_have_no_outer_wrapper_and_no_misplaced_rules() -> None:
    json_files = sorted(_DASHBOARDS_DIR.glob("*.json"))
    assert len(json_files) >= 3

    for dash_file in json_files:
        doc = json.loads(dash_file.read_text(encoding="utf-8"))
        assert "dashboard" not in doc, (
            f"{dash_file.name} must not wrap dashboard JSON in top-level {{'dashboard': ...}}"
        )
        assert isinstance(doc.get("panels"), list) and len(doc["panels"]) > 0
        assert "title" in doc and "uid" in doc

    misplaced_rules = [p.name for p in _DASHBOARDS_DIR.glob("*.yml") if p.name != "provider.yml"]
    assert misplaced_rules == [], (
        f"Prometheus rule files must live in docker/, not Grafana dashboards/: {misplaced_rules}"
    )


# ---------------------------------------------------------------------------
# 3. ISA-18.2 Alarm Rationalization & 24x7 99.99% SLO Burn-Rate Rules
# ---------------------------------------------------------------------------


def test_isa18_2_alarm_rationalization_and_alertmanager_wiring() -> None:
    rules_by_name: dict[str, dict[str, object]] = {}
    for rule_file in (_DOCKER_DIR / "alert_rules.yml", _DOCKER_DIR / "alert_rules_ops.yml"):
        doc = yaml.safe_load(rule_file.read_text(encoding="utf-8"))
        for group in doc.get("groups", []):
            for rule in group.get("rules", []):
                name = str(rule["alert"])
                rules_by_name[name] = rule
                severity = str(rule.get("labels", {}).get("severity", ""))
                assert severity != "info", (
                    f"ISA-18.2 violation: alert {name} has severity='info' (demote to Journal)"
                )
                assert severity in {"warning", "critical"}, f"Unexpected severity on {name}"
                annotations = rule.get("annotations", {})
                assert annotations.get("summary"), f"{name} missing summary annotation"
                assert annotations.get("description"), f"{name} missing description annotation"
                assert annotations.get("runbook_url"), f"{name} missing runbook_url annotation"
                assert annotations.get("operator_action"), (
                    f"{name} missing operator_action annotation"
                )

    assert "NoSignalsGenerated" not in rules_by_name
    assert rules_by_name["CriticalDrawdown"]["for"] == "0s"
    assert rules_by_name["KillSwitchActivated"]["for"] == "0s"
    assert "GatewayAvailabilityFastBurn" in rules_by_name
    assert "GatewayAvailabilitySlowBurn" in rules_by_name
    assert "SessionAvailabilityFastBurn" in rules_by_name

    prom_cfg = yaml.safe_load((_DOCKER_DIR / "prometheus.yml").read_text(encoding="utf-8"))
    assert set(prom_cfg.get("rule_files", [])) >= {"alert_rules.yml", "alert_rules_ops.yml"}
    am_targets = [
        t
        for am in prom_cfg.get("alerting", {}).get("alertmanagers", [])
        for sc in am.get("static_configs", [])
        for t in sc.get("targets", [])
    ]
    assert "alertmanager:9093" in am_targets

    am_cfg = yaml.safe_load((_DOCKER_DIR / "alertmanager.yml").read_text(encoding="utf-8"))
    assert am_cfg["route"]["receiver"]
    assert len(am_cfg.get("inhibit_rules", [])) >= 1


# ---------------------------------------------------------------------------
# 4. Dead Redis Tax Retired
# ---------------------------------------------------------------------------


def test_dead_redis_module_compose_and_dependency_retired() -> None:
    assert not (_REPO_ROOT / "quantflow" / "data" / "redis_cache.py").exists()
    compose = yaml.safe_load((_DOCKER_DIR / "docker-compose.yaml").read_text(encoding="utf-8"))
    assert "redis" not in compose.get("services", {})
    assert "redis-data" not in compose.get("volumes", {})
    assert "depends_on" not in compose["services"]["quantflow"]

    pyproject_text = (_REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert '"redis>=' not in pyproject_text


# ---------------------------------------------------------------------------
# 5. Runtime L6 Sink & L5/L7 Wiring Coverage
# ---------------------------------------------------------------------------


def test_null_and_default_sink_new_w1_pr5_methods() -> None:
    null_sink = NullMonitoringSink()
    null_sink.record_reconciliation_run(
        drift_bps=0.0, orphan_symbols=[], timestamp_seconds=1.0, ok=True
    )
    null_sink.record_kill_switch_active(True)
    null_sink.record_degradation_tier(2)
    null_sink.record_session_health(mode="paper", strategy_id="s1", up=True)

    sink = DefaultMonitoringSink()
    sink.record_reconciliation_run(
        drift_bps=42.5,
        orphan_symbols=["BTC/USDT"],
        timestamp_seconds=1_700_000_000.0,
        ok=False,
    )
    assert metrics_mod.RECONCILIATION_DRIFT_BPS._value.get() == pytest.approx(42.5)
    assert metrics_mod.RECONCILIATION_LAST_RUN_TIMESTAMP._value.get() == pytest.approx(
        1_700_000_000.0
    )
    assert metrics_mod.RECONCILIATION_LAST_RUN_OK._value.get() == 0.0

    sink.record_reconciliation_run(
        drift_bps=0.0,
        orphan_symbols=[],
        timestamp_seconds=1_700_000_060.0,
        ok=True,
    )
    assert metrics_mod.RECONCILIATION_LAST_RUN_OK._value.get() == 1.0

    sink.record_kill_switch_active(True)
    assert metrics_mod.KILL_SWITCH_ACTIVE._value.get() == 1.0
    sink.record_kill_switch_active(False)
    assert metrics_mod.KILL_SWITCH_ACTIVE._value.get() == 0.0

    sink.record_degradation_tier(3)
    assert metrics_mod.DEGRADATION_TIER._value.get() == 3.0

    sink.record_session_health(
        mode="paper",
        strategy_id="parity",
        up=True,
        bars_processed=5,
        last_bar_age_seconds=1.5,
        open_orders=2,
    )
    assert (
        metrics_mod.SESSION_OPEN_ORDERS.labels(mode="paper", strategy_id="parity")._value.get()
        == 2.0
    )


@pytest.mark.asyncio
async def test_l5_l7_components_emit_w1_pr5_metrics() -> None:
    sink = DefaultMonitoringSink()

    # DegradationController emits TIER gauge
    deg = DegradationController(monitoring_sink=sink)
    deg.set_condition("ws_reconnect", DegradationTier.TIER_2_CANCEL_ONLY, reason="reconnect")
    assert metrics_mod.DEGRADATION_TIER._value.get() == 2.0
    deg.clear_condition("ws_reconnect")
    assert metrics_mod.DEGRADATION_TIER._value.get() == 0.0

    # KillSwitch emits active=1 on activate and active=0 on deactivate
    gw = MagicMock()
    gw.cancel_all_orders = AsyncMock(return_value=[])
    gw.query_positions = AsyncMock(return_value=[])
    ks = KillSwitch(gw, monitoring_sink=sink)
    await ks.activate("w1_pr5_test")
    assert metrics_mod.KILL_SWITCH_ACTIVE._value.get() == 1.0
    ks.deactivate()
    assert metrics_mod.KILL_SWITCH_ACTIVE._value.get() == 0.0

    # ReconciliationEngine emits drift/orphan/ok metrics on both clean & drift & error runs
    portfolio = MagicMock()
    portfolio.cash = 10_000.0
    portfolio.positions = {}
    gw_rec = MagicMock()
    gw_rec.query_positions = AsyncMock(return_value=[])
    gw_rec.query_open_orders = AsyncMock(return_value=[])
    recon = ReconciliationEngine(portfolio_manager=portfolio, gateway=gw_rec, monitoring_sink=sink)
    rep_ok = await recon.run_daily_reconciliation()
    assert rep_ok.status == "completed"
    assert metrics_mod.RECONCILIATION_LAST_RUN_OK._value.get() == 1.0

    # Drift + orphan recording branch
    recon._compare_snapshots = AsyncMock(  # type: ignore[method-assign]
        return_value=DiscrepancySet(
            items=[
                Discrepancy(
                    type=DiscrepancyType.POSITION_MISMATCH,
                    symbol="BTC/USDT",
                    local_value=1.0,
                    exchange_value=1.05,
                    details={"drift_bps": 500.0},
                ),
                Discrepancy(
                    type=DiscrepancyType.ORPHAN_ORDER_EXCHANGE,
                    symbol="ETH/USDT",
                    local_value=None,
                    exchange_value=0.5,
                    details={"order_id": "ord-1"},
                ),
            ]
        )
    )
    await recon.run_daily_reconciliation()
    assert metrics_mod.RECONCILIATION_DRIFT_BPS._value.get() == pytest.approx(500.0)
    assert metrics_mod.RECONCILIATION_LAST_RUN_OK._value.get() == 0.0

    # Error path marks reconciliation_last_run_ok=0 and returns failed report
    gw_rec.query_positions = AsyncMock(side_effect=RuntimeError("exchange down"))
    rep_err = await recon.run_daily_reconciliation()
    assert rep_err.status == "failed"
    assert metrics_mod.RECONCILIATION_LAST_RUN_OK._value.get() == 0.0

    # TradingSession check_health pushes session_health both before & after a bar
    session = TradingSession(AppConfig(), [], monitoring_sink=sink)
    session.check_health()
    session._record_bar_latency("BTC/USDT", 0.0)
    session.check_health()
    assert (
        metrics_mod.SESSION_BARS_PROCESSED.labels(mode="paper", strategy_id="default")._value.get()
        >= 1.0
    )
