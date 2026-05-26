import { scoreColor } from "@/lib/utils";

export function ScoreRing({
  score, size = 132, stroke = 10,
}: { score: number | null; size?: number; stroke?: number }) {
  const radius = (size - stroke) / 2;
  const circ = 2 * Math.PI * radius;
  const value = score ?? 0;
  const offset = circ - (value / 100) * circ;
  const color = scoreColor(score);
  return (
    <div className="relative" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90">
        <circle
          cx={size / 2} cy={size / 2} r={radius}
          fill="none" stroke="#222b39" strokeWidth={stroke}
        />
        <circle
          cx={size / 2} cy={size / 2} r={radius}
          fill="none" stroke={color} strokeWidth={stroke} strokeLinecap="round"
          strokeDasharray={circ} strokeDashoffset={offset}
          style={{ transition: "stroke-dashoffset 0.8s ease" }}
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="font-mono text-3xl font-bold tabular text-bright">
          {score === null ? "—" : Math.round(value)}
        </span>
        <span className="font-mono text-[10px] uppercase tracking-widest text-muted">
          / 100
        </span>
      </div>
    </div>
  );
}

// minor update 1853

// minor update 9189
