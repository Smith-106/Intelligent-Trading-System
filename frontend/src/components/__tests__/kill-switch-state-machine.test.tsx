/**
 * W3-PR4 frontend regression tests:
 * 1. KillSwitch 4-state FSM: armed -> confirm-required -> killing -> killed (200) | partial (207) | failed (503) + 1-click retry.
 * 2. PanelErrorBoundary isolates panel crashes while keeping KillSwitch accessible; RootErrorBoundary provides standalone emergency KillSwitch.
 * 3. 401 opens AuthTokenDialog and injects Bearer token into subsequent requests.
 * 4. Layered request timeouts by route class.
 */

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import type { ReactNode } from "react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { AuthTokenDialog } from "@/components/AuthTokenDialog";
import { PanelErrorBoundary, RootErrorBoundary } from "@/components/ErrorBoundary";
import { KillSwitchButton } from "@/components/KillSwitchButton";
import { ApiError, api, getTimeoutForPath } from "@/lib/api-client";
import { useAuthStore } from "@/lib/auth-store";

function Wrapper({ children }: { children: ReactNode }) {
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  return <QueryClientProvider client={client}>{children}</QueryClientProvider>;
}

afterEach(() => {
  vi.restoreAllMocks();
  useAuthStore.getState().clearToken();
  useAuthStore.getState().dismissPrompt();
});

describe("W3-PR4 KillSwitch 4-state FSM, ErrorBoundaries, and Bearer Auth", () => {
  it("transitions armed -> confirm-required -> killing -> partial (207) -> retry -> killed (200)", async () => {
    const user = userEvent.setup();
    const killSpy = vi
      .spyOn(api, "sessionKillSwitch")
      .mockResolvedValueOnce({
        status: "partial",
        state: "active_partial",
        reason: "异常滑点",
        cancelled_orders: [],
        closed_positions: [],
        errors: ["close_BTC/USDT: exchange timeout"],
      })
      .mockResolvedValueOnce({
        status: "activated",
        state: "active_complete",
        reason: "异常滑点",
        cancelled_orders: ["ord-1"],
        closed_positions: [{ symbol: "BTC/USDT", quantity: 0.1, order_id: "ord-2" }],
        errors: [],
      });

    render(<KillSwitchButton isRunning />, { wrapper: Wrapper });
    const triggerBtn = screen.getByRole("button", { name: "触发紧急停止开关" });
    expect(triggerBtn).toHaveAttribute("data-kill-state", "armed");

    await user.click(triggerBtn);
    await user.click(screen.getByRole("button", { name: "异常滑点" }));
    await user.click(screen.getByRole("button", { name: "确认触发" }));

    await waitFor(() => {
      expect(screen.getByText("close_BTC/USDT: exchange timeout")).toBeInTheDocument();
    });
    expect(screen.getByRole("button", { name: /重试紧急停止/ })).toBeInTheDocument();

    // 1-click retry without re-entering reason
    await user.click(screen.getByRole("button", { name: /重试紧急停止/ }));
    await waitFor(() => {
      expect(screen.getByText(/已撤单 1 笔，已平仓 1 笔/)).toBeInTheDocument();
    });
    expect(killSpy).toHaveBeenCalledTimes(2);
    expect(killSpy).toHaveBeenNthCalledWith(1, "异常滑点");
    expect(killSpy).toHaveBeenNthCalledWith(2, "异常滑点");
  });

  it("handles HTTP 503 failed response cleanly and preserves retry button", async () => {
    const user = userEvent.setup();
    vi.spyOn(api, "sessionKillSwitch").mockRejectedValueOnce(
      new ApiError("exchange unreachable", 503, {
        status: "failed",
        errors: ["query_positions failed: network down"],
      }),
    );

    render(<KillSwitchButton alwaysAllowEmergency />, { wrapper: Wrapper });
    await user.click(screen.getByRole("button", { name: "触发紧急停止开关" }));
    await user.click(screen.getByRole("button", { name: "行情断连" }));
    await user.click(screen.getByRole("button", { name: "确认触发" }));

    await waitFor(() => {
      expect(screen.getByText("query_positions failed: network down")).toBeInTheDocument();
    });
    expect(screen.getByRole("button", { name: /重试紧急停止/ })).toBeInTheDocument();
  });

  it("PanelErrorBoundary isolates panel crash while sibling KillSwitch stays interactive", async () => {
    const consoleErr = vi.spyOn(console, "error").mockImplementation(() => {});
    const CrashingPanel = () => {
      throw new Error("chart render exploded");
    };

    render(
      <div>
        <KillSwitchButton alwaysAllowEmergency />
        <PanelErrorBoundary resetKey="charts">
          <CrashingPanel />
        </PanelErrorBoundary>
      </div>,
      { wrapper: Wrapper },
    );

    expect(screen.getByText("当前面板渲染异常（已隔离）")).toBeInTheDocument();
    expect(screen.getByText("chart render exploded")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "触发紧急停止开关" })).not.toBeDisabled();
    consoleErr.mockRestore();
  });

  it("RootErrorBoundary exposes standalone crash-immune emergency KillSwitch", async () => {
    const user = userEvent.setup();
    const consoleErr = vi.spyOn(console, "error").mockImplementation(() => {});
    const killSpy = vi.spyOn(api, "sessionKillSwitch").mockResolvedValue({
      status: "activated",
      errors: [],
    });
    const CrashingShell = () => {
      throw new Error("root crash");
    };

    render(
      <RootErrorBoundary>
        <CrashingShell />
      </RootErrorBoundary>,
      { wrapper: Wrapper },
    );

    expect(screen.getByText("Station 界面遇到严重异常")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "立即触发紧急停止" }));
    await waitFor(() => {
      expect(killSpy).toHaveBeenCalledWith("frontend_crash_emergency_stop");
    });
    consoleErr.mockRestore();
  });

  it("opens AuthTokenDialog on HTTP 401 and attaches Bearer token on retry", async () => {
    const user = userEvent.setup();
    const fetchMock = vi
      .spyOn(globalThis, "fetch")
      .mockResolvedValueOnce(
        new Response(JSON.stringify({ error: "unauthorized" }), {
          status: 401,
          headers: { "Content-Type": "application/json" },
        }),
      )
      .mockResolvedValueOnce(
        new Response(JSON.stringify([]), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        }),
      );

    render(<AuthTokenDialog />, { wrapper: Wrapper });

    await expect(api.strategies()).rejects.toBeInstanceOf(ApiError);
    await waitFor(() => {
      expect(screen.getByText("输入 Station 访问令牌")).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText("QUANTFLOW_STATION_TOKEN"), "my-secret-token");
    await user.click(screen.getByRole("button", { name: "保存并重试" }));

    const strategies = await api.strategies();
    expect(strategies).toEqual([]);
    const secondCallHeaders = new Headers(fetchMock.mock.calls[1]?.[1]?.headers);
    expect(secondCallHeaders.get("Authorization")).toBe("Bearer my-secret-token");
  });

  it("assigns layered timeouts by endpoint class", () => {
    expect(getTimeoutForPath("/api/session/kill-switch")).toBe(15_000);
    expect(getTimeoutForPath("/api/overview")).toBe(15_000);
    expect(getTimeoutForPath("/api/analysis/multi-tf")).toBe(60_000);
    expect(getTimeoutForPath("/api/research")).toBe(180_000);
    expect(getTimeoutForPath("/api/validate")).toBe(180_000);
  });
});
