"use client";

import { useEffect, useState } from "react";
import { LogOut, Clock, CircleDot } from "lucide-react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { useStore } from "@/store/useStore";
import { formatDate } from "@/lib/utils";
import type { SchedulerStatus } from "@/types";

const ROLE_COLOR: Record<string, string> = {
  admin: "#c6f24e", steward: "#5b9bff", viewer: "#8b97a8",
};

export function TopBar({ title }: { title: string }) {
  const router = useRouter();
  const user = useStore((s) => s.user);
  const logout = useStore((s) => s.logout);
  const [sched, setSched] = useState<SchedulerStatus | null>(null);

  useEffect(() => {
    api.schedulerStatus().then(setSched).catch(() => setSched(null));
  }, []);

  function doLogout() {
    logout();
    router.push("/login");
  }

  return (
    <header className="sticky top-0 z-20 flex h-16 items-center justify-between border-b border-line bg-ink/80 px-7 backdrop-blur">
      <h1 className="text-lg font-semibold tracking-tight text-bright">{title}</h1>

      <div className="flex items-center gap-5">
        <div className="hidden items-center gap-2 font-mono text-[11px] text-muted md:flex">
          <CircleDot
            size={12}
            className={sched?.running ? "text-healthy" : "text-muted"}
          />
          {sched?.running ? "scheduler live" : "scheduler idle"}
          {sched?.next_run && (
            <span className="flex items-center gap-1 text-soft">
              <Clock size={11} /> next {formatDate(sched.next_run)}
            </span>
          )}
        </div>

        {user && (
          <div className="flex items-center gap-3">
            <div className="text-right">
              <div className="text-sm font-medium text-bright">{user.username}</div>
              <div
                className="font-mono text-[10px] uppercase tracking-wider"
                style={{ color: ROLE_COLOR[user.role] }}
              >
                {user.role}
              </div>
            </div>
            <button
              onClick={doLogout}
              className="flex h-9 w-9 items-center justify-center rounded-lg border border-line-bright text-muted transition-colors hover:border-p1 hover:text-p1"
              title="Sign out"
            >
              <LogOut size={16} />
            </button>
          </div>
        )}
      </div>
    </header>
  );
}
