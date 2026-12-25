/**
 * Two-tier React ErrorBoundary architecture (W3-PR4):
 *
 * 1. `RootErrorBoundary`: wraps the entire app shell. Even if Topbar/Sidebar
 *    or React state crashes, renders a standalone crash-immune emergency
 *    KillSwitch trigger + reload control with zero dependency on panels/charts.
 * 2. `PanelErrorBoundary`: wraps the active panel inside `<main>` so a crash
 *    in Charts/Research/Execution NEVER disables the Topbar KillSwitch!
 */

import { Component, useState, type ErrorInfo, type ReactNode } from "react";
import { AlertTriangle, RefreshCw, ShieldAlert } from "lucide-react";
import { Button } from "@/components/ui/button";
import { ApiError, api } from "@/lib/api-client";

function StandaloneEmergencyKillSwitch() {
  const [status, setStatus] = useState<"idle" | "killing" | "killed" | "partial" | "failed">("idle");
  const [detail, setDetail] = useState<string>("");

  const triggerEmergencyKill = async () => {
    setStatus("killing");
    setDetail("");
    try {
      const res = await api.sessionKillSwitch("frontend_crash_emergency_stop");
      if (res.status === "partial") {
        setStatus("partial");
        setDetail((res.errors ?? []).join("; ") || "部分订单/持仓平仓失败，请立即重试并人工核对交易所。");
      } else if (res.status === "failed") {
        setStatus("failed");
        setDetail((res.errors ?? []).join("; ") || "紧急停止失败，请立即重试并人工核对交易所。");
      } else {
        setStatus("killed");
        setDetail(`紧急停止已生效（${res.status}）。`);
      }
    } catch (err) {
      setStatus("failed");
      if (err instanceof ApiError) {
        const payload = err.payload as { errors?: string[]; error?: string } | null;
        const errs = payload?.errors?.length ? payload.errors.join("; ") : payload?.error;
        setDetail(errs ?? err.message);
      } else {
        setDetail(err instanceof Error ? err.message : "请求失败");
      }
    }
  };

  return (
    <div className="mt-4 rounded-lg border border-destructive/40 bg-destructive/10 p-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <p className="text-sm font-semibold text-destructive">抗崩溃应急紧急停止（Kill Switch）</p>
          <p className="text-xs text-muted-foreground">
            即使前端界面崩溃，仍可直接触发后端不限流紧急平仓与撤单。
          </p>
        </div>
        <Button
          variant="destructive"
          size="sm"
          onClick={() => void triggerEmergencyKill()}
          disabled={status === "killing"}
        >
          <AlertTriangle className="mr-1.5 h-4 w-4" />
          {status === "killing"
            ? "正在触发紧急停止..."
            : status === "partial" || status === "failed"
              ? "重试紧急停止"
              : "立即触发紧急停止"}
        </Button>
      </div>
      {detail && (
        <p role="alert" className="mt-2 text-xs text-foreground">
          状态：{status} — {detail}
        </p>
      )}
    </div>
  );
}

interface BoundaryProps {
  children: ReactNode;
  resetKey?: string;
}

interface BoundaryState {
  hasError: boolean;
  error: Error | null;
}

export class RootErrorBoundary extends Component<BoundaryProps, BoundaryState> {
  state: BoundaryState = { hasError: false, error: null };

  static getDerivedStateFromError(error: Error): BoundaryState {
    return { hasError: true, error };
  }

  componentDidCatch(error: Error, info: ErrorInfo): void {
    console.error("[RootErrorBoundary] unhandled UI crash:", error, info.componentStack);
  }

  render() {
    if (!this.state.hasError) {
      return this.props.children;
    }
    return (
      <div
        role="alert"
        className="flex min-h-screen items-center justify-center bg-background p-6 text-foreground"
      >
        <div className="w-full max-w-xl rounded-xl border border-border bg-card p-6 shadow-lg">
          <div className="flex items-center gap-2 text-destructive">
            <ShieldAlert className="h-6 w-6" />
            <h1 className="text-lg font-semibold">Station 界面遇到严重异常</h1>
          </div>
          <p className="mt-2 text-sm text-muted-foreground">
            主工作台渲染异常已隔离。您可以直接触发紧急停止或重新加载页面。
          </p>
          {this.state.error && (
            <pre className="mt-3 overflow-x-auto rounded-md bg-muted p-3 text-xs text-muted-foreground">
              {this.state.error.message}
            </pre>
          )}
          <StandaloneEmergencyKillSwitch />
          <div className="mt-4 flex justify-end gap-2">
            <Button
              variant="outline"
              size="sm"
              onClick={() => this.setState({ hasError: false, error: null })}
            >
              尝试恢复界面
            </Button>
            <Button size="sm" onClick={() => window.location.reload()}>
              <RefreshCw className="mr-1.5 h-3.5 w-3.5" />
              重新加载
            </Button>
          </div>
        </div>
      </div>
    );
  }
}

export class PanelErrorBoundary extends Component<BoundaryProps, BoundaryState> {
  state: BoundaryState = { hasError: false, error: null };

  static getDerivedStateFromError(error: Error): BoundaryState {
    return { hasError: true, error };
  }

  componentDidUpdate(prevProps: BoundaryProps): void {
    if (this.state.hasError && prevProps.resetKey !== this.props.resetKey) {
      this.setState({ hasError: false, error: null });
    }
  }

  componentDidCatch(error: Error, info: ErrorInfo): void {
    console.error("[PanelErrorBoundary] panel crash isolated:", error, info.componentStack);
  }

  render() {
    if (!this.state.hasError) {
      return this.props.children;
    }
    return (
      <div
        role="alert"
        className="mx-auto my-8 max-w-lg rounded-xl border border-destructive/30 bg-card p-6"
      >
        <div className="flex items-center gap-2 text-destructive">
          <AlertTriangle className="h-5 w-5" />
          <h2 className="text-base font-semibold">当前面板渲染异常（已隔离）</h2>
        </div>
        <p className="mt-2 text-sm text-muted-foreground">
          顶部导航栏与紧急停止开关（Kill Switch）仍保持可用。您可以重试本面板或切换到其他面板。
        </p>
        {this.state.error && (
          <p className="mt-2 rounded bg-muted px-3 py-2 font-mono text-xs text-muted-foreground">
            {this.state.error.message}
          </p>
        )}
        <div className="mt-4">
          <Button
            variant="outline"
            size="sm"
            onClick={() => this.setState({ hasError: false, error: null })}
          >
            <RefreshCw className="mr-1.5 h-3.5 w-3.5" />
            重试渲染面板
          </Button>
        </div>
      </div>
    );
  }
}
