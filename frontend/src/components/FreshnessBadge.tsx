/**
 * FreshnessBadge — Server-timestamp latency & freshness badge (W3-PR5).
 *
 * Uses clock-skew-compensated server timestamps so browser clock drift never
 * triggers false staleness warnings:
 * - live (<5s)
 * - slow (5-15s)
 * - stale (>15s)
 * - disconnected
 */

import { Radio } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { type FreshnessLevel } from "@/hooks/use-session-stream";

interface FreshnessBadgeProps {
  level: FreshnessLevel;
  ageSeconds: number | null;
}

const LABELS: Record<FreshnessLevel, string> = {
  live: "实时",
  slow: "延迟",
  stale: "过期",
  disconnected: "离线",
};

const VARIANTS: Record<FreshnessLevel, "go" | "warn" | "danger" | "secondary"> = {
  live: "go",
  slow: "warn",
  stale: "danger",
  disconnected: "secondary",
};

export function FreshnessBadge({ level, ageSeconds }: FreshnessBadgeProps) {
  const ageText = ageSeconds != null ? ` · ${ageSeconds.toFixed(1)}s` : "";
  return (
    <Badge
      variant={VARIANTS[level]}
      className="gap-1.5 tabular-nums text-xs"
      data-freshness={level}
      title={`数据新鲜度：${LABELS[level]}${ageText}`}
    >
      <Radio className="h-3 w-3" />
      <span>
        {LABELS[level]}
        {ageText}
      </span>
    </Badge>
  );
}
