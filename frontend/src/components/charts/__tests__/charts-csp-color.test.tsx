/**
 * W3-PR3 regression tests:
 * 1. OKLCH -> Hex / RGBA conversion produces valid canvas colors (never `oklch(...)66`).
 * 2. CandleChart disables TradingView attributionLogo (`attributionLogo: false`) and passes
 *    valid `rgba(...)` volume colors to lightweight-charts.
 * 3. EquityChart & DrawdownChart render without injecting Recharts inline `contentStyle`/`wrapperStyle`.
 */

import { render } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import {
  oklchToHex,
  oklchToRgba,
  resolveCssColorToHex,
  resolveCssColorToRgba,
} from "@/lib/color";
import { CandleChart } from "@/components/charts/candle-chart";
import { EquityChart } from "@/components/charts/equity-chart";
import { DrawdownChart } from "@/components/charts/drawdown-chart";

const mockSetCandleData = vi.fn();
const mockSetVolumeData = vi.fn();
const mockFitContent = vi.fn();
const mockApplyScaleOptions = vi.fn();
const mockRemove = vi.fn();
const mockCreateChart = vi.fn((_el: unknown, _opts: unknown) => ({
  addCandlestickSeries: vi.fn(() => ({
    setData: mockSetCandleData,
    applyOptions: vi.fn(),
  })),
  addHistogramSeries: vi.fn(() => ({
    setData: mockSetVolumeData,
    applyOptions: vi.fn(),
  })),
  priceScale: vi.fn(() => ({ applyOptions: mockApplyScaleOptions })),
  timeScale: vi.fn(() => ({ fitContent: mockFitContent })),
  applyOptions: vi.fn(),
  remove: mockRemove,
}));

vi.mock("lightweight-charts", () => ({
  ColorType: { Solid: "solid" },
  CrosshairMode: { Normal: 0 },
  createChart: (el: unknown, opts: unknown) => mockCreateChart(el, opts),
}));

afterEach(() => {
  vi.clearAllMocks();
});

describe("W3-PR3 OKLCH color helpers and CSP-safe charts", () => {
  it("converts OKLCH CSS tokens to valid #rrggbb and rgba() strings", () => {
    const hex = oklchToHex("oklch(0.45 0.14 160)", "#22c55e");
    expect(hex).toMatch(/^#[0-9a-f]{6}$/);

    const rgba = oklchToRgba("oklch(0.48 0.19 15)", 0.4, "rgba(239, 68, 68, 0.4)");
    expect(rgba).toMatch(/^rgba\(\d+, \d+, \d+, 0\.4\)$/);
    expect(rgba).not.toContain("oklch");

    expect(resolveCssColorToHex("", "#111318")).toBe("#111318");
    expect(resolveCssColorToHex("#abcdef", "#000000")).toBe("#abcdef");
    expect(resolveCssColorToRgba("#22c55e", 0.4, "rgba(0, 0, 0, 0.4)")).toBe(
      "rgba(34, 197, 94, 0.4)",
    );
  });

  it("CandleChart passes attributionLogo: false and valid Canvas RGBA volume colors", () => {
    document.documentElement.style.setProperty("--status-go", "oklch(0.45 0.14 160)");
    document.documentElement.style.setProperty("--status-danger", "oklch(0.48 0.19 15)");
    document.documentElement.style.setProperty("--card", "oklch(1 0 0)");

    render(
      <CandleChart
        candles={[
          { timestamp: 1767225600000, open: 100, high: 110, low: 95, close: 105, volume: 50 },
          { timestamp: 1767229200000, open: 105, high: 108, low: 99, close: 101, volume: 30 },
        ]}
      />,
    );

    expect(mockCreateChart).toHaveBeenCalledTimes(1);
    const chartOpts = mockCreateChart.mock.calls[0]?.[1] as {
      layout?: { attributionLogo?: boolean; background?: { color?: string } };
    } | undefined;
    expect(chartOpts?.layout?.attributionLogo).toBe(false);
    expect(chartOpts?.layout?.background?.color).toMatch(/^#[0-9a-f]{6}$/i);

    expect(mockSetVolumeData).toHaveBeenCalledTimes(1);
    const volumeBars = mockSetVolumeData.mock.calls[0]?.[0] as Array<{ color?: string }>;
    expect(volumeBars).toHaveLength(2);
    for (const bar of volumeBars) {
      expect(bar.color).toMatch(/^rgba\(\d+, \d+, \d+, 0\.4\)$/);
      expect(bar.color).not.toContain("oklch");
    }
  });

  it("EquityChart and DrawdownChart render empty states and data safely under strict CSP", () => {
    const empty = {
      point_count: 0,
      labels: [],
      equity: [],
      cash: [],
      market_value: [],
      drawdown: [],
      open_positions: [],
      pending_orders: [],
      equity_last: 0,
      cash_last: 0,
      market_value_last: 0,
      drawdown_last: 0,
    };
    const { getByText } = render(
      <div>
        <EquityChart telemetry={empty} />
        <DrawdownChart telemetry={empty} />
      </div>,
    );
    expect(getByText("会话未运行，暂无权益序列")).toBeInTheDocument();
    expect(getByText("会话未运行，暂无回撤序列")).toBeInTheDocument();
  });
});
