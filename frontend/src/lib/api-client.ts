/**
 * Type-safe API client for QuantFlow Station backend.
 * Single source of truth: generated from quantflow/web/schemas.py via
 * `python scripts/export_station_openapi.py`.
 */

import { getStationToken, useAuthStore } from "@/lib/auth-store";
import type {
  BacktestResultPayload,
  DataDownloadRequest,
  DataDownloadResponse,
  DataSnapshotResponse,
  DataSourceTagRequest,
  DataSourceTagResponse,
  DataSymbolSummary,
  ExecutionSnapshotResponse,
  HistoryItemModel,
  HumanOverrideRequest,
  HumanOverrideResponse,
  KillSwitchResponse,
  MonitoringSnapshotResponse,
  MultiTfAnalysisRequestModel,
  MultiTfAnalysisResponseModel,
  MultiTfCandleModel,
  MultiTfSymbolResultModel,
  MultiTfTimeframeResultModel,
  OverviewResponse,
  PositionModel,
  ResearchRequest,
  ResearchResponse,
  SessionSnapshotResponse,
  SessionStartRequest,
  SessionWhatIfRequest,
  SessionWhatIfResponse,
  StrategySummary,
  ValidationRequest,
  ValidationResponse,
  ValidationSummaryPayload,
} from "@/lib/generated/api-types";

export { STATION_API_PATHS } from "@/lib/generated/api-types";

export type {
  BacktestResultPayload,
  DataDownloadRequest,
  DataDownloadResponse,
  DataSourceTagRequest,
  DataSourceTagResponse,
  HumanOverrideRequest,
  HumanOverrideResponse,
  KillSwitchResponse,
  PositionModel,
  ResearchRequest,
  SessionStartRequest,
  SessionWhatIfRequest,
  SessionWhatIfResponse,
  ValidationRequest,
  ValidationSummaryPayload,
};

// Back-compatible semantic type aliases backed directly by generated OpenAPI schemas.
export type Strategy = StrategySummary;
export type OverviewData = OverviewResponse;
export type DataSnapshot = DataSnapshotResponse;
export type DataSymbol = DataSymbolSummary;
export type ResearchResult = ResearchResponse;
export type ValidationResult = ValidationResponse;
export type HistoryItem = HistoryItemModel;
export type SessionSnapshot = SessionSnapshotResponse;
export type MonitoringSnapshot = MonitoringSnapshotResponse;
export type ExecutionSnapshot = ExecutionSnapshotResponse;
export type MultiTfAnalysisRequest = MultiTfAnalysisRequestModel;
export type MultiTfCandle = MultiTfCandleModel;
export type MultiTfTimeframeResult = MultiTfTimeframeResultModel;
export type MultiTfSymbolResult = MultiTfSymbolResultModel;
export type MultiTfAnalysisResponse = MultiTfAnalysisResponseModel;

const BASE = "";

const CONTROL_PLANE_TIMEOUT = 15_000; // 15s 控制面 / 紧急停止 / 状态快照
const MULTI_TF_TIMEOUT = 60_000; // 60s 多周期 K 线分析
const HEAVY_COMPUTE_TIMEOUT = 180_000; // 180s 研究回测 / 验证门禁 / 数据下载
const DEFAULT_TIMEOUT = 30_000; // 30s 默认超时

export class ApiError extends Error {
  readonly status: number;
  readonly payload: unknown;

  constructor(message: string, status: number, payload: unknown) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.payload = payload;
  }
}

export function getTimeoutForPath(path: string): number {
  const clean = path.split("?")[0] ?? path;
  if (
    clean.startsWith("/api/research") ||
    clean.startsWith("/api/validate") ||
    clean.startsWith("/api/data/download") ||
    clean.startsWith("/api/data/seed-demo")
  ) {
    return HEAVY_COMPUTE_TIMEOUT;
  }
  if (clean.startsWith("/api/analysis/multi-tf")) {
    return MULTI_TF_TIMEOUT;
  }
  if (
    clean.startsWith("/api/session") ||
    clean.startsWith("/api/overview") ||
    clean.startsWith("/api/monitoring") ||
    clean.startsWith("/api/execution") ||
    clean.startsWith("/api/strategies") ||
    clean.startsWith("/api/workbench/state")
  ) {
    return CONTROL_PLANE_TIMEOUT;
  }
  return DEFAULT_TIMEOUT;
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const { signal: customSignal, headers: customHeaders, ...restOptions } = options;

  // W3-PR4: layered timeouts + AbortSignal composition
  const timeoutSignal = AbortSignal.timeout(getTimeoutForPath(path));
  const finalSignal = customSignal
    ? AbortSignal.any([customSignal, timeoutSignal])
    : timeoutSignal;

  const headers = new Headers(customHeaders);
  if (!headers.has("Content-Type") && restOptions.body !== undefined) {
    headers.set("Content-Type", "application/json");
  }
  const token = getStationToken();
  if (token && !headers.has("Authorization")) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(`${BASE}${path}`, {
    ...restOptions,
    headers,
    signal: finalSignal,
  });
  const rawText = await response.text();
  let payload: unknown = null;
  if (rawText) {
    try {
      payload = JSON.parse(rawText);
    } catch {
      payload = { rawText };
    }
  }
  if (!response.ok) {
    const error = payload as { error?: string; message?: string; errors?: string[] } | null;
    const snippet =
      typeof (payload as { rawText?: unknown } | null)?.rawText === "string"
        ? `: ${(payload as { rawText: string }).rawText.slice(0, 200)}`
        : "";
    const detail =
      error?.error ??
      error?.message ??
      (Array.isArray(error?.errors) && error.errors.length > 0 ? error.errors.join("; ") : null) ??
      `Request failed (${response.status})${snippet}`;
    if (response.status === 401) {
      useAuthStore.getState().promptForAuth(detail);
    }
    throw new ApiError(detail, response.status, payload);
  }
  return payload as T;
}

function get<T>(path: string, signal?: AbortSignal): Promise<T> {
  return signal ? request<T>(path, { signal }) : request<T>(path);
}

function post<T>(path: string, body?: unknown, signal?: AbortSignal): Promise<T> {
  const options: RequestInit = {
    method: "POST",
    body: body !== undefined ? JSON.stringify(body) : undefined,
  };
  if (signal) options.signal = signal;
  return request<T>(path, options);
}

export const api = {
  // Overview
  overview: (signal?: AbortSignal) => get<OverviewData>("/api/overview", signal),
  strategies: (signal?: AbortSignal) => get<Strategy[]>("/api/strategies", signal),

  // Data
  dataSnapshot: (signal?: AbortSignal) => get<DataSnapshot>("/api/data", signal),
  dataDownload: (req: DataDownloadRequest, signal?: AbortSignal) =>
    post<DataDownloadResponse>("/api/data/download", req, signal),

  // Analysis
  analyzeMultiTf: (req: MultiTfAnalysisRequest, signal?: AbortSignal) =>
    post<MultiTfAnalysisResponse>("/api/analysis/multi-tf", req, signal),
  dataSeedDemo: (req: DataDownloadRequest, signal?: AbortSignal) =>
    post<DataDownloadResponse>("/api/data/seed-demo", req, signal),
  // W3-PR2: backend DataSourceTagRequest expects `data_source`, not `source`.
  dataTagSource: (req: DataSourceTagRequest, signal?: AbortSignal) =>
    post<DataSourceTagResponse>("/api/data/tag-source", req, signal),

  // Research
  research: (req: ResearchRequest, signal?: AbortSignal) =>
    post<ResearchResult>("/api/research", req, signal),
  researchHistory: (limit = 12, signal?: AbortSignal) =>
    get<{ items: HistoryItem[] }>(`/api/research/history?limit=${limit}`, signal),

  // Validation
  validate: (req: ValidationRequest, signal?: AbortSignal) =>
    post<ValidationResult>("/api/validate", req, signal),
  validationHistory: (limit = 12, signal?: AbortSignal) =>
    get<{ items: HistoryItem[] }>(`/api/validate/history?limit=${limit}`, signal),

  // Workbench state
  getWorkbenchState: (signal?: AbortSignal) =>
    get<{ state: Record<string, unknown> }>("/api/workbench/state", signal),
  saveWorkbenchState: (state: Record<string, unknown>, signal?: AbortSignal) =>
    post<{ state: Record<string, unknown> }>("/api/workbench/state", state, signal),

  // Monitoring
  monitoring: (signal?: AbortSignal) => get<MonitoringSnapshot>("/api/monitoring", signal),

  // Execution
  execution: (signal?: AbortSignal) => get<ExecutionSnapshot>("/api/execution", signal),

  // Session
  sessionSnapshot: (signal?: AbortSignal) => get<SessionSnapshot>("/api/session", signal),
  sessionEvents: (limit = 40, sessionId?: string, signal?: AbortSignal) => {
    const params = new URLSearchParams({ limit: String(limit) });
    if (sessionId) params.set("session_id", sessionId);
    return get<{ items: Array<Record<string, unknown>> }>(
      `/api/session/events?${params}`,
      signal,
    );
  },
  sessionHistory: (limit = 12, signal?: AbortSignal) =>
    get<{ items: HistoryItem[] }>(`/api/session/history?limit=${limit}`, signal),
  sessionStart: (req: SessionStartRequest, signal?: AbortSignal) =>
    post<SessionSnapshot>("/api/session/start", req, signal),
  sessionStop: (signal?: AbortSignal) => post<SessionSnapshot>("/api/session/stop", undefined, signal),
  sessionKillSwitch: (reason: string, signal?: AbortSignal) =>
    post<KillSwitchResponse>("/api/session/kill-switch", { reason }, signal),
  sessionWhatIf: (req: SessionWhatIfRequest, signal?: AbortSignal) =>
    post<SessionWhatIfResponse>("/api/session/what-if", req, signal),
  recordOverride: (req: HumanOverrideRequest, signal?: AbortSignal) =>
    post<HumanOverrideResponse>("/api/session/override", req, signal),
  overrideStatus: (signal?: AbortSignal) =>
    get<HumanOverrideResponse>("/api/session/override", signal),
};
