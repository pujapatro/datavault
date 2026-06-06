"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { ArrowLeft, CheckCircle2 } from "lucide-react";
import { api, apiErrorMessage } from "@/lib/api";
import { useStore } from "@/store/useStore";
import { Card, CardHeader } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Spinner } from "@/components/ui/Spinner";
import { EmptyState } from "@/components/ui/EmptyState";
import { SLATimer } from "@/components/incidents/SLATimer";
import { CommentThread } from "@/components/incidents/CommentThread";
import { AnomalyExplainer } from "@/components/ai/AnomalyExplainer";
import { SEVERITY_COLOR, formatDate } from "@/lib/utils";
import type { Incident } from "@/types";

const STATUS_COLOR: Record<string, string> = {
  open: "#ff9f43", investigating: "#5b9bff", resolved: "#4ade80", ignored: "#8b97a8",
};

export default function IncidentDetailPage() {
  const params = useParams();
  const id = Number(params.id);
  const pushToast = useStore((s) => s.pushToast);
  const [incident, setIncident] = useState<Incident | null>(null);
  const [loading, setLoading] = useState(true);
  const [resolving, setResolving] = useState(false);

  useEffect(() => {
    api.incident(id).then(setIncident).finally(() => setLoading(false));
  }, [id]);

  async function resolve() {
    setResolving(true);
    try {
      const updated = await api.resolveIncident(id);
      setIncident(updated);
      pushToast("Incident resolved", "success");
    } catch (err) {
      pushToast(apiErrorMessage(err), "error");
    } finally {
      setResolving(false);
    }
  }

  if (loading) {
    return <div className="flex h-64 items-center justify-center text-muted"><Spinner size={22} /></div>;
  }
  if (!incident) {
    return <div className="card"><EmptyState title="Incident not found" /></div>;
  }

  const resolved = incident.status === "resolved" || incident.status === "ignored";

  return (
    <div className="space-y-6">
      <Link href="/incidents" className="inline-flex items-center gap-2 text-sm text-muted hover:text-bright">
        <ArrowLeft size={15} /> Back to incidents
      </Link>

      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <Badge color={SEVERITY_COLOR[incident.severity]}>{incident.severity}</Badge>
            <Badge color={STATUS_COLOR[incident.status]}>{incident.status}</Badge>
            <SLATimer deadline={incident.sla_deadline} resolved={resolved} />
          </div>
          <h2 className="mt-3 text-2xl font-semibold text-bright">{incident.title}</h2>
          <div className="mt-1 font-mono text-xs text-muted">
            {incident.datasource_name} · opened {formatDate(incident.created_at)}
          </div>
        </div>
        {!resolved && (
          <button className="btn btn-primary" disabled={resolving} onClick={resolve}>
            {resolving ? <Spinner size={14} /> : <CheckCircle2 size={16} />}
            Resolve
          </button>
        )}
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="space-y-6 lg:col-span-2">
          <Card>
            <CardHeader title="Description" />
            <p className="px-5 py-4 text-sm leading-relaxed text-text">{incident.description}</p>
          </Card>

          <Card>
            <CardHeader title="Discussion" subtitle={`${incident.comment_count} comments`} />
            <CommentThread incidentId={incident.id} />
          </Card>
        </div>

        <div className="space-y-6">
          <Card>
            <AnomalyExplainer
              incidentId={incident.id}
              initial={incident.ai_explanation}
              onExplained={(text) =>
                setIncident((i) => (i ? { ...i, ai_explanation: text } : i))
              }
            />
          </Card>

          <Card>
            <CardHeader title="Signal source" />
            <div className="space-y-2 px-5 py-4 font-mono text-xs">
              <Row label="rule result" value={incident.rule_result ? `#${incident.rule_result}` : "—"} />
              <Row label="drift result" value={incident.drift_result ? `#${incident.drift_result}` : "—"} />
              <Row label="schema change" value={incident.schema_change ? `#${incident.schema_change}` : "—"} />
              <Row label="assigned to" value={incident.assigned_username ?? "unassigned"} />
              <Row label="resolved at" value={incident.resolved_at ? formatDate(incident.resolved_at) : "—"} />
            </div>
          </Card>
        </div>
      </div>
    </div>
  );
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex justify-between border-b border-line/50 py-1.5">
      <span className="text-muted">{label}</span>
      <span className="text-bright">{value}</span>
    </div>
  );
}
