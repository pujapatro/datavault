"use client";

import type { DataSource } from "@/types";

export function DatasetPicker({
  datasources, value, onChange,
}: {
  datasources: DataSource[];
  value: number | null;
  onChange: (id: number) => void;
}) {
  return (
    <div className="flex flex-wrap gap-2">
      {datasources.map((d) => (
        <button
          key={d.id}
          onClick={() => onChange(d.id)}
          className={`rounded-lg border px-3.5 py-2 text-sm transition-colors ${
            value === d.id
              ? "border-signal bg-signal/10 text-bright"
              : "border-line-bright text-soft hover:text-bright"
          }`}
        >
          {d.name}
          <span className="ml-2 font-mono text-[10px] uppercase text-muted">
            {d.connector_type}
          </span>
        </button>
      ))}
    </div>
  );
}
