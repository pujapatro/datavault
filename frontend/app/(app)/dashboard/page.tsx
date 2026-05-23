"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Plus, Database, ShieldAlert, Activity } from "lucide-react";
import { api } from "@/lib/api";
import { Card, CardHeader } from "@/components/ui/Card";
import { EmptyState } from "@/components/ui/EmptyState";
import { Spinner } from "@/components/ui/Spinner";
import { HealthScoreCard } from "@/components/dashboard/HealthScoreCard";
import { IncidentSummary } from "@/components/dashboard/IncidentSummary";
import { DriftAlertFeed } from "@/components/dashboard/DriftAlertFeed";
import { scoreColor, relativeTime } from "@/lib/utils";
import type { DataSource, DriftResult, Incident, PipelineRun } from "@/types";

export default function DashboardPage() {
  const [loading, setLoading] = useState(true);
  const [datasources, setDatasources] = useState<DataSource[]>([]);
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [drift, setDrift] = useState<DriftResult[]>([]);
  const [runCount, setRunCount] = useState(0);

  useEffect(() => {
    (async () => {
      try {
        const [ds, inc] = await Promise.all([api.datasources(), api.incidents()]);
        setDatasources(ds);
        setIncidents(inc);
        const driftLists = await Promise.all(
          ds.map((d) => api.drift(d.id).catch(() => [] as DriftResult[]))
        );
        setDrift(driftLists.flat());
        const runLists = await Promise.all(
          ds.map((d) => api.pipelineRuns(d.id).catch(() => [] as PipelineRun[]))
        );
        setRunCount(runLists.flat().length);
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  if (loading) {
    return (
      <div className="flex h-64 items-center justify-center text-muted">
        <Spinner size={22} />
      </div>
    );
  }

  const scored = datasources.filter((d) => d.latest_dq_score !== null);
  const avg =
    scored.length > 0
      ? scored.reduce((a, d) => a + (d.latest_dq_score ?? 0), 0) / scored.length
      : null;
  const names = Object.fromEntries(datasources.map((d) => [d.id, d.name]));

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="lg:col-span-1">
          <HealthScoreCard
            score={avg === null ? null : Math.round(avg * 10) / 10}
            datasourceCount={datasources.length}
            activeRuns={runCount}
          />
        </div>
        <div className="lg:col-span-1">
          <IncidentSummary incidents={incidents} />
        </div>
        <div className="lg:col-span-1">
          <DriftAlertFeed drift={drift} names={names} />
        </div>
      </div>

      <Card>
        <CardHeader
          title="Datasets"
          subtitle="Live quality across all registered sources"
          action={
            <Link href="/catalog/new" className="btn btn-ghost">
              <Plus size={15} /> Register
            </Link>
          }
        />
        {datasources.length === 0 ? (
          <EmptyState
            title="No datasets registered"
            hint="Register your first source to start profiling and monitoring."
          />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-line text-left font-mono text-[11px] uppercase tracking-wider text-muted">
                  <th className="px-5 py-3 font-medium">Dataset</th>
                  <th className="px-5 py-3 font-medium">Connector</th>
                  <th className="px-5 py-3 font-medium">DQ score</th>
                  <th className="px-5 py-3 font-medium">Open</th>
                  <th className="px-5 py-3 font-medium">Last run</th>
                </tr>
              </thead>
              <tbody>
                {datasources.map((d) => (
                  <tr
                    key={d.id}
                    className="border-b border-line/60 transition-colors hover:bg-surface-2/50"
                  >
                    <td className="px-5 py-3.5">
                      <Link
                        href={`/catalog/${d.id}`}
                        className="font-medium text-bright hover:text-signal"
                      >
                        {d.name}
                      </Link>
                    </td>
                    <td className="px-5 py-3.5">
                      <span className="font-mono text-xs uppercase text-soft">
                        {d.connector_type}
                      </span>
                    </td>
                    <td className="px-5 py-3.5">
                      <span
                        className="font-mono font-semibold tabular"
                        style={{ color: scoreColor(d.latest_dq_score) }}
                      >
                        {d.latest_dq_score ?? "—"}
                      </span>
                    </td>
                    <td className="px-5 py-3.5">
                      <span
                        className={
                          d.open_incidents > 0
                            ? "font-mono tabular text-p2"
                            : "font-mono tabular text-muted"
                        }
                      >
                        {d.open_incidents}
                      </span>
                    </td>
                    <td className="px-5 py-3.5 text-soft">
                      {relativeTime(d.last_run_at)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </div>
  );
}

// minor update 9949
