"use client";

import {
  Bar, BarChart, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import { DRIFT_COLOR } from "@/lib/utils";
import type { DriftResult } from "@/types";

export function DriftChart({ drift }: { drift: DriftResult[] }) {
  // Latest PSI per column.
  const byColumn = new Map<string, DriftResult>();
  for (const d of [...drift].sort(
    (a, b) => new Date(a.run_at).getTime() - new Date(b.run_at).getTime()
  )) {
    byColumn.set(d.column_name, d);
  }
  const data = Array.from(byColumn.values()).map((d) => ({
    column: d.column_name,
    psi: Number((d.psi_score ?? 0).toFixed(3)),
    status: d.drift_status,
  }));

  if (data.length === 0) {
    return (
      <div className="flex h-[260px] items-center justify-center font-mono text-sm text-muted">
        no drift comparisons yet — needs ≥ 2 profiling runs
      </div>
    );
  }

  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={data} margin={{ top: 16, right: 16, bottom: 40, left: 0 }}>
        <XAxis
          dataKey="column" stroke="#8b97a8" fontSize={11} angle={-35}
          textAnchor="end" interval={0} height={60}
          tickLine={false} axisLine={{ stroke: "#222b39" }}
        />
        <YAxis stroke="#8b97a8" fontSize={11} tickLine={false} axisLine={false} />
        <Tooltip
          cursor={{ fill: "rgba(198,242,78,0.06)" }}
          contentStyle={{ background: "#11161f", border: "1px solid #2e3a4d", borderRadius: 10, fontSize: 12 }}
          labelStyle={{ color: "#d8e0ec" }}
        />
        <Bar dataKey="psi" radius={[3, 3, 0, 0]}>
          {data.map((d, i) => (
            <Cell key={i} fill={DRIFT_COLOR[d.status]} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
