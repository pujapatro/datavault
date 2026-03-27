"use client";

import { useEffect, useState } from "react";
import { ToggleLeft, ToggleRight } from "lucide-react";
import { api, apiErrorMessage } from "@/lib/api";
import { useStore } from "@/store/useStore";
import { Card, CardHeader } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { EmptyState } from "@/components/ui/EmptyState";
import { Spinner } from "@/components/ui/Spinner";
import { DatasetPicker } from "@/components/ui/DatasetPicker";
import { RuleForm } from "@/components/rules/RuleForm";
import { RULE_SEVERITY_COLOR, num, pct, relativeTime } from "@/lib/utils";
import type { DataSource, DQRule, RuleResult } from "@/types";

export default function RulesPage() {
  const role = useStore((s) => s.user?.role);
  const pushToast = useStore((s) => s.pushToast);
  const canEdit = role === "admin" || role === "steward";

  const [datasources, setDatasources] = useState<DataSource[]>([]);
  const [selected, setSelected] = useState<number | null>(null);
  const [rules, setRules] = useState<DQRule[]>([]);
  const [results, setResults] = useState<RuleResult[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.datasources().then((ds) => {
      setDatasources(ds);
      if (ds.length) setSelected(ds[0].id);
      setLoading(false);
    });
  }, []);

  useEffect(() => {
    if (selected === null) return;
    Promise.all([api.rules(selected), api.ruleResults(selected)]).then(
      ([r, res]) => { setRules(r); setResults(res); }
    );
  }, [selected]);

  function latestResult(ruleId: number): RuleResult | undefined {
    return results
      .filter((r) => r.rule === ruleId)
      .sort((a, b) => new Date(b.evaluated_at).getTime() - new Date(a.evaluated_at).getTime())[0];
  }

  async function toggleRule(rule: DQRule) {
    try {
      const updated = await api.updateRule(rule.id, { is_enabled: !rule.is_enabled });
      setRules((rs) => rs.map((r) => (r.id === rule.id ? updated : r)));
    } catch (err) {
      pushToast(apiErrorMessage(err), "error");
    }
  }

  if (loading) {
    return <div className="flex h-64 items-center justify-center text-muted"><Spinner size={22} /></div>;
  }

  return (
    <div className="space-y-6">
      <DatasetPicker datasources={datasources} value={selected} onChange={setSelected} />

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2">
          <Card>
            <CardHeader title="Rules" subtitle={`${rules.length} configured`} />
            {rules.length === 0 ? (
              <EmptyState title="No rules yet" hint="Add a rule to start enforcing quality." />
            ) : (
              <ul className="divide-y divide-line">
                {rules.map((rule) => {
                  const res = latestResult(rule.id);
                  return (
                    <li key={rule.id} className="px-5 py-4">
                      <div className="flex items-center justify-between gap-3">
                        <div className="min-w-0">
                          <div className="flex items-center gap-2">
                            <span className="font-medium text-bright">{rule.name}</span>
                            <Badge color={RULE_SEVERITY_COLOR[rule.severity]}>{rule.severity}</Badge>
                            {!rule.is_enabled && <Badge>disabled</Badge>}
                          </div>
                          <div className="mt-1 font-mono text-xs text-muted">
                            {rule.rule_type} · {rule.column_name ?? "table-level"}
                            {rule.threshold !== null && ` · threshold ${rule.threshold}`}
                          </div>
                        </div>
                        <div className="flex items-center gap-3">
                          {res && (
                            <Badge color={res.passed ? "#4ade80" : "#ff5b5b"}>
                              {res.passed ? "pass" : "fail"}
                            </Badge>
                          )}
                          {canEdit && (
                            <button
                              onClick={() => toggleRule(rule)}
                              className="text-muted hover:text-signal"
                              title={rule.is_enabled ? "Disable" : "Enable"}
                            >
                              {rule.is_enabled
                                ? <ToggleRight size={20} className="text-signal" />
                                : <ToggleLeft size={20} />}
                            </button>
                          )}
                        </div>
                      </div>
                      {res && !res.passed && (
                        <div className="mt-2 rounded-lg border border-p1/30 bg-p1/5 px-3 py-2 text-xs text-soft">
                          {res.failure_message || "Threshold exceeded"} · actual{" "}
                          <span className="font-mono text-bright">{num(res.actual_value, 4)}</span>
                          {" · "}{relativeTime(res.evaluated_at)}
                        </div>
                      )}
                    </li>
                  );
                })}
              </ul>
            )}
          </Card>
        </div>

        <div>
          {canEdit ? (
            <Card>
              <CardHeader title="Add rule" />
              {selected !== null && (
                <RuleForm datasourceId={selected} onCreated={(r) => setRules((rs) => [r, ...rs])} />
              )}
            </Card>
          ) : (
            <Card className="p-5">
              <EmptyState title="Read-only" hint="Steward or admin role required to manage rules." />
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}

// minor update 4395
