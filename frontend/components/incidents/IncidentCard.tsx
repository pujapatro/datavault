import Link from "next/link";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { SLATimer } from "@/components/incidents/SLATimer";
import { SEVERITY_COLOR, relativeTime } from "@/lib/utils";
import type { Incident } from "@/types";

const STATUS_COLOR: Record<string, string> = {
  open: "#ff9f43", investigating: "#5b9bff", resolved: "#4ade80", ignored: "#8b97a8",
};

export function IncidentCard({ incident }: { incident: Incident }) {
  const resolved = incident.status === "resolved" || incident.status === "ignored";
  return (
    <Link href={`/incidents/${incident.id}`}>
      <Card className="group p-5 transition-all hover:border-line-bright hover:shadow-glow">
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-center gap-2">
            <Badge color={SEVERITY_COLOR[incident.severity]}>{incident.severity}</Badge>
            <Badge color={STATUS_COLOR[incident.status]}>{incident.status}</Badge>
            {incident.sla_breached && !resolved && <Badge color="#ff5b5b">SLA breach</Badge>}
          </div>
          <SLATimer deadline={incident.sla_deadline} resolved={resolved} />
        </div>
        <div className="mt-3 font-medium text-bright group-hover:text-signal">
          {incident.title}
        </div>
        <p className="mt-1 line-clamp-2 text-sm text-soft">{incident.description}</p>
        <div className="mt-3 flex items-center justify-between font-mono text-[11px] text-muted">
          <span>{incident.datasource_name}</span>
          <span>{relativeTime(incident.created_at)}</span>
        </div>
      </Card>
    </Link>
  );
}
