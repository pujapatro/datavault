"use client";

import {
  Area, AreaChart, Line, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import type { DriftForecast } from "@/types";

export function ForecastChart({ forecasts }: { forecasts: DriftForecast[] }) {
  const data = [...forecasts]
    .sort((a, b) => a.forecast_date.localeCompare(b.forecast_date))
    .map((f) => ({
      date: f.forecast_date.slice(5),
      predicted: Number(f.predicted_value.toFixed(4)),
      lower: Number(f.lower_bound.toFixed(4)),
      upper: Number(f.upper_bound.toFixed(4)),
      band: Number((f.upper_bound - f.lower_bound).toFixed(4)),
    }));

  if (data.length === 0) {
    return (
      <div className="flex h-[220px] items-center justify-center font-mono text-sm text-muted">
        no forecast yet — needs historical runs
      </div>
    );
  }

  return (
    <ResponsiveContainer width="100%" height={240}>
      <AreaChart data={data} margin={{ top: 16, right: 16, bottom: 0, left: 0 }}>
        <defs>
          <linearGradient id="band" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#5b9bff" stopOpacity={0.25} />
            <stop offset="100%" stopColor="#5b9bff" stopOpacity={0} />
          </linearGradient>
        </defs>
        <XAxis dataKey="date" stroke="#8b97a8" fontSize={11} tickLine={false} axisLine={{ stroke: "#222b39" }} />
        <YAxis stroke="#8b97a8" fontSize={11} tickLine={false} axisLine={false} />
        <Tooltip
          contentStyle={{ background: "#11161f", border: "1px solid #2e3a4d", borderRadius: 10, fontSize: 12 }}
          labelStyle={{ color: "#d8e0ec" }}
        />
        <Area type="monotone" dataKey="upper" stroke="none" fill="url(#band)" />
        <Area type="monotone" dataKey="lower" stroke="none" fill="#0a0e14" />
        <Line type="monotone" dataKey="predicted" stroke="#c6f24e" strokeWidth={2} dot={{ r: 2.5, fill: "#c6f24e" }} />
      </AreaChart>
    </ResponsiveContainer>
  );
}
