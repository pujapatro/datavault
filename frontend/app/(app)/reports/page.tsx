"use client";

import { useEffect, useState } from "react";
import { FileText, Download, FilePlus2 } from "lucide-react";
import { api, apiErrorMessage } from "@/lib/api";
import { useStore } from "@/store/useStore";
import { Card, CardHeader } from "@/components/ui/Card";
import { EmptyState } from "@/components/ui/EmptyState";
import { Spinner } from "@/components/ui/Spinner";
import type { ReportItem } from "@/types";

export default function ReportsPage() {
  const pushToast = useStore((s) => s.pushToast);
  const [history, setHistory] = useState<ReportItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [days, setDays] = useState(7);

  function refresh() {
    api.reportHistory().then(setHistory).catch(() => setHistory([]));
  }
  useEffect(() => {
    api.reportHistory().then(setHistory).catch(() => setHistory([])).finally(() => setLoading(false));
  }, []);

  async function generate() {
    setGenerating(true);
    try {
      await api.generateReport(days);
      pushToast("Weekly report generated", "success");
      refresh();
    } catch (err) {
      pushToast(apiErrorMessage(err), "error");
    } finally {
      setGenerating(false);
    }
  }

  async function download(filename: string) {
    try {
      const blob = await api.downloadReport(filename);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = filename;
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      pushToast(apiErrorMessage(err), "error");
    }
  }

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader
          title="Generate report"
          subtitle="Produces a PDF summary (WeasyPrint, with ReportLab fallback)"
        />
        <div className="flex flex-wrap items-end gap-4 px-5 py-5">
          <div>
            <label className="mb-1.5 block font-mono text-[11px] uppercase tracking-wider text-muted">
              Window (days)
            </label>
            <select className="input !w-32" value={days} onChange={(e) => setDays(Number(e.target.value))}>
              <option value={7}>7 days</option>
              <option value={14}>14 days</option>
              <option value={30}>30 days</option>
            </select>
          </div>
          <button className="btn btn-primary" disabled={generating} onClick={generate}>
            {generating ? <Spinner size={14} /> : <FilePlus2 size={16} />}
            Generate PDF
          </button>
        </div>
      </Card>

      <Card>
        <CardHeader title="Report history" subtitle={`${history.length} reports`} />
        {loading ? (
          <div className="flex h-32 items-center justify-center text-muted"><Spinner size={20} /></div>
        ) : history.length === 0 ? (
          <EmptyState title="No reports yet" hint="Generate your first weekly report above." />
        ) : (
          <ul className="divide-y divide-line">
            {history.map((r) => (
              <li key={r.filename} className="flex items-center justify-between px-5 py-3.5">
                <div className="flex items-center gap-3">
                  <FileText size={17} className="text-signal" />
                  <div>
                    <div className="font-mono text-sm text-bright">{r.filename}</div>
                    <div className="font-mono text-[11px] text-muted">{r.size_kb} KB</div>
                  </div>
                </div>
                <button className="btn btn-ghost !py-1.5 !text-xs" onClick={() => download(r.filename)}>
                  <Download size={14} /> Download
                </button>
              </li>
            ))}
          </ul>
        )}
      </Card>
    </div>
  );
}

// minor update 5809
