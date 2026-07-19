"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { ProgressEntrySchema, type ProgressEntry } from "@vitalos/shared-types";
import { useCallback, useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { useRequireAuth } from "@/hooks/use-require-auth";
import { apiFetch } from "@/lib/api";

function optionalNumber(value: string): number | undefined {
  if (value === "" || value == null) return undefined;
  const n = Number(value);
  return Number.isNaN(n) ? undefined : n;
}

type TrendPoint = {
  entry_date: string;
  value: number;
};

type ProgressSummary = {
  weight_series: TrendPoint[];
  calorie_series: TrendPoint[];
};

type BackendEntry = {
  entry_date?: string;
  metric_type: string;
  value: number;
  unit: string;
  notes?: string | null;
};

const METRIC_MAP: Array<{
  field: keyof ProgressEntry;
  metric_type: string;
  unit: string;
}> = [
  { field: "weight_kg", metric_type: "weight", unit: "kg" },
  { field: "body_fat_pct", metric_type: "body_fat", unit: "%" },
  { field: "chest_cm", metric_type: "chest", unit: "cm" },
  { field: "waist_cm", metric_type: "waist", unit: "cm" },
  { field: "hips_cm", metric_type: "hips", unit: "cm" },
  { field: "sleep_hours", metric_type: "sleep", unit: "h" },
  { field: "recovery_score", metric_type: "recovery", unit: "score" },
];

export default function ProgressPage() {
  const { loading } = useRequireAuth();
  const [summary, setSummary] = useState<ProgressSummary | null>(null);
  const [loadingSummary, setLoadingSummary] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    reset,
    formState: { isSubmitting, errors },
  } = useForm<ProgressEntry>({
    resolver: zodResolver(ProgressEntrySchema),
  });

  const loadSummary = useCallback(async () => {
    setLoadingSummary(true);
    setError(null);
    try {
      const data = await apiFetch<ProgressSummary>("/api/v1/progress/summary?days=90");
      setSummary(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load progress");
    } finally {
      setLoadingSummary(false);
    }
  }, []);

  useEffect(() => {
    if (!loading) void loadSummary();
  }, [loading, loadSummary]);

  const onSubmit = handleSubmit(async (values) => {
    setError(null);
    setSuccess(null);
    const entries: BackendEntry[] = METRIC_MAP.filter(
      (m) => values[m.field] != null && values[m.field] !== undefined,
    ).map((m) => ({
      metric_type: m.metric_type,
      value: values[m.field] as number,
      unit: m.unit,
      notes: values.notes ?? null,
    }));

    if (entries.length === 0) {
      setError("Enter at least one metric to log.");
      return;
    }

    try {
      for (const entry of entries) {
        await apiFetch("/api/v1/progress", {
          method: "POST",
          body: JSON.stringify(entry),
        });
      }
      setSuccess("Progress logged.");
      reset();
      await loadSummary();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to log progress");
    }
  });

  const chartData =
    summary?.weight_series.map((p) => ({
      date: p.entry_date,
      weight: p.value,
    })) ?? [];

  if (loading) {
    return <p className="text-muted-foreground">Loading…</p>;
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="font-display text-3xl">Progress</h1>
        <p className="text-muted-foreground">
          Log metrics and track weight over time.
        </p>
      </div>

      {error && <p className="text-sm text-destructive">{error}</p>}
      {success && <p className="text-sm text-primary">{success}</p>}

      <section className="space-y-4 rounded-lg border border-border bg-card/60 p-5">
        <h2 className="font-medium">Weight trend</h2>
        {loadingSummary ? (
          <p className="text-sm text-muted-foreground">Loading chart…</p>
        ) : chartData.length === 0 ? (
          <p className="text-sm text-muted-foreground">
            No weight entries yet. Log your weight below.
          </p>
        ) : (
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" className="stroke-border" />
                <XAxis
                  dataKey="date"
                  tick={{ fontSize: 12 }}
                  tickFormatter={(v: string) => v.slice(5)}
                />
                <YAxis tick={{ fontSize: 12 }} unit=" kg" />
                <Tooltip
                  formatter={(value: number) => [`${value} kg`, "Weight"]}
                  labelFormatter={(label) => `Date: ${label}`}
                />
                <Line
                  type="monotone"
                  dataKey="weight"
                  stroke="hsl(158 64% 32%)"
                  strokeWidth={2}
                  dot={{ r: 3 }}
                  activeDot={{ r: 5 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        )}
      </section>

      <section className="space-y-4 rounded-lg border border-border bg-card/60 p-5">
        <h2 className="font-medium">Log entry</h2>
        <form onSubmit={onSubmit} className="space-y-4" noValidate>
          <div className="grid gap-4 sm:grid-cols-2">
            <div className="space-y-2">
              <Label htmlFor="weight_kg">Weight (kg)</Label>
              <Input
                id="weight_kg"
                type="number"
                step="0.1"
                {...register("weight_kg", { setValueAs: optionalNumber })}
              />
              {errors.weight_kg && (
                <p className="text-sm text-destructive">{errors.weight_kg.message}</p>
              )}
            </div>
            <div className="space-y-2">
              <Label htmlFor="body_fat_pct">Body fat (%)</Label>
              <Input
                id="body_fat_pct"
                type="number"
                step="0.1"
                {...register("body_fat_pct", { setValueAs: optionalNumber })}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="chest_cm">Chest (cm)</Label>
              <Input
                id="chest_cm"
                type="number"
                step="0.1"
                {...register("chest_cm", { setValueAs: optionalNumber })}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="waist_cm">Waist (cm)</Label>
              <Input
                id="waist_cm"
                type="number"
                step="0.1"
                {...register("waist_cm", { setValueAs: optionalNumber })}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="hips_cm">Hips (cm)</Label>
              <Input
                id="hips_cm"
                type="number"
                step="0.1"
                {...register("hips_cm", { setValueAs: optionalNumber })}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="sleep_hours">Sleep (hours)</Label>
              <Input
                id="sleep_hours"
                type="number"
                step="0.5"
                {...register("sleep_hours", { setValueAs: optionalNumber })}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="recovery_score">Recovery score (0–100)</Label>
              <Input
                id="recovery_score"
                type="number"
                min={0}
                max={100}
                {...register("recovery_score", { setValueAs: optionalNumber })}
              />
            </div>
          </div>
          <div className="space-y-2">
            <Label htmlFor="notes">Notes</Label>
            <Textarea id="notes" {...register("notes")} />
          </div>
          <Button type="submit" disabled={isSubmitting}>
            {isSubmitting ? "Saving…" : "Log progress"}
          </Button>
        </form>
      </section>
    </div>
  );
}
