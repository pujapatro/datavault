"use client";

import { useEffect } from "react";
import { CheckCircle2, AlertTriangle, Info, X } from "lucide-react";
import { useStore } from "@/store/useStore";

const ICONS = {
  success: CheckCircle2,
  error: AlertTriangle,
  info: Info,
};
const COLORS = { success: "#4ade80", error: "#ff5b5b", info: "#5b9bff" };

export function Toaster() {
  const toasts = useStore((s) => s.toasts);
  const dismiss = useStore((s) => s.dismissToast);

  useEffect(() => {
    if (!toasts.length) return;
    const timers = toasts.map((t) => setTimeout(() => dismiss(t.id), 4200));
    return () => timers.forEach(clearTimeout);
  }, [toasts, dismiss]);

  return (
    <div className="fixed bottom-5 right-5 z-50 flex flex-col gap-2">
      {toasts.map((t) => {
        const Icon = ICONS[t.kind];
        return (
          <div
            key={t.id}
            className="card flex items-center gap-3 px-4 py-3 text-sm animate-fade-up"
            style={{ borderColor: `${COLORS[t.kind]}55` }}
          >
            <Icon size={16} style={{ color: COLORS[t.kind] }} />
            <span className="text-text">{t.message}</span>
            <button onClick={() => dismiss(t.id)} className="text-muted hover:text-bright">
              <X size={14} />
            </button>
          </div>
        );
      })}
    </div>
  );
}

// minor update 4598
