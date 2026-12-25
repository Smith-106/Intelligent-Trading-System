/**
 * W3-PR5: Single-process SSE session stream + BroadcastChannel multi-tab sync
 * + server-timestamp clock skew compensation for FreshnessBadge.
 */

import { useEffect, useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { getStationToken } from "@/lib/auth-store";

export type FreshnessLevel = "live" | "slow" | "stale" | "disconnected";

export interface StreamFreshnessState {
  connected: boolean;
  level: FreshnessLevel;
  ageSeconds: number | null;
  clockSkewMs: number;
  lastServerTimeIso: string | null;
}

const SYNC_CHANNEL_NAME = "quantflow-station-sync";

export function classifyFreshness(
  ageSeconds: number | null,
  connected: boolean,
): FreshnessLevel {
  if (!connected && ageSeconds === null) return "disconnected";
  if (ageSeconds === null) return "live";
  if (ageSeconds < 5) return "live";
  if (ageSeconds <= 15) return "slow";
  return "stale";
}

export function computeServerAgeSeconds(
  serverTimeIso: string | null,
  nowMs: number,
  clockSkewMs: number,
): number | null {
  if (!serverTimeIso) return null;
  const parsed = Date.parse(serverTimeIso);
  if (!Number.isFinite(parsed)) return null;
  const adjustedNow = nowMs + clockSkewMs;
  return Math.max(0, (adjustedNow - parsed) / 1000);
}

/** Broadcast a state change across same-origin tabs via BroadcastChannel. */
export function broadcastStationSync(event: string, payload?: unknown): void {
  if (typeof BroadcastChannel === "undefined") return;
  try {
    const ch = new BroadcastChannel(SYNC_CHANNEL_NAME);
    ch.postMessage({ event, payload, sentAt: Date.now() });
    ch.close();
  } catch {
    // Ignore restricted environment failures.
  }
}

export function useSessionStream(): StreamFreshnessState {
  const queryClient = useQueryClient();
  const [connected, setConnected] = useState(false);
  const [lastServerTimeIso, setLastServerTimeIso] = useState<string | null>(null);
  const [clockSkewMs, setClockSkewMs] = useState(0);
  const [nowMs, setNowMs] = useState(() => Date.now());

  useEffect(() => {
    const timer = window.setInterval(() => setNowMs(Date.now()), 1000);
    return () => window.clearInterval(timer);
  }, []);

  // Multi-tab sync via BroadcastChannel
  useEffect(() => {
    if (typeof BroadcastChannel === "undefined") return;
    let channel: BroadcastChannel | null = null;
    try {
      channel = new BroadcastChannel(SYNC_CHANNEL_NAME);
      channel.onmessage = (msg) => {
        const data = msg.data as { event?: string } | null;
        if (!data?.event) return;
        void queryClient.invalidateQueries({ queryKey: ["session"] });
        void queryClient.invalidateQueries({ queryKey: ["execution"] });
        void queryClient.invalidateQueries({ queryKey: ["monitoring"] });
      };
    } catch {
      return;
    }
    return () => channel?.close();
  }, [queryClient]);

  // Single-process SSE stream using fetch() so Authorization: Bearer header is supported.
  useEffect(() => {
    let active = true;
    const controller = new AbortController();

    const recordServerTimestamp = (iso: string | undefined) => {
      if (!iso) return;
      const parsed = Date.parse(iso);
      if (!Number.isFinite(parsed)) return;
      const localNow = Date.now();
      setClockSkewMs(parsed - localNow);
      setLastServerTimeIso(iso);
      setNowMs(localNow);
    };

    const connect = async () => {
      try {
        const headers = new Headers({ Accept: "text/event-stream" });
        const token = getStationToken();
        if (token) headers.set("Authorization", `Bearer ${token}`);

        const resp = await fetch("/api/session/stream", {
          headers,
          signal: controller.signal,
        });
        if (!resp.ok || !resp.body) {
          if (active) setConnected(false);
          return;
        }
        if (active) setConnected(true);
        const reader = resp.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";

        while (active) {
          const { value, done } = await reader.read();
          if (done) break;
          buffer += decoder.decode(value, { stream: true });
          const frames = buffer.split("\n\n");
          buffer = frames.pop() ?? "";
          for (const frame of frames) {
            if (!frame.trim()) continue;
            if (frame.startsWith(": heartbeat ")) {
              recordServerTimestamp(frame.slice(": heartbeat ".length).trim());
              continue;
            }
            const dataLine = frame
              .split("\n")
              .find((line) => line.startsWith("data:"))
              ?.slice(5)
              .trim();
            if (!dataLine) continue;
            try {
              const parsed = JSON.parse(dataLine) as {
                server_time_utc?: string;
                updated_at?: string;
              };
              recordServerTimestamp(parsed.server_time_utc ?? parsed.updated_at);
              void queryClient.invalidateQueries({ queryKey: ["session"] });
              void queryClient.invalidateQueries({ queryKey: ["execution"] });
              broadcastStationSync("session_stream_update");
            } catch {
              // Ignore non-JSON frame payload.
            }
          }
        }
      } catch {
        // Fallback polling handled by React Query; mark disconnected cleanly.
      } finally {
        if (active) setConnected(false);
      }
    };

    void connect();
    return () => {
      active = false;
      controller.abort();
    };
  }, [queryClient]);

  const ageSeconds = computeServerAgeSeconds(lastServerTimeIso, nowMs, clockSkewMs);
  const level = classifyFreshness(ageSeconds, connected);

  return {
    connected,
    level,
    ageSeconds,
    clockSkewMs,
    lastServerTimeIso,
  };
}
