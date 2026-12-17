"use client";

import { Area, AreaChart, Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

const GRID = "#E4E9E0";
const AXIS = "#7A867D";

interface Props<T> {
  data: T[];
  xKey: keyof T & string;
  yKey: keyof T & string;
  color: string;
  unit?: string;
  kind?: "area" | "bar";
  height?: number;
  domain?: [number | "auto", number | "auto"];
  formatValue?: (v: number) => string;
}

/**
 * Single-series chart (one measure per chart — no dual axes). The chart is always laid out
 * left-to-right so time reads the same way in French and Arabic.
 */
export function MetricChart<T extends object>({
  data,
  xKey,
  yKey,
  color,
  unit = "",
  kind = "area",
  height = 200,
  domain = ["auto", "auto"],
  formatValue = (v) => v.toFixed(1),
}: Props<T>) {
  // Keys are already checked against T by Props; Recharts only needs plain records.
  const rows = data as unknown as Record<string, unknown>[];
  const x: string = xKey;
  const y: string = yKey;
  const tooltip = (
    <Tooltip
      cursor={kind === "bar" ? { fill: "rgba(49,92,59,0.06)" } : { stroke: AXIS, strokeDasharray: "3 3" }}
      contentStyle={{ borderRadius: 10, border: "1px solid #DDE4D7", fontSize: 12, boxShadow: "0 4px 16px rgba(36,49,40,.08)" }}
      labelStyle={{ color: "#5E6B61" }}
      formatter={(v) => [`${formatValue(Number(v))} ${unit}`.trim(), ""]}
      separator=""
    />
  );
  const axes = (
    <>
      <CartesianGrid stroke={GRID} vertical={false} />
      <XAxis dataKey={x} tick={{ fontSize: 11, fill: AXIS }} tickLine={false} axisLine={{ stroke: GRID }} minTickGap={24} />
      <YAxis tick={{ fontSize: 11, fill: AXIS }} tickLine={false} axisLine={false} width={36} domain={domain} />
    </>
  );

  return (
    <div dir="ltr" style={{ height }}>
      <ResponsiveContainer width="100%" height="100%">
        {kind === "bar" ? (
          <BarChart data={rows} margin={{ top: 8, right: 8, bottom: 0, left: 0 }}>
            {axes}
            {tooltip}
            <Bar dataKey={y} fill={color} radius={[4, 4, 0, 0]} maxBarSize={18} />
          </BarChart>
        ) : (
          <AreaChart data={rows} margin={{ top: 8, right: 8, bottom: 0, left: 0 }}>
            <defs>
              <linearGradient id={`fill-${yKey}`} x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor={color} stopOpacity={0.18} />
                <stop offset="100%" stopColor={color} stopOpacity={0} />
              </linearGradient>
            </defs>
            {axes}
            {tooltip}
            <Area
              type="monotone"
              dataKey={y}
              stroke={color}
              strokeWidth={2}
              fill={`url(#fill-${yKey})`}
              dot={false}
              activeDot={{ r: 4, strokeWidth: 2, stroke: "#fff" }}
            />
          </AreaChart>
        )}
      </ResponsiveContainer>
    </div>
  );
}
