"""Single-source Pydantic v2 contracts and OpenAPI 3.1 builder for QuantFlow Station (W3-PR2).

Layer: L8 (``quantflow.web``).

All Station HTTP request/response shapes are authored here (re-using the
authoritative Pydantic request validators from ``service.py`` and
``session_manager.py``) and exported deterministically via
``scripts/export_station_openapi.py`` into both:
- ``frontend/src/lib/generated/station-openapi.json`` (OpenAPI 3.1.0)
- ``frontend/src/lib/generated/api-types.ts`` (TypeScript interfaces & unions)

This eliminates manual frontend/backend contract drift (100x exposure unit
mismatch, flat-vs-nested Research/Validation payloads, ``source`` vs
``data_source`` mismatch, redacted filesystem path leakage, etc.).
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic.json_schema import models_json_schema

from quantflow import __version__
from quantflow.web.service import (
    DataDownloadRequest,
    DataSourceTagRequest,
    ResearchRequest,
    ValidationRequest,
)
from quantflow.web.session_manager import SessionStartRequest

__all__ = [
    "STATION_API_OPERATIONS",
    "STATION_SCHEMA_MODELS",
    "AlertItem",
    "BacktestResultPayload",
    "DataDownloadRequest",
    "DataDownloadResponse",
    "DataSnapshotResponse",
    "DataSourceTagRequest",
    "DataSourceTagResponse",
    "DataSymbolSummary",
    "ErrorResponse",
    "ExecutionControlPayload",
    "ExecutionRiskPayload",
    "ExecutionSnapshotResponse",
    "ExecutionStatusPayload",
    "ExecutionSummaryPayload",
    "HistoryItemModel",
    "HistoryListResponse",
    "HumanOverrideRequest",
    "HumanOverrideResponse",
    "KillSwitchRequest",
    "KillSwitchResponse",
    "KillSwitchStateModel",
    "MonitoringSnapshotResponse",
    "MultiTfAnalysisRequestModel",
    "MultiTfAnalysisResponseModel",
    "MultiTfCandleModel",
    "MultiTfSymbolResultModel",
    "MultiTfTimeframeResultModel",
    "OrderModel",
    "OverviewResponse",
    "PositionModel",
    "ResearchRequest",
    "ResearchResponse",
    "SessionSnapshotResponse",
    "SessionStartRequest",
    "SessionWhatIfCheckItem",
    "SessionWhatIfRequest",
    "SessionWhatIfResponse",
    "StrategySummary",
    "ValidationMetricItem",
    "ValidationRequest",
    "ValidationResponse",
    "ValidationSummaryPayload",
    "WorkbenchStateResponse",
    "build_station_openapi_schema",
]

DataModeLiteral = Literal["market", "demo-seeded", "demo-ready", "hybrid", "source-unknown"]
SessionModeLiteral = Literal["paper", "sandbox", "live"]
ValidationMethodLiteral = Literal["gate", "cpcv", "dsr", "wfo", "pbo"]
KillSwitchStatusLiteral = Literal["activated", "already_active", "partial", "failed"]
OverrideGovernanceLiteral = Literal["NORMAL", "LIMIT", "BLOCK"]


class _StationModel(BaseModel):
    model_config = ConfigDict(extra="allow")


class ErrorResponse(_StationModel):
    error: str


class SourceContextModel(_StationModel):
    title: str
    message: str


class StrategySummary(_StationModel):
    """Public strategy metadata (internal ``config_path`` is redacted at HTTP boundary)."""

    strategy_id: str
    title: str
    description: str
    timeframe: str | None = None
    default_symbol: str | None = None
    symbols: list[str]
    param_space: dict[str, Any]
    params: dict[str, Any]
    exit: dict[str, Any]
    risk: dict[str, Any]


class OverviewSymbolItem(_StationModel):
    symbol: str
    files: int
    date_range: tuple[int, int] | None = None
    data_source: str
    source_breakdown: dict[str, int]


class OverviewMonitoringBlock(_StationModel):
    prometheus_port: int
    grafana_port: int
    grafana_url: str
    prometheus_url: str


class OverviewDataBlock(_StationModel):
    mode: DataModeLiteral | str
    symbol_count: int
    source_counts: dict[str, int]
    source_context: SourceContextModel
    symbols: list[OverviewSymbolItem]


class OverviewRiskBlock(_StationModel):
    max_drawdown: float
    daily_loss_limit: float
    weekly_loss_limit: float
    kill_switch_enabled: bool


class OverviewExecutionBlock(_StationModel):
    mode: str
    slippage: float
    maker_fee: float
    taker_fee: float


class OverviewStrategiesBlock(_StationModel):
    count: int
    items: list[StrategySummary]


class OverviewResponse(_StationModel):
    version: str
    phase: str
    docker_available: bool
    server_time_utc: str | None = None
    monitoring: OverviewMonitoringBlock
    data: OverviewDataBlock
    risk: OverviewRiskBlock
    execution: OverviewExecutionBlock
    strategies: OverviewStrategiesBlock


class DataSymbolSummary(_StationModel):
    symbol: str
    files: int
    range_start: str | None = None
    range_end: str | None = None
    coverage_days: int | None = None
    last_bar_age_days: int | None = None
    data_source: str
    source_breakdown: dict[str, int]


class DataSummaryBlock(_StationModel):
    symbol_count: int
    files_total: int
    earliest_bar_at: str | None = None
    latest_bar_at: str | None = None
    parquet_root_exists: bool
    duckdb_exists: bool
    source_counts: dict[str, int]
    market_symbol_count: int
    demo_symbol_count: int
    unknown_symbol_count: int
    hybrid_symbol_count: int


class DataStorageBlock(_StationModel):
    """Storage summary after HTTP boundary path redaction."""

    execution_mode: str
    source_mix: dict[str, int]


class DataLeadersBlock(_StationModel):
    latest_symbol: DataSymbolSummary | None = None
    widest_symbol: DataSymbolSummary | None = None


class DataSnapshotResponse(_StationModel):
    captured_at: str
    server_time_utc: str | None = None
    mode: DataModeLiteral | str
    source_context: SourceContextModel
    summary: DataSummaryBlock
    storage: DataStorageBlock
    leaders: DataLeadersBlock
    highlights: list[str]
    symbols: list[DataSymbolSummary]


class DateRangeModel(_StationModel):
    start: str | None = None
    end: str | None = None


class DataDownloadResponse(_StationModel):
    symbol: str
    timeframe: str
    start: str
    end: str
    rows_saved: int
    raw_rows: int
    data_source: str
    date_range: DateRangeModel


class DataSourceTagResponse(_StationModel):
    symbol: str
    data_source: str
    files_updated: int = 0


class SeriesPayload(_StationModel):
    labels: list[str] = Field(default_factory=list)
    values: list[float | None] = Field(default_factory=list)


class BacktestResultPayload(_StationModel):
    strategy_id: str
    symbol: str
    start_date: str | None = None
    end_date: str | None = None
    initial_capital: float
    final_capital: float
    total_return: float
    annual_return: float
    sharpe_ratio: float
    sortino_ratio: float
    calmar_ratio: float
    max_drawdown: float
    win_rate: float
    profit_factor: float
    num_trades: int
    report_markdown: str = ""
    equity_curve: SeriesPayload | None = None
    drawdown_curve: SeriesPayload | None = None


class SignalsCountPayload(_StationModel):
    entries: int
    exits: int
    bars: int


class ResearchResponse(_StationModel):
    """Nested response from ``POST /api/research``."""

    request: dict[str, Any]
    data_source: str
    config_summary: dict[str, Any] = Field(default_factory=dict)
    result: BacktestResultPayload
    chart: dict[str, Any] = Field(default_factory=dict)
    signals: SignalsCountPayload
    history_record: dict[str, Any] = Field(default_factory=dict)
    server_time_utc: str | None = None


class ValidationMetricItem(_StationModel):
    label: str
    value: Any = None
    format: str = "number"


class ValidationSummaryPayload(_StationModel):
    method: str
    method_label: str
    decision: str
    outcome_label: str
    outcome_tone: str
    reason: str
    primary_metric_label: str | None = None
    primary_metric_value: Any = None
    primary_metric_format: str = "number"
    secondary_metrics: list[ValidationMetricItem] = Field(default_factory=list)
    highlights: list[str] = Field(default_factory=list)


class ValidationResponse(_StationModel):
    """Nested response from ``POST /api/validate``."""

    method: ValidationMethodLiteral | str
    request: dict[str, Any]
    data_source: str
    result: dict[str, Any] = Field(default_factory=dict)
    signals: SignalsCountPayload
    summary: ValidationSummaryPayload
    history_record: dict[str, Any] = Field(default_factory=dict)
    backtest: BacktestResultPayload | None = None
    server_time_utc: str | None = None


class PositionModel(_StationModel):
    symbol: str
    side: str
    quantity: float
    entry_price: float
    current_price: float
    market_value: float
    unrealized_pnl: float
    pnl_pct: float


class OrderModel(_StationModel):
    order_id: str
    symbol: str
    side: str
    order_type: str
    status: str
    quantity: float
    price: float | None = None
    notional: float | None = None
    strategy_id: str | None = None


class KillSwitchStateModel(_StationModel):
    active: bool
    reason: str | None = None


class SessionPortfolioModel(_StationModel):
    cash: float
    market_value: float = 0.0
    equity: float
    total_value: float = 0.0
    positions: int = 0
    drawdown: float = 0.0
    peak_equity: float = 0.0


class SessionHealthModel(_StationModel):
    running: bool = False
    drawdown_ok: bool = True
    pending_orders: int = 0
    open_positions: int = 0


class SessionEventModel(_StationModel):
    event_type: str
    level: str
    title: str
    message: str
    created_at: str | None = None
    session_id: str | None = None
    data: dict[str, Any] = Field(default_factory=dict)


class SessionSnapshotResponse(_StationModel):
    running: bool
    session_id: str | None = None
    started_at: str | None = None
    updated_at: str | None = None
    server_time_utc: str | None = None
    operator_id: str | None = None
    request: dict[str, Any] | None = None
    health: SessionHealthModel
    portfolio: SessionPortfolioModel
    positions: list[PositionModel]
    open_orders: list[OrderModel]
    kill_switch: KillSwitchStateModel
    last_error: str | None = None
    recent_events: list[dict[str, Any]]
    telemetry: dict[str, Any] = Field(default_factory=dict)
    event_summary: dict[str, Any] = Field(default_factory=dict)
    dashboard: dict[str, Any] = Field(default_factory=dict)


class ExecutionStatusPayload(_StationModel):
    label: str
    tone: str
    summary: str
    session_label: str
    session_tone: str


class ExecutionSummaryPayload(_StationModel):
    mode: str
    symbol: str
    timeframe: str
    strategy_text: str
    position_count: int
    order_count: int
    gross_notional: float
    pending_notional: float
    unrealized_pnl: float
    equity: float
    cash: float
    drawdown: float
    exposure_pct: float = Field(
        description="Net market exposure as a fraction of equity (e.g. 0.50 = 50%)."
    )
    exposure_ratio: float = Field(
        default=0.0,
        description="Explicit ratio alias of exposure_pct (0.50 = 50%).",
    )


class ExecutionControlPayload(_StationModel):
    running: bool
    session_id: str | None = None
    mode: str
    symbol: str
    timeframe: str
    interval_seconds: int
    capital: float
    strategies: list[str]
    config_text: str
    strategy_text: str
    status_note: str
    status_tone: str
    uptime_label: str
    recent_event_count: int
    open_positions: int
    pending_orders: int
    gross_exposure_value: float
    net_exposure_value: float


class ExecutionTelemetryPayload(_StationModel):
    point_count: int
    labels: list[str]
    equity: list[float]
    cash: list[float]
    market_value: list[float]
    drawdown: list[float]
    open_positions: list[int]
    pending_orders: list[int]
    equity_last: float
    cash_last: float
    market_value_last: float
    drawdown_last: float


class ExecutionRiskPayload(_StationModel):
    kill_switch_active: bool
    kill_switch_reason: str | None = None
    drawdown_ok: bool
    warning_events: int
    error_events: int


class ExecutionContextPayload(_StationModel):
    source_type: str
    source_label: str
    data_source: str
    data_mode: str
    validation_label: str | None = None
    validation_tone: str
    validation_reason: str | None = None
    validation_method: str | None = None


class ExecutionEventMixPayload(_StationModel):
    by_type: dict[str, int]
    by_level: dict[str, int]


class ExecutionSnapshotResponse(_StationModel):
    captured_at: str
    server_time_utc: str | None = None
    status: ExecutionStatusPayload
    summary: ExecutionSummaryPayload
    control: ExecutionControlPayload
    telemetry: ExecutionTelemetryPayload
    risk: ExecutionRiskPayload
    positions: list[PositionModel]
    orders: list[OrderModel]
    events: list[SessionEventModel]
    event_mix: ExecutionEventMixPayload
    execution_context: ExecutionContextPayload


class AlertItem(_StationModel):
    source: str
    title: str
    message: str
    created_at: str
    tone: str
    severity: str = "info"


class MonitoringHealthBlock(_StationModel):
    overall_label: str
    overall_tone: str
    summary: str
    signals: list[str]


class MonitoringMetricsBlock(_StationModel):
    services_up: int
    services_total: int
    validation_no_go: int
    validation_go: int
    warning_events: int
    error_events: int
    research_runs: int
    validation_runs: int
    session_runs: int
    session_events: int


class MonitoringPlatformBlock(_StationModel):
    version: str | None = None
    phase: str | None = None
    docker_available: bool = False
    data_mode: str
    symbol_count: int
    source_counts: dict[str, int]
    source_context: SourceContextModel
    execution_mode: str
    kill_switch_enabled: bool


class MonitoringRuntimeBlock(_StationModel):
    active_session: bool
    session_id: str | None = None
    open_positions: int
    pending_orders: int
    status_label: str
    status_tone: str


class MonitoringServiceItem(_StationModel):
    service_id: str
    label: str
    port: int | None = None
    url: str | None = None
    reachable: bool
    status_kind: str
    status_label: str
    tone: str
    note: str
    status_hint: str


class MonitoringActivityBlock(_StationModel):
    event_levels: dict[str, int]
    event_types: dict[str, int]
    validation_outcomes: dict[str, int]


class MonitoringInternalMetricsBlock(_StationModel):
    available: bool
    portfolio_value: float | None = None
    portfolio_cash: float | None = None
    portfolio_drawdown: float | None = None
    positions_count: int | None = None
    orders_total: float = 0.0
    orders_filled_total: float = 0.0
    signals_generated_total: float = 0.0
    risk_events_total: float = 0.0
    order_latency_count: float = 0.0
    order_latency_avg: float | None = None
    bar_latency_count: float = 0.0
    bar_latency_avg: float | None = None
    signal_latency_count: float = 0.0
    signal_latency_avg: float | None = None


class MonitoringErrorBudgetBlock(_StationModel):
    tier: str
    remaining_pct: float
    postmortem_required: bool
    feature_releases_allowed: bool
    reason: str


class MonitoringDrillReceiptBlock(_StationModel):
    drill_type: str
    executed_at_utc: str
    operator_id: str
    passed: bool
    recovery_seconds: float
    notes: str = ""


class MonitoringGovernanceBlock(_StationModel):
    algo_inventory_count: int = 0
    error_budget: MonitoringErrorBudgetBlock
    latest_drill: MonitoringDrillReceiptBlock


class MonitoringLatestBlock(_StationModel):
    research: dict[str, Any] | None = None
    validation: dict[str, Any] | None = None
    session: dict[str, Any] | None = None


class MonitoringSnapshotResponse(_StationModel):
    captured_at: str
    server_time_utc: str | None = None
    health: MonitoringHealthBlock
    metrics: MonitoringMetricsBlock
    platform: MonitoringPlatformBlock
    runtime: MonitoringRuntimeBlock
    services: list[MonitoringServiceItem]
    activity: MonitoringActivityBlock
    internal_metrics: MonitoringInternalMetricsBlock
    governance: MonitoringGovernanceBlock | None = None
    alerts: list[AlertItem]
    actionable_alerts: list[AlertItem] = Field(default_factory=list)
    journal_events: list[AlertItem] = Field(default_factory=list)
    latest: MonitoringLatestBlock


class KillSwitchRequest(_StationModel):
    reason: str = Field("station_manual_override", max_length=256)


class KillSwitchResponse(_StationModel):
    status: KillSwitchStatusLiteral | str
    state: str | None = None
    reason: str | None = None
    cancelled_orders: list[str] | int = Field(default_factory=list)
    closed_positions: list[dict[str, Any]] | int = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
    server_time_utc: str | None = None


class SessionWhatIfRequest(_StationModel):
    mode: SessionModeLiteral = "live"
    strategies: list[str] = Field(default_factory=lambda: ["trend_following"])
    symbol: str = "BTC/USDT"
    timeframe: str = "1h"
    capital: float = Field(10000.0, gt=0)
    order_notional: float | None = None


class SessionWhatIfCheckItem(_StationModel):
    name: str
    passed: bool
    severity: Literal["ok", "warn", "block"] | str
    message: str


class SessionWhatIfResponse(_StationModel):
    can_proceed: bool
    ai_live_blocked: bool = False
    blocked_strategies: list[str] = Field(default_factory=list)
    risk_passed: bool
    risk_reason: str = ""
    projected_exposure_ratio: float = 0.0
    checks: list[SessionWhatIfCheckItem] = Field(default_factory=list)
    server_time_utc: str | None = None


class HumanOverrideRequest(_StationModel):
    decision: Literal["approved", "overridden", "rejected"]
    signal_id: str | None = None
    strategy_id: str = "unknown"
    symbol: str = "BTC/USDT"
    reason: str = Field(..., min_length=1, max_length=256)
    emergency: bool = False

    @field_validator("reason")
    @classmethod
    def _reason_non_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("reason must not be blank or whitespace-only")
        return stripped


class HumanOverrideResponse(_StationModel):
    entry_hash: str
    prev_hash: str
    override_rate: float
    governance_state: OverrideGovernanceLiteral | str
    sample_count: int
    override_count: int
    chain_valid: bool = True
    server_time_utc: str | None = None


class MultiTfAnalysisRequestModel(_StationModel):
    symbols: list[str]
    timeframes: list[str] | None = None
    start: str | int | None = None
    end: str | int | None = None
    fields: Literal["full", "meta"] = "meta"


class MultiTfCandleModel(_StationModel):
    timestamp: int
    open: float
    high: float
    low: float
    close: float
    volume: float


class MultiTfTimeframeResultModel(_StationModel):
    timeframe: str
    bars: int
    insufficient_data: bool = False
    warning: str | None = None
    last_close: float | None = None
    last_timestamp: int | None = None
    candles: list[MultiTfCandleModel] | None = None


class MultiTfSymbolResultModel(_StationModel):
    symbol: str
    partial: bool
    warnings: list[str]
    timeframes: list[MultiTfTimeframeResultModel]


class MultiTfAnalysisResponseModel(_StationModel):
    partial: bool
    warnings: list[str]
    results: list[MultiTfSymbolResultModel]


class HistoryItemModel(_StationModel):
    record_id: str
    created_at: str | None = None


class HistoryListResponse(_StationModel):
    items: list[HistoryItemModel]


class WorkbenchStateResponse(_StationModel):
    state: dict[str, Any]


STATION_SCHEMA_MODELS: tuple[type[BaseModel], ...] = (
    ErrorResponse,
    SourceContextModel,
    StrategySummary,
    OverviewSymbolItem,
    OverviewMonitoringBlock,
    OverviewDataBlock,
    OverviewRiskBlock,
    OverviewExecutionBlock,
    OverviewStrategiesBlock,
    OverviewResponse,
    DataSymbolSummary,
    DataSummaryBlock,
    DataStorageBlock,
    DataLeadersBlock,
    DataSnapshotResponse,
    DateRangeModel,
    DataDownloadRequest,
    DataDownloadResponse,
    DataSourceTagRequest,
    DataSourceTagResponse,
    SeriesPayload,
    BacktestResultPayload,
    SignalsCountPayload,
    ResearchRequest,
    ResearchResponse,
    ValidationRequest,
    ValidationMetricItem,
    ValidationSummaryPayload,
    ValidationResponse,
    PositionModel,
    OrderModel,
    KillSwitchStateModel,
    SessionPortfolioModel,
    SessionHealthModel,
    SessionEventModel,
    SessionStartRequest,
    SessionSnapshotResponse,
    ExecutionStatusPayload,
    ExecutionSummaryPayload,
    ExecutionControlPayload,
    ExecutionTelemetryPayload,
    ExecutionRiskPayload,
    ExecutionContextPayload,
    ExecutionEventMixPayload,
    ExecutionSnapshotResponse,
    AlertItem,
    MonitoringHealthBlock,
    MonitoringMetricsBlock,
    MonitoringPlatformBlock,
    MonitoringRuntimeBlock,
    MonitoringServiceItem,
    MonitoringActivityBlock,
    MonitoringInternalMetricsBlock,
    MonitoringLatestBlock,
    MonitoringSnapshotResponse,
    KillSwitchRequest,
    KillSwitchResponse,
    SessionWhatIfRequest,
    SessionWhatIfCheckItem,
    SessionWhatIfResponse,
    HumanOverrideRequest,
    HumanOverrideResponse,
    MultiTfAnalysisRequestModel,
    MultiTfCandleModel,
    MultiTfTimeframeResultModel,
    MultiTfSymbolResultModel,
    MultiTfAnalysisResponseModel,
    HistoryItemModel,
    HistoryListResponse,
    WorkbenchStateResponse,
)

# (http_method, path, operation_id, request_model_name | None, response_model_name, is_list_response)
STATION_API_OPERATIONS: tuple[tuple[str, str, str, str | None, str, bool], ...] = (
    ("get", "/api/overview", "getOverview", None, "OverviewResponse", False),
    ("get", "/api/strategies", "listStrategies", None, "StrategySummary", True),
    ("get", "/api/data", "getDataSnapshot", None, "DataSnapshotResponse", False),
    (
        "post",
        "/api/analysis/multi-tf",
        "analyzeMultiTf",
        "MultiTfAnalysisRequestModel",
        "MultiTfAnalysisResponseModel",
        False,
    ),
    (
        "post",
        "/api/data/download",
        "downloadData",
        "DataDownloadRequest",
        "DataDownloadResponse",
        False,
    ),
    (
        "post",
        "/api/data/seed-demo",
        "seedDemoData",
        "DataDownloadRequest",
        "DataDownloadResponse",
        False,
    ),
    (
        "post",
        "/api/data/tag-source",
        "tagDataSource",
        "DataSourceTagRequest",
        "DataSourceTagResponse",
        False,
    ),
    ("post", "/api/research", "runResearch", "ResearchRequest", "ResearchResponse", False),
    (
        "get",
        "/api/research/history",
        "getResearchHistory",
        None,
        "HistoryListResponse",
        False,
    ),
    ("post", "/api/validate", "runValidation", "ValidationRequest", "ValidationResponse", False),
    (
        "get",
        "/api/validate/history",
        "getValidationHistory",
        None,
        "HistoryListResponse",
        False,
    ),
    (
        "get",
        "/api/workbench/state",
        "getWorkbenchState",
        None,
        "WorkbenchStateResponse",
        False,
    ),
    (
        "post",
        "/api/workbench/state",
        "saveWorkbenchState",
        None,
        "WorkbenchStateResponse",
        False,
    ),
    ("get", "/api/monitoring", "getMonitoring", None, "MonitoringSnapshotResponse", False),
    ("get", "/api/execution", "getExecution", None, "ExecutionSnapshotResponse", False),
    ("get", "/api/session", "getSession", None, "SessionSnapshotResponse", False),
    ("get", "/api/session/events", "getSessionEvents", None, "HistoryListResponse", False),
    ("get", "/api/session/history", "getSessionHistory", None, "HistoryListResponse", False),
    (
        "post",
        "/api/session/start",
        "startSession",
        "SessionStartRequest",
        "SessionSnapshotResponse",
        False,
    ),
    ("post", "/api/session/stop", "stopSession", None, "SessionSnapshotResponse", False),
    (
        "post",
        "/api/session/kill-switch",
        "triggerKillSwitch",
        "KillSwitchRequest",
        "KillSwitchResponse",
        False,
    ),
    (
        "post",
        "/api/session/what-if",
        "sessionWhatIf",
        "SessionWhatIfRequest",
        "SessionWhatIfResponse",
        False,
    ),
    (
        "post",
        "/api/session/override",
        "recordHumanOverride",
        "HumanOverrideRequest",
        "HumanOverrideResponse",
        False,
    ),
    (
        "get",
        "/api/session/override",
        "getHumanOverrideStatus",
        None,
        "HumanOverrideResponse",
        False,
    ),
)


def build_station_openapi_schema() -> dict[str, Any]:
    """Generate deterministic OpenAPI 3.1.0 schema from Station Pydantic v2 models."""
    _, top_level = models_json_schema(
        [(model, "serialization") for model in STATION_SCHEMA_MODELS],
        ref_template="#/components/schemas/{model}",
    )
    schemas = dict(sorted(top_level.get("$defs", {}).items()))

    paths: dict[str, dict[str, Any]] = {}
    for method, path, op_id, req_name, resp_name, is_list in STATION_API_OPERATIONS:
        response_schema: dict[str, Any] = (
            {"type": "array", "items": {"$ref": f"#/components/schemas/{resp_name}"}}
            if is_list
            else {"$ref": f"#/components/schemas/{resp_name}"}
        )
        operation: dict[str, Any] = {
            "operationId": op_id,
            "responses": {
                "200": {
                    "description": "Success",
                    "content": {"application/json": {"schema": response_schema}},
                },
                "400": {
                    "description": "Client error",
                    "content": {
                        "application/json": {
                            "schema": {"$ref": "#/components/schemas/ErrorResponse"}
                        }
                    },
                },
            },
        }
        if req_name is not None:
            operation["requestBody"] = {
                "required": True,
                "content": {
                    "application/json": {"schema": {"$ref": f"#/components/schemas/{req_name}"}}
                },
            }
        paths.setdefault(path, {})[method] = operation

    return {
        "openapi": "3.1.0",
        "info": {
            "title": "QuantFlow Station API",
            "version": __version__,
        },
        "paths": dict(sorted(paths.items())),
        "components": {
            "schemas": schemas,
        },
    }
