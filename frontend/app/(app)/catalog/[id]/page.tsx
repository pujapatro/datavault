"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { ArrowLeft, GitCommitVertical } from "lucide-react";
import { api } from "@/lib/api";
import { Card, CardHeader } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { EmptyState } from "@/components/ui/EmptyState";
import { Spinner } from "@/components/ui/Spinner";
import { ScoreRing } from "@/components/ui/ScoreRing";
import { ProfileTable } from "@/components/profiling/ProfileTable";
import { RunNowButton } from "@/components/catalog/RunNowButton";
import { formatDate, num, relativeTime } from "@/lib/utils";
import type {
  ColumnProfile, DataSource, PipelineRun, ProfilingRun, SchemaChangeEvent,
} from "@/types";

export default function DatasetDetailPage() {
  const params = useParams();
  const id = Number(params.id);
  const [ds, setDs] = useState<DataSource | null>(null);
  const [runs, setRuns] = useState<ProfilingRun[]>([]);
  const [columns, setColumns] = useState<ColumnProfile[]>([]);
  const [pipelineRuns, setPipelineRuns] = useState<PipelineRun[]>([]);
  const [schema, setSchema] = useState<SchemaChangeEvent[]>([]);
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    const [dsData, profRuns, pRuns, schemaEvents] = await Promise.all([
      api.datasource(id),
      api.profilingRuns(id),
      api.pipelineRuns(id).catch(() => [] as PipelineRun[]),
      api.schemaChanges(id).catch(() => [] as SchemaChangeEvent[]),
    ]);
    setDs(dsData);
    setRuns(profRuns);
    setPipelineRuns(pRuns);
    setSchema(schemaEvents);
    if (profRuns.length > 0) {
      setColumns(await api.runColumns(profRuns[0].id));
    } else {
      setColumns([]);
    }
  }, [id]);

  useEffect(() => {
    load().finally(() => setLoading(false));
  }, [load]);

  if (loading) {
    return (
      <div className="flex h-64 items-center justify-center text-muted">
        <Spinner size={22} />
      </div>
    );
  }
  if (!ds) {
    return <div className="card"><EmptyState title="Dataset not found" /></div>;
  }

  const latest = runs[0];

  return (
    <div className="space-y-6">
      <Link href="/catalog" className="inline-flex items-center gap-2 text-sm text-muted hover:text-bright">
        <ArrowLeft size={15} /> Back to catalog
      </Link>

      <div className="flex flex-wrap items-start justify-between gap-5">
        <div>
          <div className="flex items-center gap-3">
            <h2 className="text-2xl font-semibold text-bright">{ds.name}</h2>
            <Badge>{ds.connector_type}</Badge>
            <Badge color="#5b9bff">{ds.sensitivity}</Badge>
          </div>
          {ds.description && <p className="mt-2 max-w-2xl text-sm text-soft">{ds.description}</p>}
          <div className="mt-2 font-mono text-xs text-muted">
            owner {ds.owner_username ?? "—"} · last run {relativeTime(ds.last_run_at)}
          </div>
        </div>
        <div className="flex items-center gap-5">
          <ScoreRing score={ds.latest_dq_score} size={92} stroke={8} />
          <RunNowButton datasourceId={id} onComplete={load} />
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
        <Metric label="Rows" value={latest ? num(latest.row_count, 0) : "—"} />
        <Metric label="Columns" value={latest ? String(latest.column_count) : "—"} />
        <Metric label="Profiling runs" value={String(runs.length)} />
        <Metric label="Pipeline runs" value={String(pipelineRuns.length)} />
      </div>

      <Card>
        <CardHeader
          title="Column profile"
          subtitle={latest ? `Latest run · ${formatDate(latest.run_at)}` : "No runs yet"}
        />
        {columns.length === 0 ? (
          <EmptyState title="No profile yet" hint="Trigger a run to profile this dataset." />
        ) : (
          <ProfileTable columns={columns} />
        )}
      </Card>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader title="Pipeline history" subtitle="Most recent runs" />
          {pipelineRuns.length === 0 ? (
            <EmptyState title="No pipeline runs" />
          ) : (
            <ul className="divide-y divide-line">
              {pipelineRuns.slice(0, 8).map((r) => (
                <li key={r.id} className="flex items-center justify-between px-5 py-3 text-sm">
                  <div>
                    <span className="font-mono text-bright">#{r.id}</span>
                    <span className="ml-2 text-muted">{r.triggered_by}</span>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="font-mono text-xs text-soft">
                      {r.summary?.rules_failed ?? 0} failed · {r.summary?.drift_alerts ?? 0} drift
                    </span>
                    <Badge color={r.status === "completed" ? "#4ade80" : "#ff5b5b"}>
                      {r.status}
                    </Badge>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </Card>

        <Card>
          <CardHeader title="Schema changes" subtitle="Tracked structural events" />
          {schema.length === 0 ? (
            <EmptyState title="No schema changes" />
          ) : (
            <ul className="divide-y divide-line">
              {schema.slice(0, 8).map((s) => (
                <li key={s.id} className="flex items-center justify-between px-5 py-3 text-sm">
                  <div className="flex items-center gap-2">
                    <GitCommitVertical size={15} className="text-muted" />
                    <span className="font-mono text-bright">{s.column_name}</span>
                    <span className="text-muted">{s.change_type.replace("_", " ")}</span>
                  </div>
                  {s.is_breaking && <Badge color="#ff5b5b">breaking</Badge>}
                </li>
              ))}
            </ul>
          )}
        </Card>
      </div>
    </div>
  );
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <Card className="p-4">
      <div className="font-mono text-2xl font-bold tabular text-bright">{value}</div>
      <div className="mt-1 font-mono text-[10px] uppercase tracking-wider text-muted">{label}</div>
    </Card>
  );
}
