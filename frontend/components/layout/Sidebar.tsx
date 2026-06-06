"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard, Database, ShieldAlert, Activity, GitBranch,
  Siren, FileText, ScrollText, Cpu,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { ThemeToggle } from "@/components/ThemeToggle";

const NAV = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/catalog", label: "Catalog", icon: Database },
  { href: "/rules", label: "Rules", icon: ShieldAlert },
  { href: "/drift", label: "Drift", icon: Activity },
  { href: "/lineage", label: "Lineage", icon: GitBranch },
  { href: "/incidents", label: "Incidents", icon: Siren },
  { href: "/reports", label: "Reports", icon: FileText },
  { href: "/audit", label: "Audit", icon: ScrollText },
];

export function Sidebar() {
  const pathname = usePathname();
  return (
    <aside className="fixed inset-y-0 left-0 z-30 flex w-[220px] flex-col border-r border-line bg-surface/70 backdrop-blur">
      <div className="flex items-center gap-2.5 px-5 py-5">
        <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-signal text-ink">
          <Cpu size={18} />
        </div>
        <div>
          <div className="font-mono text-sm font-bold tracking-tight text-bright">
            DataVault
          </div>
          <div className="font-mono text-[9px] uppercase tracking-[0.18em] text-muted">
            DQ · Observability
          </div>
        </div>
      </div>

      <nav className="flex-1 space-y-1 px-3 py-2">
        {NAV.map(({ href, label, icon: Icon }) => {
          const active = pathname === href || pathname.startsWith(`${href}/`);
          return (
            <Link
              key={href}
              href={href}
              className={cn(
                "group flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm transition-colors",
                active
                  ? "bg-surface-2 text-bright"
                  : "text-soft hover:bg-surface-2/60 hover:text-bright"
              )}
            >
              <Icon
                size={17}
                className={cn(active ? "text-signal" : "text-muted group-hover:text-soft")}
              />
              {label}
              {active && (
                <span className="ml-auto h-1.5 w-1.5 rounded-full bg-signal" />
              )}
            </Link>
          );
        })}
      </nav>

      <div className="border-t border-line px-3 py-4 space-y-4">
        <ThemeToggle />
        <div className="px-2 font-mono text-[10px] leading-relaxed text-muted">
          v1.0 · self-hosted
          <br />
          <span className="text-signal-dim">₹0 infra cost</span>
        </div>
      </div>
    </aside>
  );
}
