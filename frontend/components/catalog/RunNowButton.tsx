"use client";

import { useState } from "react";
import { Play } from "lucide-react";
import { api, apiErrorMessage } from "@/lib/api";
import { useStore } from "@/store/useStore";
import { Spinner } from "@/components/ui/Spinner";
import type { PipelineSummary } from "@/types";

export function RunNowButton({
  datasourceId, onComplete, size = "md",
}: {
  datasourceId: number;
  onComplete?: (summary: PipelineSummary) => void;
  size?: "sm" | "md";
}) {
  const role = useStore((s) => s.user?.role);
  const pushToast = useStore((s) => s.pushToast);
  const [running, setRunning] = useState(false);
  const canRun = role === "admin" || role === "steward";

  async function run() {
    if (!canRun) {
      pushToast("Viewer role cannot trigger pipeline runs", "error");
      return;
    }
    setRunning(true);
    try {
      const summary = await api.runPipeline(datasourceId);
      if (summary.error) {
        pushToast(`Run failed: ${summary.error}`, "error");
      } else {
        pushToast(
          `Run complete · ${summary.rows_ingested.toLocaleString()} rows · ` +
            `${summary.rules_failed} failed rules`,
          "success"
        );
      }
      onComplete?.(summary);
    } catch (err) {
      pushToast(apiErrorMessage(err), "error");
    } finally {
      setRunning(false);
    }
  }

  return (
    <button
      onClick={run}
      disabled={running || !canRun}
      className={`btn btn-primary ${size === "sm" ? "!px-3 !py-1.5 text-xs" : ""}`}
      title={canRun ? "Trigger pipeline" : "Requires steward or admin role"}
    >
      {running ? <Spinner size={14} /> : <Play size={size === "sm" ? 13 : 15} />}
      {running ? "Running…" : "Run now"}
    </button>
  );
}

// minor update 8459
