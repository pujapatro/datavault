"use client";

import { useState, Fragment } from "react";
import { ChevronDown, ChevronRight } from "lucide-react";
import { Badge } from "@/components/ui/Badge";
import { DistributionChart } from "@/components/profiling/DistributionChart";
import { num, pct } from "@/lib/utils";
import type { ColumnProfile } from "@/types";

const TYPE_COLOR: Record<string, string> = {
  integer: "#5b9bff", float: "#5b9bff", string: "#c6f24e",
  datetime: "#ff9f43", boolean: "#4ade80",
};

export function ProfileTable({ columns }: { columns: ColumnProfile[] }) {
  const [open, setOpen] = useState<number | null>(null);

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-line text-left font-mono text-[11px] uppercase tracking-wider text-muted">
            <th className="px-5 py-3 font-medium">Column</th>
            <th className="px-5 py-3 font-medium">Type</th>
            <th className="px-5 py-3 font-medium">Nulls</th>
            <th className="px-5 py-3 font-medium">Distinct</th>
            <th className="px-5 py-3 font-medium">Valid</th>
            <th className="px-5 py-3 font-medium" />
          </tr>
        </thead>
        <tbody>
          {columns.map((c) => {
            const isOpen = open === c.id;
            const validity = (1 - c.type_mismatch_rate) * c.pattern_match_rate;
            return (
              <Fragment key={c.id}>
                <tr
                  className="cursor-pointer border-b border-line/60 transition-colors hover:bg-surface-2/50"
                  onClick={() => setOpen(isOpen ? null : c.id)}
                >
                  <td className="px-5 py-3.5 font-mono text-bright">{c.column_name}</td>
                  <td className="px-5 py-3.5">
                    <Badge color={TYPE_COLOR[c.detected_type] ?? "#8b97a8"}>
                      {c.detected_type}
                    </Badge>
                  </td>
                  <td className="px-5 py-3.5">
                    <span className={c.null_rate > 0.05 ? "text-p2" : "text-soft"}>
                      {pct(c.null_rate)}
                    </span>
                  </td>
                  <td className="px-5 py-3.5 text-soft">{num(c.distinct_count, 0)}</td>
                  <td className="px-5 py-3.5">
                    <div className="flex items-center gap-2">
                      <div className="h-1.5 w-16 overflow-hidden rounded-full bg-ink">
                        <div
                          className="h-full rounded-full"
                          style={{
                            width: `${validity * 100}%`,
                            background: validity > 0.9 ? "#4ade80" : "#ff9f43",
                          }}
                        />
                      </div>
                      <span className="font-mono text-xs text-soft">{pct(validity, 0)}</span>
                    </div>
                  </td>
                  <td className="px-5 py-3.5 text-muted">
                    {isOpen ? <ChevronDown size={16} /> : <ChevronRight size={16} />}
                  </td>
                </tr>
                {isOpen && (
                  <tr className="bg-ink/40">
                    <td colSpan={6} className="px-5 py-5">
                      <div className="grid gap-6 md:grid-cols-2">
                        <div className="grid grid-cols-2 gap-x-6 gap-y-2 font-mono text-xs">
                          <Stat label="min" value={c.min_val ?? "—"} />
                          <Stat label="max" value={c.max_val ?? "—"} />
                          <Stat label="mean" value={num(c.mean)} />
                          <Stat label="median" value={num(c.median)} />
                          <Stat label="std dev" value={num(c.std_dev)} />
                          <Stat label="skew" value={num(c.skewness)} />
                          <Stat label="cardinality" value={pct(c.cardinality_ratio)} />
                          <Stat label="pattern match" value={pct(c.pattern_match_rate)} />
                        </div>
                        <div>
                          <div className="mb-2 font-mono text-[10px] uppercase tracking-wider text-muted">
                            distribution (percentiles)
                          </div>
                          <DistributionChart column={c} />
                        </div>
                      </div>
                    </td>
                  </tr>
                )}
              </Fragment>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex justify-between border-b border-line/50 py-1">
      <span className="text-muted">{label}</span>
      <span className="text-bright">{value}</span>
    </div>
  );
}
