"use client";

import { useEffect, useState } from "react";
import { Send } from "lucide-react";
import { api, apiErrorMessage } from "@/lib/api";
import { useStore } from "@/store/useStore";
import { Spinner } from "@/components/ui/Spinner";
import { EmptyState } from "@/components/ui/EmptyState";
import { relativeTime } from "@/lib/utils";
import type { IncidentComment } from "@/types";

export function CommentThread({ incidentId }: { incidentId: number }) {
  const pushToast = useStore((s) => s.pushToast);
  const [comments, setComments] = useState<IncidentComment[]>([]);
  const [text, setText] = useState("");
  const [sending, setSending] = useState(false);

  useEffect(() => {
    api.incidentComments(incidentId).then(setComments).catch(() => setComments([]));
  }, [incidentId]);

  async function send() {
    if (!text.trim()) return;
    setSending(true);
    try {
      const c = await api.addComment(incidentId, text.trim());
      setComments((cs) => [...cs, c]);
      setText("");
    } catch (err) {
      pushToast(apiErrorMessage(err), "error");
    } finally {
      setSending(false);
    }
  }

  return (
    <div>
      {comments.length === 0 ? (
        <EmptyState title="No comments yet" />
      ) : (
        <ul className="space-y-3 px-5 py-4">
          {comments.map((c) => (
            <li key={c.id} className="rounded-lg border border-line bg-ink/50 px-4 py-3">
              <div className="flex items-center justify-between font-mono text-[11px] text-muted">
                <span className="text-soft">{c.author_username ?? "system"}</span>
                <span>{relativeTime(c.created_at)}</span>
              </div>
              <p className="mt-1.5 text-sm text-text">{c.content}</p>
            </li>
          ))}
        </ul>
      )}
      <div className="flex gap-2 border-t border-line px-5 py-4">
        <input
          className="input"
          placeholder="Add a comment…"
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && send()}
        />
        <button className="btn btn-primary" disabled={sending} onClick={send}>
          {sending ? <Spinner size={14} /> : <Send size={15} />}
        </button>
      </div>
    </div>
  );
}

// minor update 2820
