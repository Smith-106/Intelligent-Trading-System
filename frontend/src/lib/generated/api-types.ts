/* eslint-disable */
/**
 * AUTO-GENERATED FILE — DO NOT EDIT MANUALLY.
 * Source of truth: quantflow/web/schemas.py
 * Regenerate via: python scripts/export_station_openapi.py
 */

export interface AlertItem {
  source: string;
  title: string;
  message: string;
  created_at: string;
  tone: string;
  severity?: string;
  [key: string]: unknown;
}

export interface BacktestResultPayload {
  strategy_id: string;
  symbol: string;
  start_date?: string | null;
  end_date?: string | null;
  initial_capital: number;
  final_capital: number;
  total_return: number;
  annual_return: number;
  sharpe_ratio: number;
  sortino_ratio: number;
  calmar_ratio: number;
  max_drawdown: number;
  win_rate: number;
  profit_factor: number;
  num_trades: number;
  report_markdown?: string;
  equity_curve?: SeriesPayload | null;
  drawdown_curve?: SeriesPayload | null;
  [key: string]: unknown;
}

export interface DataDownloadRequest {
  symbol?: string;
  timeframe?: string;
  start?: string;
  end?: string;
  config_path?: string;
}

export interface DataDownloadResponse {
  symbol: string;
  timeframe: string;
  start: string;
  end: string;
  rows_saved: number;
  raw_rows: number;
  data_source: string;
  date_range: DateRangeModel;
  [key: string]: unknown;
}

export interface DataLeadersBlock {
  latest_symbol?: DataSymbolSummary | null;
  widest_symbol?: DataSymbolSummary | null;
  [key: string]: unknown;
}

export interface DataSnapshotResponse {
  captured_at: string;
  server_time_utc?: string | null;
  mode: "market" | "demo-seeded" | "demo-ready" | "hybrid" | "source-unknown" | string;
  source_context: SourceContextModel;
  summary: DataSummaryBlock;
  storage: DataStorageBlock;
  leaders: DataLeadersBlock;
  highlights: Array<string>;
  symbols: Array<DataSymbolSummary>;
  [key: string]: unknown;
}

export interface DataSourceTagRequest {
  symbol?: string;
  data_source?: string;
  config_path?: string;
}

export interface DataSourceTagResponse {
  symbol: string;
  data_source: string;
  files_updated?: number;
  [key: string]: unknown;
}

export interface DataStorageBlock {
  execution_mode: string;
  source_mix: Record<string, number>;
  [key: string]: unknown;
}

export interface DataSummaryBlock {
  symbol_count: number;
  files_total: number;
  earliest_bar_at?: string | null;
  latest_bar_at?: string | null;
  parquet_root_exists: boolean;
  duckdb_exists: boolean;
  source_counts: Record<string, number>;
  market_symbol_count: number;
  demo_symbol_count: number;
  unknown_symbol_count: number;
  hybrid_symbol_count: number;
  [key: string]: unknown;
}

export interface DataSymbolSummary {
  symbol: string;
  files: number;
  range_start?: string | null;
  range_end?: string | null;
  coverage_days?: number | null;
  last_bar_age_days?: number | null;
  data_source: string;
  source_breakdown: Record<string, number>;
  [key: string]: unknown;
}

export interface DateRangeModel {
  start?: string | null;
  end?: string | null;
  [key: string]: unknown;
}

export interface ErrorResponse {
  error: string;
  [key: string]: unknown;
}

export interface ExecutionContextPayload {
  source_type: string;
  source_label: string;
  data_source: string;
  data_mode: string;
  validation_label?: string | null;
  validation_tone: string;
  validation_reason?: string | null;
  validation_method?: string | null;
  [key: string]: unknown;
}

export interface ExecutionControlPayload {
  running: boolean;
  session_id?: string | null;
  mode: string;
  symbol: string;
  timeframe: string;
  interval_seconds: number;
  capital: number;
  strategies: Array<string>;
  config_text: string;
  strategy_text: string;
  status_note: string;
  status_tone: string;
  uptime_label: string;
  recent_event_count: number;
  open_positions: number;
  pending_orders: number;
  gross_exposure_value: number;
  net_exposure_value: number;
  [key: string]: unknown;
}

export interface ExecutionEventMixPayload {
  by_type: Record<string, number>;
  by_level: Record<string, number>;
  [key: string]: unknown;
}

export interface ExecutionRiskPayload {
  kill_switch_active: boolean;
  kill_switch_reason?: string | null;
  drawdown_ok: boolean;
  warning_events: number;
  error_events: number;
  [key: string]: unknown;
}

export interface ExecutionSnapshotResponse {
  captured_at: string;
  server_time_utc?: string | null;
  status: ExecutionStatusPayload;
  summary: ExecutionSummaryPayload;
  control: ExecutionControlPayload;
  telemetry: ExecutionTelemetryPayload;
  risk: ExecutionRiskPayload;
  positions: Array<PositionModel>;
  orders: Array<OrderModel>;
  events: Array<SessionEventModel>;
  event_mix: ExecutionEventMixPayload;
  execution_context: ExecutionContextPayload;
  [key: string]: unknown;
}

export interface ExecutionStatusPayload {
  label: string;
  tone: string;
  summary: string;
  session_label: string;
  session_tone: string;
  [key: string]: unknown;
}

export interface ExecutionSummaryPayload {
  mode: string;
  symbol: string;
  timeframe: string;
  strategy_text: string;
  position_count: number;
  order_count: number;
  gross_notional: number;
  pending_notional: number;
  unrealized_pnl: number;
  equity: number;
  cash: number;
  drawdown: number;
  exposure_pct: number;
  exposure_ratio?: number;
  [key: string]: unknown;
}

export interface ExecutionTelemetryPayload {
  point_count: number;
  labels: Array<string>;
  equity: Array<number>;
  cash: Array<number>;
  market_value: Array<number>;
  drawdown: Array<number>;
  open_positions: Array<number>;
  pending_orders: Array<number>;
  equity_last: number;
  cash_last: number;
  market_value_last: number;
  drawdown_last: number;
  [key: string]: unknown;
}

export interface HistoryItemModel {
  record_id: string;
  created_at?: string | null;
  [key: string]: unknown;
}

export interface HistoryListResponse {
  items: Array<HistoryItemModel>;
  [key: string]: unknown;
}

export interface HumanOverrideRequest {
  decision: "approved" | "overridden" | "rejected";
  signal_id?: string | null;
  strategy_id?: string;
  symbol?: string;
  reason: string;
  emergency?: boolean;
  [key: string]: unknown;
}

export interface HumanOverrideResponse {
  entry_hash: string;
  prev_hash: string;
  override_rate: number;
  governance_state: "NORMAL" | "LIMIT" | "BLOCK" | string;
  sample_count: number;
  override_count: number;
  chain_valid?: boolean;
  server_time_utc?: string | null;
  [key: string]: unknown;
}

export interface KillSwitchRequest {
  reason?: string;
  [key: string]: unknown;
}

export interface KillSwitchResponse {
  status: "activated" | "already_active" | "partial" | "failed" | string;
  state?: string | null;
  reason?: string | null;
  cancelled_orders?: Array<string> | number;
  closed_positions?: Array<Record<string, unknown>> | number;
  errors?: Array<string>;
  server_time_utc?: string | null;
  [key: string]: unknown;
}

export interface KillSwitchStateModel {
  active: boolean;
  reason?: string | null;
  [key: string]: unknown;
}

export interface MonitoringActivityBlock {
  event_levels: Record<string, number>;
  event_types: Record<string, number>;
  validation_outcomes: Record<string, number>;
  [key: string]: unknown;
}

export interface MonitoringDrillReceiptBlock {
  drill_type: string;
  executed_at_utc: string;
  operator_id: string;
  passed: boolean;
  recovery_seconds: number;
  notes?: string;
  [key: string]: unknown;
}

export interface MonitoringErrorBudgetBlock {
  tier: string;
  remaining_pct: number;
  postmortem_required: boolean;
  feature_releases_allowed: boolean;
  reason: string;
  [key: string]: unknown;
}

export interface MonitoringGovernanceBlock {
  algo_inventory_count?: number;
  error_budget: MonitoringErrorBudgetBlock;
  latest_drill: MonitoringDrillReceiptBlock;
  [key: string]: unknown;
}

export interface MonitoringHealthBlock {
  overall_label: string;
  overall_tone: string;
  summary: string;
  signals: Array<string>;
  [key: string]: unknown;
}

export interface MonitoringInternalMetricsBlock {
  available: boolean;
  portfolio_value?: number | null;
  portfolio_cash?: number | null;
  portfolio_drawdown?: number | null;
  positions_count?: number | null;
  orders_total?: number;
  orders_filled_total?: number;
  signals_generated_total?: number;
  risk_events_total?: number;
  order_latency_count?: number;
  order_latency_avg?: number | null;
  bar_latency_count?: number;
  bar_latency_avg?: number | null;
  signal_latency_count?: number;
  signal_latency_avg?: number | null;
  [key: string]: unknown;
}

export interface MonitoringLatestBlock {
  research?: Record<string, unknown> | null;
  validation?: Record<string, unknown> | null;
  session?: Record<string, unknown> | null;
  [key: string]: unknown;
}

export interface MonitoringMetricsBlock {
  services_up: number;
  services_total: number;
  validation_no_go: number;
  validation_go: number;
  warning_events: number;
  error_events: number;
  research_runs: number;
  validation_runs: number;
  session_runs: number;
  session_events: number;
  [key: string]: unknown;
}

export interface MonitoringPlatformBlock {
  version?: string | null;
  phase?: string | null;
  docker_available?: boolean;
  data_mode: string;
  symbol_count: number;
  source_counts: Record<string, number>;
  source_context: SourceContextModel;
  execution_mode: string;
  kill_switch_enabled: boolean;
  [key: string]: unknown;
}

export interface MonitoringRuntimeBlock {
  active_session: boolean;
  session_id?: string | null;
  open_positions: number;
  pending_orders: number;
  status_label: string;
  status_tone: string;
  [key: string]: unknown;
}

export interface MonitoringServiceItem {
  service_id: string;
  label: string;
  port?: number | null;
  url?: string | null;
  reachable: boolean;
  status_kind: string;
  status_label: string;
  tone: string;
  note: string;
  status_hint: string;
  [key: string]: unknown;
}

export interface MonitoringSnapshotResponse {
  captured_at: string;
  server_time_utc?: string | null;
  health: MonitoringHealthBlock;
  metrics: MonitoringMetricsBlock;
  platform: MonitoringPlatformBlock;
  runtime: MonitoringRuntimeBlock;
  services: Array<MonitoringServiceItem>;
  activity: MonitoringActivityBlock;
  internal_metrics: MonitoringInternalMetricsBlock;
  governance?: MonitoringGovernanceBlock | null;
  alerts: Array<AlertItem>;
  actionable_alerts?: Array<AlertItem>;
  journal_events?: Array<AlertItem>;
  latest: MonitoringLatestBlock;
  [key: string]: unknown;
}

export interface MultiTfAnalysisRequestModel {
  symbols: Array<string>;
  timeframes?: Array<string> | null;
  start?: string | number | null;
  end?: string | number | null;
  fields?: "full" | "meta";
  [key: string]: unknown;
}

export interface MultiTfAnalysisResponseModel {
  partial: boolean;
  warnings: Array<string>;
  results: Array<MultiTfSymbolResultModel>;
  [key: string]: unknown;
}

export interface MultiTfCandleModel {
  timestamp: number;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
  [key: string]: unknown;
}

export interface MultiTfSymbolResultModel {
  symbol: string;
  partial: boolean;
  warnings: Array<string>;
  timeframes: Array<MultiTfTimeframeResultModel>;
  [key: string]: unknown;
}

export interface MultiTfTimeframeResultModel {
  timeframe: string;
  bars: number;
  insufficient_data?: boolean;
  warning?: string | null;
  last_close?: number | null;
  last_timestamp?: number | null;
  candles?: Array<MultiTfCandleModel> | null;
  [key: string]: unknown;
}

export interface OrderModel {
  order_id: string;
  symbol: string;
  side: string;
  order_type: string;
  status: string;
  quantity: number;
  price?: number | null;
  notional?: number | null;
  strategy_id?: string | null;
  [key: string]: unknown;
}

export interface OverviewDataBlock {
  mode: "market" | "demo-seeded" | "demo-ready" | "hybrid" | "source-unknown" | string;
  symbol_count: number;
  source_counts: Record<string, number>;
  source_context: SourceContextModel;
  symbols: Array<OverviewSymbolItem>;
  [key: string]: unknown;
}

export interface OverviewExecutionBlock {
  mode: string;
  slippage: number;
  maker_fee: number;
  taker_fee: number;
  [key: string]: unknown;
}

export interface OverviewMonitoringBlock {
  prometheus_port: number;
  grafana_port: number;
  grafana_url: string;
  prometheus_url: string;
  [key: string]: unknown;
}

export interface OverviewResponse {
  version: string;
  phase: string;
  docker_available: boolean;
  server_time_utc?: string | null;
  monitoring: OverviewMonitoringBlock;
  data: OverviewDataBlock;
  risk: OverviewRiskBlock;
  execution: OverviewExecutionBlock;
  strategies: OverviewStrategiesBlock;
  [key: string]: unknown;
}

export interface OverviewRiskBlock {
  max_drawdown: number;
  daily_loss_limit: number;
  weekly_loss_limit: number;
  kill_switch_enabled: boolean;
  [key: string]: unknown;
}

export interface OverviewStrategiesBlock {
  count: number;
  items: Array<StrategySummary>;
  [key: string]: unknown;
}

export interface OverviewSymbolItem {
  symbol: string;
  files: number;
  date_range?: [number, number] | null;
  data_source: string;
  source_breakdown: Record<string, number>;
  [key: string]: unknown;
}

export interface PositionModel {
  symbol: string;
  side: string;
  quantity: number;
  entry_price: number;
  current_price: number;
  market_value: number;
  unrealized_pnl: number;
  pnl_pct: number;
  [key: string]: unknown;
}

export interface ResearchRequest {
  strategy?: string;
  symbol?: string;
  start?: string | null;
  end?: string | null;
  capital?: number;
  fee?: number;
  config_path?: string;
  params?: Record<string, unknown> | null;
}

export interface ResearchResponse {
  request: Record<string, unknown>;
  data_source: string;
  config_summary?: Record<string, unknown>;
  result: BacktestResultPayload;
  chart?: Record<string, unknown>;
  signals: SignalsCountPayload;
  history_record?: Record<string, unknown>;
  server_time_utc?: string | null;
  [key: string]: unknown;
}

export interface SeriesPayload {
  labels?: Array<string>;
  values?: Array<number | null>;
  [key: string]: unknown;
}

export interface SessionEventModel {
  event_type: string;
  level: string;
  title: string;
  message: string;
  created_at?: string | null;
  session_id?: string | null;
  data?: Record<string, unknown>;
  [key: string]: unknown;
}

export interface SessionHealthModel {
  running?: boolean;
  drawdown_ok?: boolean;
  pending_orders?: number;
  open_positions?: number;
  [key: string]: unknown;
}

export interface SessionPortfolioModel {
  cash: number;
  market_value?: number;
  equity: number;
  total_value?: number;
  positions?: number;
  drawdown?: number;
  peak_equity?: number;
  [key: string]: unknown;
}

export interface SessionSnapshotResponse {
  running: boolean;
  session_id?: string | null;
  started_at?: string | null;
  updated_at?: string | null;
  server_time_utc?: string | null;
  operator_id?: string | null;
  request?: Record<string, unknown> | null;
  health: SessionHealthModel;
  portfolio: SessionPortfolioModel;
  positions: Array<PositionModel>;
  open_orders: Array<OrderModel>;
  kill_switch: KillSwitchStateModel;
  last_error?: string | null;
  recent_events: Array<Record<string, unknown>>;
  telemetry?: Record<string, unknown>;
  event_summary?: Record<string, unknown>;
  dashboard?: Record<string, unknown>;
  [key: string]: unknown;
}

export interface SessionStartRequest {
  mode?: "paper" | "sandbox" | "live";
  strategies?: Array<string>;
  symbol?: string;
  timeframe?: string;
  interval_seconds?: number;
  capital?: number;
  config_path?: string;
}

export interface SessionWhatIfCheckItem {
  name: string;
  passed: boolean;
  severity: "ok" | "warn" | "block" | string;
  message: string;
  [key: string]: unknown;
}

export interface SessionWhatIfRequest {
  mode?: "paper" | "sandbox" | "live";
  strategies?: Array<string>;
  symbol?: string;
  timeframe?: string;
  capital?: number;
  order_notional?: number | null;
  [key: string]: unknown;
}

export interface SessionWhatIfResponse {
  can_proceed: boolean;
  ai_live_blocked?: boolean;
  blocked_strategies?: Array<string>;
  risk_passed: boolean;
  risk_reason?: string;
  projected_exposure_ratio?: number;
  checks?: Array<SessionWhatIfCheckItem>;
  server_time_utc?: string | null;
  [key: string]: unknown;
}

export interface SignalsCountPayload {
  entries: number;
  exits: number;
  bars: number;
  [key: string]: unknown;
}

export interface SourceContextModel {
  title: string;
  message: string;
  [key: string]: unknown;
}

export interface StrategySummary {
  strategy_id: string;
  title: string;
  description: string;
  timeframe?: string | null;
  default_symbol?: string | null;
  symbols: Array<string>;
  param_space: Record<string, unknown>;
  params: Record<string, unknown>;
  exit: Record<string, unknown>;
  risk: Record<string, unknown>;
  [key: string]: unknown;
}

export interface ValidationMetricItem {
  label: string;
  value?: unknown;
  format?: string;
  [key: string]: unknown;
}

export interface ValidationRequest {
  strategy?: string;
  symbol?: string;
  start?: string | null;
  end?: string | null;
  method?: "gate" | "cpcv" | "dsr" | "wfo" | "pbo";
  groups?: number;
  test_groups?: number;
  n_trials?: number;
  optimize_trials?: number;
  optimize_method?: string;
  optimize_objective?: string;
  wfo_windows?: number;
  capital?: number;
  fee?: number;
  config_path?: string;
  params?: Record<string, unknown> | null;
}

export interface ValidationResponse {
  method: "gate" | "cpcv" | "dsr" | "wfo" | "pbo" | string;
  request: Record<string, unknown>;
  data_source: string;
  result?: Record<string, unknown>;
  signals: SignalsCountPayload;
  summary: ValidationSummaryPayload;
  history_record?: Record<string, unknown>;
  backtest?: BacktestResultPayload | null;
  server_time_utc?: string | null;
  [key: string]: unknown;
}

export interface ValidationSummaryPayload {
  method: string;
  method_label: string;
  decision: string;
  outcome_label: string;
  outcome_tone: string;
  reason: string;
  primary_metric_label?: string | null;
  primary_metric_value?: unknown;
  primary_metric_format?: string;
  secondary_metrics?: Array<ValidationMetricItem>;
  highlights?: Array<string>;
  [key: string]: unknown;
}

export interface WorkbenchStateResponse {
  state: Record<string, unknown>;
  [key: string]: unknown;
}

export const STATION_API_PATHS = {
  analyzeMultiTf: "/api/analysis/multi-tf",
  getDataSnapshot: "/api/data",
  downloadData: "/api/data/download",
  seedDemoData: "/api/data/seed-demo",
  tagDataSource: "/api/data/tag-source",
  getExecution: "/api/execution",
  getMonitoring: "/api/monitoring",
  getOverview: "/api/overview",
  runResearch: "/api/research",
  getResearchHistory: "/api/research/history",
  getSession: "/api/session",
  getSessionEvents: "/api/session/events",
  getSessionHistory: "/api/session/history",
  triggerKillSwitch: "/api/session/kill-switch",
  getHumanOverrideStatus: "/api/session/override",
  recordHumanOverride: "/api/session/override",
  startSession: "/api/session/start",
  stopSession: "/api/session/stop",
  sessionWhatIf: "/api/session/what-if",
  listStrategies: "/api/strategies",
  runValidation: "/api/validate",
  getValidationHistory: "/api/validate/history",
  getWorkbenchState: "/api/workbench/state",
  saveWorkbenchState: "/api/workbench/state",
} as const;
