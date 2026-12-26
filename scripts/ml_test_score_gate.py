#!/usr/bin/env python3
"""Google ML Test Score (28-item rubric) programmatic CI gate (W3-PR6).

Implements Breck et al. (2017) *The ML Test Score: A Rubric for ML Production
Readiness and Technical Debt Reduction* across four pillars (7 items each):

- Data (D1..D7)
- Model (M1..M7)
- Infrastructure (I1..I7)
- Monitoring (O1..O7)

Scoring per item:
- ``1.0``: both implementation evidence (code files + required symbols) AND
  automated verification evidence (unit/integration tests or CI gates) exist.
- ``0.5``: only implementation evidence exists (missing automated test/gate).
- ``0.0``: implementation evidence is missing.

The overall score is the **weakest-link** pillar score ``min(data, model,
infra, monitor)`` (out of ``7.0``). Exits ``0`` iff ``weakest_link > min_score``
(default ``3.5``), otherwise ``1``.
"""

from __future__ import annotations

import argparse
import ast
import json
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class EvidenceSpec:
    """One filesystem + symbol/token evidence requirement."""

    relpath: str
    required_tokens: tuple[str, ...] = ()


@dataclass(frozen=True)
class RubricItem:
    """One Google ML Test Score checklist item."""

    item_id: str
    pillar: str
    title: str
    code_evidence: tuple[EvidenceSpec, ...]
    test_evidence: tuple[EvidenceSpec, ...]


RUBRIC_ITEMS: tuple[RubricItem, ...] = (
    # ---------------- Pillar 1: Data (7 items) ----------------
    RubricItem(
        item_id="D1",
        pillar="data",
        title="Feature expectations captured in typed schema & contract",
        code_evidence=(
            EvidenceSpec("quantflow/common/feature_protocol.py", ("FeatureSpec", "FeatureFrame")),
        ),
        test_evidence=(
            EvidenceSpec("tests/unit/test_w1_pr2_canonical_pit_data.py", ("FeatureSpec",)),
        ),
    ),
    RubricItem(
        item_id="D2",
        pillar="data",
        title="All features are beneficial (drift sensitivity & pruning)",
        code_evidence=(
            EvidenceSpec("quantflow/strategy/drift_monitor.py", ("feature_psi",)),
            EvidenceSpec("quantflow/strategy/research/iaf_prune_cpcv.py", ("run_iaf_prune_cpcv",)),
        ),
        test_evidence=(
            EvidenceSpec(
                "tests/unit/test_w3_pr1_drift_artifacts_trust.py", ("DefaultDriftMonitor",)
            ),
        ),
    ),
    RubricItem(
        item_id="D3",
        pillar="data",
        title="No feature's cost is too much (bounded warmup & store caching)",
        code_evidence=(EvidenceSpec("quantflow/data/feature_store.py", ("FeatureStore",)),),
        test_evidence=(
            EvidenceSpec("tests/unit/test_w1_pr2_canonical_pit_data.py", ("FeatureStore",)),
        ),
    ),
    RubricItem(
        item_id="D4",
        pillar="data",
        title="Privacy, secret redaction, and PIT zero-lookahead invariants",
        code_evidence=(
            EvidenceSpec("quantflow/common/redaction.py", ("SECRET_ENV_NAMES",)),
            EvidenceSpec("quantflow/strategy/validation/lookahead.py", ("scan_strategy",)),
        ),
        test_evidence=(EvidenceSpec("tests/unit/test_w1_pr2_canonical_pit_data.py", ("compute",)),),
    ),
    RubricItem(
        item_id="D5",
        pillar="data",
        title="New features can be added quickly via factor registry",
        code_evidence=(EvidenceSpec("quantflow/indicators/base.py", ("FactorRegistry",)),),
        test_evidence=(EvidenceSpec("tests/unit/test_indicators.py", ("FactorRegistry",)),),
    ),
    RubricItem(
        item_id="D6",
        pillar="data",
        title="Data pipeline tested for quality, gaps, and causal cleaning",
        code_evidence=(
            EvidenceSpec("quantflow/data/dq_monitor.py", ("validate_bar",)),
            EvidenceSpec("quantflow/data/cleaner.py", ("clean_ohlcv",)),
        ),
        test_evidence=(
            EvidenceSpec("tests/unit/test_w1_pr2_canonical_pit_data.py", ("DataQualityMonitor",)),
        ),
    ),
    RubricItem(
        item_id="D7",
        pillar="data",
        title="Feature generation code shared identically between training & serving",
        code_evidence=(
            EvidenceSpec(
                "quantflow/indicators/canonical_pipeline.py",
                ("DefaultCanonicalFeaturePipeline", "dag_hash", "compute_bar"),
            ),
        ),
        test_evidence=(
            EvidenceSpec("tests/unit/test_w1_pr2_canonical_pit_data.py", ("dag_hash",)),
        ),
    ),
    # ---------------- Pillar 2: Model (7 items) ----------------
    RubricItem(
        item_id="M1",
        pillar="model",
        title="Model specs reviewed and registered fail-closed",
        code_evidence=(EvidenceSpec("quantflow/strategy/model_registry.py", ("ModelRegistry",)),),
        test_evidence=(
            EvidenceSpec("tests/unit/test_ai_training_registry.py", ("ModelRegistry",)),
        ),
    ),
    RubricItem(
        item_id="M2",
        pillar="model",
        title="Offline proxy metrics correlated with live execution costs (4-component IS)",
        code_evidence=(
            EvidenceSpec(
                "quantflow/strategy/validation/cost_fidelity.py", ("assert_promotion_cost_ready",)
            ),
            EvidenceSpec(
                "quantflow/strategy/research/tca_is.py", ("ImplementationShortfallReport",)
            ),
        ),
        test_evidence=(
            EvidenceSpec(
                "tests/unit/test_w2_pr1_fidelity_and_is.py",
                ("compute_implementation_shortfall",),
            ),
        ),
    ),
    RubricItem(
        item_id="M3",
        pillar="model",
        title="All hyperparameters tuned reproducibly with full trial ledger",
        code_evidence=(
            EvidenceSpec("quantflow/strategy/research/optimizer.py", ("StrategyOptimizer",)),
            EvidenceSpec(
                "quantflow/strategy/validation/trial_ledger_sqlite.py", ("SQLiteTrialLedger",)
            ),
        ),
        test_evidence=(
            EvidenceSpec("tests/unit/test_w2_pr2_trial_ledger.py", ("SQLiteTrialLedger",)),
        ),
    ),
    RubricItem(
        item_id="M4",
        pillar="model",
        title="Impact of model staleness & TTL measured and enforced",
        code_evidence=(
            EvidenceSpec("quantflow/strategy/model_artifact.py", ("max_age_hours",)),
            EvidenceSpec("quantflow/strategy/drift_monitor.py", ("evaluate",)),
        ),
        test_evidence=(
            EvidenceSpec("tests/unit/test_w3_pr1_drift_artifacts_trust.py", ("max_age_hours",)),
        ),
    ),
    RubricItem(
        item_id="M5",
        pillar="model",
        title="Simpler baseline models compared via net benchmark excess gate",
        code_evidence=(
            EvidenceSpec(
                "quantflow/strategy/research/benchmark_excess.py", ("gate_beats_benchmark",)
            ),
            EvidenceSpec(
                "quantflow/strategy/templates/trend_following.py", ("TrendFollowingStrategy",)
            ),
        ),
        test_evidence=(
            EvidenceSpec("tests/unit/test_w2_pr3_stat_gates_golden.py", ("benchmark_close",)),
        ),
    ),
    RubricItem(
        item_id="M6",
        pillar="model",
        title="Model quality calibrated with uncertainty bounds & local attributions",
        code_evidence=(
            EvidenceSpec("quantflow/common/models.py", ("confidence_interval", "top_attributions")),
            EvidenceSpec("quantflow/strategy/validation/dsr.py", ("deflated_sharpe_ratio",)),
        ),
        test_evidence=(
            EvidenceSpec(
                "tests/unit/test_w3_pr1_drift_artifacts_trust.py", ("confidence_interval",)
            ),
        ),
    ),
    RubricItem(
        item_id="M7",
        pillar="model",
        title="Model evaluated across regimes and purged OOS slices (CPCV/PBO/WFO)",
        code_evidence=(
            EvidenceSpec("quantflow/strategy/validation/cpcv.py", ("cpcv_backtest",)),
            EvidenceSpec("quantflow/strategy/validation/pbo.py", ("probability_of_overfitting",)),
            EvidenceSpec("quantflow/strategy/validation/wfo.py", ("walk_forward_optimization",)),
        ),
        test_evidence=(
            EvidenceSpec("tests/unit/test_w2_pr3_stat_gates_golden.py", ("deflated_sharpe_ratio",)),
        ),
    ),
    # ---------------- Pillar 3: Infrastructure (7 items) ----------------
    RubricItem(
        item_id="I1",
        pillar="infra",
        title="Training & replay are deterministic and reproducible",
        code_evidence=(
            EvidenceSpec("quantflow/common/clock.py", ("ReplayClock",)),
            EvidenceSpec("quantflow/strategy/ai_training.py", ("AITrainingPipeline",)),
        ),
        test_evidence=(
            EvidenceSpec("tests/unit/test_w1_pr1_deterministic_kernel.py", ("ReplayClock",)),
        ),
    ),
    RubricItem(
        item_id="I2",
        pillar="infra",
        title="Model specification code is unit tested with strict branch coverage",
        code_evidence=(EvidenceSpec("pyproject.toml", ("branch = true", "fail_under = 100")),),
        test_evidence=(
            EvidenceSpec(
                "tests/unit/test_w3_pr1_drift_artifacts_trust.py",
                ("ModelArtifactLoader", "DefaultDriftMonitor"),
            ),
        ),
    ),
    RubricItem(
        item_id="I3",
        pillar="infra",
        title="Full ML/trading pipeline has end-to-end integration tests",
        code_evidence=(EvidenceSpec("quantflow/trading/session.py", ("TradingSession",)),),
        test_evidence=(
            EvidenceSpec("tests/integration/test_paper_session_lifecycle.py", ("TradingSession",)),
            EvidenceSpec(
                "tests/integration/test_paper_reconcile_killswitch.py", ("TradingSession",)
            ),
        ),
    ),
    RubricItem(
        item_id="I4",
        pillar="infra",
        title="Model quality & 4-stage promotion gate verified before serving",
        code_evidence=(
            EvidenceSpec("quantflow/strategy/validation/promotion_fsm.py", ("PromotionGateFSM",)),
            EvidenceSpec("quantflow/strategy/validation/gate.py", ("validation_gate",)),
        ),
        test_evidence=(
            EvidenceSpec(
                "tests/unit/test_w3_pr6_promotion_fsm_and_ml_score.py", ("PromotionGateFSM",)
            ),
        ),
    ),
    RubricItem(
        item_id="I5",
        pillar="infra",
        title="Signed model artifact manifests & SHA-256 verification before load",
        code_evidence=(
            EvidenceSpec("quantflow/strategy/model_artifact.py", ("ModelArtifactLoader",)),
            EvidenceSpec("quantflow/common/drift_protocol.py", ("ModelArtifactManifest",)),
        ),
        test_evidence=(
            EvidenceSpec(
                "tests/unit/test_w3_pr1_drift_artifacts_trust.py", ("ModelArtifactLoader",)
            ),
        ),
    ),
    RubricItem(
        item_id="I6",
        pillar="infra",
        title="Models & execution can be rolled back safely via FSM + KillSwitch + WAL",
        code_evidence=(
            EvidenceSpec(
                "quantflow/strategy/validation/promotion_fsm.py", ("evaluate_live_rollback",)
            ),
            EvidenceSpec("quantflow/execution/kill_switch.py", ("KillSwitch",)),
            EvidenceSpec("quantflow/execution/wal.py", ("SqliteOrderWal",)),
        ),
        test_evidence=(
            EvidenceSpec(
                "tests/unit/test_w1_pr3_wal_hardguard_audit_chaos.py", ("SqliteOrderWal",)
            ),
            EvidenceSpec(
                "tests/unit/test_w3_pr6_promotion_fsm_and_ml_score.py", ("retire_on_rollback",)
            ),
        ),
    ),
    RubricItem(
        item_id="I7",
        pillar="infra",
        title="CI enforces OpenAPI/TS contracts, WCAG, architecture layers & ML Test Score",
        code_evidence=(
            EvidenceSpec(
                ".github/workflows/ci.yml",
                ("export_station_openapi.py --check", "wcag_audit.py", "ml_test_score_gate.py"),
            ),
            EvidenceSpec("scripts/export_station_openapi.py", ("main",)),
        ),
        test_evidence=(
            EvidenceSpec("tests/unit/test_architecture_layers.py", ("ALLOWED_DYNAMIC_IMPORTS",)),
            EvidenceSpec(
                "tests/unit/test_web_contracts.py", ("test_openapi_schema_and_exporter_check",)
            ),
        ),
    ),
    # ---------------- Pillar 4: Monitoring (7 items) ----------------
    RubricItem(
        item_id="O1",
        pillar="monitor",
        title="Upstream data dependency freshness & DQ monitored continuously",
        code_evidence=(
            EvidenceSpec("quantflow/data/dq_monitor.py", ("DataQualityMonitor",)),
            EvidenceSpec("quantflow/monitoring/metrics.py", ("update_session_health",)),
        ),
        test_evidence=(
            EvidenceSpec("tests/unit/test_w1_pr2_canonical_pit_data.py", ("DataQualityMonitor",)),
        ),
    ),
    RubricItem(
        item_id="O2",
        pillar="monitor",
        title="Training-serving feature & covariate drift (PSI/KS/Wasserstein) monitored",
        code_evidence=(
            EvidenceSpec(
                "quantflow/strategy/drift_monitor.py",
                ("compute_feature_psi", "ks_2samp", "wasserstein_distance"),
            ),
            EvidenceSpec("quantflow/monitoring/metrics.py", ("ML_COVARIATE_PSI",)),
        ),
        test_evidence=(
            EvidenceSpec(
                "tests/unit/test_w3_pr1_drift_artifacts_trust.py",
                ("DefaultDriftMonitor", "max_psi"),
            ),
        ),
    ),
    RubricItem(
        item_id="O3",
        pillar="monitor",
        title="Numerical stability, NaN/Inf fail-closed invariants & hard pre-trade guards",
        code_evidence=(
            EvidenceSpec("quantflow/signal/risk_engine.py", ("dry_run_check",)),
            EvidenceSpec("quantflow/execution/pretrade_guard.py", ("GatewayPreTradeGuard",)),
        ),
        test_evidence=(
            EvidenceSpec("tests/unit/test_w0_pr3_risk_engine_hardening.py", ("RiskEngine",)),
        ),
    ),
    RubricItem(
        item_id="O4",
        pillar="monitor",
        title="Computational performance & SLO latency histograms tracked",
        code_evidence=(
            EvidenceSpec(
                "quantflow/monitoring/metrics.py",
                ("BAR_PROCESSING_LATENCY", "ORDER_LATENCY"),
            ),
        ),
        test_evidence=(
            EvidenceSpec(
                "tests/unit/test_web_killswitch_auth_parity.py",
                ("test_kill_switch_http_status_semantics",),
            ),
        ),
    ),
    RubricItem(
        item_id="O5",
        pillar="monitor",
        title="Model concept drift (rolling IC, Brier delta, Page-Hinkley) monitored",
        code_evidence=(
            EvidenceSpec("quantflow/strategy/drift_monitor.py", ("page_hinkley_triggered",)),
            EvidenceSpec("quantflow/monitoring/metrics.py", ("ML_CONCEPT_BRIER_DELTA",)),
        ),
        test_evidence=(
            EvidenceSpec(
                "tests/unit/test_w3_pr1_drift_artifacts_trust.py", ("page_hinkley_detect",)
            ),
        ),
    ),
    RubricItem(
        item_id="O6",
        pillar="monitor",
        title="Human-in-the-loop calibrated trust & Override Rate hash-chain monitored",
        code_evidence=(
            EvidenceSpec("quantflow/web/history.py", ("verify_human_override_chain",)),
            EvidenceSpec("quantflow/monitoring/metrics.py", ("HUMAN_OVERRIDE_RATE",)),
        ),
        test_evidence=(
            EvidenceSpec(
                "tests/unit/test_whatif_and_override_ledger.py", ("verify_human_override_chain",)
            ),
        ),
    ),
    RubricItem(
        item_id="O7",
        pillar="monitor",
        title="Automated de-risking (never unsupervised retrain) & exchange reconciliation",
        code_evidence=(
            EvidenceSpec(
                "quantflow/common/drift_protocol.py", ("DETERMINISTIC_FALLBACK", "HALT_ENTRIES")
            ),
            EvidenceSpec("quantflow/reconciliation/engine.py", ("ReconciliationEngine",)),
        ),
        test_evidence=(
            EvidenceSpec(
                "tests/unit/test_w3_pr1_drift_artifacts_trust.py", ("DETERMINISTIC_FALLBACK",)
            ),
        ),
    ),
)

PILLARS: tuple[str, ...] = ("data", "model", "infra", "monitor")


def _extract_python_ast_info(tree: ast.AST) -> tuple[set[str], int]:
    """Collect AST-verified symbol names and count of asserting behavioral tests."""
    symbols: set[str] = set()
    asserting_tests = 0
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            symbols.add(node.name)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith(
                "test_"
            ):
                has_assert = any(
                    isinstance(sub, ast.Assert)
                    or (
                        isinstance(sub, ast.Call)
                        and isinstance(sub.func, ast.Attribute)
                        and sub.func.attr in {"raises", "warns"}
                    )
                    for sub in ast.walk(node)
                )
                if has_assert:
                    asserting_tests += 1
        elif isinstance(node, ast.Name):
            symbols.add(node.id)
        elif isinstance(node, ast.Attribute):
            symbols.add(node.attr)
        elif isinstance(node, ast.alias):
            symbols.add(node.name.split(".")[-1])
            if node.asname:
                symbols.add(node.asname)
        elif isinstance(node, ast.keyword) and node.arg:
            symbols.add(node.arg)
    return symbols, asserting_tests


def _check_evidence(
    repo_root: Path,
    specs: Sequence[EvidenceSpec],
    *,
    is_test: bool = False,
) -> tuple[bool, list[str]]:
    missing: list[str] = []
    for spec in specs:
        target = repo_root / spec.relpath
        if not target.is_file():
            missing.append(f"missing file: {spec.relpath}")
            continue
        text = target.read_text(encoding="utf-8", errors="replace")
        if target.suffix == ".py":
            try:
                tree = ast.parse(text, filename=spec.relpath)
            except SyntaxError as exc:
                missing.append(f"syntax error in {spec.relpath}: {exc}")
                continue
            symbols, asserting_tests = _extract_python_ast_info(tree)
            for token in spec.required_tokens:
                if token not in symbols:
                    missing.append(f"missing AST symbol {token!r} in {spec.relpath}")
            if is_test and asserting_tests == 0:
                missing.append(f"no behavioral asserting test functions in {spec.relpath}")
        else:
            for token in spec.required_tokens:
                if token not in text:
                    missing.append(f"missing token {token!r} in {spec.relpath}")
    return len(missing) == 0, missing


def evaluate_ml_test_score(
    repo_root: Path,
    *,
    min_score: float = 3.5,
) -> dict[str, Any]:
    """Evaluate all 28 Google ML Test Score items against ``repo_root``."""
    pillar_scores: dict[str, float] = {pillar: 0.0 for pillar in PILLARS}
    items_report: list[dict[str, Any]] = []

    for item in RUBRIC_ITEMS:
        code_ok, code_missing = _check_evidence(repo_root, item.code_evidence, is_test=False)
        test_ok, test_missing = _check_evidence(repo_root, item.test_evidence, is_test=True)
        if code_ok and test_ok:
            score = 1.0
        elif code_ok:
            score = 0.5
        else:
            score = 0.0
        pillar_scores[item.pillar] += score
        items_report.append(
            {
                "id": item.item_id,
                "pillar": item.pillar,
                "title": item.title,
                "score": score,
                "code_ok": code_ok,
                "test_ok": test_ok,
                "missing": code_missing + test_missing,
            }
        )

    weakest_pillar = min(PILLARS, key=lambda p: pillar_scores[p])
    weakest_score = pillar_scores[weakest_pillar]
    passed = weakest_score > min_score
    return {
        "total_items": len(RUBRIC_ITEMS),
        "pillar_scores": pillar_scores,
        "weakest_pillar": weakest_pillar,
        "weakest_score": weakest_score,
        "min_score_threshold": float(min_score),
        "passed": passed,
        "items": items_report,
    }


def _parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Programmatic 28-item Google ML Test Score CI gate.",
    )
    parser.add_argument(
        "--min-score",
        type=float,
        default=3.5,
        help="Strict lower bound required for weakest pillar score (default: 3.5).",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Repository root directory to audit.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit structured JSON report to stdout.",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = _parse_args(argv)
    report = evaluate_ml_test_score(args.repo_root.resolve(), min_score=args.min_score)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        scores = report["pillar_scores"]
        print(
            "Google ML Test Score (28 items): "
            f"data={scores['data']:.1f}/7.0, "
            f"model={scores['model']:.1f}/7.0, "
            f"infra={scores['infra']:.1f}/7.0, "
            f"monitor={scores['monitor']:.1f}/7.0 | "
            f"weakest={report['weakest_pillar']} ({report['weakest_score']:.1f}/7.0) "
            f"threshold>{report['min_score_threshold']:.1f}"
        )
        for item in report["items"]:
            if item["score"] < 1.0:
                print(
                    f"  [{item['id']}] score={item['score']:.1f} {item['title']} "
                    f"-> {'; '.join(item['missing'])}"
                )
        status = "PASS" if report["passed"] else "FAIL"
        print(f"Result: {status}")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
