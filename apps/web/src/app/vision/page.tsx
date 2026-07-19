"use client";

import { useState } from "react";

import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { useRequireAuth } from "@/hooks/use-require-auth";
import { apiFetch } from "@/lib/api";

type VisionResponse = {
  pose: {
    status?: string;
    feedback?: string[];
    score?: number;
  };
  reps?: {
    reps?: number;
    phases?: string[];
    method?: string;
  } | null;
  video?: Record<string, unknown> | null;
};

const DEMO_LANDMARKS = [
  { name: "left_shoulder", x: 0.35, y: 0.32 },
  { name: "right_shoulder", x: 0.65, y: 0.32 },
  { name: "left_elbow", x: 0.28, y: 0.48 },
  { name: "right_elbow", x: 0.72, y: 0.48 },
  { name: "left_wrist", x: 0.22, y: 0.62 },
  { name: "right_wrist", x: 0.78, y: 0.62 },
  { name: "left_hip", x: 0.4, y: 0.58 },
  { name: "right_hip", x: 0.6, y: 0.58 },
  { name: "left_knee", x: 0.38, y: 0.78 },
  { name: "right_knee", x: 0.62, y: 0.78 },
];

export default function VisionPage() {
  const { loading } = useRequireAuth();
  const [landmarksJson, setLandmarksJson] = useState("");
  const [result, setResult] = useState<VisionResponse | null>(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const analyze = async (landmarks: Array<Record<string, number | string>>) => {
    setAnalyzing(true);
    setError(null);
    setResult(null);
    try {
      const data = await apiFetch<VisionResponse>("/api/v1/vision/analyze", {
        method: "POST",
        body: JSON.stringify({
          landmarks,
          angles_sequence: [90, 95, 100, 105, 110],
          video_metadata: { duration_seconds: 12, fps: 30 },
        }),
      });
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Analysis failed");
    } finally {
      setAnalyzing(false);
    }
  };

  const runDemo = () => {
    setLandmarksJson(JSON.stringify(DEMO_LANDMARKS, null, 2));
    void analyze(DEMO_LANDMARKS);
  };

  const runCustom = () => {
    try {
      const parsed = JSON.parse(landmarksJson) as Array<Record<string, number | string>>;
      if (!Array.isArray(parsed)) throw new Error("Expected a JSON array of landmarks.");
      void analyze(parsed);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Invalid JSON");
    }
  };

  if (loading) {
    return <p className="text-muted-foreground">Loading…</p>;
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="font-display text-3xl">Vision analysis</h1>
        <p className="text-muted-foreground">
          Paste pose landmark JSON or run the demo squat analysis.
        </p>
      </div>

      <section className="space-y-4 rounded-lg border border-border bg-card/60 p-5">
        <div className="space-y-2">
          <Label htmlFor="landmarks">Landmarks JSON</Label>
          <Textarea
            id="landmarks"
            rows={12}
            className="font-mono text-xs"
            placeholder='[{"name":"left_shoulder","x":0.35,"y":0.32}, ...]'
            value={landmarksJson}
            onChange={(e) => setLandmarksJson(e.target.value)}
          />
        </div>
        <div className="flex gap-2">
          <Button type="button" variant="outline" onClick={runDemo} disabled={analyzing}>
            Run demo
          </Button>
          <Button type="button" onClick={runCustom} disabled={analyzing || !landmarksJson.trim()}>
            {analyzing ? "Analyzing…" : "Analyze"}
          </Button>
        </div>
      </section>

      {error && <p className="text-sm text-destructive">{error}</p>}

      {result && (
        <section className="space-y-4 rounded-lg border border-border bg-card/60 p-5">
          <h2 className="font-medium">Feedback</h2>
          {result.pose?.score != null && (
            <p className="text-sm">
              Form score: <span className="font-medium">{result.pose.score}</span>
              {result.pose.status ? ` · ${result.pose.status}` : ""}
            </p>
          )}
          {result.pose?.feedback && result.pose.feedback.length > 0 ? (
            <ul className="list-inside list-disc space-y-1 text-sm">
              {result.pose.feedback.map((item, i) => (
                <li key={i}>{item}</li>
              ))}
            </ul>
          ) : (
            <p className="text-sm text-muted-foreground">No pose feedback returned.</p>
          )}
          {result.reps && (
            <div className="text-sm text-muted-foreground">
              Reps detected: {result.reps.reps ?? "—"}
              {result.reps.method ? ` (${result.reps.method})` : ""}
            </div>
          )}
        </section>
      )}
    </div>
  );
}
