"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { ShieldCheck, Database, ArrowRight } from "lucide-react";
import { api, apiErrorMessage } from "@/lib/api";
import { useStore } from "@/store/useStore";
import { Spinner } from "@/components/ui/Spinner";

export default function LoginPage() {
  const router = useRouter();
  const setAuth = useStore((s) => s.setAuth);
  const pushToast = useStore((s) => s.pushToast);
  const [username, setUsername] = useState("admin");
  const [password, setPassword] = useState("admin");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function submit() {
    setLoading(true);
    setError("");
    try {
      const data = await api.login(username, password);
      setAuth(data.access, data.refresh, data.user);
      pushToast(`Signed in as ${data.user.username}`, "success");
      router.push("/dashboard");
    } catch (err) {
      setError(apiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="relative flex min-h-screen items-center justify-center overflow-hidden px-4">
      <div
        className="pointer-events-none absolute -top-40 left-1/2 h-[520px] w-[820px] -translate-x-1/2 rounded-full opacity-30 blur-[120px]"
        style={{ background: "radial-gradient(circle, #c6f24e 0%, transparent 70%)" }}
      />
      <div className="relative w-full max-w-[420px] animate-fade-up">
        <div className="mb-7 flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-signal text-ink">
            <Database size={22} />
          </div>
          <div>
            <div className="font-mono text-lg font-bold tracking-tight text-bright">
              DataVault
            </div>
            <div className="font-mono text-[11px] uppercase tracking-[0.18em] text-muted">
              Observability Console
            </div>
          </div>
        </div>

        <div className="card p-7">
          <h1 className="text-xl font-semibold text-bright">Sign in</h1>
          <p className="mt-1 text-sm text-soft">
            Access the data quality control plane.
          </p>

          <div className="mt-6 space-y-4">
            <div>
              <label className="mb-1.5 block font-mono text-[11px] uppercase tracking-wider text-muted">
                Username
              </label>
              <input
                className="input"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && submit()}
              />
            </div>
            <div>
              <label className="mb-1.5 block font-mono text-[11px] uppercase tracking-wider text-muted">
                Password
              </label>
              <input
                className="input"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && submit()}
              />
            </div>

            {error && (
              <div className="rounded-lg border border-p1/40 bg-p1/10 px-3 py-2 text-sm text-p1">
                {error}
              </div>
            )}

            <button className="btn btn-primary w-full" disabled={loading} onClick={submit}>
              {loading ? <Spinner /> : <>Enter console <ArrowRight size={16} /></>}
            </button>
          </div>

          <div className="mt-5 flex items-center gap-2 rounded-lg border border-line bg-ink/60 px-3 py-2.5 text-xs text-muted">
            <ShieldCheck size={14} className="text-signal" />
            Demo accounts — admin/admin · steward/steward · viewer/viewer
          </div>
        </div>
      </div>
    </div>
  );
}
