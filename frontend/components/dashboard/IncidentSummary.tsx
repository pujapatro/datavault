import Link from "next/link";
import { Card, CardHeader } from "@/components/ui/Card";
import { SEVERITY_COLOR } from "@/lib/utils";
import type { Incident, IncidentSeverity } from "@/types";

const ORDER: IncidentSeverity[] = ["p1", "p2", "p3", "p4"];
const LABEL: Record<IncidentSeverity, string> = {
  p1: "P1 · Critical", p2: "P2 · High", p3: "P3 · Medium", p4: "P4 · Low",
};

export function IncidentSummary({ incidents }: { incidents: Incident[] }) {
  const open = incidents.filter((i) => i.status !== "resolved" && i.status !== "ignored");
  const counts = ORDER.map((sev) => ({
    sev, count: open.filter((i) => i.severity === sev).length,
  }));
  const max = Math.max(1, ...counts.map((c) => c.count));
  const breached = open.filter((i) => i.sla_breached).length;

  return (
    <Card>
      <CardHeader
        title="Open incidents"
        subtitle={`${open.length} open · ${breached} SLA breached`}
        action={
          <Link href="/incidents" className="font-mono text-xs text-signal hover:underline">
            view all →
          </Link>
        }
      />
      <div className="space-y-3 px-5 py-5">
        {counts.map(({ sev, count }) => (
          <div key={sev} className="flex items-center gap-3">
            <div className="w-24 font-mono text-[11px] uppercase tracking-wider text-soft">
              {LABEL[sev]}
            </div>
            <div className="h-2 flex-1 overflow-hidden rounded-full bg-ink">
              <div
                className="h-full rounded-full transition-all duration-700"
                style={{
                  width: `${(count / max) * 100}%`,
                  background: SEVERITY_COLOR[sev],
                  minWidth: count > 0 ? 6 : 0,
                }}
              />
            </div>
            <div className="w-7 text-right font-mono text-sm tabular text-bright">
              {count}
            </div>
          </div>
        ))}
      </div>
    </Card>
  );
}
