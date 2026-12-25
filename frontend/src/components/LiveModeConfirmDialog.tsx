import { useEffect, useState } from "react";
import { ShieldCheck } from "lucide-react";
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
import { WhatIfPreviewCard } from "@/components/WhatIfPreviewCard";
import {
  api,
  type SessionWhatIfRequest,
  type SessionWhatIfResponse,
} from "@/lib/api-client";

interface LiveModeConfirmDialogProps {
  open: boolean;
  onConfirm: () => void;
  onCancel: () => void;
  isSubmitting: boolean;
  /** W3-PR5: run pure side-effect-free RiskEngine what-if check before live start. */
  sessionConfig?: SessionWhatIfRequest;
}

/**
 * P0 H3 + W3-PR5: 实盘启动双因素 + what-if 预演确认对话框
 * 必须同时满足：
 * 1. RiskEngine what-if 预演通过且无未晋升 AI/ML 策略阻断
 * 2. 勾选“我了解风险”
 * 3. 且输入确认词 "START LIVE"
 */
export function LiveModeConfirmDialog({
  open,
  onConfirm,
  onCancel,
  isSubmitting,
  sessionConfig,
}: LiveModeConfirmDialogProps) {
  const [acknowledged, setAcknowledged] = useState(false);
  const [confirmText, setConfirmText] = useState("");
  const [whatIf, setWhatIf] = useState<SessionWhatIfResponse | null>(null);
  const [whatIfLoading, setWhatIfLoading] = useState(false);
  const [whatIfError, setWhatIfError] = useState<string | null>(null);

  useEffect(() => {
    if (!open || !sessionConfig) {
      setWhatIf(null);
      setWhatIfError(null);
      setWhatIfLoading(false);
      return;
    }
    let cancelled = false;
    setWhatIfLoading(true);
    setWhatIfError(null);
    void api
      .sessionWhatIf(sessionConfig)
      .then((res) => {
        if (!cancelled) setWhatIf(res);
      })
      .catch((err: unknown) => {
        if (!cancelled) {
          setWhatIf(null);
          setWhatIfError(err instanceof Error ? err.message : "what-if 校验失败");
        }
      })
      .finally(() => {
        if (!cancelled) setWhatIfLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [open, sessionConfig]);

  const whatIfAllowed =
    !sessionConfig || (!whatIfLoading && !whatIfError && whatIf?.can_proceed === true && !whatIf.ai_live_blocked);

  // REV-022-RV10 + W3-PR5: high-risk confirmations require BOTH factors AND clean what-if gate.
  const isConfirmed =
    acknowledged && confirmText.toUpperCase() === "START LIVE" && whatIfAllowed;

  const handleClose = () => {
    setAcknowledged(false);
    setConfirmText("");
    onCancel();
  };

  const handleConfirm = () => {
    setAcknowledged(false);
    setConfirmText("");
    onConfirm();
  };

  return (
    <Dialog open={open} onOpenChange={(v) => { if (!v) handleClose(); }}>
      <DialogContent aria-describedby="live-confirm-description">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2 text-destructive">
            <ShieldCheck className="h-5 w-5" />
            实盘启动最终确认
          </DialogTitle>
          <DialogDescription id="live-confirm-description">
            再次确认您已阅读所有风险提示，并准备使用真实资金启动交易会话。
          </DialogDescription>
        </DialogHeader>

        <div className="grid gap-4 py-4">
          {sessionConfig && (
            <WhatIfPreviewCard
              result={whatIf}
              loading={whatIfLoading}
              error={whatIfError}
            />
          )}

          <div className="space-y-3">
            <label className="flex cursor-pointer items-center space-x-2">
              <input
                type="checkbox"
                checked={acknowledged}
                onChange={(e) => setAcknowledged(e.target.checked)}
                id="risk-ack"
                className="h-4 w-4 rounded border-input accent-destructive"
              />
              <span className="text-sm">
                我了解实盘交易存在本金损失风险，已做好充分准备
              </span>
            </label>

            <div>
              <label htmlFor="live-confirm-text" className="text-sm font-medium">
                且输入确认词以继续：
              </label>
              <Input
                id="live-confirm-text"
                value={confirmText}
                onChange={(e) => setConfirmText(e.target.value)}
                placeholder="START LIVE"
                className="mt-1"
              />
            </div>
          </div>

          <div className="rounded-md bg-muted p-3 text-xs text-muted-foreground">
            <strong>提示：</strong>此为不可逆操作。启动后将实时监控交易事件和风险指标。
          </div>
        </div>

        <DialogFooter>
          <Button variant="outline" onClick={handleClose} disabled={isSubmitting}>
            取消
          </Button>
          <Button
            variant="destructive"
            onClick={handleConfirm}
            disabled={!isConfirmed || isSubmitting}
            aria-disabled={!isConfirmed}
          >
            {isSubmitting ? "正在启动..." : "确认启动实盘"}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
