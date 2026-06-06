"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { Plus, Search } from "lucide-react";
import { api } from "@/lib/api";
import { DatasetCard } from "@/components/catalog/DatasetCard";
import { EmptyState } from "@/components/ui/EmptyState";
import { Spinner } from "@/components/ui/Spinner";
import type { DataSource } from "@/types";

export default function CatalogPage() {
  const [datasources, setDatasources] = useState<DataSource[]>([]);
  const [loading, setLoading] = useState(true);
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState("all");

  useEffect(() => {
    api.datasources().then(setDatasources).finally(() => setLoading(false));
  }, []);

  const connectors = useMemo(
    () => ["all", ...Array.from(new Set(datasources.map((d) => d.connector_type)))],
    [datasources]
  );

  const filtered = datasources.filter((d) => {
    const matchesQuery = d.name.toLowerCase().includes(query.toLowerCase());
    const matchesFilter = filter === "all" || d.connector_type === filter;
    return matchesQuery && matchesFilter;
  });

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-3">
          <div className="relative">
            <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-muted" />
            <input
              className="input !w-64 !pl-9"
              placeholder="Search datasets…"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            />
          </div>
          <div className="flex gap-1.5">
            {connectors.map((c) => (
              <button
                key={c}
                onClick={() => setFilter(c)}
                className={`rounded-lg border px-3 py-1.5 font-mono text-xs uppercase tracking-wider transition-colors ${
                  filter === c
                    ? "border-signal bg-signal/10 text-signal"
                    : "border-line-bright text-muted hover:text-soft"
                }`}
              >
                {c}
              </button>
            ))}
          </div>
        </div>
        <Link href="/catalog/new" className="btn btn-primary">
          <Plus size={16} /> Register dataset
        </Link>
      </div>

      {loading ? (
        <div className="flex h-64 items-center justify-center text-muted">
          <Spinner size={22} />
        </div>
      ) : filtered.length === 0 ? (
        <div className="card">
          <EmptyState
            title="No datasets match"
            hint="Try a different filter, or register a new source."
          />
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {filtered.map((d) => (
            <DatasetCard key={d.id} ds={d} />
          ))}
        </div>
      )}
    </div>
  );
}
