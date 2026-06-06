import Link from "next/link";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { scoreColor, relativeTime } from "@/lib/utils";
import type { DataSource } from "@/types";

const SENS_COLOR: Record<string, string> = {
  public: "#4ade80", internal: "#5b9bff", confidential: "#ff9f43", restricted: "#ff5b5b",
};

export function DatasetCard({ ds }: { ds: DataSource }) {
  return (
    <Link href={`/catalog/${ds.id}`}>
      <Card className="group h-full p-5 transition-all hover:border-line-bright hover:shadow-glow">
        <div className="flex items-start justify-between gap-3">
          <div className="min-w-0">
            <div className="truncate text-base font-semibold text-bright group-hover:text-signal">
              {ds.name}
            </div>
            <div className="mt-0.5 font-mono text-[11px] uppercase tracking-wider text-muted">
              {ds.connector_type}
            </div>
          </div>
          <div className="text-right">
            <div
              className="font-mono text-2xl font-bold tabular"
              style={{ color: scoreColor(ds.latest_dq_score) }}
            >
              {ds.latest_dq_score ?? "—"}
            </div>
            <div className="font-mono text-[9px] uppercase tracking-wider text-muted">DQ</div>
          </div>
        </div>

        {ds.description && (
          <p className="mt-3 line-clamp-2 text-sm text-soft">{ds.description}</p>
        )}

        <div className="mt-4 flex flex-wrap items-center gap-2">
          <Badge color={SENS_COLOR[ds.sensitivity]}>{ds.sensitivity}</Badge>
          {ds.open_incidents > 0 && (
            <Badge color="#ff9f43">{ds.open_incidents} open</Badge>
          )}
          {ds.tags?.slice(0, 2).map((t) => (
            <span key={t} className="font-mono text-[11px] text-muted">#{t}</span>
          ))}
        </div>

        <div className="mt-4 border-t border-line pt-3 font-mono text-[11px] text-muted">
          last run {relativeTime(ds.last_run_at)}
        </div>
      </Card>
    </Link>
  );
}
