/**
 * W3-PR5 frontend regression tests:
 * 1. FreshnessBadge & server-timestamp clock-skew compensation (live/slow/stale/disconnected).
 * 2. LiveModeConfirmDialog runs whatIf preview, fixes copy "且输入确认词以继续：",
 *    and blocks confirm when ai_live_blocked / !can_proceed.
 * 3. DecisionTrustDrawer renders calibrated CI, top-3 local factor attributions,
 *    model lineage, and records overrides into hash-chained ledger.
 * 4. OverrideRateMeter renders NORMAL/LIMIT/BLOCK and chain validity badges.
 * 5. Persisted workbench hydration from /api/workbench/state.
 */

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import type { ReactNode } from "react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { DecisionTrustDrawer } from "@/components/DecisionTrustDrawer";
import { FreshnessBadge } from "@/components/FreshnessBadge";
import { LiveModeConfirmDialog } from "@/components/LiveModeConfirmDialog";
import { OverrideRateMeter } from "@/components/OverrideRateMeter";
import {
  classifyFreshness,
  computeServerAgeSeconds,
  useSessionStream,
} from "@/hooks/use-session-stream";
import { api } from "@/lib/api-client";
import { useUIStore } from "@/stores/ui-store";
import {
  hydrateWorkbenchFromServer,
  useWorkbenchStore,
} from "@/stores/workbench-store";

function Wrapper({ children }: { children: ReactNode }) {
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  return <QueryClientProvider client={client}>{children}</QueryClientProvider>;
}

afterEach(() => {
  vi.restoreAllMocks();
});

describe("W3-PR5 Freshness, WhatIf, Trust Drawer, Override Governance & Persisted Workbench", () => {
  it("compensates browser clock skew and classifies live/slow/stale/disconnected", () => {
    const serverTs = "2026-06-01T12:00:00.000Z";
    const serverMs = Date.parse(serverTs);
    // Browser clock is 60s behind server clock -> skew = +60_000ms.
    const skewedLocalNow = serverMs - 60_000 + 2_000; // 2s after serverTs in server time
    const age = computeServerAgeSeconds(serverTs, skewedLocalNow, 60_000);
    expect(age).toBeCloseTo(2.0, 2);
    expect(classifyFreshness(age, true)).toBe("live");
    expect(classifyFreshness(8.5, true)).toBe("slow");
    expect(classifyFreshness(22.0, true)).toBe("stale");
    expect(classifyFreshness(null, false)).toBe("disconnected");

    const { rerender } = render(<FreshnessBadge level="live" ageSeconds={1.2} />);
    expect(screen.getByText(/实时 · 1\.2s/)).toBeInTheDocument();
    rerender(<FreshnessBadge level="stale" ageSeconds={18.4} />);
    expect(screen.getByText(/过期 · 18\.4s/)).toBeInTheDocument();
  });

  it("LiveModeConfirmDialog fixes copy to 且 and blocks live start when whatIf rejects AI strategy", async () => {
    const user = userEvent.setup();
    vi.spyOn(api, "sessionWhatIf").mockResolvedValueOnce({
      can_proceed: false,
      ai_live_blocked: true,
      blocked_strategies: ["ai_factor_strategy"],
      risk_passed: true,
      risk_reason: "",
      projected_exposure_ratio: 0.1,
      checks: [
        {
          name: "ai_live_promotion_gate",
          passed: false,
          severity: "block",
          message: "Unpromoted AI/ML strategies blocked in live mode: ai_factor_strategy",
        },
      ],
    });

    const onConfirm = vi.fn();
    render(
      <LiveModeConfirmDialog
        open
        onConfirm={onConfirm}
        onCancel={vi.fn()}
        isSubmitting={false}
        sessionConfig={{
          mode: "live",
          strategies: ["ai_factor_strategy"],
          symbol: "BTC/USDT",
          timeframe: "1h",
          capital: 10000,
        }}
      />,
      { wrapper: Wrapper },
    );

    // Fixed copy uses 且 instead of 或
    expect(screen.getByText("且输入确认词以继续：")).toBeInTheDocument();
    expect(screen.queryByText("或输入确认词以继续：")).not.toBeInTheDocument();

    await waitFor(() => {
      expect(screen.getByText(/未晋升 AI\/ML 策略禁止直接进入实盘/)).toBeInTheDocument();
    });

    // Even after completing BOTH checkbox + passphrase, button stays disabled due to whatIf block!
    await user.click(screen.getByRole("checkbox"));
    await user.type(screen.getByPlaceholderText("START LIVE"), "START LIVE");
    expect(screen.getByRole("button", { name: "确认启动实盘" })).toBeDisabled();
    expect(onConfirm).not.toHaveBeenCalled();
  });

  it("LiveModeConfirmDialog unlocks confirm when whatIf passes and both factors satisfied", async () => {
    const user = userEvent.setup();
    vi.spyOn(api, "sessionWhatIf").mockResolvedValueOnce({
      can_proceed: true,
      ai_live_blocked: false,
      blocked_strategies: [],
      risk_passed: true,
      risk_reason: "",
      projected_exposure_ratio: 0.1,
      checks: [
        {
          name: "risk_dry_run",
          passed: true,
          severity: "ok",
          message: "RiskEngine dry-run passed with zero breaches.",
        },
      ],
    });

    const onConfirm = vi.fn();
    render(
      <LiveModeConfirmDialog
        open
        onConfirm={onConfirm}
        onCancel={vi.fn()}
        isSubmitting={false}
        sessionConfig={{
          mode: "live",
          strategies: ["trend_following"],
          symbol: "BTC/USDT",
          timeframe: "1h",
          capital: 10000,
        }}
      />,
      { wrapper: Wrapper },
    );

    await waitFor(() => {
      expect(screen.getByText("风控 what-if 预演通过")).toBeInTheDocument();
    });

    await user.click(screen.getByRole("checkbox"));
    await user.type(screen.getByPlaceholderText("START LIVE"), "START LIVE");
    const confirmBtn = screen.getByRole("button", { name: "确认启动实盘" });
    expect(confirmBtn).not.toBeDisabled();
    await user.click(confirmBtn);
    expect(onConfirm).toHaveBeenCalledTimes(1);
  });

  it("DecisionTrustDrawer shows calibrated CI, top-3 attributions, and records governed override", async () => {
    const user = userEvent.setup();
    const overrideSpy = vi.spyOn(api, "recordOverride").mockResolvedValueOnce({
      entry_hash: "abc123",
      prev_hash: "GENESIS",
      override_rate: 0.05,
      governance_state: "NORMAL",
      sample_count: 20,
      override_count: 1,
      chain_valid: true,
    });

    render(
      <DecisionTrustDrawer
        open
        onOpenChange={vi.fn()}
        signal={{
          signal_id: "sig-42",
          strategy_id: "ai_factor_strategy",
          symbol: "BTC/USDT",
          direction: "long",
          confidence_lower: 0.55,
          confidence_upper: 0.82,
          model_version: "v2.1.0",
          ai_lane: "shadow",
          factor_attributions: {
            momentum_20: 0.42,
            volatility_14: -0.18,
            funding_z: 0.31,
            minor_noise: 0.02,
          },
        }}
      />,
      { wrapper: Wrapper },
    );

    expect(screen.getByText(/校准置信区间：\[55\.0%, 82\.0%\]/)).toBeInTheDocument();
    expect(screen.getByText("momentum_20")).toBeInTheDocument();
    expect(screen.getByText("funding_z")).toBeInTheDocument();
    expect(screen.getByText("volatility_14")).toBeInTheDocument();
    expect(screen.queryByText("minor_noise")).not.toBeInTheDocument();

    await user.type(screen.getByLabelText(/人工审核\/覆写原因/), "流动性偏薄降仓");
    await user.click(screen.getByRole("button", { name: "记录覆写" }));

    await waitFor(() => {
      expect(overrideSpy).toHaveBeenCalledWith(
        expect.objectContaining({
          decision: "overridden",
          signal_id: "sig-42",
          strategy_id: "ai_factor_strategy",
          reason: "流动性偏薄降仓",
        }),
      );
      expect(screen.getByText(/已记入哈希链台账（NORMAL，覆写率 5\.0%）/)).toBeInTheDocument();
    });
  });

  it("OverrideRateMeter displays BLOCK governance state and hash-chain integrity", () => {
    render(
      <OverrideRateMeter
        status={{
          entry_hash: "deadbeef",
          prev_hash: "cafebabe",
          override_rate: 0.2,
          governance_state: "BLOCK",
          sample_count: 20,
          override_count: 4,
          chain_valid: true,
        }}
      />,
    );
    expect(screen.getByText("BLOCK")).toBeInTheDocument();
    expect(screen.getByText("哈希链完整")).toBeInTheDocument();
    expect(screen.getByText("20.0%")).toBeInTheDocument();
  });

  it("hydrates theme, density, and sessionForm from backend /api/workbench/state", async () => {
    vi.spyOn(api, "getWorkbenchState").mockResolvedValueOnce({
      state: {
        theme: "light",
        density: "compact",
        sessionForm: {
          mode: "sandbox",
          symbol: "ETH/USDT",
          timeframe: "4h",
          capital: 25000,
          strategies: ["trend_following"],
          interval_seconds: 30,
        },
      },
    });

    await hydrateWorkbenchFromServer();
    expect(useUIStore.getState().theme).toBe("light");
    expect(useUIStore.getState().density).toBe("compact");
    expect(useWorkbenchStore.getState().sessionForm.symbol).toBe("ETH/USDT");
    expect(useWorkbenchStore.getState().sessionForm.mode).toBe("sandbox");
  });

  it("useSessionStream schedules bounded exponential-backoff reconnect after disconnect (W3-02)", async () => {
    vi.useFakeTimers();
    try {
      const fetchMock = vi
        .spyOn(globalThis, "fetch")
        .mockRejectedValueOnce(new Error("transient disconnect"))
        .mockResolvedValueOnce(new Response(null, { status: 503 }));

      function StreamProbe() {
        const s = useSessionStream();
        return <div data-testid="stream-state">{s.level}</div>;
      }

      const { unmount } = render(<StreamProbe />, { wrapper: Wrapper });
      await vi.advanceTimersByTimeAsync(1_400);
      expect(fetchMock.mock.calls.length).toBeGreaterThanOrEqual(2);
      unmount();

      // HTTP 401 stops reconnect loop instead of spinning forever
      fetchMock.mockReset();
      fetchMock.mockResolvedValue(new Response(null, { status: 401 }));
      const second = render(<StreamProbe />, { wrapper: Wrapper });
      await vi.advanceTimersByTimeAsync(5_000);
      expect(fetchMock).toHaveBeenCalledTimes(1);
      second.unmount();
    } finally {
      vi.useRealTimers();
    }
  });
});
