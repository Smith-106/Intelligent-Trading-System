/**
 * W3-PR2 contract regression tests:
 * 1. ExecutionPanel formats 0..1 exposure fraction (0.50 -> "50.0%", never "0.5%").
 * 2. ResearchPanel consumes nested ResearchResponse (request / result / report_markdown).
 * 3. ValidationPanel consumes nested ValidationResponse (summary.*) and exposes DSR method.
 * 4. api.dataTagSource sends `data_source` matching DataSourceTagRequest.
 */

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import type { ReactNode } from "react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { api, type ExecutionSnapshot, type ResearchResult, type ValidationResult } from "@/lib/api-client";
import { ExecutionPanel } from "@/panels/execution";
import { ResearchPanel } from "@/panels/research";
import { ValidationPanel } from "@/panels/validation";

vi.mock("@/components/charts/equity-chart", () => ({
  EquityChart: () => <div data-testid="mock-equity-chart" />,
}));

vi.mock("@/components/charts/drawdown-chart", () => ({
  DrawdownChart: () => <div data-testid="mock-drawdown-chart" />,
}));

function Wrapper({ children }: { children: ReactNode }) {
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  return <QueryClientProvider client={client}>{children}</QueryClientProvider>;
}

afterEach(() => {
  vi.restoreAllMocks();
});

describe("W3-PR2 API contract alignment", () => {
  it("ExecutionPanel renders 0.50 exposure fraction as 50.0% (no 100x understatement)", async () => {
    const mockSnap: ExecutionSnapshot = {
      captured_at: "2026-01-02T00:00:00Z",
      server_time_utc: "2026-01-02T00:00:00Z",
      status: {
        label: "Execution Online",
        tone: "accent",
        summary: "Running",
        session_label: "Running",
        session_tone: "accent",
      },
      summary: {
        mode: "paper",
        symbol: "BTC/USDT",
        timeframe: "1h",
        strategy_text: "trend_following",
        position_count: 1,
        order_count: 0,
        gross_notional: 5000,
        pending_notional: 0,
        unrealized_pnl: 120,
        equity: 10000,
        cash: 5000,
        drawdown: -0.01,
        exposure_pct: 0.5,
        exposure_ratio: 0.5,
      },
      control: {
        running: true,
        session_id: "sess-1",
        mode: "paper",
        symbol: "BTC/USDT",
        timeframe: "1h",
        interval_seconds: 60,
        capital: 10000,
        strategies: ["trend_following"],
        config_text: "paper | BTC/USDT | 1h",
        strategy_text: "trend_following",
        status_note: "Online",
        status_tone: "accent",
        uptime_label: "10m 00s",
        recent_event_count: 1,
        open_positions: 1,
        pending_orders: 0,
        gross_exposure_value: 5000,
        net_exposure_value: 5000,
      },
      telemetry: {
        point_count: 1,
        labels: ["2026-01-02T00:00:00Z"],
        equity: [10000],
        cash: [5000],
        market_value: [5000],
        drawdown: [-0.01],
        open_positions: [1],
        pending_orders: [0],
        equity_last: 10000,
        cash_last: 5000,
        market_value_last: 5000,
        drawdown_last: -0.01,
      },
      risk: {
        kill_switch_active: false,
        kill_switch_reason: null,
        drawdown_ok: true,
        warning_events: 0,
        error_events: 0,
      },
      positions: [],
      orders: [],
      events: [],
      event_mix: { by_type: {}, by_level: {} },
      execution_context: {
        source_type: "runtime",
        source_label: "最近运行配置",
        data_source: "demo",
        data_mode: "demo-seeded",
        validation_label: null,
        validation_tone: "muted",
        validation_reason: null,
        validation_method: null,
      },
    };
    vi.spyOn(api, "execution").mockResolvedValue(mockSnap);

    render(<ExecutionPanel />, { wrapper: Wrapper });

    await waitFor(() => {
      expect(screen.getByText("50.0%")).toBeInTheDocument();
    });
    expect(screen.queryByText("0.5%")).not.toBeInTheDocument();
  });

  it("ResearchPanel reads nested ResearchResponse fields and markdown report", async () => {
    const user = userEvent.setup();
    vi.spyOn(api, "strategies").mockResolvedValue([
      {
        strategy_id: "trend_following",
        title: "Trend Following",
        description: "desc",
        timeframe: "1h",
        default_symbol: "BTC/USDT",
        symbols: ["BTC/USDT"],
        param_space: {},
        params: {},
        exit: {},
        risk: {},
      },
    ]);
    vi.spyOn(api, "researchHistory").mockResolvedValue({ items: [] });

    const mockResearch: ResearchResult = {
      request: { strategy: "trend_following", symbol: "BTC/USDT" },
      data_source: "okx",
      config_summary: { exchange: "okx" },
      result: {
        strategy_id: "trend_following",
        symbol: "BTC/USDT",
        initial_capital: 10000,
        final_capital: 12345,
        total_return: 0.2345,
        annual_return: 0.41,
        sharpe_ratio: 1.876,
        sortino_ratio: 2.5,
        calmar_ratio: 2.1,
        max_drawdown: -0.055,
        win_rate: 0.62,
        profit_factor: 1.9,
        num_trades: 28,
        report_markdown: "## Backtest Summary OK",
      },
      chart: {},
      signals: { entries: 28, exits: 28, bars: 500 },
      history_record: { record_id: "res-1" },
    };
    vi.spyOn(api, "research").mockResolvedValue(mockResearch);

    render(<ResearchPanel />, { wrapper: Wrapper });
    await user.click(screen.getByRole("button", { name: "启动研究" }));

    await waitFor(() => {
      expect(screen.getByText("1.876")).toBeInTheDocument();
      expect(screen.getByText("## Backtest Summary OK")).toBeInTheDocument();
    });
  });

  it("ValidationPanel exposes DSR method and reads nested ValidationResponse.summary", async () => {
    const user = userEvent.setup();
    vi.spyOn(api, "strategies").mockResolvedValue([
      {
        strategy_id: "trend_following",
        title: "Trend Following",
        description: "desc",
        timeframe: "1h",
        default_symbol: "BTC/USDT",
        symbols: ["BTC/USDT"],
        param_space: {},
        params: {},
        exit: {},
        risk: {},
      },
    ]);
    vi.spyOn(api, "validationHistory").mockResolvedValue({ items: [] });

    const mockVal: ValidationResult = {
      method: "dsr",
      request: { strategy: "trend_following", symbol: "BTC/USDT", method: "dsr" },
      data_source: "okx",
      result: { dsr: 0.9721 },
      signals: { entries: 20, exits: 20, bars: 500 },
      summary: {
        method: "dsr",
        method_label: "Deflated Sharpe Ratio",
        decision: "GO",
        outcome_label: "GO",
        outcome_tone: "accent",
        reason: "DSR clears 0.95 significance floor.",
        primary_metric_label: "DSR",
        primary_metric_value: 0.9721,
        primary_metric_format: "number",
        secondary_metrics: [{ label: "PBO", value: 0.12, format: "percent" }],
        highlights: ["DSR clears 0.95 significance floor."],
      },
      history_record: { record_id: "val-1" },
    };
    vi.spyOn(api, "validate").mockResolvedValue(mockVal);

    render(<ValidationPanel />, { wrapper: Wrapper });
    const methodSelect = screen.getByLabelText("验证方法") as HTMLSelectElement;
    expect(Array.from(methodSelect.options).map((o) => o.value)).toContain("dsr");

    await user.click(screen.getByRole("button", { name: "启动验证" }));
    await waitFor(() => {
      expect(screen.getByText("DSR clears 0.95 significance floor.")).toBeInTheDocument();
      expect(screen.getByText("0.9721")).toBeInTheDocument();
      expect(screen.getByText("12.00%")).toBeInTheDocument();
    });
  });

  it("api.dataTagSource sends data_source field (not source)", async () => {
    const fetchMock = vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(JSON.stringify({ symbol: "BTC/USDT", data_source: "okx", files_updated: 1 }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      }),
    );

    await api.dataTagSource({ symbol: "BTC/USDT", data_source: "okx" });
    expect(fetchMock).toHaveBeenCalledTimes(1);
    const call = fetchMock.mock.calls[0];
    expect(call).toBeDefined();
    const init = call?.[1];
    expect(JSON.parse(String(init?.body))).toEqual({ symbol: "BTC/USDT", data_source: "okx" });
  });
});
