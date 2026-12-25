/**
 * WhatIfPreviewCard — Displays pure RiskEngine dry-run + AI live gate checks (W3-PR5).
 */

import { AlertTriangle, CheckCircle2, ShieldAlert } from "lucide-react";
import type { SessionWhatIfResponse } from "@/lib/api-client";
import { fmtPct } from "@/lib/format";

interface WhatIfPreviewCardProps {
  result: SessionWhatIfResponse | null;
  loading: boolean;
  error: string | null;
}

export function WhatIfPreviewCard({ result, loading, error }: WhatIfPreviewCardProps) {
  if (loading) {
    return (
      <div className="rounded-md border border-border bg-muted/40 p-3 text-xs text-muted-foreground">
        正在执行无副作用 RiskEngine what-if 预演校验...
      </div>
    );
  }

  if (error) {
    return (
      <div
        role="alert"
        className="rounded-md border border-destructive/40 bg-destructive/10 p-3 text-xs text-destructive"
      >
        what-if 预演校验失败（Fail-Closed 阻断）：{error}
      </div>
    );
  }

  if (!result) return null;

  return (
    <div
      className={`rounded-md border p-3 text-xs ${
        result.can_proceed
          ? "border-status-go/40 bg-status-go/5"
          : "border-destructive/40 bg-destructive/10"
      }`}
      data-whatif-can-proceed={String(result.can_proceed)}
    >
      <div className="flex items-center justify-between gap-2 font-medium">
        <span className={result.can_proceed ? "text-status-go" : "text-destructive"}>
          {result.can_proceed ? "风控 what-if 预演通过" : "风控 what-if 预演拦截"}
        </span>
        <span className="tabular-nums text-muted-foreground">
          预计暴露度：{fmtPct(result.projected_exposure_ratio, 1)}
        </span>
      </div>

      {result.ai_live_blocked && (result.blocked_strategies ?? []).length > 0 && (
        <p role="alert" className="mt-1.5 font-medium text-destructive">
          未晋升 AI/ML 策略禁止直接进入实盘：{(result.blocked_strategies ?? []).join(", ")}
        </p>
      )}

      <ul className="mt-2 space-y-1">
        {(result.checks ?? []).map((check) => (
          <li key={check.name} className="flex items-start gap-1.5">
            {check.severity === "block" ? (
              <ShieldAlert className="mt-0.5 h-3.5 w-3.5 shrink-0 text-destructive" />
            ) : check.severity === "warn" ? (
              <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0 text-status-warn" />
            ) : (
              <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-status-go" />
            )}
            <span className="text-foreground">{check.message}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
