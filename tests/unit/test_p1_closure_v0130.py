"""P1 closure & v0.13.0 production-wiring tests covering every new governance path."""

from __future__ import annotations

import asyncio
import copy
import json
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pandas as pd
import pytest
from aiohttp.test_utils import TestClient, TestServer
from pydantic import ValidationError
from typer.testing import CliRunner

from quantflow.cli.main import app as cli_app
from quantflow.common.clock import FrozenClock
from quantflow.common.config import AppConfig, RiskConfig, load_config
from quantflow.common.event_bus import EventBus
from quantflow.common.ml_governance import (
    EsmaRecalibrationBudget,
    EsmaRecalibrationGuard,
    RecalibrationRecord,
    RecalibrationVerdict,
)
from quantflow.common.models import Bar, Direction, Position, Signal
from quantflow.common.portfolio_governance import (
    CVaRRepairResult,
    LinearCVaRConstraintRepairer,
    PendingReservation,
    PendingReservationLedger,
)
from quantflow.common.promotion_governance import (
    BlueGreenHandoverPlan,
    DualHumanApproval,
    HumanApprovalSignature,
    HysteresisRollbackPolicy,
    build_sleeve_registry_from_inventory,
    load_algorithm_inventory,
    sign_human_approval,
)
from quantflow.common.sre_governance import pending_quarterly_drill_receipt
from quantflow.execution.exchange_health import ExchangeHealthMonitor
from quantflow.execution.gateway_base import GatewayBase, GatewayError, OpenOrder
from quantflow.execution.okx_gateway import OKXGateway
from quantflow.execution.paper_gateway import PaperGateway
from quantflow.indicators.meta_features import OpenInterestFeatures
from quantflow.signal.book_risk_budget import BookRiskBudget
from quantflow.signal.portfolio import PendingView, PortfolioManager
from quantflow.signal.risk_engine import RiskEngine
from quantflow.strategy.base import StrategyBase
from quantflow.strategy.model_registry import STATUS_PAPER, ModelRegistry
from quantflow.strategy.research.backtest import BacktestEngine
from quantflow.strategy.validation import gate as gate_module
from quantflow.strategy.validation.gate import _infer_bar_hours, validation_gate
from quantflow.strategy.validation.paper_readiness import PaperReadinessConfig
from quantflow.strategy.validation.promotion_fsm import (
    PromotionGateFSM,
    PromotionStage,
)
from quantflow.trading.session import TradingSession
from quantflow.web.app import create_app
from quantflow.web.history import StationHistoryStore
from quantflow.web.schemas import HumanOverrideRequest
from quantflow.web.service import StationService
from quantflow.web.session_manager import SessionStartRequest, StationSessionManager


class _DummyStrategy(StrategyBase):
    def __init__(self, name: str = "trend_following") -> None:
        super().__init__(name=name)

    def on_bar(self, ctx: Any, bar: Any) -> None:
        return None

    def generate_signals(self, df: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
        zeros = pd.Series(False, index=df.index)
        return zeros, zeros


def _signed_dual_approval(
    *,
    model_id: str = "m1",
    notional_cap_usd: float = 1000.0,
    hmac_key: str = "unit-test-hmac-secret",
) -> DualHumanApproval:
    p = sign_human_approval(
        model_id=model_id,
        notional_cap_usd=notional_cap_usd,
        approver_id="alice",
        role="risk_officer",
        signed_at_utc="2026-12-26T00:00:00Z",
        hmac_key=hmac_key,
    )
    s = sign_human_approval(
        model_id=model_id,
        notional_cap_usd=notional_cap_usd,
        approver_id="bob",
        role="trading_lead",
        signed_at_utc="2026-12-26T00:05:00Z",
        hmac_key=hmac_key,
    )
    return DualHumanApproval(
        model_id=model_id,
        notional_cap_usd=notional_cap_usd,
        primary=p,
        secondary=s,
    )


def test_app_config_deepcopy_and_model_copy_rebind_parent_refs() -> None:
    cfg = AppConfig()
    cfg.risk.kill_switch_enabled = False

    deep_copied = copy.deepcopy(cfg)
    assert deep_copied is not cfg
    assert deep_copied.execution._parent_app_ref is not None
    assert deep_copied.execution._parent_app_ref.get() is deep_copied
    with pytest.raises(ValueError, match="kill_switch_enabled"):
        deep_copied.execution.mode = "live"
    assert cfg.execution.mode == "paper"

    mc_deep = cfg.model_copy(deep=True)
    assert mc_deep.execution._parent_app_ref is not None
    assert mc_deep.execution._parent_app_ref.get() is mc_deep
    with pytest.raises(ValueError, match="kill_switch_enabled"):
        mc_deep.execution.mode = "live"

    mc_shallow = cfg.model_copy(deep=False)
    assert mc_shallow.execution.mode == "paper"


def test_esma_recalibration_guard_halts_future_timestamps() -> None:
    guard = EsmaRecalibrationGuard(EsmaRecalibrationBudget())
    now_ms = 1_700_000_000_000
    future_rec = RecalibrationRecord(
        model_id="m1",
        timestamp_ms=now_ms + 60_000,
        psi_delta_vs_baseline=0.01,
        param_l2_delta_vs_baseline=0.01,
        operator_id="ops",
    )
    verdict, detail = guard.evaluate((future_rec,), now_ms=now_ms)
    assert verdict == RecalibrationVerdict.HALT_RECALIBRATION
    assert detail == "future_recalibration_timestamp"


def test_pending_reservation_ledger_full_lifecycle_and_signed_queries() -> None:
    ledger = PendingReservationLedger()
    bad_dir = PendingReservation("o0", "BTC/USDT", "trend", "beta", 100.0, 1000, direction=0)
    with pytest.raises(ValueError, match="direction"):
        ledger.reserve(bad_dir)

    e1 = PendingReservation("o1", "BTC/USDT", "trend", "beta", 500.0, 1000, direction=1)
    e2 = PendingReservation("o2", "ETH/USDT", "mr", "overlay", 300.0, 1001, direction=-1)
    ledger.reserve(e1)
    ledger.reserve(e2)
    with pytest.raises(ValueError, match="Duplicate"):
        ledger.reserve(e1)

    assert ledger.order_ids() == frozenset({"o1", "o2"})
    assert len(ledger.entries()) == 2
    assert ledger.signed_sleeve_notional("beta") == pytest.approx(500.0)
    assert ledger.signed_sleeve_notional("overlay") == pytest.approx(-300.0)
    assert ledger.signed_symbol_notional("BTC/USDT") == pytest.approx(500.0)
    assert ledger.signed_symbol_notional("ETH/USDT") == pytest.approx(-300.0)
    assert ledger.signed_total_notional() == pytest.approx(200.0)

    # rekey edge cases + valid move
    assert ledger.rekey("o1", "") is None
    assert ledger.rekey("o1", "o1") is None
    assert ledger.rekey("missing", "o9") is None
    moved = ledger.rekey("o1", "ex-1")
    assert moved is not None
    assert moved.order_id == "ex-1"
    assert moved.direction == 1
    assert "ex-1" in ledger.order_ids() and "o1" not in ledger.order_ids()

    # partial_update edge cases + update + release on <= 0
    assert ledger.partial_update("missing", 50.0) is None
    updated = ledger.partial_update("ex-1", 200.0)
    assert updated is not None and updated.notional_usd == pytest.approx(200.0)
    popped = ledger.partial_update("ex-1", 0.0)
    assert popped is not None and popped.order_id == "ex-1"
    assert "ex-1" not in ledger.order_ids()

    assert ledger.clear() == 1
    assert ledger.total_notional() == 0.0


def test_dual_human_approval_validation_and_inventory_edge_cases(tmp_path: Path) -> None:
    hmac_key = "k-secret"
    valid = _signed_dual_approval(hmac_key=hmac_key)
    assert valid.verify(hmac_key) == []
    as_dict = valid.to_dict()
    assert as_dict["model_id"] == "m1"
    assert as_dict["primary"]["role"] == "risk_officer"

    # Bad model_id, same role, empty/pipe fields
    bad_model = DualHumanApproval(
        model_id="bad|id",
        notional_cap_usd=100.0,
        primary=HumanApprovalSignature("a", "risk", "00", "2026-12-26T00:00:00Z"),
        secondary=HumanApprovalSignature("b", "RISK", "00", "2026-12-26T00:01:00Z"),
    )
    errs = bad_model.verify(hmac_key)
    assert any("model_id" in e for e in errs)
    assert any("distinct approver roles" in e for e in errs)

    blank_and_pipe = DualHumanApproval(
        model_id="m2",
        notional_cap_usd=100.0,
        primary=HumanApprovalSignature("", "risk", "00", "2026-12-26T00:00:00Z"),
        secondary=HumanApprovalSignature("b|2", "lead", "00", "2026-12-26T00:01:00Z"),
    )
    errs2 = blank_and_pipe.verify(hmac_key)
    assert any("must be non-empty" in e for e in errs2)
    assert any("must not contain '|'" in e for e in errs2)

    # load_algorithm_inventory missing / invalid / mixed
    assert load_algorithm_inventory(tmp_path / "does_not_exist.yaml") == ()
    bad_yaml = tmp_path / "bad.yaml"
    bad_yaml.write_text("- not-a-dict\n", encoding="utf-8")
    assert load_algorithm_inventory(bad_yaml) == ()

    mixed_yaml = tmp_path / "mixed.yaml"
    mixed_yaml.write_text(
        "algorithms:\n"
        "  - not_a_dict\n"
        "  - algo_id: '   '\n"
        "  - algo_id: custom_alpha\n"
        "    owner: quant\n"
        "    operator: ops\n"
        "    venue: okx\n"
        "    strategy_version: '1.0'\n"
        "    max_notional_usd: 5000\n"
        "    status: shadow\n"
        "    sleeve_id: custom_sleeve\n",
        encoding="utf-8",
    )
    loaded = load_algorithm_inventory(mixed_yaml)
    assert len(loaded) == 1
    assert loaded[0].sleeve_id == "custom_sleeve"

    reg = build_sleeve_registry_from_inventory(loaded)
    resolved = reg.resolve("custom_alpha")
    assert resolved is not None
    assert resolved.sleeve_id == "custom_sleeve"
    assert reg.has_policy("custom_sleeve") is True


@pytest.mark.asyncio
async def test_gateway_fetch_time_and_exchange_health_none_probe() -> None:
    # PaperGateway fetch_time uses clock; OKXGateway fetch_time handles all branches
    clock = FrozenClock(now_ms=1_700_000_000_000)
    paper = PaperGateway(clock=clock)
    assert await paper.fetch_time() == 1_700_000_000_000

    # ExchangeHealthMonitor treats void probe returning None as healthy and False as failure
    now = [100.0]
    health = ExchangeHealthMonitor(
        window_seconds=60.0,
        error_rate_threshold=0.2,
        min_samples=2,
        cooldown_seconds=10.0,
        clock=lambda: now[0],
    )
    health.record_api_error("e1")
    health.record_api_error("e2")
    assert health.circuit_open() is True
    now[0] = 115.0
    assert health.is_half_open is True

    async def _none_probe() -> None:
        return None

    assert await health.probe_half_open(_none_probe) is True
    assert health.snapshot()["recovery_streak"] == 1

    async def _false_probe() -> bool:
        return False

    assert await health.probe_half_open(_false_probe) is False
    assert health.circuit_open() is True
    assert health.is_half_open is False

    # OKXGateway fetch_time branches without touching health_monitor
    gw = OKXGateway(health_monitor=health)
    with pytest.raises(GatewayError, match="not connected"):
        await gw.fetch_time()

    class _FakeEx:
        def __init__(self, behavior: Any) -> None:
            self._behavior = behavior

        async def fetch_time(self) -> Any:
            if callable(self._behavior):
                return await self._behavior()
            return self._behavior

    gw._connected = True

    # 1) timeout
    async def _slow() -> int:
        raise TimeoutError()

    gw._exchange = _FakeEx(_slow)
    with pytest.raises(GatewayError, match="timed out"):
        await gw.fetch_time()

    # 2) generic error
    async def _boom() -> int:
        raise RuntimeError("boom")

    gw._exchange = _FakeEx(_boom)
    with pytest.raises(GatewayError, match="failed"):
        await gw.fetch_time()

    # 3) bool / non-numeric / non-finite / <= 0 -> None
    for bad_val in (True, "not-a-number", float("nan"), -5.0, 0.0):
        gw._exchange = _FakeEx(bad_val)
        assert await gw.fetch_time() is None

    # 4) seconds vs milliseconds
    gw._exchange = _FakeEx(1_700_000_000.5)
    assert await gw.fetch_time() == 1_700_000_000_500
    gw._exchange = _FakeEx(1_700_000_000_123)
    assert await gw.fetch_time() == 1_700_000_000_123

    # Verify GatewayBase concrete default returns None via a minimal subclass
    class _MinimalGw(GatewayBase):
        async def connect(self, config: dict[str, Any] | None = None) -> None:
            return None

        async def disconnect(self) -> None:
            return None

        async def send_order(self, order: Any) -> str:
            return "id"

        async def cancel_order(self, order_id: str, symbol: str) -> bool:
            return True

        async def query_order(self, order_id: str, symbol: str) -> dict[str, Any]:
            return {}

        async def query_open_orders(self, symbol: str) -> list[OpenOrder]:
            return []

        async def query_balance(self) -> dict[str, Any]:
            return {}

        async def query_positions(self) -> list[Position]:
            return []

        @property
        def is_connected(self) -> bool:
            return True

    assert await _MinimalGw().fetch_time() is None


def test_portfolio_and_risk_engine_dedup_signed_pending_and_sweep() -> None:
    clock = FrozenClock(now_ms=10_000)
    ledger = PendingReservationLedger()
    registry = build_sleeve_registry_from_inventory()
    pm = PortfolioManager(
        initial_capital=10_000.0,
        clock=clock,
        reservation_ledger=ledger,
        sleeve_registry=registry,
    )
    pm.reserve("o1", "BTC/USDT", 1000.0, "trend_following", direction=1)
    pm.reserve("o2", "ETH/USDT", 400.0, "mean_reversion", direction=-1)

    # partial_confirm down to <= POSITION_EPSILON removes from both portfolio & ledger
    pm.partial_confirm("o1", 1000.0)
    assert "o1" not in ledger.order_ids()

    # sweep_stale_pending clears both portfolio & ledger
    clock.advance(200.0)
    swept = pm.sweep_stale_pending(max_age_ms=120_000)
    assert swept == ["o2"]
    assert "o2" not in ledger.order_ids()

    # Dedup between PendingView and PendingReservationLedger in RiskEngine
    pm.reserve("o3", "BTC/USDT", 1000.0, "trend_following", direction=1)
    # Extra external entry only in ledger (short)
    ledger.reserve(
        PendingReservation("o4", "BTC/USDT", "mean_reversion", "overlay", 500.0, 210_000, -1)
    )
    budget = BookRiskBudget(
        book_gross_limit=0.50,
        book_net_limit=0.50,
        kill_drawdown=0.20,
        factor_sleeve_limits={"beta": 0.50, "overlay": 0.50},
    )
    re = RiskEngine(
        RiskConfig(),
        book_risk_budget=budget,
        sleeve_registry=registry,
        reservation_ledger=ledger,
    )
    sig = Signal(
        symbol="BTC/USDT",
        direction=Direction.LONG,
        strength=0.10,
        price=50_000.0,
        strategy_id="trend_following",
    )
    # PendingView has o3 (1000); ledger has o3 (deduped!) + o4 (-500).
    # Total gross = 1000 + 500 = 1500; net = +1000 - 500 = +500; proposed = +1000 -> total gross 2500 <= 5000 PASS
    decision = re._check_book_risk_budget(
        sig,
        pm.portfolio,
        pm.pending_view(),
    )
    assert decision.passed is True

    # Also check legacy PendingView without signed_total falls back cleanly
    legacy_pv = PendingView(total=100.0, by_symbol={"BTC/USDT": 100.0}, by_strategy={})
    decision2 = re._check_book_risk_budget(
        sig,
        pm.portfolio,
        legacy_pv,
    )
    assert decision2.passed is True


def test_validation_gate_bar_hours_and_symmetric_funding_drag(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # 1) _infer_bar_hours: 1h index, duplicate timestamps fallback, RangeIndex fallback
    idx_1h = pd.date_range("2025-01-01", periods=10, freq="1h")
    assert _infer_bar_hours(idx_1h, 8760) == pytest.approx(1.0)
    dup_idx = pd.DatetimeIndex([pd.Timestamp("2025-01-01")] * 4)
    assert _infer_bar_hours(dup_idx, 365) == pytest.approx(24.0)
    assert _infer_bar_hours(pd.RangeIndex(10), 252) == pytest.approx(8760.0 / 252.0)

    # 2) BacktestEngine symmetric funding_abs_drag_per_bar hurts BOTH long and short
    idx = pd.date_range("2025-01-01", periods=20, freq="1h")
    flat = pd.Series(np.full(20, 100.0), index=idx)
    e_long = pd.Series([True] + [False] * 19, index=idx)
    x_long = pd.Series([False] * 18 + [True, False], index=idx)
    bt_long_zero = BacktestEngine().run_backtest(
        flat, e_long, x_long, fee=0.0, slippage=0.0, funding_abs_drag_per_bar=0.0
    )
    bt_long_drag = BacktestEngine().run_backtest(
        flat, e_long, x_long, fee=0.0, slippage=0.0, funding_abs_drag_per_bar=0.001
    )
    assert bt_long_drag.equity_curve.iloc[-1] < bt_long_zero.equity_curve.iloc[-1]

    bt_short_zero = BacktestEngine().run_backtest(
        flat,
        e_long,
        x_long,
        direction=-1,
        fee=0.0,
        slippage=0.0,
        funding_abs_drag_per_bar=0.0,
    )
    bt_short_drag = BacktestEngine().run_backtest(
        flat,
        e_long,
        x_long,
        direction=-1,
        fee=0.0,
        slippage=0.0,
        funding_abs_drag_per_bar=0.001,
    )
    assert bt_short_drag.equity_curve.iloc[-1] < bt_short_zero.equity_curve.iloc[-1]

    # 3) validation_gate passes bar_hours/8 normalized funding drag on 1h bars
    captured: dict[str, float] = {}
    orig_run = BacktestEngine.run_backtest

    def _spy_run(self: BacktestEngine, *args: Any, **kwargs: Any) -> Any:
        captured["drag"] = float(kwargs.get("funding_abs_drag_per_bar", -1.0))
        return orig_run(self, *args, **kwargs)

    monkeypatch.setattr(BacktestEngine, "run_backtest", _spy_run)
    monkeypatch.setattr(
        gate_module,
        "cpcv_backtest",
        lambda *a, **kw: {
            "passed": True,
            "pbo": 0.1,
            "path_results": [{"oos_sharpe": 2.0, "oos_win_rate": 0.6}],
        },
    )
    monkeypatch.setattr(
        gate_module, "deflated_sharpe_ratio", lambda **kw: {"passed": False, "dsr": 0.5, **kw}
    )
    validation_gate(
        flat,
        pd.Series(False, index=idx),
        pd.Series(False, index=idx),
        assumed_abs_funding_per_8h=0.0008,
    )
    assert captured["drag"] == pytest.approx(0.0001)


def test_promotion_fsm_and_model_registry_dual_approval_and_esma_guard(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fsm = PromotionGateFSM()
    hmac_key = "promo-secret"
    good_dual = _signed_dual_approval(model_id="m1", hmac_key=hmac_key)

    # 1) Mismatched expected_model_id + invalid signature
    res_mismatch = fsm.evaluate_stage_2_to_3(
        paper_readiness_passed=True,
        human_approval=good_dual,
        approval_hmac_key="wrong-key",
        expected_model_id="other_model",
    )
    assert res_mismatch.allowed is False
    assert any("does not match expected_model_id" in r for r in res_mismatch.reasons)
    assert any("cryptographic signature invalid" in r for r in res_mismatch.reasons)

    # 2) ESMA guard HALT_RECALIBRATION blocks even with valid dual approval
    now_ms = int(datetime.now(UTC).timestamp() * 1000)
    halt_rec = RecalibrationRecord("m1", now_ms + 60_000, 0.01, 0.01, "ops")
    res_halt = fsm.evaluate_stage_2_to_3(
        paper_readiness_passed=True,
        human_approval=good_dual,
        approval_hmac_key=hmac_key,
        expected_model_id="m1",
        recalibration_records=(halt_rec,),
    )
    assert res_halt.allowed is False
    assert any("ESMA recalibration guard halt" in r for r in res_halt.reasons)

    # 3) ESMA guard REQUIRE_DUAL_REVIEW blocks when dual_approval not verified, passes when verified
    warn_rec = RecalibrationRecord("m1", now_ms - 1000, 0.30, 0.05, "ops")
    res_need_dual = fsm.evaluate_stage_2_to_3(
        paper_readiness_passed=True,
        require_human_approval=False,
        human_approval=None,
        recalibration_records=(warn_rec,),
        recalibration_now_ms=now_ms,
    )
    assert res_need_dual.allowed is False
    assert any("requires verified dual review" in r for r in res_need_dual.reasons)

    res_ok_dual = fsm.evaluate_stage_2_to_3(
        paper_readiness_passed=True,
        human_approval=good_dual,
        approval_hmac_key=hmac_key,
        expected_model_id="m1",
        recalibration_records=(warn_rec,),
        recalibration_now_ms=now_ms,
    )
    assert res_ok_dual.allowed is True
    assert res_ok_dual.to_stage == PromotionStage.STAGE_3_CANARY_LIVE

    # 4) ESMA ALLOW path via ModelRegistry.promote_to_live using env HMAC key
    allow_rec = RecalibrationRecord("m1", now_ms - 1000, 0.05, 0.02, "ops")
    monkeypatch.setenv("QUANTFLOW_APPROVAL_HMAC_KEY", hmac_key)
    reg_dir = tmp_path / "reg"
    reg = ModelRegistry(
        reg_dir,
        paper_readiness=PaperReadinessConfig(enabled=False),
    )
    (reg_dir / "m1.json").write_text(
        json.dumps(
            {
                "model_id": "m1",
                "status": STATUS_PAPER,
                "promotion_stage": PromotionStage.STAGE_2_SHADOW.value,
            }
        ),
        encoding="utf-8",
    )
    promoted = reg.promote_to_live(
        "m1",
        human_approval=good_dual,
        recalibration_records=(allow_rec,),
        recalibration_now_ms=now_ms,
    )
    assert promoted["promotion_stage"] == PromotionStage.STAGE_3_CANARY_LIVE.value
    assert promoted["human_approval"]["model_id"] == "m1"


@pytest.mark.asyncio
async def test_trading_session_cvar_repair_and_canary_rollback_governance() -> None:
    clock = FrozenClock(now_ms=1_700_000_000_000)
    cfg = load_config("quantflow/config/default.yaml")

    class _StubRegistry:
        def __init__(self) -> None:
            self.calls: list[dict[str, Any]] = []

        def retire_on_rollback(
            self,
            model_id: str,
            *,
            error_budget_exhausted: bool = False,
            drift_action: str | None = None,
            override_governance_state: str = "NORMAL",
        ) -> dict[str, Any]:
            rec = {
                "model_id": model_id,
                "rolled_back": bool(error_budget_exhausted),
                "drift_action": drift_action,
                "override_governance_state": override_governance_state,
            }
            self.calls.append(rec)
            return rec

    reg = _StubRegistry()

    class _StubRepairer:
        def __init__(self, approved: bool, repaired: float) -> None:
            self.approved = approved
            self.repaired = repaired

        def repair(
            self,
            *,
            proposed_notional_usd: float,
            current_cvar_95: float,
            cvar_limit_95: float,
        ) -> CVaRRepairResult:
            return CVaRRepairResult(
                approved=self.approved,
                original_notional_usd=proposed_notional_usd,
                repaired_notional_usd=self.repaired,
                projected_cvar_95=min(current_cvar_95, cvar_limit_95),
                reason="ok" if self.approved else "rejected",
            )

    policy = HysteresisRollbackPolicy(
        consecutive_breaches_required=2,
        cooldown_seconds=60.0,
        max_rollbacks_per_24h=2,
    )
    plan = BlueGreenHandoverPlan(
        blue_session_id="blue-1",
        green_session_id="green-1",
        symbol_scope=("BTC/USDT",),
        notional_cap_usd=10_000.0,
        reconciled_before_cutover=True,
    )
    session = TradingSession(
        cfg,
        [_DummyStrategy("trend_following")],
        initial_capital=10_000.0,
        clock=clock,
        model_registry=reg,
        active_model_id="canary-1",
        override_rate_provider=lambda: (0.05, 25),
        error_budget_provider=lambda: False,
        drift_action_provider=lambda: None,
        cvar_repairer=LinearCVaRConstraintRepairer(),
    )
    # configure_canary_governance both None and populated branches + properties
    session.configure_canary_governance()
    session.configure_canary_governance(rollback_policy=policy, handover_plan=plan)
    assert session.rollback_policy == policy
    assert session.handover_plan == plan

    # 1) check_canary_rollback: non-triggered skips ModelRegistry -> breach 1 -> breach 2 (rollback 1) -> cooldown -> rollback 2 -> 24h cap -> >24h eviction
    non_trig = session.check_canary_rollback(error_budget_exhausted=False)
    assert non_trig is not None and non_trig["rolled_back"] is False
    assert len(reg.calls) == 0

    # Breach 1 of 2 -> returns None
    assert session.check_canary_rollback(error_budget_exhausted=True) is None
    # Breach 2 of 2 -> triggers rollback 1
    rb1 = session.check_canary_rollback(error_budget_exhausted=True)
    assert rb1 is not None and rb1["rolled_back"] is True

    # Immediately within cooldown (60s): streak reaches 2 but cooldown suppresses
    assert session.check_canary_rollback(error_budget_exhausted=True) is None
    assert session.check_canary_rollback(error_budget_exhausted=True) is None

    # Advance past cooldown (61s), re-promote canary-1 for clean test
    clock.advance(61.0)
    assert session.check_canary_rollback(error_budget_exhausted=True) is not None  # rollback 2

    # Third rollback within 24h blocked by max_rollbacks_per_24h=2
    clock.advance(61.0)
    assert session.check_canary_rollback(error_budget_exhausted=True) is None
    assert session.check_canary_rollback(error_budget_exhausted=True) is None

    # Advance > 24h so old timestamps are evicted from deque
    clock.advance(86_500.0)
    assert session.check_canary_rollback(error_budget_exhausted=True) is not None

    # 2) _periodic_maintenance with providers, without providers, and provider error
    await session._periodic_maintenance()
    session._override_rate_provider = None
    session._error_budget_provider = None
    session._drift_action_provider = None
    await session._periodic_maintenance()

    def _bad_provider() -> tuple[float, int]:
        raise RuntimeError("provider down")

    session._override_rate_provider = _bad_provider
    await session._periodic_maintenance()

    # 3) CVaR repair block & scaling paths inside _on_signal
    await session.start(mode="paper")
    try:
        # Seed mild negative return history (>= 30 samples) so _check_var passes
        # while populating current_cvar_95 < 0.0 for the CVaR repairer gate.
        for _ in range(35):
            session._risk_engine.add_return(-0.01)

        sig = Signal(
            symbol="BTC/USDT",
            direction=Direction.LONG,
            strength=0.20,
            price=50_000.0,
            strategy_id="trend_following",
        )
        # First force repair rejection -> early return, no order placed
        session._risk_engine._cvar_repairer = _StubRepairer(approved=False, repaired=0.0)
        await session._process_signal(sig)
        assert session._risk_engine.current_cvar_95 is not None
        assert session._risk_engine.current_cvar_95 < 0.0
        assert session._order_seq == 0

        # Now force repair scaling -> order proceeds with repaired notional
        session._risk_engine._cvar_repairer = _StubRepairer(approved=True, repaired=500.0)
        await session._process_signal(sig)
        assert session._order_seq == 1
    finally:
        await session.stop()


@pytest.mark.asyncio
async def test_web_override_blank_reason_409_and_corrupted_created_at(tmp_path: Path) -> None:
    with pytest.raises(ValidationError, match="blank"):
        HumanOverrideRequest(decision="overridden", reason="   \t\n ")

    # History store ignores missing / non-str / unparseable created_at rows
    store = StationHistoryStore(base_dir=tmp_path / "hist")
    override_path = tmp_path / "hist" / "human_overrides.jsonl"
    override_path.parent.mkdir(parents=True, exist_ok=True)
    bad_rows = [
        json.dumps({"decision": "overridden", "reason": "no ts"}),
        json.dumps({"decision": "overridden", "reason": "int ts", "created_at": 12345}),
        json.dumps({"decision": "overridden", "reason": "bad ts", "created_at": "not-a-date"}),
    ]
    override_path.write_text("\n".join(bad_rows) + "\n", encoding="utf-8")
    summary = store.human_override_summary()
    assert summary["sample_count"] == 0
    assert summary["override_count"] == 0

    # HTTP 409 when service.record_human_override raises ValueError
    app = create_app(history_store=StationHistoryStore(base_dir=tmp_path / "web_hist"))
    from quantflow.web.app import STATION_SERVICE_KEY

    def _raise_conflict(
        req: HumanOverrideRequest, *, operator_id: str
    ) -> tuple[dict[str, Any], int]:
        raise ValueError("Human Override Rate in BLOCK state")

    app[STATION_SERVICE_KEY].record_human_override = _raise_conflict  # type: ignore[method-assign]
    async with TestClient(TestServer(app)) as client:
        resp = await client.post(
            "/api/session/override",
            json={"decision": "overridden", "reason": "manual risk cut"},
        )
        assert resp.status == 409
        body = await resp.json()
        assert "BLOCK" in body["error"]


class _GovSessionStub:
    configured: list[tuple[Any, Any]] = []

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        self._event_bus = EventBus()
        self._running = True

    @property
    def event_bus(self) -> EventBus:
        return self._event_bus

    @property
    def last_error(self) -> str | None:
        return None

    def configure_canary_governance(
        self,
        *,
        rollback_policy: Any = None,
        handover_plan: Any = None,
    ) -> None:
        self.configured.append((rollback_policy, handover_plan))

    def adjust_capital(self, capital: float) -> None:
        return None

    async def start(self, **kwargs: Any) -> None:
        return None

    async def run_data_loop(self, **kwargs: Any) -> None:
        self._running = False
        await asyncio.sleep(0)

    async def stop(self) -> None:
        self._running = False

    def snapshot_state(self) -> dict[str, Any]:
        return {
            "health": {"running": False},
            "cash": 100000.0,
            "portfolio": {
                "cash": 100000.0,
                "equity": 100000.0,
                "total_value": 100000.0,
                "drawdown": 0.0,
            },
            "positions": [],
            "open_orders": [],
            "kill_switch": {"active": False, "reason": ""},
        }


def test_cli_configure_canary_governance_branch(monkeypatch: pytest.MonkeyPatch) -> None:
    _GovSessionStub.configured = []
    monkeypatch.setattr("quantflow.trading.session.TradingSession", _GovSessionStub)
    result = CliRunner().invoke(
        cli_app,
        ["run", "--mode", "paper", "--strategy", "trend_following", "--symbol", "BTC/USDT"],
    )
    assert result.exit_code == 0
    assert len(_GovSessionStub.configured) == 1
    assert isinstance(_GovSessionStub.configured[0][0], HysteresisRollbackPolicy)
    assert isinstance(_GovSessionStub.configured[0][1], BlueGreenHandoverPlan)


@pytest.mark.asyncio
async def test_station_manager_configure_canary_governance_branch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _GovSessionStub.configured = []
    monkeypatch.setattr("quantflow.web.session_manager.TradingSession", _GovSessionStub)
    monkeypatch.setattr(
        "quantflow.web.session_manager.load_config",
        lambda path, **kwargs: SimpleNamespace(execution=SimpleNamespace(mode="paper")),
    )
    monkeypatch.setattr(
        "quantflow.web.session_manager.get_strategy_factories",
        lambda: {"trend_following": lambda _: _DummyStrategy("trend_following")},
    )
    mgr = StationSessionManager(history_store=StationHistoryStore(base_dir=tmp_path / "mgr"))
    await mgr.start(
        SessionStartRequest(
            mode="paper",
            strategies=["trend_following"],
            symbol="BTC/USDT",
            timeframe="1h",
            interval_seconds=30,
        )
    )
    await mgr.stop()
    assert len(_GovSessionStub.configured) == 1
    assert _GovSessionStub.configured[0][1].symbol_scope == ("BTC/USDT",)


def test_open_interest_features_missing_usd_and_zero_division_inf() -> None:
    # Missing USD column -> empty DataFrame (no KeyError / silent unit mixing)
    df_no_usd = pd.DataFrame({"timestamp": [1, 2, 3], "open_interest": [0.0, 100.0, 120.0]})
    assert OpenInterestFeatures().compute(df_no_usd).empty

    # Zero-to-nonzero transition produces NaN instead of +inf
    df_zero = pd.DataFrame(
        {
            "timestamp": [1, 2, 3, 4],
            "open_interest_usd": [0.0, 100.0, 120.0, 150.0],
            "open_interest": [0.0, 10.0, 12.0, 15.0],
        }
    )
    out = OpenInterestFeatures().compute(df_zero)
    assert not np.isinf(out["oi_change_1"].to_numpy(dtype=float)).any()
    assert not np.isinf(out["oi_change_3"].to_numpy(dtype=float)).any()
    assert pd.isna(out["oi_change_1"].iloc[1])
    assert pd.isna(out["oi_usd_ratio"].iloc[0])


def test_v0132_ledger_rekey_collision_atomic_upsert_and_risk_engine_strategy_abs() -> None:
    # 1) PendingReservationLedger.upsert & collision-safe rekey
    ledger = PendingReservationLedger()
    e1 = PendingReservation("o1", "BTC/USDT", "trend_following", "beta", 500.0, 1000, direction=1)
    e2 = PendingReservation(
        "o2", "ETH/USDT", "mean_reversion", "overlay", 300.0, 1001, direction=-1
    )
    ledger.upsert(e1)
    ledger.upsert(
        PendingReservation("o1", "BTC/USDT", "trend_following", "beta", 750.0, 1002, direction=1)
    )
    assert ledger.total_notional() == pytest.approx(750.0)
    with pytest.raises(ValueError, match="finite and > 0"):
        ledger.upsert(
            PendingReservation("o1", "BTC/USDT", "trend_following", "beta", 0.0, 1003, direction=1)
        )
    ledger.reserve(e2)
    with pytest.raises(ValueError, match="Duplicate pending reservation order_id"):
        ledger.rekey("o1", "o2")
    # Neither entry is lost or overwritten on collision
    assert ledger.order_ids() == frozenset({"o1", "o2"})
    assert ledger.symbol_notional("BTC/USDT") == pytest.approx(750.0)
    assert ledger.symbol_notional("ETH/USDT") == pytest.approx(300.0)

    # 2) PortfolioManager multi-constituent sleeve, atomic upsert, stale-entry release, collision-safe rekey_pending
    clock = FrozenClock(now_ms=10_000)
    pm_ledger = PendingReservationLedger()
    registry = build_sleeve_registry_from_inventory()
    pm = PortfolioManager(
        initial_capital=10_000.0,
        clock=clock,
        reservation_ledger=pm_ledger,
        sleeve_registry=registry,
    )
    assert pm._resolve_sleeve_id("unmapped,trend_following") == "beta"
    assert pm._resolve_sleeve_id("completely_unmapped") == "default"

    pm.reserve("p1", "BTC/USDT", 1000.0, "unmapped,trend_following", direction=1)
    assert pm_ledger.sleeve_notional("beta") == pytest.approx(1000.0)
    # Overwrite with 0.0 / NaN releases stale ledger entry
    pm.reserve("p1", "BTC/USDT", 0.0, "unmapped,trend_following", direction=1)
    assert "p1" not in pm_ledger.order_ids()
    pm.reserve("p1", "BTC/USDT", 600.0, "trend_following", direction=1)
    pm.reserve("p1", "BTC/USDT", float("nan"), "trend_following", direction=1)
    assert "p1" not in pm_ledger.order_ids()

    pm.reserve("p1", "BTC/USDT", 600.0, "trend_following", direction=1)
    pm.reserve("p2", "ETH/USDT", 400.0, "mean_reversion", direction=1)
    with pytest.raises(ValueError, match="Duplicate"):
        pm.rekey_pending("p1", "p2")
    assert "p1" in pm._pending and "p2" in pm._pending

    # 3) RiskEngine ledger-only entries accumulate strategy_abs + constituent sleeve_abs
    re_ledger = PendingReservationLedger()
    re_ledger.reserve(
        PendingReservation(
            "ext-match", "BTC/USDT", "unmapped,trend_following", "custom", 2500.0, 10_000, 1
        )
    )
    re_ledger.reserve(
        PendingReservation("ext-empty-sid", "ETH/USDT", "", "other", 100.0, 10_001, 1)
    )
    re_ledger.reserve(
        PendingReservation("ext-other", "SOL/USDT", "mean_reversion", "overlay", 100.0, 10_002, 1)
    )
    budget = BookRiskBudget(
        book_gross_limit=2.0,
        book_net_limit=2.0,
        kill_drawdown=0.50,
        strategy_limits={"trend_following": 0.30},
        factor_sleeve_limits={"beta": 0.30, "overlay": 0.50},
    )
    re = RiskEngine(
        RiskConfig(),
        book_risk_budget=budget,
        sleeve_registry=registry,
        reservation_ledger=re_ledger,
    )
    sig = Signal(
        symbol="BTC/USDT",
        direction=Direction.LONG,
        strength=0.10,
        price=50_000.0,
        strategy_id="trend_following",
    )
    # Ledger-only ext-match adds 2500 + proposed 1000 = 3500 > 3000 strategy & beta sleeve limit
    decision = re._check_book_risk_budget(sig, pm.portfolio, None)
    assert decision.passed is False
    assert "book_risk_budget:" in decision.reason


def test_v0132_promotion_governance_hmac_and_field_validation() -> None:
    with pytest.raises(ValueError, match="hmac_key"):
        sign_human_approval(
            model_id="m1",
            notional_cap_usd=1000.0,
            approver_id="alice",
            role="risk",
            signed_at_utc="2026-12-26T00:00:00Z",
            hmac_key="   ",
        )
    with pytest.raises(ValueError, match="notional_cap_usd"):
        sign_human_approval(
            model_id="m1",
            notional_cap_usd=0.0,
            approver_id="alice",
            role="risk",
            signed_at_utc="2026-12-26T00:00:00Z",
            hmac_key="secret",
        )
    with pytest.raises(ValueError, match="notional_cap_usd"):
        sign_human_approval(
            model_id="m1",
            notional_cap_usd=float("nan"),
            approver_id="alice",
            role="risk",
            signed_at_utc="2026-12-26T00:00:00Z",
            hmac_key="secret",
        )
    with pytest.raises(ValueError, match="must be non-empty"):
        sign_human_approval(
            model_id=" ",
            notional_cap_usd=1000.0,
            approver_id="alice",
            role="risk",
            signed_at_utc="2026-12-26T00:00:00Z",
            hmac_key="secret",
        )
    with pytest.raises(ValueError, match="must not contain"):
        sign_human_approval(
            model_id="m1",
            notional_cap_usd=1000.0,
            approver_id="alice",
            role="risk|lead",
            signed_at_utc="2026-12-26T00:00:00Z",
            hmac_key="secret",
        )

    valid = _signed_dual_approval(hmac_key="secret")
    assert any("missing hmac_key" in e for e in valid.verify("   "))


@pytest.mark.asyncio
async def test_v0132_session_clock_drift_half_open_handover_and_rollback_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    clock = FrozenClock(now_ms=1_700_000_000_000)
    cfg = load_config("quantflow/config/default.yaml")

    class _FailingRegistry:
        def retire_on_rollback(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
            raise RuntimeError("registry disk I/O error")

    session = TradingSession(
        cfg,
        [_DummyStrategy("trend_following")],
        initial_capital=10_000.0,
        clock=clock,
        model_registry=_FailingRegistry(),
        active_model_id="canary-fail",
    )

    # 1) Live handover gate fails closed BEFORE _execution.start when reconciled_before_cutover=False
    exec_started = False

    async def _spy_exec_start(*args: Any, **kwargs: Any) -> None:
        nonlocal exec_started
        exec_started = True

    with monkeypatch.context() as m:
        m.setattr(session._execution, "start", _spy_exec_start)
        unreconciled = BlueGreenHandoverPlan(
            blue_session_id="b1",
            green_session_id="g1",
            symbol_scope=("BTC/USDT",),
            notional_cap_usd=10_000.0,
            reconciled_before_cutover=False,
        )
        session.configure_canary_governance(handover_plan=unreconciled)
        with pytest.raises(RuntimeError, match="reconciled_before_cutover"):
            await session.start(mode="live")
        assert exec_started is False
        with pytest.raises(RuntimeError, match="reconciled_before_cutover"):
            await session.start(mode="okx")
        assert exec_started is False

        # Reconciled plan passes handover gate (kill_switch_enabled=True in default config)
        reconciled = BlueGreenHandoverPlan(
            blue_session_id="b1",
            green_session_id="g1",
            symbol_scope=("BTC/USDT",),
            notional_cap_usd=10_000.0,
            reconciled_before_cutover=True,
        )
        session.configure_canary_governance(handover_plan=reconciled)
        await session.start(mode="live")
        assert exec_started is True
        await session.stop()

    # 2) check_clock_drift rejects bool, str, NaN, 0, and negative values safely
    await session.start(mode="paper")
    try:
        gw = session._execution._gateway
        assert gw is not None
        for bad_ts in (True, False, "1700000000000", float("nan"), float("inf"), 0.0, -5.0):

            async def _bad_fetch(val: Any = bad_ts) -> Any:
                return val

            gw.fetch_time = _bad_fetch  # type: ignore[method-assign]
            assert await session.check_clock_drift() is None

        # 3) Half-open on_bar probe wrapper rejects None/invalid fetch_time & handles non-callable probe_fn
        eh = ExchangeHealthMonitor(cooldown_seconds=10.0, clock=clock)
        session._exchange_health = eh
        for _ in range(5):
            eh.record_api_error("500")
        clock.advance(20.0)
        assert eh.is_half_open is True

        async def _none_fetch() -> None:
            return None

        gw.fetch_time = _none_fetch  # type: ignore[method-assign]
        await session.on_bar(Bar("BTC/USDT", clock.now_ms(), 100.0, 101.0, 99.0, 100.0, 10.0))
        assert eh.circuit_open() is True
        assert eh.is_half_open is False

        clock.advance(20.0)
        assert eh.is_half_open is True
        gw.fetch_time = None  # type: ignore[assignment]
        await session.on_bar(Bar("BTC/USDT", clock.now_ms(), 100.0, 101.0, 99.0, 100.0, 10.0))
        assert eh.circuit_open() is True
    finally:
        await session.stop()

    # 4) Failed retire_on_rollback does NOT consume 24h rollback quota
    with pytest.raises(RuntimeError, match="registry disk I/O error"):
        session.check_canary_rollback(error_budget_exhausted=True)
    assert len(session._canary_rollback_timestamps_s) == 0


def test_v0132_honest_sre_error_budget_and_shared_drill_receipt(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    receipt = pending_quarterly_drill_receipt()
    assert receipt.drill_type == "kill_switch_quarterly"
    assert receipt.passed is False
    assert receipt.notes == "pending_quarterly_drill"

    store = StationHistoryStore(base_dir=tmp_path / "sre_hist")
    events = [
        {
            "event_type": "risk",
            "level": "error",
            "title": f"Risk alert {idx}",
            "message": f"synthetic error event {idx}",
            "created_at": datetime.now(UTC).isoformat(),
        }
        for idx in range(10)
    ]
    monkeypatch.setattr("quantflow.web.service._docker_available", lambda: False)
    svc = StationService(history_store=store)
    snap = svc.monitoring_snapshot(
        session_snapshot={"session_id": "s1", "running": True},
        session_history=[],
        session_events=events,
    )
    assert snap["metrics"]["error_events"] >= 10
    eb = snap["governance"]["error_budget"]
    assert eb["tier"] == "NORMAL"
    assert eb["remaining_pct"] == pytest.approx(100.0)
    assert "unmeasured_downtime" in eb["reason"]
    assert f"discrete_error_events={snap['metrics']['error_events']}" in eb["reason"]
    assert snap["governance"]["latest_drill"]["passed"] is False

    cli_res = CliRunner().invoke(cli_app, ["status"])
    assert cli_res.exit_code == 0
    assert "unmeasured downtime" in cli_res.output
    assert "PENDING" in cli_res.output
