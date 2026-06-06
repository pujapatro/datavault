"use client";

import {
  Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import type { ColumnProfile } from "@/types";

/**
 * Approximate distribution shape from the profile's percentile markers.
 * (The raw rows are not shipped to the client; percentiles give a faithful
 * sketch of where the mass sits.)
 */
export function DistributionChart({ column }: { column: ColumnProfile }) {
  const points = [
    { label: "p5", value: column.p5 },
    { label: "p25", value: column.p25 },
    { label: "p50", value: column.median },
    { label: "p75", value: column.p75 },
    { label: "p95", value: column.p95 },
  ].filter((p) => p.value !== null) as { label: string; value: number }[];

  if (points.length === 0) {
    return (
      <div className="flex h-[120px] items-center justify-center font-mono text-xs text-muted">
        non-numeric column
      </div>
    );
  }

  return (
    <ResponsiveContainer width="100%" height={120}>
      <BarChart data={points} margin={{ top: 8, right: 8, bottom: 0, left: 8 }}>
        <XAxis
          dataKey="label" stroke="#8b97a8" fontSize={10}
          tickLine={false} axisLine={{ stroke: "#222b39" }}
        />
        <YAxis hide />
        <Tooltip
          cursor={{ fill: "rgba(198,242,78,0.06)" }}
          contentStyle={{
            background: "#11161f", border: "1px solid #2e3a4d",
            borderRadius: 10, fontSize: 12,
          }}
          labelStyle={{ color: "#8b97a8" }}
        />
        <Bar dataKey="value" fill="#c6f24e" radius={[3, 3, 0, 0]} />
      </BarChart>
    </ResponsiveContainer>
  );
}
