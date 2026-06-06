"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { api, apiErrorMessage } from "@/lib/api";
import { useStore } from "@/store/useStore";
import { Spinner } from "@/components/ui/Spinner";
import type { ConnectorType, Sensitivity } from "@/types";

const CONNECTORS: { value: ConnectorType; label: string; hint: string }[] = [
  { value: "csv", label: "CSV / Parquet", hint: "Local file path" },
  { value: "filesystem", label: "Filesystem (watched)", hint: "Folder of files" },
  { value: "postgres", label: "PostgreSQL", hint: "Table or query" },
  { value: "api", label: "REST API", hint: "JSON endpoint" },
  { value: "snowflake", label: "Snowflake", hint: "Credentials via .env" },
];

type ConfigState = Record<string, string>;

export function ConnectorForm() {
  const router = useRouter();
  const pushToast = useStore((s) => s.pushToast);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [connector, setConnector] = useState<ConnectorType>("csv");
  const [sensitivity, setSensitivity] = useState<Sensitivity>("internal");
  const [tags, setTags] = useState("");
  const [config, setConfig] = useState<ConfigState>({});
  const [saving, setSaving] = useState(false);

  function setCfg(key: string, value: string) {
    setConfig((c) => ({ ...c, [key]: value }));
  }

  function buildConfig(): Record<string, unknown> {
    const c: Record<string, unknown> = {};
    for (const [k, v] of Object.entries(config)) {
      if (v !== "" && v !== undefined) c[k] = v;
    }
    return c;
  }

  async function submit() {
    if (!name.trim()) {
      pushToast("Name is required", "error");
      return;
    }
    setSaving(true);
    try {
      const ds = await api.createDatasource({
        name,
        description,
        connector_type: connector,
        connection_config: buildConfig(),
        sensitivity,
        tags: tags.split(",").map((t) => t.trim()).filter(Boolean),
        is_active: true,
      });
      pushToast(`Registered "${ds.name}"`, "success");
      router.push(`/catalog/${ds.id}`);
    } catch (err) {
      pushToast(apiErrorMessage(err), "error");
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="space-y-5">
      <Field label="Name">
        <input className="input" value={name} onChange={(e) => setName(e.target.value)}
          placeholder="e.g. Orders (PostgreSQL)" />
      </Field>

      <Field label="Description">
        <textarea className="input min-h-[72px] resize-y" value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="What does this dataset contain?" />
      </Field>

      <Field label="Connector">
        <div className="grid grid-cols-2 gap-2 md:grid-cols-3">
          {CONNECTORS.map((c) => (
            <button
              key={c.value}
              type="button"
              onClick={() => { setConnector(c.value); setConfig({}); }}
              className={`rounded-lg border px-3 py-2.5 text-left transition-colors ${
                connector === c.value
                  ? "border-signal bg-signal/10"
                  : "border-line-bright hover:border-soft"
              }`}
            >
              <div className="text-sm font-medium text-bright">{c.label}</div>
              <div className="font-mono text-[10px] text-muted">{c.hint}</div>
            </button>
          ))}
        </div>
      </Field>

      <ConnectorFields connector={connector} config={config} setCfg={setCfg} />

      <div className="grid grid-cols-2 gap-4">
        <Field label="Sensitivity">
          <select className="input" value={sensitivity}
            onChange={(e) => setSensitivity(e.target.value as Sensitivity)}>
            <option value="public">public</option>
            <option value="internal">internal</option>
            <option value="confidential">confidential</option>
            <option value="restricted">restricted</option>
          </select>
        </Field>
        <Field label="Tags (comma separated)">
          <input className="input" value={tags} onChange={(e) => setTags(e.target.value)}
            placeholder="finance, daily" />
        </Field>
      </div>

      <div className="flex justify-end gap-3 pt-2">
        <button className="btn btn-ghost" onClick={() => router.push("/catalog")}>
          Cancel
        </button>
        <button className="btn btn-primary" disabled={saving} onClick={submit}>
          {saving ? <Spinner size={14} /> : "Register dataset"}
        </button>
      </div>
    </div>
  );
}

function ConnectorFields({
  connector, config, setCfg,
}: {
  connector: ConnectorType;
  config: ConfigState;
  setCfg: (k: string, v: string) => void;
}) {
  const text = (key: string, label: string, placeholder = "") => (
    <Field label={label}>
      <input className="input" value={config[key] ?? ""}
        onChange={(e) => setCfg(key, e.target.value)} placeholder={placeholder} />
    </Field>
  );

  if (connector === "csv")
    return text("path", "File path", "local_data/nyc_taxi_sample.csv");
  if (connector === "filesystem")
    return text("folder", "Folder path", "local_data");
  if (connector === "postgres")
    return (
      <div className="grid grid-cols-2 gap-4">
        {text("host", "Host", "localhost")}
        {text("port", "Port", "5432")}
        {text("dbname", "Database", "analytics")}
        {text("user", "User", "postgres")}
        {text("password", "Password")}
        {text("table", "Table (or use query)", "public.orders")}
        <div className="col-span-2">{text("query", "Custom SQL query (optional)", "SELECT * FROM orders")}</div>
      </div>
    );
  if (connector === "api")
    return (
      <div className="grid grid-cols-2 gap-4">
        <div className="col-span-2">{text("url", "Endpoint URL", "https://api.example.com/v1/records")}</div>
        {text("method", "Method", "GET")}
        {text("response_data_path", "Data path (dotted)", "data.results")}
        {text("auth_token", "Bearer token (optional)")}
      </div>
    );
  if (connector === "snowflake")
    return (
      <div className="space-y-4">
        <div className="rounded-lg border border-info/40 bg-info/10 px-3 py-2.5 text-xs text-soft">
          Snowflake credentials are read from environment variables
          (SNOWFLAKE_ACCOUNT, USER, PASSWORD, WAREHOUSE, DATABASE, SCHEMA).
          Provide a table or query below.
        </div>
        {text("table", "Table", "ANALYTICS.PUBLIC.ORDERS")}
        {text("query", "Custom query (optional)")}
      </div>
    );
  return null;
}

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div>
      <label className="mb-1.5 block font-mono text-[11px] uppercase tracking-wider text-muted">
        {label}
      </label>
      {children}
    </div>
  );
}
