"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { Card, CardHeader } from "@/components/ui/Card";
import { EmptyState } from "@/components/ui/EmptyState";
import { Spinner } from "@/components/ui/Spinner";
import { LineageGraph } from "@/components/lineage/LineageGraph";
import type { LineageGraph as Graph } from "@/types";

export default function LineagePage() {
  const [graph, setGraph] = useState<Graph | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.lineage().then(setGraph).finally(() => setLoading(false));
  }, []);

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader
          title="Data lineage"
          subtitle="Force-directed graph · node colour = DQ score · red badge = open incidents"
        />
        <div className="p-5">
          {loading ? (
            <div className="flex h-[420px] items-center justify-center text-muted"><Spinner size={22} /></div>
          ) : !graph || graph.nodes.length === 0 ? (
            <EmptyState title="No lineage yet" hint="Lineage is seeded with the demo data and grows as you connect sources." />
          ) : (
            <LineageGraph graph={graph} />
          )}
        </div>
      </Card>

      <div className="flex flex-wrap gap-5 px-1 font-mono text-xs text-muted">
        <Legend color="#5b9bff" label="source" />
        <Legend color="#c6f24e" label="transform" />
        <Legend color="#ff9f43" label="output" />
        <Legend color="#ff5b5b" label="open incidents" />
      </div>
    </div>
  );
}

function Legend({ color, label }: { color: string; label: string }) {
  return (
    <span className="flex items-center gap-2">
      <span className="h-2.5 w-2.5 rounded-full" style={{ background: color }} /> {label}
    </span>
  );
}
