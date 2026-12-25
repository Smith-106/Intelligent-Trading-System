"""QuantFlow strategy validation — anti-overfitting verification pipeline."""

from quantflow.strategy.validation.cost_fidelity import (
    CostFidelityError,
    assert_promotion_cost_ready,
    attach_cost_fidelity,
    require_cost_grid,
    require_dual_risk_report,
)
from quantflow.strategy.validation.cpcv import cpcv_backtest, split_cpcv
from quantflow.strategy.validation.dsr import deflated_sharpe_ratio
from quantflow.strategy.validation.gate import validation_gate
from quantflow.strategy.validation.lookahead import (
    LookaheadFinding,
    LookaheadReport,
    scan_strategies,
    scan_strategy,
)
from quantflow.strategy.validation.monte_carlo import (
    MonteCarloResult,
    monte_carlo_stress,
    returns_bootstrap_stress,
    trade_shuffle_stress,
)
from quantflow.strategy.validation.paper_readiness import (
    PaperReadinessConfig,
    PaperReadinessError,
    assert_paper_readiness,
    check_paper_readiness,
    is_retryable_soak_failure,
)
from quantflow.strategy.validation.pbo import probability_of_overfitting
from quantflow.strategy.validation.promotion_fsm import (
    HumanLiveApproval,
    PromotionGateFSM,
    PromotionStage,
    PromotionTransitionResult,
)
from quantflow.strategy.validation.promotion_path import (
    PromotionPathError,
    assert_promotion_path_ready,
    attach_promotion_path,
    check_promotion_path,
)
from quantflow.strategy.validation.wfo import walk_forward_optimization

__all__ = [
    "CostFidelityError",
    "HumanLiveApproval",
    "LookaheadFinding",
    "LookaheadReport",
    "MonteCarloResult",
    "PaperReadinessConfig",
    "PaperReadinessError",
    "PromotionGateFSM",
    "PromotionPathError",
    "PromotionStage",
    "PromotionTransitionResult",
    "assert_paper_readiness",
    "assert_promotion_cost_ready",
    "assert_promotion_path_ready",
    "attach_cost_fidelity",
    "attach_promotion_path",
    "check_paper_readiness",
    "check_promotion_path",
    "cpcv_backtest",
    "deflated_sharpe_ratio",
    "is_retryable_soak_failure",
    "monte_carlo_stress",
    "probability_of_overfitting",
    "require_cost_grid",
    "require_dual_risk_report",
    "returns_bootstrap_stress",
    "scan_strategies",
    "scan_strategy",
    "split_cpcv",
    "trade_shuffle_stress",
    "validation_gate",
    "walk_forward_optimization",
]
