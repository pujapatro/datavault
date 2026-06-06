import { Card, CardHeader } from "@/components/ui/Card";
import { EmptyState } from "@/components/ui/EmptyState";
import { Badge } from "@/components/ui/Badge";
import { DRIFT_COLOR, num, relativeTime } from "@/lib/utils";
import type { DriftResult } from "@/types";

export function DriftAlertFeed({
  drift, names,
}: {
  drift: DriftResult[];
  names: Record<number, string>;
}) {
  const alerts = drift
    .filter((d) => d.drift_status !== "none")
    .sort((a, b) => new Date(b.run_at).getTime() - new Date(a.run_at).getTime())
    .slice(0, 8);

  return (
    <Card>
      <CardHeader title="Drift activity" subtitle="Latest distribution shifts across the fleet" />
      {alerts.length === 0 ? (
        <EmptyState
          title="No drift detected"
          hint="Drift is computed once a dataset has at least two profiling runs to compare."
        />
      ) : (
        <ul className="divide-y divide-line">
          {alerts.map((d) => (
            <li key={d.id} className="flex items-center justify-between gap-3 px-5 py-3">
              <div className="min-w-0">
                <div className="truncate font-mono text-sm text-bright">{d.column_name}</div>
                <div className="truncate text-xs text-muted">
                  {names[d.datasource] ?? `dataset #${d.datasource}`} ·{" "}
                  PSI {num(d.psi_score, 3)} · {relativeTime(d.run_at)}
                </div>
              </div>
              <Badge color={DRIFT_COLOR[d.drift_status]}>{d.drift_status}</Badge>
            </li>
          ))}
        </ul>
      )}
    </Card>
  );
}
