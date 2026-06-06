"use client";

import { useEffect, useState } from "react";
import { usePathname, useRouter } from "next/navigation";
import { Sidebar } from "@/components/layout/Sidebar";
import { TopBar } from "@/components/layout/TopBar";
import { useStore } from "@/store/useStore";
import { Spinner } from "@/components/ui/Spinner";

const TITLES: Record<string, string> = {
  dashboard: "Dashboard",
  catalog: "Data Catalog",
  rules: "Quality Rules",
  drift: "Drift Detection",
  lineage: "Data Lineage",
  incidents: "Incidents",
  reports: "Reports",
  audit: "Audit Log",
};

export default function AppLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const router = useRouter();
  const pathname = usePathname();
  const token = useStore((s) => s.accessToken);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    if (!token) {
      router.replace("/login");
    } else {
      setReady(true);
    }
  }, [token, router]);

  if (!ready) {
    return (
      <div className="flex min-h-screen items-center justify-center text-muted">
        <Spinner size={22} />
      </div>
    );
  }

  const segment = pathname.split("/")[1] ?? "dashboard";
  const title = TITLES[segment] ?? "DataVault";

  return (
    <div className="min-h-screen">
      <Sidebar />
      <div className="pl-[220px]">
        <TopBar title={title} />
        <main className="px-7 py-7">{children}</main>
      </div>
    </div>
  );
}
