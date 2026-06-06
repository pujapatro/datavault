"use client";

import { useEffect, useState } from "react";
import { Clock } from "lucide-react";
import { timeUntil } from "@/lib/utils";

export function SLATimer({
  deadline, resolved,
}: { deadline: string | null; resolved?: boolean }) {
  const [, setTick] = useState(0);
  useEffect(() => {
    const t = setInterval(() => setTick((n) => n + 1), 30000);
    return () => clearInterval(t);
  }, []);

  if (resolved) {
    return <span className="font-mono text-xs text-healthy">resolved</span>;
  }
  const { label, overdue } = timeUntil(deadline);
  return (
    <span
      className="inline-flex items-center gap-1 font-mono text-xs"
      style={{ color: overdue ? "#ff5b5b" : "#aab6c6" }}
    >
      <Clock size={12} /> {label}
    </span>
  );
}
