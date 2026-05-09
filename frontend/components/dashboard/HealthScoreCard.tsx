import { Card } from "@/components/ui/Card";
import { ScoreRing } from "@/components/ui/ScoreRing";
import { scoreColor } from "@/lib/utils";

export function HealthScoreCard({
  score, datasourceCount, activeRuns,
}: {
  score: number | null;
  datasourceCount: number;
  activeRuns: number;
}) {
  const label =
    score === null ? "No data yet"
    : score >= 85 ? "Healthy"
    : score >= 70 ? "Watch"
    : score >= 50 ? "Degraded"
    : "Critical";

  return (
    <Card className="flex items-center gap-7 p-6">
      <ScoreRing score={score} />
      <div>
        <div className="font-mono text-[11px] uppercase tracking-[0.14em] text-muted">
          Fleet data quality
        </div>
        <div
          className="mt-1 text-2xl font-bold tracking-tight"
          style={{ color: scoreColor(score) }}
        >
          {label}
        </div>
        <div className="mt-4 flex gap-6">
          <div>
            <div className="font-mono text-2xl font-bold tabular text-bright">
              {datasourceCount}
            </div>
            <div className="font-mono text-[10px] uppercase tracking-wider text-muted">
              datasets
            </div>
          </div>
          <div>
            <div className="font-mono text-2xl font-bold tabular text-bright">
              {activeRuns}
            </div>
            <div className="font-mono text-[10px] uppercase tracking-wider text-muted">
              pipeline runs
            </div>
          </div>
        </div>
      </div>
    </Card>
  );
}

// minor update 8189
