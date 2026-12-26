"""W3-PR6 unit tests: 4-Stage PromotionGateFSM, mid-soak ModelRegistry fix, and ML Test Score gate."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import pytest

from quantflow.common.drift_protocol import FallbackAction
from quantflow.common.promotion_governance import DualHumanApproval, sign_human_approval
from quantflow.strategy.model_registry import (
    STATUS_LIVE,
    STATUS_PAPER,
    STATUS_REJECTED,
    ModelRegistry,
    ModelRegistryError,
)
from quantflow.strategy.validation.cost_fidelity import build_funding_tca
from quantflow.strategy.validation.paper_readiness import (
    PaperReadinessConfig,
    PaperReadinessError,
    check_paper_readiness,
    is_retryable_soak_failure,
)
from quantflow.strategy.validation.promotion_fsm import (
    HumanLiveApproval,
    PromotionGateFSM,
    PromotionStage,
)
from scripts.ml_test_score_gate import RUBRIC_ITEMS, evaluate_ml_test_score
from scripts.ml_test_score_gate import main as ml_score_main


def _go_report() -> dict[str, Any]:
    return {
        "decision": "GO",
        "fee_slip_grid": [
            {"taker_fee": 0.0, "slippage": 0.0, "sharpe": 1.2, "return_pct": 25.0},
            {"taker_fee": 0.001, "slippage": 0.001, "sharpe": 0.7, "return_pct": 12.0},
        ],
        "funding_tca": build_funding_tca(mode="assumption"),
        "execution_path": "paper_replay",
        "data_fingerprint": {"aggregate": "w3-pr6-fingerprint"},
    }


class TestPromotionGateFSM:
    def test_stage_0_to_1_pass_and_fail_branches(self) -> None:
        ok = PromotionGateFSM.evaluate_stage_0_to_1(
            lookahead_clean=True,
            deterministic_replay_ok=True,
            dsr=0.97,
            pbo=0.12,
            min_trl_passed=True,
            cost_grid_passed=True,
            model5_excess_positive=True,
        )
        assert ok.allowed is True
        assert ok.from_stage == PromotionStage.STAGE_0_RESEARCH
        assert ok.to_stage == PromotionStage.STAGE_1_CONFORMANCE
        assert ok.to_dict()["to_stage"] == "stage_1_conformance"

        failed = PromotionGateFSM.evaluate_stage_0_to_1(
            lookahead_clean=False,
            deterministic_replay_ok=False,
            dsr=math.nan,
            pbo=0.35,
            min_trl_passed=False,
            cost_grid_passed=False,
            model5_excess_positive=False,
        )
        assert failed.allowed is False
        assert failed.to_stage == PromotionStage.STAGE_0_RESEARCH
        assert failed.retryable is True
        assert len(failed.reasons) == 7

    def test_stage_1_to_2_pass_and_fail_branches(self) -> None:
        ok = PromotionGateFSM.evaluate_stage_1_to_2(
            manifest_verified=True,
            conformance_passed=True,
            ml_test_score_min=5.5,
            pretrade_guard_passed=True,
            kill_switch_drill_passed=True,
        )
        assert ok.allowed is True
        assert ok.to_stage == PromotionStage.STAGE_2_SHADOW

        failed = PromotionGateFSM.evaluate_stage_1_to_2(
            manifest_verified=False,
            conformance_passed=False,
            ml_test_score_min=3.0,
            pretrade_guard_passed=False,
            kill_switch_drill_passed=False,
        )
        assert failed.allowed is False
        assert failed.to_stage == PromotionStage.STAGE_1_CONFORMANCE
        assert failed.retryable is True
        assert len(failed.reasons) == 5

    def test_stage_2_to_3_all_guards_and_mid_soak_retryable(self) -> None:
        hmac_key = "w3-pr6-promotion-hmac-key"
        ts = "2026-12-26T00:00:00Z"
        legacy_single = HumanLiveApproval(
            approved_by="ops-lead",
            approval_signature="hmac-sha256:" + "a" * 64,
            notional_cap_usd=25_000.0,
            approved_at=ts,
        )
        assert legacy_single.validate() == []
        assert legacy_single.to_dict()["notional_cap_usd"] == 25_000.0

        # Single regex-only HumanLiveApproval MUST be rejected fail-closed
        single_rejected = PromotionGateFSM.evaluate_stage_2_to_3(
            paper_readiness_passed=True,
            human_approval=legacy_single,
        )
        assert single_rejected.allowed is False
        assert any("DualHumanApproval" in r for r in single_rejected.reasons)

        valid_approval = DualHumanApproval(
            model_id="m-fsm",
            notional_cap_usd=25_000.0,
            primary=sign_human_approval(
                model_id="m-fsm",
                notional_cap_usd=25_000.0,
                approver_id="ops-lead",
                role="ops_lead",
                signed_at_utc=ts,
                hmac_key=hmac_key,
            ),
            secondary=sign_human_approval(
                model_id="m-fsm",
                notional_cap_usd=25_000.0,
                approver_id="risk-officer",
                role="risk_officer",
                signed_at_utc=ts,
                hmac_key=hmac_key,
            ),
        )

        ok = PromotionGateFSM.evaluate_stage_2_to_3(
            paper_readiness_passed=True,
            implementation_shortfall_pct=18.5,
            max_psi=0.08,
            human_approval=valid_approval,
            approval_hmac_key=hmac_key,
            expected_model_id="m-fsm",
            override_rate=0.04,
            override_sample_count=30,
        )
        assert ok.allowed is True
        assert ok.to_stage == PromotionStage.STAGE_3_CANARY_LIVE

        # Mid-soak failure stays in STAGE_2_SHADOW (retryable=True)
        mid_soak_custom = PromotionGateFSM.evaluate_stage_2_to_3(
            paper_readiness_passed=False,
            paper_readiness_reasons=("paper_days=3 < 7",),
            human_approval=valid_approval,
            approval_hmac_key=hmac_key,
        )
        assert mid_soak_custom.allowed is False
        assert mid_soak_custom.to_stage == PromotionStage.STAGE_2_SHADOW
        assert mid_soak_custom.retryable is True
        assert "paper_days=3 < 7" in mid_soak_custom.reasons

        # Default reason when paper_readiness_reasons is empty + missing approval
        mid_soak_default = PromotionGateFSM.evaluate_stage_2_to_3(
            paper_readiness_passed=False,
            human_approval=None,
            require_human_approval=True,
        )
        assert mid_soak_default.allowed is False
        assert mid_soak_default.retryable is True
        assert any("soak" in r for r in mid_soak_default.reasons)
        assert any("DualHumanApproval" in r for r in mid_soak_default.reasons)

        # Invalid approval, IS > 50%, PSI >= 0.20, Override > 8%, AI bypass lane
        bad_approval = HumanLiveApproval(
            approved_by=" ",
            approval_signature="",
            notional_cap_usd=-10.0,
        )
        blocked = PromotionGateFSM.evaluate_stage_2_to_3(
            paper_readiness_passed=True,
            implementation_shortfall_pct=55.0,
            max_psi=0.24,
            human_approval=bad_approval,
            override_rate=0.12,
            override_sample_count=25,
            ai_bypass_lane=True,
        )
        assert blocked.allowed is False
        assert blocked.to_stage == PromotionStage.STAGE_2_SHADOW
        assert blocked.retryable is False
        assert len(blocked.reasons) == 8

        # Optional human approval disabled succeeds when other checks pass
        optional_ok = PromotionGateFSM.evaluate_stage_2_to_3(
            paper_readiness_passed=True,
            human_approval=None,
            require_human_approval=False,
            override_rate=0.5,
            override_sample_count=5,
        )
        assert optional_ok.allowed is True

    def test_live_rollback_triggers_and_no_op(self) -> None:
        stay = PromotionGateFSM.evaluate_live_rollback(
            error_budget_exhausted=False,
            drift_action=FallbackAction.THROTTLE_50,
            override_governance_state="LIMIT",
        )
        assert stay.rollback_triggered is False
        assert stay.allowed is False
        assert stay.to_stage == PromotionStage.STAGE_3_CANARY_LIVE

        retire = PromotionGateFSM.evaluate_live_rollback(
            error_budget_exhausted=True,
            drift_action=FallbackAction.DETERMINISTIC_FALLBACK,
            override_governance_state="BLOCK",
        )
        assert retire.rollback_triggered is True
        assert retire.allowed is True
        assert retire.to_stage == PromotionStage.RETIRED
        assert len(retire.reasons) == 3

        retire_str = PromotionGateFSM.evaluate_live_rollback(
            drift_action="halt_entries",
        )
        assert retire_str.rollback_triggered is True
        assert retire_str.to_stage == PromotionStage.RETIRED


class TestModelRegistryPromotionAndRollback:
    def test_mid_soak_keeps_paper_shadow_and_subsequent_promotion_succeeds(
        self, tmp_path: Path
    ) -> None:
        assert PaperReadinessError.retryable is True
        fail_res = check_paper_readiness({"paper_days": 2, "fills": 5})
        assert is_retryable_soak_failure(fail_res) is True
        pass_res = check_paper_readiness(
            {"paper_days": 14, "fills": 30},
            config=PaperReadinessConfig(min_paper_days=7, min_fills=20),
        )
        assert is_retryable_soak_failure(pass_res) is False

        reg = ModelRegistry(tmp_path, require_human_approval=True)
        entry = reg.register("m-soak", "LGBM", "dag-h1", _go_report())
        assert entry["status"] == STATUS_PAPER
        assert entry["promotion_stage"] == PromotionStage.STAGE_1_CONFORMANCE.value
        entry = reg.advance_to_shadow(
            "m-soak",
            manifest_verified=True,
            conformance_passed=True,
            ml_test_score_min=4.0,
            pretrade_guard_passed=True,
            kill_switch_drill_passed=True,
        )
        assert entry["promotion_stage"] == PromotionStage.STAGE_2_SHADOW.value

        # Mid-soak attempt fails closed WITHOUT killing the candidate
        with pytest.raises(ModelRegistryError, match="paper readiness"):
            reg.promote_to_live("m-soak", paper_evidence={"paper_days": 3, "fills": 10})
        mid = reg.get("m-soak")
        assert mid is not None
        assert mid["status"] == STATUS_PAPER
        assert mid["promotion_stage"] == PromotionStage.STAGE_2_SHADOW.value

        # Missing human approval keeps candidate in STAGE_2_SHADOW
        reg.attach_paper_evidence("m-soak", {"paper_days": 30, "fills": 40})
        with pytest.raises(ModelRegistryError, match="DualHumanApproval"):
            reg.promote_to_live("m-soak")
        still_shadow = reg.get("m-soak")
        assert still_shadow is not None
        assert still_shadow["status"] == STATUS_PAPER

        # Override rate > 8% blocks promotion while keeping STAGE_2_SHADOW
        hmac_key = "soak-dual-approval-key"
        ts = "2026-12-26T00:00:00Z"
        approval = DualHumanApproval(
            model_id="m-soak",
            notional_cap_usd=10_000.0,
            primary=sign_human_approval(
                model_id="m-soak",
                notional_cap_usd=10_000.0,
                approver_id="risk-officer",
                role="risk_officer",
                signed_at_utc=ts,
                hmac_key=hmac_key,
            ),
            secondary=sign_human_approval(
                model_id="m-soak",
                notional_cap_usd=10_000.0,
                approver_id="ops-lead",
                role="ops_lead",
                signed_at_utc=ts,
                hmac_key=hmac_key,
            ),
        )
        with pytest.raises(ModelRegistryError, match="Override Rate"):
            reg.promote_to_live(
                "m-soak",
                human_approval=approval,
                approval_hmac_key=hmac_key,
                override_rate=0.11,
                override_sample_count=25,
            )

        # Clean promotion to STAGE_3_CANARY_LIVE succeeds
        live = reg.promote_to_live(
            "m-soak",
            human_approval=approval,
            approval_hmac_key=hmac_key,
            override_rate=0.05,
            override_sample_count=25,
            implementation_shortfall_pct=15.0,
            max_psi=0.06,
        )
        assert live["status"] == STATUS_LIVE
        assert live["promotion_stage"] == PromotionStage.STAGE_3_CANARY_LIVE.value
        assert live["human_approval"]["primary"]["approver_id"] == "risk-officer"

        # No-op rollback check keeps model live
        unchanged = reg.retire_on_rollback("m-soak")
        assert unchanged["status"] == STATUS_LIVE

        # Drift fallback triggers automatic retirement to RETIRED
        retired = reg.retire_on_rollback(
            "m-soak",
            drift_action=FallbackAction.DETERMINISTIC_FALLBACK,
        )
        assert retired["status"] == STATUS_REJECTED
        assert retired["promotion_stage"] == PromotionStage.RETIRED.value
        assert retired["rollback_reasons"]

    def test_retire_on_rollback_guards_missing_and_non_live(self, tmp_path: Path) -> None:
        reg = ModelRegistry(tmp_path)
        with pytest.raises(ModelRegistryError, match="not found"):
            reg.retire_on_rollback("missing")
        reg.register("m-paper", "RF", "h", _go_report())
        with pytest.raises(ModelRegistryError, match="not live"):
            reg.retire_on_rollback("m-paper", error_budget_exhausted=True)

        # Explicit require_human_approval=False override on strict registry works
        strict_reg = ModelRegistry(tmp_path / "strict", require_human_approval=True)
        strict_reg.register("m-ov", "RF", "h", _go_report())
        strict_reg.advance_to_shadow(
            "m-ov",
            manifest_verified=True,
            conformance_passed=True,
            ml_test_score_min=4.0,
            pretrade_guard_passed=True,
            kill_switch_drill_passed=True,
        )
        promoted = strict_reg.promote_to_live(
            "m-ov",
            paper_evidence={"paper_days": 30, "fills": 30},
            require_human_approval=False,
        )
        assert promoted["status"] == STATUS_LIVE


class TestMLTestScoreGate:
    def test_repo_passes_28_item_google_ml_test_score_above_3(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert len(RUBRIC_ITEMS) == 28
        repo_root = Path(__file__).resolve().parents[2]
        report = evaluate_ml_test_score(repo_root, min_score=3.0)
        assert report["total_items"] == 28
        assert report["passed"] is True
        assert report["weakest_score"] > 3.0
        for score in report["pillar_scores"].values():
            assert score > 3.0

        # CLI human output & JSON output return 0
        assert ml_score_main(["--repo-root", str(repo_root)]) == 0
        assert "Result: PASS" in capsys.readouterr().out
        assert ml_score_main(["--repo-root", str(repo_root), "--json"]) == 0
        assert '"passed": true' in capsys.readouterr().out

    def test_cli_fails_when_threshold_exceeds_max_or_empty_repo(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        repo_root = Path(__file__).resolve().parents[2]
        assert ml_score_main(["--repo-root", str(repo_root), "--min-score", "7.1"]) == 1
        assert "Result: FAIL" in capsys.readouterr().out

        # Empty repo scores 0.0 on all pillars and reports missing evidence
        empty_report = evaluate_ml_test_score(tmp_path, min_score=3.0)
        assert empty_report["passed"] is False
        assert empty_report["weakest_score"] == 0.0
        assert ml_score_main(["--repo-root", str(tmp_path)]) == 1
        assert "missing file:" in capsys.readouterr().out
