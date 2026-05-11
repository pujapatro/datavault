"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { Card, CardHeader } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { EmptyState } from "@/components/ui/EmptyState";
import { Spinner } from "@/components/ui/Spinner";
import { formatDate } from "@/lib/utils";
import type { AuditLog } from "@/types";

const ACTION_COLOR: Record<string, string> = {
  POST: "#4ade80", PATCH: "#5b9bff", PUT: "#5b9bff", DELETE: "#ff5b5b",
};

export default function AuditPage() {
  const [logs, setLogs] = useState<AuditLog[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.auditLogs().then(setLogs).finally(() => setLoading(false));
  }, []);

  return (
    <Card>
      <CardHeader title="Audit log" subtitle="Every state-changing API call, with actor and source IP" />
      {loading ? (
        <div className="flex h-32 items-center justify-center text-muted"><Spinner size={20} /></div>
      ) : logs.length === 0 ? (
        <EmptyState title="No audit entries yet" hint="Mutating actions (create, update, resolve) appear here." />
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-line text-left font-mono text-[11px] uppercase tracking-wider text-muted">
                <th className="px-5 py-3 font-medium">When</th>
                <th className="px-5 py-3 font-medium">User</th>
                <th className="px-5 py-3 font-medium">Action</th>
                <th className="px-5 py-3 font-medium">Resource</th>
                <th className="px-5 py-3 font-medium">IP</th>
              </tr>
            </thead>
            <tbody>
              {logs.map((l) => (
                <tr key={l.id} className="border-b border-line/60">
                  <td className="px-5 py-3 text-soft">{formatDate(l.timestamp)}</td>
                  <td className="px-5 py-3 font-mono text-bright">{l.username ?? "—"}</td>
                  <td className="px-5 py-3">
                    <Badge color={ACTION_COLOR[l.action] ?? "#8b97a8"}>{l.action}</Badge>
                  </td>
                  <td className="px-5 py-3 font-mono text-xs text-soft">
                    {l.resource_type}{l.resource_id && ` #${l.resource_id}`}
                  </td>
                  <td className="px-5 py-3 font-mono text-xs text-muted">{l.ip_address ?? "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </Card>
  );
}

// minor update 4362

// minor update 6507
