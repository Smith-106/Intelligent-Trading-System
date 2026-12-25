/**
 * 权益曲线 AreaChart — Recharts 实现（W3-PR3 零 inline style，兼容严格 CSP）。
 *
 * 主 Area: equity（primary 色渐变填充）；叠加 Line: cash / market_value（muted 色）。
 * Tooltip 与 Legend 使用纯 Tailwind 自定义组件，避免 Recharts 注入内联 style。
 */
import {
  Area,
  AreaChart,
  CartesianGrid,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  Legend,
} from "recharts";
import type { Telemetry } from "./telemetry-helpers";
import { zipTelemetry, formatCompactNumber } from "./telemetry-helpers";

interface EquityChartProps {
  telemetry: Telemetry;
}

interface TooltipEntry {
  name?: string;
  value?: number | string;
  dataKey?: string | number;
}

function EquityTooltip({
  active,
  label,
  payload,
}: {
  active?: boolean;
  label?: string;
  payload?: TooltipEntry[];
}) {
  if (!active || !payload || payload.length === 0) return null;
  return (
    <div className="rounded-lg border border-border bg-card px-3 py-2 text-xs text-foreground shadow-md">
      {label && <p className="mb-1 text-muted-foreground">{label}</p>}
      <div className="space-y-0.5 tabular-nums">
        {payload.map((entry, idx) => {
          const num = typeof entry.value === "number" ? entry.value : Number(entry.value ?? 0);
          return (
            <div key={String(entry.dataKey ?? idx)} className="flex items-center justify-between gap-4">
              <span className="text-muted-foreground">{entry.name ?? String(entry.dataKey ?? "")}</span>
              <span className="font-medium">
                {Number.isFinite(num)
                  ? num.toLocaleString(undefined, { maximumFractionDigits: 2 })
                  : "-"}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}

function EquityLegend({ payload }: { payload?: Array<{ value?: string; dataKey?: string }> }) {
  if (!payload || payload.length === 0) return null;
  const dotClassFor = (key: string | undefined): string => {
    if (key === "equity") return "bg-primary";
    if (key === "market_value") return "bg-accent";
    return "bg-muted-foreground";
  };
  return (
    <div className="mt-1 flex flex-wrap items-center justify-center gap-4 text-xs text-muted-foreground">
      {payload.map((item, idx) => (
        <span key={String(item.dataKey ?? idx)} className="inline-flex items-center gap-1.5">
          <span className={`inline-block h-2 w-2 rounded-full ${dotClassFor(item.dataKey)}`} />
          {item.value}
        </span>
      ))}
    </div>
  );
}

export function EquityChart({ telemetry }: EquityChartProps) {
  const rows = zipTelemetry(telemetry);

  if (rows.length === 0) {
    return (
      <div className="flex h-[240px] items-center justify-center">
        <p className="text-sm text-muted-foreground">会话未运行，暂无权益序列</p>
      </div>
    );
  }

  return (
    <div className="h-[240px] w-full">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={rows} margin={{ top: 4, right: 8, bottom: 0, left: 0 }}>
          <defs>
            <linearGradient id="equityGradient" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="var(--color-primary)" stopOpacity={0.3} />
              <stop offset="100%" stopColor="var(--color-primary)" stopOpacity={0.02} />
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
            tickFormatter={formatCompactNumber}
            tick={{ fontSize: 11, fill: "var(--color-muted-foreground)" }}
            tickLine={false}
            axisLine={false}
            width={52}
          />
          <Tooltip content={<EquityTooltip />} />
          <Legend content={<EquityLegend />} />
          <Area
            type="monotone"
            dataKey="equity"
            name="权益"
            stroke="var(--color-primary)"
            strokeWidth={2}
            fill="url(#equityGradient)"
            dot={false}
            activeDot={{ r: 3 }}
          />
          <Line
            type="monotone"
            dataKey="cash"
            name="现金"
            stroke="var(--color-muted-foreground)"
            strokeWidth={1}
            dot={false}
          />
          <Line
            type="monotone"
            dataKey="market_value"
            name="市值"
            stroke="var(--color-accent)"
            strokeWidth={1}
            dot={false}
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
