"use client";

import { useEffect, useMemo, useState } from "react";
import { api } from "@/lib/api";
import { Card, CardHeader } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { EmptyState } from "@/components/ui/EmptyState";
import { Spinner } from "@/components/ui/Spinner";
import { DatasetPicker } from "@/components/ui/DatasetPicker";
import { DriftChart } from "@/components/drift/DriftChart";
import { ForecastChart } from "@/components/drift/ForecastChart";
import { DRIFT_COLOR, num } from "@/lib/utils";
import type { DataSource, DriftForecast, DriftResult } from "@/types";

export default function DriftPage() {
  const [datasources, setDatasources] = useState<DataSource[]>([]);
  const [selected, setSelected] = useState<number | null>(null);
  const [drift, setDrift] = useState<DriftResult[]>([]);
  const [forecasts, setForecasts] = useState<DriftForecast[]>([]);
  const [forecastColumn, setForecastColumn] = useState<string | null>(null);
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
    Promise.all([api.drift(selected), api.driftForecast(selected)]).then(
      ([d, f]) => {
        setDrift(d);
        setForecasts(f);
        setForecastColumn(f.length ? f[0].column_name : null);
      }
    );
  }, [selected]);

  const forecastColumns = useMemo(
    () => Array.from(new Set(forecasts.map((f) => f.column_name))),
    [forecasts]
  );
  const shownForecast = forecasts.filter((f) => f.column_name === forecastColumn);
  const willBreach = forecasts.some((f) => f.will_breach_threshold);

  if (loading) {
    return <div className="flex h-64 items-center justify-center text-muted"><Spinner size={22} /></div>;
  }

  return (
    <div className="space-y-6">
      <DatasetPicker datasources={datasources} value={selected} onChange={setSelected} />

      <Card>
        <CardHeader
          title="Distribution drift (PSI by column)"
          subtitle="KS-test + PSI vs the previous profiling run"
        />
        <div className="p-5">
          <DriftChart drift={drift} />
        </div>
      </Card>

      <Card>
        <CardHeader
          title="Predictive forecast"
          subtitle="Projected null-rate trend (Prophet, with linear fallback)"
          action={
            willBreach ? <Badge color="#ff5b5b">breach predicted</Badge>
            : <Badge color="#4ade80">stable</Badge>
          }
        />
        {forecastColumns.length > 1 && (
          <div className="flex flex-wrap gap-1.5 px-5 pt-4">
            {forecastColumns.map((c) => (
              <button
                key={c}
                onClick={() => setForecastColumn(c)}
                className={`rounded-md border px-2.5 py-1 font-mono text-[11px] transition-colors ${
                  forecastColumn === c
                    ? "border-signal text-signal"
                    : "border-line-bright text-muted hover:text-soft"
                }`}
              >
                {c}
              </button>
            ))}
          </div>
        )}
        <div className="p-5">
          <ForecastChart forecasts={shownForecast} />
        </div>
      </Card>

      <Card>
        <CardHeader title="Drift detail" subtitle="Per-column statistics" />
        {drift.length === 0 ? (
          <EmptyState title="No drift records" hint="Run the pipeline at least twice to compare distributions." />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-line text-left font-mono text-[11px] uppercase tracking-wider text-muted">
                  <th className="px-5 py-3 font-medium">Column</th>
                  <th className="px-5 py-3 font-medium">PSI</th>
                  <th className="px-5 py-3 font-medium">KS p-value</th>
                  <th className="px-5 py-3 font-medium">Status</th>
                </tr>
              </thead>
              <tbody>
                {drift.slice(0, 30).map((d) => (
                  <tr key={d.id} className="border-b border-line/60">
                    <td className="px-5 py-3 font-mono text-bright">{d.column_name}</td>
                    <td className="px-5 py-3 text-soft">{num(d.psi_score, 3)}</td>
                    <td className="px-5 py-3 text-soft">{num(d.ks_pvalue, 4)}</td>
                    <td className="px-5 py-3">
                      <Badge color={DRIFT_COLOR[d.drift_status]}>{d.drift_status}</Badge>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </div>
  );
}
