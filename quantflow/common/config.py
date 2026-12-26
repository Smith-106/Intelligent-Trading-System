"""Configuration management for QuantFlow.

Priority: CLI args > Environment variables > YAML defaults.
"""

from __future__ import annotations

import copy
import os
import weakref
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, Field, PrivateAttr, model_validator


class _WeakParentRef:
    """Deepcopy-safe weak reference back to the owning AppConfig."""

    __slots__ = ("_ref",)

    def __init__(self, target: AppConfig) -> None:
        self._ref = weakref.ref(target)

    def get(self) -> AppConfig | None:
        return self._ref()

    def __deepcopy__(self, memo: dict[int, Any]) -> None:
        return None


class _StrictModel(BaseModel):
    """W1-PR4 / QI-W0 Strict Config: reject unknown keys & revalidate on assignment."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)
    _parent_app_ref: _WeakParentRef | None = PrivateAttr(default=None)

    def __setattr__(self, name: str, value: Any) -> None:
        if name.startswith("_"):
            super().__setattr__(name, value)
            return
        prev = getattr(self, name, None)
        super().__setattr__(name, value)
        parent_ref = self._parent_app_ref
        if parent_ref is not None:
            parent = parent_ref.get()
            if parent is not None:
                try:
                    parent._check_live_safety()
                except Exception:
                    super().__setattr__(name, prev)
                    raise


class DataConfig(_StrictModel):
    parquet_dir: str = "./data/parquet"
    duckdb_path: str = "./data/quantflow.duckdb"
    redis_url: str = "redis://localhost:6379"
    exchange: str = "okx"
    sandbox: bool = False
    rate_limit: int = 10


class IndicatorConfig(_StrictModel):
    rsi_period: int = 14
    macd_fast: int = 12
    macd_slow: int = 26
    macd_signal: int = 9
    atr_period: int = 14
    bollinger_period: int = 20
    bollinger_std: float = 2.0


class ValidationConfig(_StrictModel):
    cpcv_groups: int = 8
    cpcv_test_groups: int = 2
    embargo_periods: int = 5
    dsr_threshold: float = 0.95
    pbo_threshold: float = 0.5
    wfo_oos_efficiency: float = 0.5


class StrategyConfig(_StrictModel):
    research_engine: str = "eventdriven"  # drift-realign DFT-2c8d4f1e: vectorbt 已移除, default 改 eventdriven (BacktestEngine)。注: 字段当前零消费方 (schema-drift)。
    validation: ValidationConfig = Field(default_factory=ValidationConfig)


class ExchangeHealthConfig(_StrictModel):
    """T-s1-04: exchange health monitor + circuit breaker (risk.exchange_health).

    enabled defaults to false — zero behavior change for existing runs.
    YAML-driven via default.yaml risk.exchange_health (no hardcoding).
    """

    enabled: bool = False
    # 滑动窗口错误率阈值（> 阈值触发熔断）
    error_rate_threshold: float = 0.5
    # 滑动窗口长度（秒）
    window_seconds: float = 60.0
    # 连续 50011（限频）次数阈值（≥ 阈值直接触发，不看错误率）
    rate_limit_streak: int = 3
    # 熔断冷却时间（秒）；冷却后需连续 3 次 success 观察窗才恢复（滞回）
    cooldown_seconds: float = 300.0


class DynamicBudgetConfig(_StrictModel):
    """s4 (T-s4-01): volatility-scaled per-strategy budget (default OFF).

    When ``enabled`` is false (default) the engine keeps the static
    ``strategy_risk_budgets`` behavior byte-for-byte. When enabled, each
    budgeted strategy's budget fraction is scaled down by
    ``max(1, realized_vol / target_vol)`` (EWMA of recent returns), clamped
    to ``[min_scale, max_scale]``. Rising volatility shrinks the budget
    (fail-closed); an empty/insufficient return history falls back to the
    static budget (fail-safe).
    """

    enabled: bool = False
    #: EWMA span for realized-volatility estimation (bars).
    vol_ewma_span: int = 30
    #: Annualized target volatility fraction (e.g. 0.15 = 15% annual).
    target_vol_pct: float = 0.15
    #: Annualization factor (crypto trades 24/7/365).
    vol_annualization: int = 365
    #: Minimum/maximum scaling factors applied to the static budget.
    min_scale: float = 0.5
    max_scale: float = 1.5
    #: Minimum return samples before volatility scaling is applied.
    min_samples: int = 30
    # s5 (T-s5-02): additionally scale budgets by portfolio CVaR — when the
    # historical CVaR is worse than cvar_limit, budgets shrink by
    # max(1, |CVaR| / |cvar_limit|). Default OFF (zero behavior change);
    # opt-in via risk.dynamic_budget.var_scaling in YAML.
    var_scaling: bool = False


class PortfolioOptimizationConfig(_StrictModel):
    """s5 (T-s5-02): portfolio-level optimization (default OFF).

    When ``enabled`` is false (default) the engine keeps the static
    per-strategy allocation behavior byte-for-byte. When enabled, the
    engine tracks per-strategy returns and, every ``rebalance_every_n_bars``
    bars, recomputes risk-parity weights via ``RiskParityOptimizer`` and
    pushes them into ``PortfolioManager.set_allocation`` so sizing follows
    the balanced-risk weights. Any optimization failure degrades to equal
    weights (fail-closed, never raises).
    """

    enabled: bool = False
    #: Allocation method: risk_parity (default) | mean_variance (min-var).
    method: str = "risk_parity"
    #: Rolling window (bars) for per-strategy realized-volatility estimation.
    vol_window: int = 30
    #: Minimum samples per strategy before its volatility is trusted.
    min_samples: int = 30
    #: Rebalance cadence in bars (48 = every ~2 days on 1h bars).
    rebalance_every_n_bars: int = 48
    #: Fallback allocation when optimization cannot run (equal or static).
    fallback: str = "equal"
    #: Optimization grain: ``strategy`` (default, s5) or ``symbol`` (shared-book
    #: multi-asset risk parity with periodic rebalance). ``symbol`` tracks
    #: per-symbol returns and writes ``PortfolioManager`` symbol weights so
    #: sizing becomes ``strategy_weight * symbol_weight``.
    level: str = "strategy"


class PaperReadinessConfig(_StrictModel):
    """T016: minimum paper session sample before paper→live promotion."""

    enabled: bool = True
    min_paper_days: float = 28.0
    min_fills: int = 20
    min_orders: int = 0
    require_evidence: bool = True


class BookRiskBudgetConfig(_StrictModel):
    """Highflyer-style hierarchical book budget (default OFF).

    When enabled, RiskEngine runs BookRiskBudget after exchange checks:
    book gross/net caps, optional strategy caps, factor sleeves (beta/overlay),
    and drawdown kill for risk-increasing entries.
    """

    enabled: bool = False
    book_gross_limit: float = 1.2
    book_net_limit: float = 1.2
    kill_drawdown: float = 0.15
    beta_sleeve: float = 1.0
    overlay_sleeve: float = 0.30


class HardRiskLimitsConfig(_StrictModel):
    """W1-PR3: unbypassable L5 gateway pre-trade hard guard limits."""

    enabled: bool = False
    max_order_notional: float = 50_000.0
    max_gross_notional: float = 200_000.0
    price_collar_pct: float = 0.05
    daily_loss_limit: float = -0.05
    max_drawdown: float = -0.15
    max_orders_per_minute: int = 30


class RiskConfig(_StrictModel):
    position_limit_pct: float = 0.20
    max_positions: int = 5
    daily_loss_limit: float = -0.03
    weekly_loss_limit: float = -0.05
    max_drawdown: float = -0.10
    kill_switch_enabled: bool = True
    # CVaR (Expected Shortfall) threshold at 95% confidence. If the historical
    # CVaR of recent returns is worse (more negative) than this, new signals
    # are blocked. Negative because it represents a loss fraction.
    cvar_limit: float = -0.05
    # Fraction of the full-Kelly bet to use (0.5 = half-Kelly). Loaded from
    # risk.kelly_fraction in default.yaml; previously hardcoded in TradingSession
    # so the YAML value was silently dropped.
    kelly_fraction: float = 0.5
    # Confidence level for VaR/CVaR (historical). Loaded from risk.var_confidence
    # in default.yaml; previously hardcoded as 0.95 in risk_engine, so the YAML
    # value was silently dropped.
    var_confidence: float = 0.95
    # Volatility-targeting cap (opt-in, default None = OFF). When set, position
    # size is additionally bounded by min(half-Kelly, vol-target, single-name
    # cap). vol_target_pct is the target annualized volatility fraction (e.g.
    # 0.15 = 15% annual); position notional is scaled so the strategy's
    # contribution to portfolio volatility does not exceed this target.
    # Default OFF preserves the byte-for-byte backtest baseline (deep-research
    # F3 / P1); enable explicitly via risk.vol_target_pct in YAML.
    vol_target_pct: float | None = None
    # Annualization factor for volatility (crypto trades 24/7/365).
    vol_annualization: int = 365
    # Rolling window (in bars) for realized-volatility estimation when
    # vol-targeting is enabled.
    vol_window: int = 30
    # PositionSizer fixed-method 仓位比例（原 position_sizer.py 硬编码 0.10，
    # ISS-20260721-012 config-source）。默认值对齐硬编码以保 backtest baseline。
    fixed_pct: float = 0.10
    # PositionSizer 最小下单名义价值阈值（原 position_sizer.py 硬编码 10.0，
    # ISS-20260721-012 config-source）。低于此值的订单被跳过。
    min_order_notional: float = 10.0
    # W21a/W22c: funding as risk gate (not alpha; not B3 signal threshold).
    # B3 entry_threshold=0.001 is a frozen signal contract (KEEP_B0) — do not
    # "fix" B3 by flipping these risk knobs. See docs/research/w22-*.md.
    # When enabled, |funding_rate| above max_funding_rate_abs blocks new
    # entries and adds pause reason "funding_risk_gate". Optional hard path
    # activates KillSwitch.
    funding_risk_gate_enabled: bool = False
    max_funding_rate_abs: float = 0.001  # e.g. 0.1% per settlement
    funding_risk_gate_kill: bool = False  # True → KillSwitch.activate (hard)
    # T-s1-04: 单所总敞口上限（持仓名义 + pending）占 net value 的比例。
    # pydantic 默认 None（不设限）保既有单测/回测零变化；default.yaml 写 0.8。
    exchange_exposure_limit_pct: float | None = None
    # T-s1-04: 交易所健康度监控/熔断（默认关闭）。
    exchange_health: ExchangeHealthConfig = Field(default_factory=ExchangeHealthConfig)
    # s4 (T-s4-01): volatility-scaled dynamic strategy budget (default OFF).
    dynamic_budget: DynamicBudgetConfig = Field(default_factory=DynamicBudgetConfig)
    # s5 (T-s5-02): portfolio-level risk-parity allocation (default OFF).
    portfolio_optimization: PortfolioOptimizationConfig = Field(
        default_factory=PortfolioOptimizationConfig
    )
    # T016: paper→live minimum sample / duration (default ON).
    paper_readiness: PaperReadinessConfig = Field(default_factory=PaperReadinessConfig)
    # Highflyer-style book budget (default OFF — zero behavior change).
    book_risk_budget: BookRiskBudgetConfig = Field(default_factory=BookRiskBudgetConfig)
    # W1-PR3: L5 gateway-level hard guard limits (default OFF for paper/backtest).
    hard_limits: HardRiskLimitsConfig = Field(default_factory=HardRiskLimitsConfig)


class OrderbookFillConfig(_StrictModel):
    """Optional paper BBO orderbook-touch fill parameters (W16/W1-PR4)."""

    enabled: bool = False
    extra_slippage: float = 0.0
    bbo_max_age_sec: float = 0.0


class ExecutionConfig(_StrictModel):
    mode: str = "paper"
    order_timeout: int = 30
    reconnect_interval: int = 5
    reconnect_attempts: int = 5
    slippage: float = 0.001
    maker_fee: float = 0.0008
    taker_fee: float = 0.001
    # ISS-20260723-005: OKX account/market scope. "spot" (default) trades spot
    # pairs and derives holdings from fetch_balance; "swap" trades derivatives
    # and reads the contracts schema from fetch_positions. Drives OKXGateway
    # defaultType + query_positions branch.
    market_type: str = "spot"
    # T-s2-04: funding/OI 喂数接线开关（默认 false 零行为变化）。YAML 写权在
    # config/strategies/funding_rate.yaml（避免 default.yaml wave3 冲突）。
    funding_feed_enabled: bool = False
    # W20a: optional ticker BBO poll → push_ticker_bbo (default false = bar_proxy only).
    # Does not enable orderbook_fill; only refreshes BBO cache when poll is on.
    bbo_poll_enabled: bool = False
    bbo_poll_interval_s: float = 5.0
    # W23a: optional public-trades poll → TradesStore (default false).
    # Not a full WS tape; REST fetch_trades on an interval for CVD research.
    trades_poll_enabled: bool = False
    trades_poll_interval_s: float = 30.0
    trades_store_dir: str = "data/trades"
    trades_poll_limit: int = 100
    # M4-2.4: multi-symbol support. When non-empty, TradingSession creates
    # per-(strategy, symbol) instances and the data loop rotates over all
    # symbols. Empty list = legacy single-symbol mode (symbol supplied by
    # CLI --symbol or data loop argument). Backward compatible.
    symbols: list[str] = Field(default_factory=list)
    # W0-PR5 (Strict Config Step 1): declare execution options used by
    # overlays/gateways/engine so YAML overrides are typed and preserved.
    orderbook_fill_enabled: bool = False
    orderbook_fill: OrderbookFillConfig = Field(default_factory=OrderbookFillConfig)
    ws_order_stream: bool = False
    partial_fill_ratio: float | None = None


class AlertChannelConfig(_StrictModel):
    type: str = "telegram"
    chat_id: str = ""
    token: str = ""


class MonitoringConfig(_StrictModel):
    prometheus_port: int = 8000
    grafana_port: int = 3000
    alert_channels: list[AlertChannelConfig] = Field(default_factory=list)


class ReconciliationConfig(_StrictModel):
    """L7 reconciliation loop settings (T-s1-01; wired in TradingSession w2).

    ``enabled`` defaults to False so existing runs keep byte-for-byte behavior;
    the wave2 TradingSession wiring reads these values when assembling the
    ReconciliationEngine.
    """

    enabled: bool = False
    interval_minutes: float = 5.0
    drift_threshold_bps: float = 100.0
    order_staleness_seconds: float = 300.0


class StateConfig(_StrictModel):
    """Session checkpoint/restore settings (T-s1-03 + W1-PR3 WAL/audit)."""

    enabled: bool = False
    checkpoint_dir: str = "./data/checkpoints"
    checkpoint_interval_minutes: float = 5.0
    wal_path: str = "./data/oms_wal.sqlite"
    audit_log_path: str = "./data/audit/decisions.jsonl"


class RDAgentConfigModel(_StrictModel):
    """RD-Agent factor-mining settings (s3-ai-research-pipeline; default OFF).

    ``enabled`` defaults to False so existing runs keep byte-for-byte
    behavior. When enabled, ``discover_factors`` prefers a real RD-Agent CLI
    invocation (LLM-driven factor search) and falls back to the built-in
    Alpha158-style baseline when the CLI or an LLM key is unavailable.
    """

    enabled: bool = False
    llm_backend: str = "litellm"
    chat_model: str = ""
    llm_api_base: str = ""
    llm_timeout_seconds: float = 300.0
    cli_timeout_seconds: float = 600.0


class AutoLoopConfigModel(_StrictModel):
    """s4 (T-s4-02): auto research loop — train → validate → register/reject.

    ``enabled`` defaults to False (zero behavior change). When enabled,
    ``AutoResearchLoop`` orchestrates one iteration per call: candidate model
    trained via ``AITrainingPipeline``, validated by ``validation_gate``, then
    registered (GO → paper) or rejected (NO-GO) in the model registry with an
    append-only JSONL decision log.
    """

    enabled: bool = False
    log_path: str = "./data/ai_loop/decisions.jsonl"
    validation_kwargs: dict[str, Any] = Field(default_factory=dict)
    training_kwargs: dict[str, Any] = Field(default_factory=dict)


class AIConfig(_StrictModel):
    """AI-layer settings (s3): RD-Agent wiring + model registry (default OFF)."""

    rdagent: RDAgentConfigModel = Field(default_factory=RDAgentConfigModel)
    model_registry_enabled: bool = False
    registry_dir: str = "./data/models"
    # s4 (T-s4-02): auto research loop (default OFF).
    auto_loop: AutoLoopConfigModel = Field(default_factory=AutoLoopConfigModel)


class KolReferenceConfig(_StrictModel):
    """KOL Discord consensus as size reference only (default OFF).

    Never opens/closes/reverses from KOL alone. When enabled, multiplies
    PositionSizer notional if consensus aligns/opposes the system signal.
    """

    enabled: bool = False
    max_boost: float = 0.15
    max_cut: float = 0.25
    min_abs_score: float = 0.35
    require_actionable: bool = True
    max_age_hours: float = 6.0
    consensus_path: str = "data/kol_signals/latest_consensus.json"


class AppConfig(_StrictModel):
    data: DataConfig = Field(default_factory=DataConfig)
    indicators: IndicatorConfig = Field(default_factory=IndicatorConfig)
    strategy: StrategyConfig = Field(default_factory=StrategyConfig)
    risk: RiskConfig = Field(default_factory=RiskConfig)
    execution: ExecutionConfig = Field(default_factory=ExecutionConfig)
    monitoring: MonitoringConfig = Field(default_factory=MonitoringConfig)
    reconciliation: ReconciliationConfig = Field(default_factory=ReconciliationConfig)
    state: StateConfig = Field(default_factory=StateConfig)
    ai: AIConfig = Field(default_factory=AIConfig)
    # KOL market assessment / live-call reference weight (advisory).
    kol_reference: KolReferenceConfig = Field(default_factory=KolReferenceConfig)

    def _check_live_safety(self) -> None:
        """QI-W0: validate live-mode safety invariants (callable from validator & mutators)."""
        if self.execution.mode in ("live", "okx"):
            if not self.risk.kill_switch_enabled:
                raise ValueError("Live mode requires risk.kill_switch_enabled=True")
            if not self.risk.hard_limits.enabled:
                raise ValueError("Live mode requires risk.hard_limits.enabled=True")
            if not self.risk.exchange_health.enabled:
                raise ValueError("Live mode requires risk.exchange_health.enabled=True")
            if not self.reconciliation.enabled:
                raise ValueError("Live mode requires reconciliation.enabled=True")
            if not self.state.enabled or not self.state.wal_path.strip():
                raise ValueError(
                    "Live mode requires state.enabled=True and a non-empty state.wal_path"
                )
            if not self.state.audit_log_path.strip():
                raise ValueError("Live mode requires a non-empty state.audit_log_path")

    def _bind_parent_refs(self) -> None:
        """Bind weak parent references on safety-critical nested configs."""
        parent_ref = _WeakParentRef(self)
        for child in (
            self.execution,
            self.risk,
            self.risk.hard_limits,
            self.risk.exchange_health,
            self.reconciliation,
            self.state,
        ):
            child._parent_app_ref = parent_ref

    @model_validator(mode="after")
    def _validate_live_safety(self) -> AppConfig:
        """W1-PR4 / QI-W0: enforce mandatory safety controls when execution.mode is live."""
        self._bind_parent_refs()
        self._check_live_safety()
        return self

    def __deepcopy__(self, memo: dict[int, Any] | None = None) -> AppConfig:
        copied = super().__deepcopy__(memo)
        copied._bind_parent_refs()
        return copied

    def model_copy(
        self,
        *,
        update: Mapping[str, Any] | None = None,
        deep: bool = False,
    ) -> AppConfig:
        copied = super().model_copy(update=update, deep=deep)
        if deep:
            copied._bind_parent_refs()
        return copied


_PACKAGE_ROOT = Path(__file__).resolve().parent.parent
_PACKAGE_DEFAULT_CONFIG = _PACKAGE_ROOT / "config" / "default.yaml"
_DEFAULT_CONFIG_ALIASES = {
    "config/default.yaml",
    "quantflow/config/default.yaml",
    "default.yaml",
}


def resolve_config_path(config_path: str | Path | None = None) -> Path:
    """Resolve config path for source tree and installed package execution."""
    if config_path is None:
        return _PACKAGE_DEFAULT_CONFIG

    path = Path(config_path)
    if path.exists():
        return path

    normalized = path.as_posix()
    if normalized in _DEFAULT_CONFIG_ALIASES:
        return _PACKAGE_DEFAULT_CONFIG

    if not path.is_absolute():
        package_relative = _PACKAGE_ROOT / path
        if package_relative.exists():
            return package_relative

    return path


def resolve_config_path_safe(config_path: str | Path | None) -> Path:
    """Confine an untrusted ``config_path`` to the packaged config tree.

    Used by web request handlers that forward request-supplied ``config_path``
    values. Rejects absolute paths and ``..`` traversal that would escape the
    package root, preventing arbitrary YAML reads/writes via path traversal.
    CLI/internal callers should use :func:`resolve_config_path` instead.
    """
    if config_path is None:
        return _PACKAGE_DEFAULT_CONFIG

    path = Path(config_path)
    if path.is_absolute():
        raise ValueError(f"Absolute config paths are not allowed: {config_path!r}")
    if any(part == ".." for part in path.parts):
        raise ValueError(
            f"Parent-traversal segments are not allowed in config path: {config_path!r}"
        )

    normalized = path.as_posix()
    if normalized in _DEFAULT_CONFIG_ALIASES:
        return _PACKAGE_DEFAULT_CONFIG

    package_relative = _PACKAGE_ROOT / path
    try:
        resolved = package_relative.resolve(strict=False)
        resolved.relative_to(_PACKAGE_ROOT)
    except ValueError as exc:
        raise ValueError(f"Config path escapes the package config tree: {config_path!r}") from exc
    return resolved


# W0-PR5 (Strict Config Step 1): operational/secret env vars that share the
# QUANTFLOW_ prefix for deployment/auth but are NOT AppConfig schema fields.
_OPERATIONAL_ENV_VARS: frozenset[str] = frozenset(
    {
        "QUANTFLOW_STATION_TOKEN",
        "QUANTFLOW_REDIS_PASSWORD",
        "QUANTFLOW_AUDIT_HMAC_KEY",
        "QUANTFLOW_ARTIFACT_HMAC_KEY",
        "QUANTFLOW_OPERATOR_ID",
        "QUANTFLOW_HOST_PORT",
        "QUANTFLOW_ENV",
        "QUANTFLOW_LOG_LEVEL",
        "QUANTFLOW_LOG_FORMAT",
    }
)


def load_config(
    config_path: str | Path | None = None,
    cli_overrides: dict[str, Any] | None = None,
) -> AppConfig:
    """Load config with priority: CLI args > env vars > user YAML > default.yaml.

    W0-PR5 (Strict Config Step 1):
      - Always loads packaged ``default.yaml`` as the base layer so partial
        user/overlay YAMLs inherit default values cleanly.
      - Fails fast with ``FileNotFoundError`` when an explicit ``config_path``
        does not exist (never silently swallows typos).

    Args:
        config_path: Path to YAML config file (or None for packaged default).
        cli_overrides: Dict of CLI argument overrides (highest priority).
    """
    with open(_PACKAGE_DEFAULT_CONFIG, encoding="utf-8") as default_f:
        raw: dict[str, Any] = yaml.safe_load(default_f) or {}

    if config_path is not None:
        path = resolve_config_path(config_path)
        if path.resolve() != _PACKAGE_DEFAULT_CONFIG.resolve():
            if not path.exists():
                raise FileNotFoundError(f"Config file not found: {config_path}")
            with open(path, encoding="utf-8") as f:
                user_raw = yaml.safe_load(f) or {}
            raw = _deep_merge(raw, user_raw)

    # Layer 2: environment variable overrides (QUANTFLOW_ prefix)
    env_overrides = _load_env_overrides()
    raw = _deep_merge(raw, env_overrides)

    # Layer 3: CLI overrides (highest priority)
    if cli_overrides:
        raw = _deep_merge(raw, cli_overrides)

    return AppConfig(**raw)


def _load_env_overrides() -> dict[str, Any]:
    """Load config overrides from environment variables with QUANTFLOW_ prefix.

    Operational/secret env vars in ``_OPERATIONAL_ENV_VARS`` are excluded so
    they are never injected into ``AppConfig``.

    Examples:
        QUANTFLOW_RISK__MAX_DRAWDOWN=-0.15 → risk.max_drawdown: -0.15
        QUANTFLOW_DATA__SANDBOX=true → data.sandbox: true
        QUANTFLOW_EXECUTION__MODE=live → execution.mode: live
    """
    result: dict[str, Any] = {}
    prefix = "QUANTFLOW_"
    for key, value in os.environ.items():
        if not key.startswith(prefix) or key in _OPERATIONAL_ENV_VARS:
            continue
        path_parts = key[len(prefix) :].lower().split("__")
        parsed = _parse_env_value(value)
        _set_nested(result, path_parts, parsed)
    return result


def _parse_env_value(value: str) -> Any:
    """Parse env var string to appropriate Python type.

    W0-PR5 (Strict Config Step 1): parse ``int`` BEFORE ``bool`` so numeric
    strings like ``"0"`` and ``"1"`` stay ``int`` rather than being coerced
    into ``bool``.
    """
    stripped = value.strip()
    try:
        return int(stripped)
    except ValueError:
        pass
    lowered = stripped.lower()
    if lowered in ("true", "yes"):
        return True
    if lowered in ("false", "no"):
        return False
    try:
        return float(stripped)
    except ValueError:
        pass
    return value


def _set_nested(d: dict[str, Any], keys: list[str], value: Any) -> None:
    """Set a value in a nested dict using a list of keys."""
    for key in keys[:-1]:
        d = d.setdefault(key, {})
    d[keys[-1]] = value


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """Recursively merge override into base. Override wins on conflicts."""
    result = copy.deepcopy(base)
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result


SENSITIVE_FIELDS = {"token", "secret", "api_key", "passphrase", "password"}


def _sanitize_config(data: dict[str, Any]) -> dict[str, Any]:
    """Remove sensitive fields from config dict before serialization."""
    result: dict[str, Any] = {}
    for key, value in data.items():
        if key in SENSITIVE_FIELDS:
            result[key] = "***REDACTED***"
        elif isinstance(value, dict):
            result[key] = _sanitize_config(value)
        elif isinstance(value, list):
            result[key] = [
                _sanitize_config(item) if isinstance(item, dict) else item for item in value
            ]
        else:
            result[key] = value
    return result


def save_config(config: AppConfig, config_path: str | Path, sanitize: bool = True) -> None:
    """Save config to YAML file. Sensitive fields are redacted by default."""
    path = Path(config_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = config.model_dump()
    if sanitize:
        data = _sanitize_config(data)
    with open(path, "w", encoding="utf-8") as f:
        yaml.dump(data, f, default_flow_style=False)
