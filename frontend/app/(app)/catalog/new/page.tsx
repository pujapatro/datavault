"use client";

import Link from "next/link";
import { ArrowLeft } from "lucide-react";
import { Card } from "@/components/ui/Card";
import { ConnectorForm } from "@/components/catalog/ConnectorForm";

export default function NewDatasetPage() {
  return (
    <div className="mx-auto max-w-3xl space-y-5">
      <Link href="/catalog" className="inline-flex items-center gap-2 text-sm text-muted hover:text-bright">
        <ArrowLeft size={15} /> Back to catalog
      </Link>
      <div>
        <h2 className="text-xl font-semibold text-bright">Register a dataset</h2>
        <p className="mt-1 text-sm text-soft">
          Connect a source. DataVault will profile it, evaluate quality rules,
          and start monitoring for drift and schema changes.
        </p>
      </div>
      <Card className="p-6">
        <ConnectorForm />
      </Card>
    </div>
  );
}

// minor update 1573
