/**
 * AuthTokenDialog — Radix Dialog prompting for QUANTFLOW_STATION_TOKEN on 401 (W3-PR4).
 */

import { useState, type FormEvent } from "react";
import { KeyRound } from "lucide-react";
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
import { useAuthStore } from "@/lib/auth-store";

export function AuthTokenDialog() {
  const authRequired = useAuthStore((s) => s.authRequired);
  const lastError = useAuthStore((s) => s.lastError);
  const submitToken = useAuthStore((s) => s.submitToken);
  const dismissPrompt = useAuthStore((s) => s.dismissPrompt);
  const queryClient = useQueryClient();

  const [inputToken, setInputToken] = useState("");

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    const trimmed = inputToken.trim();
    if (!trimmed) return;
    submitToken(trimmed);
    setInputToken("");
    void queryClient.invalidateQueries();
  };

  return (
    <Dialog open={authRequired} onOpenChange={(open) => !open && dismissPrompt()}>
      <DialogContent aria-describedby="auth-token-description">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            <KeyRound className="h-5 w-5 text-primary" />
            输入 Station 访问令牌
          </DialogTitle>
          <DialogDescription id="auth-token-description">
            服务端要求全端点 Bearer Token 鉴权。令牌仅保存在当前标签页的 sessionStorage 中。
          </DialogDescription>
        </DialogHeader>

        <form onSubmit={handleSubmit} className="grid gap-4 py-2">
          {lastError && (
            <p role="alert" className="rounded-md bg-destructive/10 p-2.5 text-sm text-destructive">
              {lastError}
            </p>
          )}
          <div className="grid gap-2">
            <label htmlFor="station-bearer-token" className="text-sm font-medium">
              QUANTFLOW_STATION_TOKEN
            </label>
            <Input
              id="station-bearer-token"
              type="password"
              autoComplete="off"
              value={inputToken}
              onChange={(e) => setInputToken(e.target.value)}
              placeholder="粘贴 Bearer Token"
              aria-required="true"
            />
          </div>
          <DialogFooter>
            <Button type="button" variant="outline" onClick={dismissPrompt}>
              取消
            </Button>
            <Button type="submit" disabled={!inputToken.trim()}>
              保存并重试
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
