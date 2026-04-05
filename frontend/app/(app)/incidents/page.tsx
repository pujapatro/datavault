"use client";

import { useEffect, useMemo, useState } from "react";
import { api } from "@/lib/api";
import { IncidentCard } from "@/components/incidents/IncidentCard";
import { EmptyState } from "@/components/ui/EmptyState";
import { Spinner } from "@/components/ui/Spinner";
import type { Incident } from "@/types";

const STATUS_TABS = ["all", "open", "investigating", "resolved"] as const;
const SEV_TABS = ["all", "p1", "p2", "p3", "p4"] as const;

export default function IncidentsPage() {
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [loading, setLoading] = useState(true);
  const [status, setStatus] = useState<(typeof STATUS_TABS)[number]>("all");
  const [sev, setSev] = useState<(typeof SEV_TABS)[number]>("all");

  useEffect(() => {
    api.incidents().then(setIncidents).finally(() => setLoading(false));
  }, []);

  const filtered = useMemo(
    () =>
      incidents.filter(
        (i) =>
          (status === "all" || i.status === status) &&
          (sev === "all" || i.severity === sev)
      ),
    [incidents, status, sev]
  );

  if (loading) {
    return <div className="flex h-64 items-center justify-center text-muted"><Spinner size={22} /></div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center gap-4">
        <Tabs items={STATUS_TABS} value={status} onChange={setStatus} />
        <div className="h-5 w-px bg-line" />
        <Tabs items={SEV_TABS} value={sev} onChange={setSev} />
      </div>

      {filtered.length === 0 ? (
        <div className="card"><EmptyState title="No incidents match" hint="Adjust the filters above." /></div>
      ) : (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {filtered.map((i) => <IncidentCard key={i.id} incident={i} />)}
        </div>
      )}
    </div>
  );
}

function Tabs<T extends string>({
  items, value, onChange,
}: {
  items: readonly T[];
  value: T;
  onChange: (v: T) => void;
}) {
  return (
    <div className="flex gap-1.5">
      {items.map((item) => (
        <button
          key={item}
          onClick={() => onChange(item)}
          className={`rounded-lg border px-3 py-1.5 font-mono text-xs uppercase tracking-wider transition-colors ${
            value === item
              ? "border-signal bg-signal/10 text-signal"
              : "border-line-bright text-muted hover:text-soft"
          }`}
        >
          {item}
        </button>
      ))}
    </div>
  );
}

// minor update 8464
