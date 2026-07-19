"use client";

import Link from "next/link";

import { Button } from "@/components/ui/button";
import { useRequireAuth } from "@/hooks/use-require-auth";

export default function DashboardPage() {
  const { user, loading } = useRequireAuth();

  if (loading || !user) {
    return <p className="text-muted-foreground">Loading…</p>;
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-3xl">Dashboard</h1>
        <p className="text-muted-foreground">
          Welcome{user.full_name ? `, ${user.full_name}` : ""}.
        </p>
      </div>
      <div className="grid gap-4 sm:grid-cols-2">
        {!user.onboarding_completed && (
          <div className="rounded-lg border border-border bg-card/60 p-5">
            <h2 className="font-medium">Finish onboarding</h2>
            <p className="mt-1 text-sm text-muted-foreground">
              Tell us about your goals so we can personalize your plan.
            </p>
            <Button asChild className="mt-4">
              <Link href="/onboarding">Continue</Link>
            </Button>
          </div>
        )}
        <div className="rounded-lg border border-border bg-card/60 p-5">
          <h2 className="font-medium">Coach chat</h2>
          <p className="mt-1 text-sm text-muted-foreground">
            Ask VitalOS for workouts, nutrition, or science-backed advice.
          </p>
          <Button asChild variant="outline" className="mt-4">
            <Link href="/chat">Open chat</Link>
          </Button>
        </div>
        <div className="rounded-lg border border-border bg-card/60 p-5">
          <h2 className="font-medium">Progress</h2>
          <p className="mt-1 text-sm text-muted-foreground">
            Track weight, macros, sleep, and personal records.
          </p>
          <Button asChild variant="outline" className="mt-4">
            <Link href="/progress">View progress</Link>
          </Button>
        </div>
        <div className="rounded-lg border border-border bg-card/60 p-5">
          <h2 className="font-medium">Workouts</h2>
          <p className="mt-1 text-sm text-muted-foreground">
            Browse exercises and generate adaptive programs.
          </p>
          <Button asChild variant="outline" className="mt-4">
            <Link href="/workouts">Open workouts</Link>
          </Button>
        </div>
        <div className="rounded-lg border border-border bg-card/60 p-5">
          <h2 className="font-medium">Nutrition</h2>
          <p className="mt-1 text-sm text-muted-foreground">
            Search foods, generate meal plans, and grocery lists.
          </p>
          <Button asChild variant="outline" className="mt-4">
            <Link href="/nutrition">Open nutrition</Link>
          </Button>
        </div>
        <div className="rounded-lg border border-border bg-card/60 p-5">
          <h2 className="font-medium">Vision</h2>
          <p className="mt-1 text-sm text-muted-foreground">
            Analyze form from pose landmarks and get feedback.
          </p>
          <Button asChild variant="outline" className="mt-4">
            <Link href="/vision">Open vision</Link>
          </Button>
        </div>
      </div>
    </div>
  );
}
