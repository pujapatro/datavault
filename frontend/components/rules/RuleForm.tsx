"use client";

import { useState } from "react";
import { api, apiErrorMessage } from "@/lib/api";
import { useStore } from "@/store/useStore";
import { Spinner } from "@/components/ui/Spinner";
import type { DQRule, RuleType, Severity } from "@/types";

const RULE_TYPES: { value: RuleType; label: string; needsThreshold: string }[] = [
  { value: "null_rate", label: "Null rate ≤ threshold", needsThreshold: "max null fraction (e.g. 0.05)" },
  { value: "outlier_rate", label: "Outlier rate ≤ threshold", needsThreshold: "max outlier fraction (e.g. 0.01)" },
  { value: "uniqueness", label: "Uniqueness ≥ threshold", needsThreshold: "min cardinality (e.g. 0.99)" },
  { value: "range", label: "Values within range", needsThreshold: "max out-of-range fraction" },
  { value: "freshness", label: "Freshness (max age hours)", needsThreshold: "max age in hours" },
  { value: "custom_sql", label: "Custom (pandas query)", needsThreshold: "max matching fraction" },
  { value: "referential", label: "Referential (non-null FK)", needsThreshold: "max unmatched fraction" },
];

export function RuleForm({
  datasourceId, onCreated,
}: {
  datasourceId: number;
  onCreated: (rule: DQRule) => void;
}) {
  const pushToast = useStore((s) => s.pushToast);
  const [name, setName] = useState("");
  const [ruleType, setRuleType] = useState<RuleType>("null_rate");
  const [column, setColumn] = useState("");
  const [severity, setSeverity] = useState<Severity>("high");
  const [threshold, setThreshold] = useState("0.05");
  const [assertion, setAssertion] = useState("");
  const [saving, setSaving] = useState(false);

  const meta = RULE_TYPES.find((r) => r.value === ruleType)!;
  const showAssertion = ruleType === "custom_sql" || ruleType === "range";

  async function submit() {
    if (!name.trim()) {
      pushToast("Rule name is required", "error");
      return;
    }
    setSaving(true);
    try {
      const rule = await api.createRule(datasourceId, {
        name,
        rule_type: ruleType,
        column_name: column || null,
        severity,
        threshold: threshold === "" ? null : Number(threshold),
        sql_assertion: assertion || null,
        is_enabled: true,
      });
      pushToast(`Rule "${rule.name}" created`, "success");
      setName(""); setColumn(""); setAssertion("");
      onCreated(rule);
    } catch (err) {
      pushToast(apiErrorMessage(err), "error");
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="space-y-4 p-5">
      <input className="input" placeholder="Rule name"
        value={name} onChange={(e) => setName(e.target.value)} />

      <select className="input" value={ruleType}
        onChange={(e) => setRuleType(e.target.value as RuleType)}>
        {RULE_TYPES.map((r) => <option key={r.value} value={r.value}>{r.label}</option>)}
      </select>

      <div className="grid grid-cols-2 gap-3">
        <input className="input" placeholder="Column name"
          value={column} onChange={(e) => setColumn(e.target.value)} />
        <select className="input" value={severity}
          onChange={(e) => setSeverity(e.target.value as Severity)}>
          <option value="critical">critical</option>
          <option value="high">high</option>
          <option value="medium">medium</option>
          <option value="low">low</option>
        </select>
      </div>

      <div>
        <input className="input" placeholder={meta.needsThreshold}
          value={threshold} onChange={(e) => setThreshold(e.target.value)} />
      </div>

      {showAssertion && (
        <input className="input font-mono text-xs"
          placeholder={ruleType === "range" ? "min,max  e.g. 0,100" : "pandas query e.g. fare_amount < 0"}
          value={assertion} onChange={(e) => setAssertion(e.target.value)} />
      )}

      <button className="btn btn-primary w-full" disabled={saving} onClick={submit}>
        {saving ? <Spinner size={14} /> : "Add rule"}
      </button>
    </div>
  );
}
