import { useState } from "react";
import { AlertTriangle, CheckCircle2, RotateCcw, ShieldAlert, Zap } from "lucide-react";
import { useQueryClient } from "@tanstack/react-query";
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
import { useToast } from "@/hooks/use-toast";
import { ApiError, api, type KillSwitchResponse } from "@/lib/api-client";

/**
 * W3-PR4: Crash-immune Kill Switch 4-state UI FSM:
 *   armed -> confirm-required -> killing -> killed | partial | failed
 *
 * - Permanently hoisted in Topbar (outside PanelErrorBoundary).
 * - Backend `/api/session/kill-switch` is unthrottled (never 429) and maps
 *   partial -> HTTP 207, failed -> HTTP 503.
 * - `partial` and `failed` keep the dialog open with exact backend errors and
 *   a 1-click retry action without re-entering the reason.
 */
export type KillSwitchUiState =
  | "armed"
  | "confirm-required"
  | "killing"
  | "killed"
  | "partial"
  | "failed";

const PRESET_REASONS = [
  "异常滑点",
  "策略漂移",
  "行情断连",
  "手动风控停机",
] as const;

interface KillSwitchButtonProps {
  isRunning?: boolean;
  /** When hoisted in Topbar, keep emergency trigger clickable even if poll is stale. */
  alwaysAllowEmergency?: boolean;
}

export function KillSwitchButton({
  isRunning = false,
  alwaysAllowEmergency = false,
}: KillSwitchButtonProps) {
  const [uiState, setUiState] = useState<KillSwitchUiState>("armed");
  const [reason, setReason] = useState("");
  const [lastResponse, setLastResponse] = useState<KillSwitchResponse | null>(null);
  const [errors, setErrors] = useState<string[]>([]);
  const queryClient = useQueryClient();
  const { toast } = useToast();

  const dialogOpen = uiState !== "armed";
  const buttonDisabled = !alwaysAllowEmergency && !isRunning;

  const invalidateRelated = () => {
    void queryClient.invalidateQueries({ queryKey: ["execution"] });
    void queryClient.invalidateQueries({ queryKey: ["session"] });
    void queryClient.invalidateQueries({ queryKey: ["monitoring"] });
    void queryClient.invalidateQueries({ queryKey: ["overview"] });
  };

  const executeKillSwitch = async () => {
    const trimmed = reason.trim();
    if (!trimmed) return;
    setUiState("killing");
    setErrors([]);
    try {
      const res = await api.sessionKillSwitch(trimmed);
      setLastResponse(res);
      const status = String(res.status ?? "activated").toLowerCase();
      if (status === "partial") {
        setUiState("partial");
        setErrors(res.errors?.length ? res.errors : ["部分挂单撤销或持仓平仓失败，请立即重试并人工核对交易所。"]);
        toast({
          title: "紧急停止部分生效（HTTP 207）",
          description: "存在残留订单或仓位未平仓，请检查错误详情并立即重试。",
          variant: "destructive",
        });
      } else if (status === "failed") {
        setUiState("failed");
        setErrors(res.errors?.length ? res.errors : ["紧急停止执行失败，请重试并人工核对交易所。"]);
        toast({
          title: "紧急停止失败（HTTP 503）",
          description: "服务端未能确认撤单与平仓，请立即重试。",
          variant: "destructive",
        });
      } else {
        setUiState("killed");
        toast({
          title: "紧急停止已触发",
          description: "会话已被强制终止，请检查风控日志。",
          variant: "destructive",
        });
      }
    } catch (err) {
      setUiState("failed");
      if (err instanceof ApiError) {
        const payload = err.payload as KillSwitchResponse | { error?: string } | null;
        if (payload && typeof payload === "object" && "errors" in payload && Array.isArray(payload.errors) && payload.errors.length > 0) {
          setLastResponse(payload as KillSwitchResponse);
          setErrors(payload.errors);
        } else {
          setErrors([err.message]);
        }
      } else {
        setErrors([err instanceof Error ? err.message : "未知错误"]);
      }
      toast({
        title: "触发失败",
        description: err instanceof Error ? err.message : "未知错误",
        variant: "destructive",
      });
    } finally {
      invalidateRelated();
    }
  };

  const handleOpenChange = (open: boolean) => {
    if (uiState === "killing") return;
    if (!open) {
      setUiState("armed");
      if (uiState === "killed") {
        setReason("");
        setErrors([]);
        setLastResponse(null);
      }
    } else {
      setUiState("confirm-required");
    }
  };

  return (
    <>
      <Button
        variant="destructive"
        size="sm"
        onClick={() => setUiState("confirm-required")}
        disabled={buttonDisabled}
        className="gap-1.5"
        aria-label="触发紧急停止开关"
        data-kill-state={uiState}
      >
        <AlertTriangle className="h-4 w-4" />
        <span>{isRunning ? "紧急停止" : alwaysAllowEmergency ? "紧急停止" : "已停止"}</span>
      </Button>

      <Dialog open={dialogOpen} onOpenChange={handleOpenChange}>
        <DialogContent aria-describedby="kill-switch-description" data-kill-state={uiState}>
          <DialogHeader>
            <DialogTitle className="flex items-center gap-2 text-destructive">
              <Zap className="h-5 w-5" />
              {uiState === "killed"
                ? "紧急停止已生效"
                : uiState === "partial"
                  ? "紧急停止部分生效（需立即复核）"
                  : uiState === "failed"
                    ? "紧急停止执行失败（需立即重试）"
                    : "紧急停止确认"}
            </DialogTitle>
            <DialogDescription id="kill-switch-description">
              此操作将通过不限流应急通道立即终止当前交易会话、撤销全部挂单并平仓。
            </DialogDescription>
          </DialogHeader>

          <div className="grid gap-4 py-3">
            {uiState === "killed" ? (
              <div
                role="status"
                className="rounded-md border border-status-go/40 bg-status-go/10 p-3 text-sm text-foreground"
              >
                <div className="flex items-center gap-2 font-medium text-status-go">
                  <CheckCircle2 className="h-4 w-4" />
                  <span>状态：{lastResponse?.status ?? "activated"}</span>
                </div>
                <p className="mt-1 text-xs text-muted-foreground">
                  已撤单{" "}
                  {Array.isArray(lastResponse?.cancelled_orders)
                    ? lastResponse.cancelled_orders.length
                    : (lastResponse?.cancelled_orders ?? 0)}{" "}
                  笔，已平仓{" "}
                  {Array.isArray(lastResponse?.closed_positions)
                    ? lastResponse.closed_positions.length
                    : (lastResponse?.closed_positions ?? 0)}{" "}
                  笔。原因：{reason}
                </p>
              </div>
            ) : (
              <>
                <div className="grid gap-2">
                  <span className="text-xs font-medium text-muted-foreground">快捷应急原因</span>
                  <div className="flex flex-wrap gap-1.5">
                    {PRESET_REASONS.map((preset) => (
                      <Button
                        key={preset}
                        type="button"
                        variant={reason === preset ? "destructive" : "outline"}
                        size="sm"
                        className="h-7 px-2.5 text-xs"
                        disabled={uiState === "killing"}
                        onClick={() => setReason(preset)}
                      >
                        {preset}
                      </Button>
                    ))}
                  </div>
                </div>

                <div className="grid gap-2">
                  <label htmlFor="kill-reason" className="text-sm font-medium">
                    终止原因 *
                  </label>
                  <Input
                    id="kill-reason"
                    value={reason}
                    onChange={(e) => setReason(e.target.value)}
                    placeholder="例如：异常滑点、策略漂移、行情断连等"
                    aria-required="true"
                    disabled={uiState === "killing"}
                  />
                </div>
              </>
            )}

            {(uiState === "partial" || uiState === "failed") && errors.length > 0 && (
              <div
                role="alert"
                className="rounded-md border border-destructive/40 bg-destructive/10 p-3 text-sm text-destructive"
              >
                <div className="flex items-center gap-1.5 font-semibold">
                  <ShieldAlert className="h-4 w-4" />
                  <span>{uiState === "partial" ? "部分平仓/撤单失败" : "触发失败"}</span>
                </div>
                <ul className="mt-1.5 list-disc space-y-1 pl-4 text-xs">
                  {errors.map((errMsg, idx) => (
                    <li key={`${idx}-${errMsg}`}>{errMsg}</li>
                  ))}
                </ul>
              </div>
            )}

            {uiState === "confirm-required" && (
              <div className="rounded-md bg-destructive/10 p-3 text-sm text-destructive">
                <strong>注意：</strong>此操作会被记录到不可篡改的风控审计日志，无法撤销。
              </div>
            )}
          </div>

          <DialogFooter>
            {uiState === "killed" ? (
              <Button onClick={() => handleOpenChange(false)}>完成</Button>
            ) : (
              <>
                <Button
                  variant="outline"
                  onClick={() => handleOpenChange(false)}
                  disabled={uiState === "killing"}
                >
                  取消
                </Button>
                <Button
                  variant="destructive"
                  onClick={() => void executeKillSwitch()}
                  disabled={!reason.trim() || uiState === "killing"}
                >
                  {uiState === "killing" ? (
                    "正在触发..."
                  ) : uiState === "partial" || uiState === "failed" ? (
                    <>
                      <RotateCcw className="mr-1.5 h-3.5 w-3.5" />
                      重试紧急停止
                    </>
                  ) : (
                    "确认触发"
                  )}
                </Button>
              </>
            )}
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </>
  );
}
