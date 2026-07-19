"use client";

import type { Exercise, ProgramGenerate } from "@vitalos/shared-types";
import { useCallback, useState } from "react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select } from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { useRequireAuth } from "@/hooks/use-require-auth";
import { apiFetch } from "@/lib/api";

type ExerciseSearchResponse = {
  items: Exercise[];
  total: number;
  limit: number;
  offset: number;
};

type WorkoutProgram = {
  id: string;
  name: string;
  goal: string;
  location: string;
  days_per_week: number;
  duration_minutes: number;
  week_number: number;
  plan: Record<string, unknown>;
};

type WorkoutLogPublic = {
  id: string;
  exercise_id: string;
  volume: number;
  performed_at: string;
};

export default function WorkoutsPage() {
  const { loading } = useRequireAuth();
  const [query, setQuery] = useState("");
  const [exercises, setExercises] = useState<Exercise[]>([]);
  const [searching, setSearching] = useState(false);
  const [programs, setPrograms] = useState<WorkoutProgram[]>([]);
  const [loadingPrograms, setLoadingPrograms] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const [genGoal, setGenGoal] = useState<ProgramGenerate["goal"]>("hypertrophy");
  const [genLocation, setGenLocation] = useState<ProgramGenerate["location"]>("gym");
  const [genDays, setGenDays] = useState(3);
  const [genDuration, setGenDuration] = useState(45);

  const [logExerciseId, setLogExerciseId] = useState("");
  const [logReps, setLogReps] = useState(10);
  const [logWeight, setLogWeight] = useState(0);
  const [logNotes, setLogNotes] = useState("");
  const [logging, setLogging] = useState(false);

  const searchExercises = useCallback(async () => {
    setSearching(true);
    setError(null);
    try {
      const params = new URLSearchParams({ limit: "20" });
      if (query.trim()) params.set("q", query.trim());
      const data = await apiFetch<ExerciseSearchResponse>(
        `/api/v1/exercises?${params}`,
      );
      setExercises(data.items);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Search failed");
    } finally {
      setSearching(false);
    }
  }, [query]);

  const loadPrograms = useCallback(async () => {
    setLoadingPrograms(true);
    setError(null);
    try {
      const data = await apiFetch<WorkoutProgram[]>("/api/v1/workouts/programs");
      setPrograms(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load programs");
    } finally {
      setLoadingPrograms(false);
    }
  }, []);

  const generateProgram = async () => {
    setGenerating(true);
    setError(null);
    setSuccess(null);
    try {
      const payload: ProgramGenerate = {
        goal: genGoal,
        location: genLocation,
        days_per_week: genDays,
        duration_minutes: genDuration,
        equipment: [],
      };
      await apiFetch<WorkoutProgram>("/api/v1/workouts/programs/generate", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      setSuccess("Program generated.");
      await loadPrograms();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Generation failed");
    } finally {
      setGenerating(false);
    }
  };

  const submitLog = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!logExerciseId.trim()) {
      setError("Exercise ID is required to log a workout.");
      return;
    }
    setLogging(true);
    setError(null);
    setSuccess(null);
    try {
      const result = await apiFetch<WorkoutLogPublic>("/api/v1/workouts/logs", {
        method: "POST",
        body: JSON.stringify({
          exercise_id: logExerciseId.trim(),
          sets: [{ reps: logReps, weight_kg: logWeight || null }],
          notes: logNotes || null,
        }),
      });
      setSuccess(`Logged workout (volume: ${result.volume.toFixed(0)}).`);
      setLogNotes("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Log failed");
    } finally {
      setLogging(false);
    }
  };

  if (loading) {
    return <p className="text-muted-foreground">Loading…</p>;
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="font-display text-3xl">Workouts</h1>
        <p className="text-muted-foreground">
          Search exercises, generate programs, and log sessions.
        </p>
      </div>

      {error && <p className="text-sm text-destructive">{error}</p>}
      {success && <p className="text-sm text-primary">{success}</p>}

      <section className="space-y-4 rounded-lg border border-border bg-card/60 p-5">
        <h2 className="font-medium">Exercise search</h2>
        <div className="flex gap-2">
          <Input
            aria-label="Search exercises"
            placeholder="e.g. squat, bench press"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && searchExercises()}
          />
          <Button type="button" onClick={searchExercises} disabled={searching}>
            {searching ? "Searching…" : "Search"}
          </Button>
        </div>
        {exercises.length > 0 && (
          <ul className="divide-y divide-border text-sm">
            {exercises.map((ex) => (
              <li key={ex.id} className="flex flex-col gap-1 py-3">
                <span className="font-medium">{ex.name}</span>
                <span className="text-muted-foreground">
                  {ex.primary_muscles.join(", ")}
                  {ex.equipment ? ` · ${ex.equipment}` : ""}
                </span>
                <button
                  type="button"
                  className="w-fit text-left text-xs text-primary underline"
                  onClick={() => setLogExerciseId(ex.id)}
                >
                  Use for log
                </button>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="space-y-4 rounded-lg border border-border bg-card/60 p-5">
        <h2 className="font-medium">Generate program</h2>
        <div className="grid gap-4 sm:grid-cols-2">
          <div className="space-y-2">
            <Label htmlFor="gen-goal">Goal</Label>
            <Select
              id="gen-goal"
              value={genGoal}
              onChange={(e) => setGenGoal(e.target.value as ProgramGenerate["goal"])}
            >
              <option value="strength">Strength</option>
              <option value="hypertrophy">Hypertrophy</option>
              <option value="fat_loss">Fat loss</option>
              <option value="muscle_gain">Muscle gain</option>
              <option value="endurance">Endurance</option>
            </Select>
          </div>
          <div className="space-y-2">
            <Label htmlFor="gen-location">Location</Label>
            <Select
              id="gen-location"
              value={genLocation}
              onChange={(e) =>
                setGenLocation(e.target.value as ProgramGenerate["location"])
              }
            >
              <option value="gym">Gym</option>
              <option value="home">Home</option>
            </Select>
          </div>
          <div className="space-y-2">
            <Label htmlFor="gen-days">Days per week</Label>
            <Input
              id="gen-days"
              type="number"
              min={2}
              max={6}
              value={genDays}
              onChange={(e) => setGenDays(Number(e.target.value))}
            />
          </div>
          <div className="space-y-2">
            <Label htmlFor="gen-duration">Duration (min)</Label>
            <Input
              id="gen-duration"
              type="number"
              min={30}
              max={120}
              value={genDuration}
              onChange={(e) => setGenDuration(Number(e.target.value))}
            />
          </div>
        </div>
        <div className="flex gap-2">
          <Button type="button" onClick={generateProgram} disabled={generating}>
            {generating ? "Generating…" : "Generate program"}
          </Button>
          <Button type="button" variant="outline" onClick={loadPrograms} disabled={loadingPrograms}>
            {loadingPrograms ? "Loading…" : "Refresh programs"}
          </Button>
        </div>
      </section>

      <section className="space-y-4 rounded-lg border border-border bg-card/60 p-5">
        <h2 className="font-medium">Your programs</h2>
        {programs.length === 0 ? (
          <p className="text-sm text-muted-foreground">
            No programs yet. Generate one above.
          </p>
        ) : (
          <ul className="space-y-3 text-sm">
            {programs.map((p) => (
              <li key={p.id} className="rounded-md border border-border p-3">
                <p className="font-medium">{p.name}</p>
                <p className="text-muted-foreground">
                  {p.goal} · {p.location} · {p.days_per_week}d/wk · week {p.week_number}
                </p>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="space-y-4 rounded-lg border border-border bg-card/60 p-5">
        <h2 className="font-medium">Log workout</h2>
        <form onSubmit={submitLog} className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="log-exercise-id">Exercise ID</Label>
            <Input
              id="log-exercise-id"
              value={logExerciseId}
              onChange={(e) => setLogExerciseId(e.target.value)}
              placeholder="Select from search or paste UUID"
            />
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <div className="space-y-2">
              <Label htmlFor="log-reps">Reps</Label>
              <Input
                id="log-reps"
                type="number"
                min={1}
                value={logReps}
                onChange={(e) => setLogReps(Number(e.target.value))}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="log-weight">Weight (kg)</Label>
              <Input
                id="log-weight"
                type="number"
                min={0}
                step="0.5"
                value={logWeight}
                onChange={(e) => setLogWeight(Number(e.target.value))}
              />
            </div>
          </div>
          <div className="space-y-2">
            <Label htmlFor="log-notes">Notes</Label>
            <Textarea
              id="log-notes"
              value={logNotes}
              onChange={(e) => setLogNotes(e.target.value)}
            />
          </div>
          <Button type="submit" disabled={logging}>
            {logging ? "Saving…" : "Log set"}
          </Button>
        </form>
      </section>
    </div>
  );
}
