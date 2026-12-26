"""QI-W2 behavioral & branch-coverage tests: Portfolio Governance, Canary FSM & Replay (W2-01..W2-11)."""

from __future__ import annotations

import hashlib
import hmac
import math
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, MagicMock

import pandas as pd
import pytest
import yaml

from quantflow.common.audit import HashChainedAuditSink, NullDecisionAuditSink
from quantflow.common.clock import DeterministicIdProvider, ReplayClock
from quantflow.common.config import AppConfig, PaperReadinessConfig, RiskConfig
from quantflow.common.drift_protocol import FallbackAction
from quantflow.common.models import (
    Bar,
    Direction,
    Order,
    OrderRequest,
    OrderSide,
    Portfolio,
    Signal,
)
from quantflow.common.pause_reasons import PauseReasonSet
from quantflow.common.portfolio_governance import (
    CVaRConstraintRepairer,
    LinearCVaRConstraintRepairer,
    PendingReservation,
    PendingReservationLedger,
    SleevePolicy,
    SleeveRegistry,
)
from quantflow.common.promotion_governance import (
    AlgorithmInventoryRecord,
    BlueGreenHandoverPlan,
    DualHumanApproval,
    HumanApprovalSignature,
    HysteresisRollbackPolicy,
    RollbackTriggerKind,
)
from quantflow.execution.gateway_base import OpenOrder
from quantflow.execution.wal import SqliteOrderWal
from quantflow.signal.book_risk_budget import BookRiskBudget
from quantflow.signal.risk_engine import RiskEngine
from quantflow.strategy.base import StrategyBase, StrategyContext
from quantflow.strategy.model_registry import (
    STATUS_REJECTED,
    ModelRegistry,
    ModelRegistryError,
)
from quantflow.strategy.validation.cost_fidelity import build_funding_tca
from quantflow.strategy.validation.promotion_fsm import (
    HumanLiveApproval,
    PromotionGateFSM,
    PromotionStage,
)
from quantflow.trading.replay import build_multi_symbol_session, build_session, replay
from quantflow.trading.session import TradingSession


def _go_report() -> dict[str, Any]:
    return {
        "decision": "GO",
        "fee_slip_grid": [
            {"taker_fee": 0.0, "slippage": 0.0, "sharpe": 1.2, "return_pct": 25.0},
            {"taker_fee": 0.001, "slippage": 0.001, "sharpe": 0.7, "return_pct": 12.0},
        ],
        "funding_tca": build_funding_tca(mode="assumption"),
        "execution_path": "paper_replay",
        "data_fingerprint": {"aggregate": "qi-w2-fp"},
    }


def _sign_dual(model_id: str, cap: float, approver: str, role: str, ts: str, key: str) -> str:
    msg = f"{model_id}|{cap:.2f}|{approver}|{role}|{ts}".encode()
    return hmac.new(key.encode("utf-8"), msg, hashlib.sha256).hexdigest()


class _FixedLongStrategy(StrategyBase):
    """Emits a LONG signal on every bar for pause-isolation tests."""

    def on_init(self, ctx: StrategyContext) -> None:
        return None

    def on_bar(self, ctx: StrategyContext, bar: Bar) -> None:
        ctx.emit_signal(
            bar.symbol,
            Direction.LONG,
            strength=0.2,
            price=bar.close,
            strategy_id=self.name,
        )

    def generate_signals(self, df: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
        return pd.Series(dtype=bool), pd.Series(dtype=bool)


class TestQIW2PortfolioGovernanceSeam:
    def test_sleeve_registry_ledger_and_cvar_repairer(self) -> None:
        policy = SleevePolicy(
            sleeve_id="overlay",
            max_gross_pct=0.35,
            max_net_pct=0.30,
            max_cvar_95=0.05,
        )
        registry = SleeveRegistry()
        registry.register_policy(policy)
        registry.bind("alpha_overlay", "overlay")
        assert registry.resolve("alpha_overlay") == policy
        assert registry.resolve("unregistered") is None
        with pytest.raises(KeyError, match="Unknown sleeve_id"):
            registry.bind("x", "missing_sleeve")

        ledger = PendingReservationLedger()
        r1 = PendingReservation("o1", "BTC/USDT", "alpha_overlay", "overlay", 15_000.0, 1000)
        r2 = PendingReservation("o2", "ETH/USDT", "beta_core", "beta", 5_000.0, 1001)
        ledger.reserve(r1)
        ledger.reserve(r2)
        assert ledger.sleeve_notional("overlay") == pytest.approx(15_000.0)
        assert ledger.symbol_notional("BTC/USDT") == pytest.approx(15_000.0)
        assert ledger.total_notional() == pytest.approx(20_000.0)
        assert ledger.release("o1") == r1
        assert ledger.release("missing") is None
        assert ledger.total_notional() == pytest.approx(5_000.0)

        with pytest.raises(ValueError, match="finite and > 0"):
            ledger.reserve(PendingReservation("o3", "BTC/USDT", "a", "overlay", 0.0, 1002))
        with pytest.raises(ValueError, match="finite and > 0"):
            ledger.reserve(PendingReservation("o4", "BTC/USDT", "a", "overlay", math.nan, 1002))

        repairer = LinearCVaRConstraintRepairer()
        assert isinstance(repairer, CVaRConstraintRepairer)
        bad_nf = repairer.repair(
            proposed_notional_usd=math.nan, current_cvar_95=0.03, cvar_limit_95=0.05
        )
        assert bad_nf.approved is False and bad_nf.reason == "non_finite_input"
        bad_neg = repairer.repair(
            proposed_notional_usd=-10.0, current_cvar_95=0.03, cvar_limit_95=0.05
        )
        assert bad_neg.approved is False and bad_neg.reason == "non_positive_notional_or_limit"
        bad_lim = repairer.repair(
            proposed_notional_usd=1000.0, current_cvar_95=0.03, cvar_limit_95=0.0
        )
        assert bad_lim.approved is False
        ok_res = repairer.repair(
            proposed_notional_usd=1000.0, current_cvar_95=0.04, cvar_limit_95=0.05
        )
        assert ok_res.approved is True and ok_res.repaired_notional_usd == pytest.approx(1000.0)
        scaled = repairer.repair(
            proposed_notional_usd=1000.0, current_cvar_95=0.10, cvar_limit_95=0.05
        )
        assert scaled.approved is True
        assert scaled.repaired_notional_usd == pytest.approx(500.0)
        assert scaled.reason == "scaled_to_cvar_limit"

    def test_risk_engine_uses_sleeve_registry_ledger_and_cvar_repairer(self) -> None:
        registry = SleeveRegistry(
            {
                "overlay": SleevePolicy("overlay", 0.30, 0.30, 0.05),
                "beta": SleevePolicy("beta", 0.80, 0.80, 0.08),
            }
        )
        registry.bind("strat_a", "overlay")
        ledger = PendingReservationLedger()
        ledger.reserve(PendingReservation("ord-1", "BTC/USDT", "strat_a", "overlay", 25_000.0, 1))
        budget = BookRiskBudget(
            book_gross_limit=1.0,
            book_net_limit=1.0,
            factor_sleeve_limits={"overlay": 0.30, "beta": 0.80},
        )
        engine = RiskEngine(
            RiskConfig(),
            book_risk_budget=budget,
            sleeve_registry=registry,
            reservation_ledger=ledger,
            cvar_repairer=LinearCVaRConstraintRepairer(),
        )
        pf = Portfolio(cash=100_000.0)
        # Overlay sleeve already has 25k reserved + 20k proposed > 30k cap -> blocked
        sig_over = Signal("ETH/USDT", Direction.LONG, 0.20, 3_000.0, strategy_id="strat_a")
        dec = engine._check_book_risk_budget(sig_over, pf)
        assert dec.passed is False
        assert dec.reason.startswith("book_risk_budget:")

        # Unbound strategy (sleeve is None) still accounts for total ledger gross cleanly
        sig_unbound = Signal("SOL/USDT", Direction.LONG, 0.10, 100.0, strategy_id="unbound")
        assert engine._check_book_risk_budget(sig_unbound, pf).passed is True

        # CVaR repairer wired on RiskEngine (configured vs unconfigured)
        repaired = engine.repair_notional_for_cvar(
            proposed_notional_usd=10_000.0, current_cvar_95=0.10, cvar_limit_95=0.05
        )
        assert repaired.repaired_notional_usd == pytest.approx(5_000.0)
        plain_engine = RiskEngine(RiskConfig())
        passthrough = plain_engine.repair_notional_for_cvar(
            proposed_notional_usd=10_000.0, current_cvar_95=0.10, cvar_limit_95=0.05
        )
        assert passthrough.repaired_notional_usd == pytest.approx(10_000.0)
        assert passthrough.reason == "no_repairer_configured"


class TestQIW2ScopedPausesAndIsolation:
    def test_pause_reason_set_scoped_operations(self) -> None:
        p = PauseReasonSet()
        p.add("funding_risk_gate:BTC/USDT", scope="symbol:BTC/USDT")
        p.add("funding_risk_gate:BTC/USDT_extra", scope="symbol:BTC/USDT")
        p.add("sleeve_dd", scope="sleeve:overlay")
        assert p.is_paused is True
        assert p.is_paused_for(symbol="BTC/USDT") is True
        assert p.is_paused_for(symbol="ETH/USDT") is False
        assert p.is_paused_for(sleeve="overlay") is True
        assert p.is_paused_for(sleeve="beta") is False
        assert "scoped" in p.snapshot()

        # Partial removal keeps non-empty bucket; removing last deletes bucket; missing scope is safe
        p.remove("funding_risk_gate:BTC/USDT_extra", scope="symbol:BTC/USDT")
        assert p.is_paused_for(symbol="BTC/USDT") is True
        p.remove("funding_risk_gate:BTC/USDT", scope="symbol:BTC/USDT")
        assert p.is_paused_for(symbol="BTC/USDT") is False
        p.remove("nonexistent", scope="symbol:UNKNOWN")
        p.set_manual_stop(True)
        assert p.is_paused_for(symbol="ETH/USDT", sleeve="beta") is True
        p.clear()
        assert p.is_paused is False

    @pytest.mark.asyncio
    async def test_session_per_symbol_and_per_sleeve_pause_isolation(self) -> None:
        cfg = AppConfig()
        cfg.risk.funding_risk_gate_enabled = True
        cfg.risk.max_funding_rate_abs = 0.001
        registry = SleeveRegistry(
            {
                "overlay": SleevePolicy("overlay", 0.5, 0.5, 0.05),
                "beta": SleevePolicy("beta", 0.5, 0.5, 0.05),
            }
        )
        registry.bind("s_overlay", "overlay")
        registry.bind("s_beta", "beta")

        s_overlay = _FixedLongStrategy(name="s_overlay")
        s_beta = _FixedLongStrategy(name="s_beta")
        session = TradingSession(cfg, [s_overlay, s_beta], sleeve_registry=registry)
        await session.start(mode="paper")

        blocked_reasons: list[str] = []
        session.event_bus.subscribe(
            "risk",
            lambda e: (
                blocked_reasons.append(str(e.data.get("reason", "")))
                if e.data.get("type") == "signal_blocked"
                else None
            ),
        )
        # Funding spike on BTC/USDT pauses ONLY BTC/USDT, leaving ETH/USDT unblocked
        session.note_funding_rate("BTC/USDT", 0.005)
        assert session._risk_pauses.is_paused_for(symbol="BTC/USDT") is True
        assert session._risk_pauses.is_paused_for(symbol="ETH/USDT") is False

        await session.on_bar(Bar("BTC/USDT", 1700000000000, 100.0, 101.0, 99.0, 100.0, 10.0))
        assert any("funding_risk_gate:BTC/USDT" in r for r in blocked_reasons)

        blocked_reasons.clear()
        await session.on_bar(Bar("ETH/USDT", 1700000060000, 100.0, 101.0, 99.0, 100.0, 10.0))
        assert not any("funding_risk_gate" in r for r in blocked_reasons)
        await session.stop()


class TestQIW2PromotionGovernanceAndCanaryFSM:
    def test_dual_human_approval_and_promotion_governance_contracts(self) -> None:
        key = "test-hmac-secret-key"
        ts = "2026-12-26T00:00:00Z"
        p_sig = HumanApprovalSignature(
            "alice",
            "risk_officer",
            _sign_dual("m1", 25_000.0, "alice", "risk_officer", ts, key),
            ts,
        )
        s_sig = HumanApprovalSignature(
            "bob", "ops_lead", _sign_dual("m1", 25_000.0, "bob", "ops_lead", ts, key), ts
        )
        dual = DualHumanApproval("m1", 25_000.0, p_sig, s_sig)
        assert dual.verify(key) == []
        assert len(dual.verify("")) == 1
        assert len(dual.verify("wrong-key")) == 2

        same_person = DualHumanApproval("m1", -100.0, p_sig, p_sig)
        errs = same_person.verify(key)
        assert any("notional_cap_usd" in e for e in errs)
        assert any("distinct" in e for e in errs)

        plan = BlueGreenHandoverPlan("blue-1", "green-1", ("BTC/USDT",), 10_000.0, True)
        hyst = HysteresisRollbackPolicy()
        rec = AlgorithmInventoryRecord("tf", "quant", "ops", "okx", "0.11.0", 50_000.0, "shadow")
        assert plan.reconciled_before_cutover is True
        assert hyst.consecutive_breaches_required == 2
        assert rec.algo_id == "tf"
        assert RollbackTriggerKind.ERROR_BUDGET_EXHAUSTED == "error_budget_exhausted"

    def test_weak_signature_rejected_and_stage1_enforced(self, tmp_path: Path) -> None:
        weak = HumanLiveApproval(
            approved_by="alice", approval_signature="ok", notional_cap_usd=1000.0
        )
        assert len(weak.validate()) == 1
        weak_prefixed = HumanLiveApproval(
            approved_by="alice", approval_signature="ed25519:ok", notional_cap_usd=1000.0
        )
        assert len(weak_prefixed.validate()) == 1

        # Floor raised to 3.5 and min_paper_days raised to 28.0
        assert PaperReadinessConfig().min_paper_days == 28.0
        res_low = PromotionGateFSM.evaluate_stage_1_to_2(
            manifest_verified=True, conformance_passed=True, ml_test_score_min=3.4
        )
        assert res_low.allowed is False
        res_ok = PromotionGateFSM.evaluate_stage_1_to_2(
            manifest_verified=True, conformance_passed=True, ml_test_score_min=3.6
        )
        assert res_ok.allowed is True

        reg = ModelRegistry(tmp_path)
        entry = reg.register("m-stage1", "RF", "h1", _go_report())
        assert entry["promotion_stage"] == PromotionStage.STAGE_1_CONFORMANCE.value

        # Cannot skip Stage 1 directly to live
        with pytest.raises(ModelRegistryError, match="STAGE_1_CONFORMANCE"):
            reg.promote_to_live("m-stage1", paper_evidence={"paper_days": 30, "fills": 30})

        # Missing & rejected models fail advance_to_shadow
        with pytest.raises(ModelRegistryError, match="not found"):
            reg.advance_to_shadow("missing")
        reg.register("m-rej", "RF", "h2", {"decision": "NO-GO"})
        with pytest.raises(ModelRegistryError, match="cannot enter STAGE_2_SHADOW"):
            reg.advance_to_shadow("m-rej")

        # Bare call with fail-closed defaults keeps model in STAGE_1_CONFORMANCE
        with pytest.raises(ModelRegistryError, match="conformance gate"):
            reg.advance_to_shadow("m-stage1")
        assert reg.get("m-stage1")["promotion_stage"] == PromotionStage.STAGE_1_CONFORMANCE.value

        # Failing conformance score keeps model in STAGE_1_CONFORMANCE
        with pytest.raises(ModelRegistryError, match="conformance gate"):
            reg.advance_to_shadow(
                "m-stage1",
                manifest_verified=True,
                conformance_passed=True,
                ml_test_score_min=3.2,
                pretrade_guard_passed=True,
                kill_switch_drill_passed=True,
            )
        assert reg.get("m-stage1")["promotion_stage"] == PromotionStage.STAGE_1_CONFORMANCE.value

        # Passing conformance advances to STAGE_2_SHADOW
        shadow = reg.advance_to_shadow(
            "m-stage1",
            manifest_verified=True,
            conformance_passed=True,
            ml_test_score_min=5.0,
            pretrade_guard_passed=True,
            kill_switch_drill_passed=True,
        )
        assert shadow["promotion_stage"] == PromotionStage.STAGE_2_SHADOW.value

        # Default 28-day shadow soak rejects 27-day paper evidence
        with pytest.raises(ModelRegistryError, match="paper readiness"):
            reg.promote_to_live(
                "m-stage1",
                paper_evidence={"paper_days": 27.0, "fills": 40},
                require_human_approval=False,
            )


class TestQIW2SessionWiringReplayAndInventory:
    @pytest.mark.asyncio
    async def test_session_auto_wires_wal_audit_probe_recon_and_rollback(
        self, tmp_path: Path
    ) -> None:
        # 1. Auto-wired WAL + Audit when state.enabled=True with paths
        cfg = AppConfig()
        cfg.state.enabled = True
        cfg.state.checkpoint_dir = str(tmp_path / "ckpt")
        cfg.state.wal_path = str(tmp_path / "oms.sqlite")
        cfg.state.audit_log_path = str(tmp_path / "audit.jsonl")
        cfg.risk.exchange_health.enabled = True
        cfg.risk.exchange_health.cooldown_seconds = 1.0

        clock = ReplayClock(start_ms=10_000)
        reg = ModelRegistry(tmp_path / "models", require_human_approval=False)
        reg.register("m-live", "RF", "h", _go_report())
        reg.advance_to_shadow(
            "m-live",
            manifest_verified=True,
            conformance_passed=True,
            ml_test_score_min=4.0,
            pretrade_guard_passed=True,
            kill_switch_drill_passed=True,
        )
        reg.promote_to_live("m-live", paper_evidence={"paper_days": 30, "fills": 30})

        session = TradingSession(
            cfg,
            [],
            clock=clock,
            model_registry=reg,
            active_model_id="m-live",
        )
        assert isinstance(session.wal, SqliteOrderWal)
        assert isinstance(session.audit_sink, HashChainedAuditSink)
        await session.start(mode="paper")

        # Trigger half-open exchange health and verify on_bar calls probe_half_open
        eh = session._exchange_health
        assert eh is not None
        for _ in range(5):
            eh.record_api_error("500")
        assert eh.circuit_open() is True
        clock.advance_to_ms(20_000)
        assert eh.is_half_open is True
        probe_mock = AsyncMock(return_value=20_000)
        session._execution._gateway.fetch_time = probe_mock
        await session.on_bar(Bar("BTC/USDT", 20_000, 100.0, 101.0, 99.0, 100.0, 10.0))
        probe_mock.assert_awaited_once()

        # Reconcile after reconnect: clean WAL passes; unresolved WAL intent fails closed
        session._build_reconciliation_engine()
        assert session._reconciliation_engine is not None
        clean_rep = MagicMock()
        clean_rep.status = "completed"
        clean_rep.discrepancies.total_discrepancies = 0
        session._reconciliation_engine.run_daily_reconciliation = AsyncMock(return_value=clean_rep)
        assert await session.reconcile_after_reconnect() is True

        # Track an open exchange order + local order + unresolved WAL intent -> returns False
        session._execution.order_manager.track(
            OrderRequest(
                symbol="BTC/USDT",
                side=OrderSide.BUY,
                order_type="market",
                quantity=1.0,
            )
        )
        session._execution._gateway.query_open_orders = AsyncMock(
            return_value=[
                OpenOrder(
                    id="ex-1",
                    symbol="BTC/USDT",
                    side="buy",
                    order_type="limit",
                    price=100.0,
                    filled_amount=0.0,
                    status="open",
                    timestamp=20_000.0,
                ),
                OpenOrder(
                    id="",
                    symbol="BTC/USDT",
                    side="buy",
                    order_type="limit",
                    price=100.0,
                    filled_amount=0.0,
                    status="open",
                    timestamp=20_000.0,
                ),
            ]
        )
        session.wal.log_intent(
            Order(
                order_id="",
                client_order_id="cid-unresolved",
                symbol="BTC/USDT",
                side=OrderSide.BUY,
                order_type="market",
                quantity=1.0,
                price=100.0,
                strategy_id="s1",
            )
        )
        assert await session.reconcile_after_reconnect() is False

        # When gateway is None during WAL reconnect, open_ids defaults to empty set cleanly
        orig_gw = session._execution._gateway
        session._execution._gateway = None
        assert await session.reconcile_after_reconnect() is False
        session._execution._gateway = orig_gw

        # Canary rollback wired to ModelRegistry.retire_on_rollback
        retired = session.check_canary_rollback(
            drift_action=FallbackAction.DETERMINISTIC_FALLBACK.value
        )
        assert retired is not None
        assert retired["status"] == STATUS_REJECTED
        assert retired["promotion_stage"] == PromotionStage.RETIRED.value
        await session.stop()

        # 2. Blank wal_path / audit_log_path + unbound rollback returns None cleanly
        cfg2 = AppConfig()
        cfg2.state.enabled = True
        cfg2.state.wal_path = ""
        cfg2.state.audit_log_path = ""
        s2 = TradingSession(cfg2, [])
        assert s2.wal is None
        assert isinstance(s2.audit_sink, NullDecisionAuditSink)
        assert s2.check_canary_rollback(error_budget_exhausted=True) is None
        s2._reconciliation_engine = MagicMock(
            run_daily_reconciliation=AsyncMock(return_value=clean_rep)
        )
        assert await s2.reconcile_after_reconnect() is True

    @pytest.mark.asyncio
    async def test_replay_wires_deterministic_clock_and_ids(self) -> None:
        s1 = build_session("mean_reversion")
        s2 = build_multi_symbol_session("mean_reversion", ["BTC/USDT", "ETH/USDT"])
        assert isinstance(s1._clock, ReplayClock)
        assert isinstance(s1._id_provider, DeterministicIdProvider)
        assert s1._deterministic_replay is True
        assert isinstance(s2._clock, ReplayClock)
        assert isinstance(s2._id_provider, DeterministicIdProvider)
        assert s2._deterministic_replay is True

        bars = pd.DataFrame(
            {
                "timestamp": [1700000000000 + i * 3_600_000 for i in range(40)],
                "open": [100.0 + (i % 5) for i in range(40)],
                "high": [102.0 + (i % 5) for i in range(40)],
                "low": [98.0 + (i % 5) for i in range(40)],
                "close": [100.0 + (i % 5) for i in range(40)],
                "volume": [1000.0] * 40,
            }
        )
        c1 = await replay(build_session("mean_reversion"), bars, "BTC/USDT")
        c2 = await replay(build_session("mean_reversion"), bars, "BTC/USDT")
        assert c1 == c2

    def test_algo_inventory_yaml_is_rts6_machine_readable(self) -> None:
        inv_path = Path(__file__).resolve().parents[2] / "quantflow/config/algo_inventory.yaml"
        assert inv_path.is_file()
        data = yaml.safe_load(inv_path.read_text(encoding="utf-8"))
        assert isinstance(data, dict)
        algos = data.get("algorithms", [])
        assert len(algos) >= 3
        for item in algos:
            for key in (
                "algo_id",
                "owner",
                "operator",
                "venue",
                "strategy_version",
                "risk_limits",
                "max_notional_usd",
                "status",
                "last_conformance_utc",
            ):
                assert key in item
