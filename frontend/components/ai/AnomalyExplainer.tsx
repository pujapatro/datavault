"use client";

import { useState } from "react";
import { Sparkles } from "lucide-react";
import { api, apiErrorMessage } from "@/lib/api";
import { useStore } from "@/store/useStore";
import { Spinner } from "@/components/ui/Spinner";

export function AnomalyExplainer({
  incidentId, initial, onExplained,
}: {
  incidentId: number;
  initial: string;
  onExplained?: (text: string) => void;
}) {
  const pushToast = useStore((s) => s.pushToast);
  const [text, setText] = useState(initial);
  const [loading, setLoading] = useState(false);

  async function explain() {
    setLoading(true);
    try {
      const updated = await api.explainIncident(incidentId);
      setText(updated.ai_explanation);
      onExplained?.(updated.ai_explanation);
    } catch (err) {
      pushToast(apiErrorMessage(err), "error");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="p-5">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2 font-mono text-xs uppercase tracking-wider text-muted">
          <Sparkles size={14} className="text-signal" /> AI root-cause analysis
        </div>
        <button className="btn btn-ghost !py-1.5 !text-xs" disabled={loading} onClick={explain}>
          {loading ? <Spinner size={13} /> : <Sparkles size={13} />}
          {text ? "Regenerate" : "Explain"}
        </button>
      </div>
      {text ? (
        <p className="mt-3 whitespace-pre-line text-sm leading-relaxed text-text">{text}</p>
      ) : (
        <p className="mt-3 text-sm text-muted">
          Generate an AI explanation of the likely root cause and a remediation step.
        </p>
      )}
    </div>
  );
}
