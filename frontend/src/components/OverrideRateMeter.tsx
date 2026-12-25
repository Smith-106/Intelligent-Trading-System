/**
 * OverrideRateMeter — Displays rolling Human Override Rate vs 8% LIMIT / 15% BLOCK
 * governance thresholds and SHA-256 hash-chain integrity status (W3-PR5).
 */

import { ShieldAlert, ShieldCheck } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { HumanOverrideResponse } from "@/lib/api-client";
import { fmtPct } from "@/lib/format";

interface OverrideRateMeterProps {
  status: HumanOverrideResponse | null | undefined;
}

export function OverrideRateMeter({ status }: OverrideRateMeterProps) {
  if (!status) return null;

  const state = status.governance_state;
  const badgeVariant = state === "BLOCK" ? "danger" : state === "LIMIT" ? "warn" : "go";

  return (
    <Card data-override-governance={state}>
      <CardHeader className="flex flex-row items-center justify-between pb-3">
        <CardTitle className="text-base">人工覆写治理台账（8% / 15% 门禁）</CardTitle>
        <div className="flex items-center gap-2">
          <Badge variant={status.chain_valid ? "go" : "danger"} className="gap-1 text-xs">
            {status.chain_valid ? (
              <ShieldCheck className="h-3 w-3" />
            ) : (
              <ShieldAlert className="h-3 w-3" />
            )}
            {status.chain_valid ? "哈希链完整" : "哈希链异常"}
          </Badge>
          <Badge variant={badgeVariant} className="text-xs">
            {state}
          </Badge>
        </div>
      </CardHeader>
      <CardContent className="space-y-2 text-xs">
        <div className="flex items-center justify-between tabular-nums">
          <span className="text-muted-foreground">
            滚动覆写率（{status.override_count}/{status.sample_count} 样本）
          </span>
          <span className="text-sm font-semibold text-foreground">
            {fmtPct(status.override_rate, 1)}
          </span>
        </div>
        <p className="text-muted-foreground">
          治理阈值：样本数 ≥ 20 时，≤ 8% 正常（NORMAL），8%–15% 告警限流（LIMIT），&gt; 15% 阻断非应急覆写（BLOCK）。
        </p>
        <p className="truncate font-mono text-muted-foreground">
          最新链哈希：{status.entry_hash}
        </p>
      </CardContent>
    </Card>
  );
}
