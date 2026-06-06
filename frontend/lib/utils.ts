import { clsx, type ClassValue } from "clsx";
import type { DriftStatus, IncidentSeverity, Severity } from "@/types";

export function cn(...inputs: ClassValue[]): string {
  return clsx(inputs);
}

export function formatDate(value: string | null): string {
  if (!value) return "—";
  const d = new Date(value);
  return d.toLocaleString(undefined, {
    month: "short", day: "numeric", hour: "2-digit", minute: "2-digit",
  });
}

export function relativeTime(value: string | null): string {
  if (!value) return "—";
  const diff = Date.now() - new Date(value).getTime();
  const mins = Math.round(diff / 60000);
  if (mins < 1) return "just now";
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.round(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  return `${Math.round(hrs / 24)}d ago`;
}

export function timeUntil(value: string | null): { label: string; overdue: boolean } {
  if (!value) return { label: "—", overdue: false };
  const diff = new Date(value).getTime() - Date.now();
  const overdue = diff < 0;
  const mins = Math.round(Math.abs(diff) / 60000);
  const hrs = Math.floor(mins / 60);
  const rem = mins % 60;
  const label = hrs > 0 ? `${hrs}h ${rem}m` : `${mins}m`;
  return { label: overdue ? `${label} overdue` : `${label} left`, overdue };
}

export function scoreColor(score: number | null): string {
  if (score === null) return "#8b97a8";
  if (score >= 85) return "#4ade80";
  if (score >= 70) return "#ffd34e";
  if (score >= 50) return "#ff9f43";
  return "#ff5b5b";
}

export const SEVERITY_COLOR: Record<IncidentSeverity, string> = {
  p1: "#ff5b5b", p2: "#ff9f43", p3: "#ffd34e", p4: "#5b9bff",
};

export const RULE_SEVERITY_COLOR: Record<Severity, string> = {
  critical: "#ff5b5b", high: "#ff9f43", medium: "#ffd34e", low: "#5b9bff",
};

export const DRIFT_COLOR: Record<DriftStatus, string> = {
  none: "#4ade80", warning: "#ffd34e", significant: "#ff9f43", critical: "#ff5b5b",
};

export function pct(value: number | null, digits = 1): string {
  if (value === null || value === undefined) return "—";
  return `${(value * 100).toFixed(digits)}%`;
}

export function num(value: number | null, digits = 2): string {
  if (value === null || value === undefined) return "—";
  return Number(value).toLocaleString(undefined, { maximumFractionDigits: digits });
}
