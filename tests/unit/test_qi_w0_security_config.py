"""Behavioral tests for QI-W0 Layer-0 security, strict config, audit & guard contracts."""

from __future__ import annotations

import copy
import gc
from pathlib import Path

import pytest
from pydantic import ValidationError

from quantflow.common.audit import HashChainedAuditSink
from quantflow.common.config import (
    _OPERATIONAL_ENV_VARS,
    AppConfig,
    ExchangeHealthConfig,
    ExecutionConfig,
    HardRiskLimitsConfig,
    ReconciliationConfig,
    RiskConfig,
    StateConfig,
    _StrictModel,
    load_config,
)
from quantflow.common.pretrade import HardRiskLimits, PreTradeCheckRequest
from quantflow.common.redaction import REDACTED_PLACEHOLDER, SECRET_ENV_NAMES, redact_secrets
from quantflow.execution.pretrade_guard import GatewayPreTradeGuard


def _valid_live_config() -> AppConfig:
    return AppConfig(
        execution=ExecutionConfig(mode="live"),
        risk=RiskConfig(
            kill_switch_enabled=True,
            hard_limits=HardRiskLimitsConfig(enabled=True),
            exchange_health=ExchangeHealthConfig(enabled=True),
        ),
        reconciliation=ReconciliationConfig(enabled=True),
        state=StateConfig(
            enabled=True,
            wal_path="./data/oms_wal.sqlite",
            audit_log_path="./data/audit/decisions.jsonl",
        ),
    )


def test_w0_01_strict_model_validate_assignment_and_rollback() -> None:
    """Post-load mutation violating live safety raises and rolls back cleanly."""
    assert _StrictModel.model_config.get("validate_assignment") is True
    cfg = AppConfig()
    with pytest.raises(ValueError, match="Live mode requires"):
        cfg.execution.mode = "live"
    assert cfg.execution.mode == "paper"

    live_cfg = _valid_live_config()
    with pytest.raises(ValueError, match=r"hard_limits\.enabled"):
        live_cfg.risk.hard_limits.enabled = False
    assert live_cfg.risk.hard_limits.enabled is True

    # Deepcopy remains safe and detached submodel after parent GC does not crash.
    cloned = copy.deepcopy(cfg)
    assert cloned.execution.mode == "paper"
    detached = AppConfig().execution
    gc.collect()
    detached.mode = "live"
    assert detached.mode == "live"


def test_w0_02_03_04_live_safety_requires_hard_limits_exchange_health_and_audit() -> None:
    """Live mode rejects disabled hard_limits, disabled exchange_health, or empty audit_log_path."""
    with pytest.raises(ValidationError, match=r"hard_limits\.enabled"):
        AppConfig(
            execution=ExecutionConfig(mode="live"),
            risk=RiskConfig(
                kill_switch_enabled=True,
                hard_limits=HardRiskLimitsConfig(enabled=False),
                exchange_health=ExchangeHealthConfig(enabled=True),
            ),
            reconciliation=ReconciliationConfig(enabled=True),
            state=StateConfig(enabled=True),
        )
    with pytest.raises(ValidationError, match=r"exchange_health\.enabled"):
        AppConfig(
            execution=ExecutionConfig(mode="live"),
            risk=RiskConfig(
                kill_switch_enabled=True,
                hard_limits=HardRiskLimitsConfig(enabled=True),
                exchange_health=ExchangeHealthConfig(enabled=False),
            ),
            reconciliation=ReconciliationConfig(enabled=True),
            state=StateConfig(enabled=True),
        )
    with pytest.raises(ValidationError, match=r"audit_log_path"):
        AppConfig(
            execution=ExecutionConfig(mode="live"),
            risk=RiskConfig(
                kill_switch_enabled=True,
                hard_limits=HardRiskLimitsConfig(enabled=True),
                exchange_health=ExchangeHealthConfig(enabled=True),
            ),
            reconciliation=ReconciliationConfig(enabled=True),
            state=StateConfig(enabled=True, audit_log_path="   "),
        )


def test_w0_05_06_artifact_hmac_key_operational_and_redacted(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """QUANTFLOW_ARTIFACT_HMAC_KEY is accepted by load_config() and scrubbed by redact_secrets()."""
    secret = "qf-w0-artifact-hmac-secret-xyz"
    monkeypatch.setenv("QUANTFLOW_ARTIFACT_HMAC_KEY", secret)
    assert "QUANTFLOW_ARTIFACT_HMAC_KEY" in _OPERATIONAL_ENV_VARS
    assert "RECONCILIATION_SECRET_KEY" not in _OPERATIONAL_ENV_VARS
    assert "QUANTFLOW_ARTIFACT_HMAC_KEY" in SECRET_ENV_NAMES
    assert "RECONCILIATION_SECRET_KEY" not in SECRET_ENV_NAMES

    cfg = load_config()
    assert cfg.execution.mode == "paper"
    redacted = redact_secrets(f"sign failed with {secret}")
    assert secret not in redacted
    assert REDACTED_PLACEHOLDER in redacted


def test_w0_07_audit_sink_resume_fail_closed_on_tamper(tmp_path: Path) -> None:
    """HashChainedAuditSink._resume_from_disk rejects tampered JSONL fail-closed."""
    p = tmp_path / "audit.jsonl"
    sink = HashChainedAuditSink(p, hmac_secret="")
    sink.record(decision="ALLOW", reason="ok", symbol="BTC/USDT")
    p.write_text(p.read_text(encoding="utf-8").replace("ALLOW", "TAMPERED"), encoding="utf-8")
    with pytest.raises(ValueError, match="Audit log chain verification failed"):
        HashChainedAuditSink(p, hmac_secret="")


def test_w0_08_reduce_only_enforces_price_sanity_and_collar() -> None:
    """reduce_only orders still must pass finite price and price collar checks."""
    guard = GatewayPreTradeGuard(HardRiskLimits(enabled=True, price_collar_pct=0.05))
    bad_collar = guard.check(
        PreTradeCheckRequest(
            symbol="BTC/USDT",
            side="sell",
            quantity=1.0,
            price=1.0,
            reference_price=100_000.0,
            reduce_only=True,
        )
    )
    assert bad_collar.allowed is False
    assert bad_collar.code == "price_collar_breach"

    bad_price = guard.check(
        PreTradeCheckRequest(
            symbol="BTC/USDT",
            side="sell",
            quantity=1.0,
            price=0.0,
            reference_price=None,
            reduce_only=True,
        )
    )
    assert bad_price.allowed is False
    assert bad_price.code == "invalid_price"

    valid_close = guard.check(
        PreTradeCheckRequest(
            symbol="BTC/USDT",
            side="sell",
            quantity=1.0,
            price=99_000.0,
            reference_price=100_000.0,
            reduce_only=True,
            current_gross_notional=1_000_000.0,
            current_daily_pnl_pct=-0.50,
            current_drawdown_pct=-0.50,
        )
    )
    assert valid_close.allowed is True
    assert valid_close.code == "ok_reduce_only"
