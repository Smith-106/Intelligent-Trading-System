/**
 * 回撤曲线 AreaChart — Recharts 实现（W3-PR3 零 inline style，兼容严格 CSP）。
 *
 * drawdown 经 zipTelemetry 已转为百分比（0.05 → 5）。
 * Area 使用 status-danger 色，正值 = 回撤幅度。
 */
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { Telemetry } from "./telemetry-helpers";
import { zipTelemetry } from "./telemetry-helpers";
import { fmtPct } from "@/lib/format";

interface DrawdownChartProps {
  telemetry: Telemetry;
}

function DrawdownTooltip({
  active,
  label,
  payload,
}: {
  active?: boolean;
  label?: string;
  payload?: Array<{ value?: number | string }>;
}) {
  if (!active || !payload || payload.length === 0) return null;
  const raw = payload[0]?.value;
  const num = typeof raw === "number" ? raw : Number(raw ?? 0);
  return (
    <div className="rounded-lg border border-border bg-card px-3 py-2 text-xs text-foreground shadow-md">
      {label && <p className="mb-1 text-muted-foreground">{label}</p>}
      <div className="flex items-center justify-between gap-4 tabular-nums">
        <span className="text-muted-foreground">回撤</span>
        <span className="font-medium text-status-danger">
          {Number.isFinite(num) ? `${num.toFixed(2)}%` : "-"}
        </span>
      </div>
    </div>
  );
}

export function DrawdownChart({ telemetry }: DrawdownChartProps) {
  const rows = zipTelemetry(telemetry);

  if (rows.length === 0) {
    return (
      <div className="flex h-[240px] items-center justify-center">
        <p className="text-sm text-muted-foreground">会话未运行，暂无回撤序列</p>
      </div>
    );
  }

  return (
    <div className="h-[240px] w-full">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={rows} margin={{ top: 4, right: 8, bottom: 0, left: 0 }}>
          <defs>
            <linearGradient id="drawdownGradient" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="var(--color-status-danger)" stopOpacity={0.3} />
              <stop offset="100%" stopColor="var(--color-status-danger)" stopOpacity={0.02} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" vertical={false} />
          <XAxis
            dataKey="label"
            tick={{ fontSize: 11, fill: "var(--color-muted-foreground)" }}
            interval="preserveStartEnd"
            tickLine={false}
            axisLine={{ stroke: "var(--color-border)" }}
          />
          <YAxis
            // hy3 RV-008：drawdown 序列已在 zipTelemetry 中转为百分比（0.05→5），
            // 故先 /100 还原为小数交给 fmtPct 格式化，避免直接 fmtPct 产生 500% 百倍误差。
            tickFormatter={(v: number) => fmtPct(Math.abs(v) / 100, 1)}
            tick={{ fontSize: 11, fill: "var(--color-muted-foreground)" }}
            tickLine={false}
            axisLine={false}
            width={52}
          />
          <Tooltip content={<DrawdownTooltip />} />
          <Area
            type="monotone"
            dataKey="drawdown"
            name="回撤"
            stroke="var(--color-status-danger)"
            strokeWidth={2}
            fill="url(#drawdownGradient)"
            dot={false}
            activeDot={{ r: 3 }}
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
