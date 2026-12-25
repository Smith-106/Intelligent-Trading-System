/**
 * DecisionTrustDrawer — Displays calibrated confidence interval, top 2-3 local
 * factor attributions, model lineage, and governed override actions (W3-PR5).
 */

import { useState } from "react";
import { ShieldCheck, SlidersHorizontal } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { api, type HumanOverrideResponse } from "@/lib/api-client";
import { fmtPct } from "@/lib/format";

export interface DecisionTrustSignal {
  signal_id?: string;
  strategy_id: string;
  symbol: string;
  direction?: string;
  strength?: number;
  confidence_lower?: number | null;
  confidence_upper?: number | null;
  factor_attributions?: Record<string, number> | null;
  model_version?: string | null;
  ai_lane?: string | null;
}

interface DecisionTrustDrawerProps {
  signal: DecisionTrustSignal | null;
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onOverrideRecorded?: (res: HumanOverrideResponse) => void;
}

export function DecisionTrustDrawer({
  signal,
  open,
  onOpenChange,
  onOverrideRecorded,
}: DecisionTrustDrawerProps) {
  const [reason, setReason] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [feedback, setFeedback] = useState<string | null>(null);

  if (!signal) return null;

  const topFactors = Object.entries(signal.factor_attributions ?? {})
    .sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]))
    .slice(0, 3);

  const submitDecision = async (decision: "approved" | "overridden" | "rejected") => {
    const trimmed = reason.trim() || `operator_${decision}`;
    setSubmitting(true);
    setFeedback(null);
    try {
      const res = await api.recordOverride({
        decision,
        signal_id: signal.signal_id ?? null,
        strategy_id: signal.strategy_id,
        symbol: signal.symbol,
        reason: trimmed,
        emergency: false,
      });
      setFeedback(
        `已记入哈希链台账（${res.governance_state}，覆写率 ${fmtPct(res.override_rate, 1)}）。`,
      );
      setReason("");
      onOverrideRecorded?.(res);
    } catch (err) {
      setFeedback(err instanceof Error ? err.message : "记录失败");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent aria-describedby="trust-drawer-desc">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            <SlidersHorizontal className="h-4 w-4 text-primary" />
            决策可信度与因子归因
          </DialogTitle>
          <DialogDescription id="trust-drawer-desc">
            {signal.strategy_id} · {signal.symbol}
            {signal.model_version ? ` · ${signal.model_version}` : ""}
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-4 py-2 text-sm">
          <div className="flex flex-wrap items-center gap-2">
            {signal.ai_lane && <Badge variant="secondary">AI 车道：{signal.ai_lane}</Badge>}
            {signal.direction && <Badge variant="outline">方向：{signal.direction}</Badge>}
            {signal.confidence_lower != null && signal.confidence_upper != null && (
              <Badge variant="go" className="tabular-nums">
                校准置信区间：[{fmtPct(signal.confidence_lower, 1)},{" "}
                {fmtPct(signal.confidence_upper, 1)}]
              </Badge>
            )}
          </div>

          <div>
            <p className="mb-1.5 text-xs font-medium text-muted-foreground">
              Top {topFactors.length || 0} 局部因子归因
            </p>
            {topFactors.length > 0 ? (
              <div className="space-y-1.5">
                {topFactors.map(([factor, weight]) => (
                  <div
                    key={factor}
                    className="flex items-center justify-between rounded-md border border-border px-3 py-1.5 text-xs"
                  >
                    <span className="font-medium">{factor}</span>
                    <span
                      className={`tabular-nums font-semibold ${
                        weight >= 0 ? "text-status-go" : "text-status-danger"
                      }`}
                    >
                      {weight >= 0 ? "+" : ""}
                      {weight.toFixed(3)}
                    </span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-xs text-muted-foreground">当前信号为规则策略，无 ML 归因向量。</p>
            )}
          </div>

          <div className="grid gap-1.5">
            <label htmlFor="override-reason-input" className="text-xs font-medium text-muted-foreground">
              人工审核/覆写原因（写入防篡改哈希链）
            </label>
            <Input
              id="override-reason-input"
              value={reason}
              onChange={(e) => setReason(e.target.value)}
              placeholder="例如：流动性偏薄、宏观事件降仓等"
              disabled={submitting}
            />
          </div>

          {feedback && (
            <p role="status" className="rounded-md bg-muted px-3 py-2 text-xs text-foreground">
              {feedback}
            </p>
          )}
        </div>

        <DialogFooter className="flex flex-wrap gap-2">
          <Button
            variant="outline"
            size="sm"
            disabled={submitting}
            onClick={() => void submitDecision("approved")}
          >
            <ShieldCheck className="mr-1.5 h-3.5 w-3.5" />
            确认放行
          </Button>
          <Button
            variant="secondary"
            size="sm"
            disabled={submitting}
            onClick={() => void submitDecision("overridden")}
          >
            记录覆写
          </Button>
          <Button
            variant="destructive"
            size="sm"
            disabled={submitting}
            onClick={() => void submitDecision("rejected")}
          >
            拒绝信号
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
