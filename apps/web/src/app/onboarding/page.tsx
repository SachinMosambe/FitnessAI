"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import {
  ActivityLevelSchema,
  DietPreferenceSchema,
  ExperienceLevelSchema,
  FitnessGoalSchema,
  GenderSchema,
  ProfileUpsertSchema,
  type HealthMetrics,
  type ProfilePublic,
  type ProfileUpsert,
} from "@vitalos/shared-types";
import Link from "next/link";
import { useState } from "react";
import { Controller, useForm } from "react-hook-form";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select } from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { useAuth } from "@/features/auth/auth-context";
import { useRequireAuth } from "@/hooks/use-require-auth";
import { apiFetch } from "@/lib/api";

const STEPS = ["Basics", "Goals", "Lifestyle", "Nutrition"] as const;

const STEP_FIELDS: (keyof ProfileUpsert)[][] = [
  ["full_name", "age", "gender", "height_cm", "weight_kg", "target_weight_kg"],
  [
    "fitness_goal",
    "activity_level",
    "experience_level",
    "workout_days_per_week",
    "workout_duration_minutes",
  ],
  ["equipment", "location", "sleep_hours"],
  ["diet_preference", "allergies", "injuries"],
];

const EQUIPMENT_OPTIONS = [
  "dumbbells",
  "barbell",
  "kettlebell",
  "resistance bands",
  "pull-up bar",
  "bench",
  "cable machine",
  "treadmill",
  "bodyweight only",
] as const;

const LABELS: Record<string, string> = {
  lose_fat: "Lose fat",
  build_muscle: "Build muscle",
  strength: "Strength",
  endurance: "Endurance",
  general_fitness: "General fitness",
  recomposition: "Recomposition",
  sedentary: "Sedentary",
  lightly_active: "Lightly active",
  moderately_active: "Moderately active",
  very_active: "Very active",
  extra_active: "Extra active",
  beginner: "Beginner",
  intermediate: "Intermediate",
  advanced: "Advanced",
  male: "Male",
  female: "Female",
  other: "Other",
  prefer_not_to_say: "Prefer not to say",
  omnivore: "Omnivore",
  vegetarian: "Vegetarian",
  vegan: "Vegan",
  pescatarian: "Pescatarian",
  keto: "Keto",
  paleo: "Paleo",
  mediterranean: "Mediterranean",
};

function enumOptions(schema: { options: string[] }) {
  return schema.options.map((value) => ({
    value,
    label: LABELS[value] ?? value.replace(/_/g, " "),
  }));
}

function parseList(value: string): string[] {
  return value
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);
}

function MetricsSummary({ metrics }: { metrics: HealthMetrics }) {
  return (
    <dl className="mt-4 grid gap-3 sm:grid-cols-2">
      <div>
        <dt className="text-sm text-muted-foreground">BMI</dt>
        <dd className="font-medium">{metrics.bmi.toFixed(1)}</dd>
      </div>
      <div>
        <dt className="text-sm text-muted-foreground">BMR</dt>
        <dd className="font-medium">{Math.round(metrics.bmr)} kcal/day</dd>
      </div>
      <div>
        <dt className="text-sm text-muted-foreground">TDEE</dt>
        <dd className="font-medium">{Math.round(metrics.tdee)} kcal/day</dd>
      </div>
      <div>
        <dt className="text-sm text-muted-foreground">Daily calories</dt>
        <dd className="font-medium">{Math.round(metrics.daily_calories)} kcal</dd>
      </div>
      <div>
        <dt className="text-sm text-muted-foreground">Protein</dt>
        <dd className="font-medium">{Math.round(metrics.protein_g)} g</dd>
      </div>
      <div>
        <dt className="text-sm text-muted-foreground">Carbs / Fat</dt>
        <dd className="font-medium">
          {Math.round(metrics.carbs_g)} g / {Math.round(metrics.fat_g)} g
        </dd>
      </div>
      <div>
        <dt className="text-sm text-muted-foreground">Water</dt>
        <dd className="font-medium">{Math.round(metrics.water_ml)} ml</dd>
      </div>
      {metrics.goal_timeline_weeks != null && (
        <div>
          <dt className="text-sm text-muted-foreground">Goal timeline</dt>
          <dd className="font-medium">{metrics.goal_timeline_weeks} weeks</dd>
        </div>
      )}
    </dl>
  );
}

export default function OnboardingPage() {
  const { loading } = useRequireAuth();
  const { refreshUser } = useAuth();
  const [step, setStep] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [profile, setProfile] = useState<ProfilePublic | null>(null);
  const [allergiesText, setAllergiesText] = useState("");
  const [injuriesText, setInjuriesText] = useState("");

  const {
    register,
    control,
    handleSubmit,
    trigger,
    formState: { errors, isSubmitting },
  } = useForm<ProfileUpsert>({
    resolver: zodResolver(ProfileUpsertSchema),
    defaultValues: {
      gender: "prefer_not_to_say",
      fitness_goal: "general_fitness",
      activity_level: "moderately_active",
      experience_level: "beginner",
      diet_preference: "omnivore",
      equipment: [],
      allergies: [],
      injuries: [],
      location: "",
      workout_days_per_week: 3,
      workout_duration_minutes: 45,
      sleep_hours: 7,
    },
  });

  const onNext = async () => {
    setError(null);
    const valid = await trigger(STEP_FIELDS[step]);
    if (valid) setStep((s) => Math.min(s + 1, STEPS.length - 1));
  };

  const onBack = () => {
    setError(null);
    setStep((s) => Math.max(s - 1, 0));
  };

  const onSubmit = handleSubmit(async (values) => {
    setError(null);
    try {
      const payload: ProfileUpsert = {
        ...values,
        allergies: parseList(allergiesText),
        injuries: parseList(injuriesText),
        location: values.location || null,
      };
      const result = await apiFetch<ProfilePublic>("/api/v1/profile", {
        method: "PUT",
        body: JSON.stringify(payload),
      });
      await refreshUser();
      setProfile(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save profile");
    }
  });

  if (loading) {
    return <p className="text-muted-foreground">Loading…</p>;
  }

  if (profile) {
    return (
      <div className="mx-auto max-w-lg space-y-6">
        <div>
          <h1 className="font-display text-3xl">Profile saved</h1>
          <p className="text-muted-foreground">
            Your personalized metrics are ready.
          </p>
        </div>
        <div className="rounded-lg border border-border bg-card/60 p-5">
          <h2 className="font-medium">Computed metrics</h2>
          <MetricsSummary metrics={profile.metrics} />
        </div>
        <Button asChild className="w-full">
          <Link href="/dashboard">Go to dashboard</Link>
        </Button>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-lg space-y-6">
      <div>
        <h1 className="font-display text-3xl">Onboarding</h1>
        <p className="text-muted-foreground">
          Step {step + 1} of {STEPS.length}: {STEPS[step]}
        </p>
      </div>

      <nav aria-label="Onboarding progress" className="flex gap-2">
        {STEPS.map((name, i) => (
          <div
            key={name}
            className={`h-2 flex-1 rounded-full ${
              i <= step ? "bg-primary" : "bg-muted"
            }`}
            aria-current={i === step ? "step" : undefined}
            title={name}
          />
        ))}
      </nav>

      <form onSubmit={onSubmit} className="space-y-4" noValidate>
        {step === 0 && (
          <>
            <div className="space-y-2">
              <Label htmlFor="full_name">Full name</Label>
              <Input id="full_name" autoComplete="name" {...register("full_name")} />
              {errors.full_name && (
                <p className="text-sm text-destructive">{errors.full_name.message}</p>
              )}
            </div>
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="space-y-2">
                <Label htmlFor="age">Age</Label>
                <Input
                  id="age"
                  type="number"
                  min={13}
                  max={120}
                  {...register("age", { valueAsNumber: true })}
                />
                {errors.age && (
                  <p className="text-sm text-destructive">{errors.age.message}</p>
                )}
              </div>
              <div className="space-y-2">
                <Label htmlFor="gender">Gender</Label>
                <Select id="gender" {...register("gender")}>
                  {enumOptions(GenderSchema).map((o) => (
                    <option key={o.value} value={o.value}>
                      {o.label}
                    </option>
                  ))}
                </Select>
                {errors.gender && (
                  <p className="text-sm text-destructive">{errors.gender.message}</p>
                )}
              </div>
            </div>
            <div className="grid gap-4 sm:grid-cols-3">
              <div className="space-y-2">
                <Label htmlFor="height_cm">Height (cm)</Label>
                <Input
                  id="height_cm"
                  type="number"
                  step="0.1"
                  {...register("height_cm", { valueAsNumber: true })}
                />
                {errors.height_cm && (
                  <p className="text-sm text-destructive">{errors.height_cm.message}</p>
                )}
              </div>
              <div className="space-y-2">
                <Label htmlFor="weight_kg">Weight (kg)</Label>
                <Input
                  id="weight_kg"
                  type="number"
                  step="0.1"
                  {...register("weight_kg", { valueAsNumber: true })}
                />
                {errors.weight_kg && (
                  <p className="text-sm text-destructive">{errors.weight_kg.message}</p>
                )}
              </div>
              <div className="space-y-2">
                <Label htmlFor="target_weight_kg">Target (kg)</Label>
                <Input
                  id="target_weight_kg"
                  type="number"
                  step="0.1"
                  {...register("target_weight_kg", { valueAsNumber: true })}
                />
                {errors.target_weight_kg && (
                  <p className="text-sm text-destructive">
                    {errors.target_weight_kg.message}
                  </p>
                )}
              </div>
            </div>
          </>
        )}

        {step === 1 && (
          <>
            <div className="space-y-2">
              <Label htmlFor="fitness_goal">Fitness goal</Label>
              <Select id="fitness_goal" {...register("fitness_goal")}>
                {enumOptions(FitnessGoalSchema).map((o) => (
                  <option key={o.value} value={o.value}>
                    {o.label}
                  </option>
                ))}
              </Select>
              {errors.fitness_goal && (
                <p className="text-sm text-destructive">{errors.fitness_goal.message}</p>
              )}
            </div>
            <div className="space-y-2">
              <Label htmlFor="activity_level">Activity level</Label>
              <Select id="activity_level" {...register("activity_level")}>
                {enumOptions(ActivityLevelSchema).map((o) => (
                  <option key={o.value} value={o.value}>
                    {o.label}
                  </option>
                ))}
              </Select>
              {errors.activity_level && (
                <p className="text-sm text-destructive">
                  {errors.activity_level.message}
                </p>
              )}
            </div>
            <div className="space-y-2">
              <Label htmlFor="experience_level">Experience</Label>
              <Select id="experience_level" {...register("experience_level")}>
                {enumOptions(ExperienceLevelSchema).map((o) => (
                  <option key={o.value} value={o.value}>
                    {o.label}
                  </option>
                ))}
              </Select>
              {errors.experience_level && (
                <p className="text-sm text-destructive">
                  {errors.experience_level.message}
                </p>
              )}
            </div>
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="space-y-2">
                <Label htmlFor="workout_days_per_week">Days per week</Label>
                <Input
                  id="workout_days_per_week"
                  type="number"
                  min={1}
                  max={7}
                  {...register("workout_days_per_week", { valueAsNumber: true })}
                />
                {errors.workout_days_per_week && (
                  <p className="text-sm text-destructive">
                    {errors.workout_days_per_week.message}
                  </p>
                )}
              </div>
              <div className="space-y-2">
                <Label htmlFor="workout_duration_minutes">Session length (min)</Label>
                <Input
                  id="workout_duration_minutes"
                  type="number"
                  min={15}
                  max={180}
                  {...register("workout_duration_minutes", { valueAsNumber: true })}
                />
                {errors.workout_duration_minutes && (
                  <p className="text-sm text-destructive">
                    {errors.workout_duration_minutes.message}
                  </p>
                )}
              </div>
            </div>
          </>
        )}

        {step === 2 && (
          <>
            <fieldset className="space-y-2">
              <legend className="text-sm font-medium">Equipment available</legend>
              <Controller
                name="equipment"
                control={control}
                render={({ field }) => (
                  <div className="grid gap-2 sm:grid-cols-2">
                    {EQUIPMENT_OPTIONS.map((item) => {
                      const checked = field.value?.includes(item) ?? false;
                      return (
                        <label
                          key={item}
                          className="flex cursor-pointer items-center gap-2 rounded-md border border-border px-3 py-2 text-sm"
                        >
                          <input
                            type="checkbox"
                            className="h-4 w-4 accent-primary"
                            checked={checked}
                            onChange={(e) => {
                              const next = e.target.checked
                                ? [...(field.value ?? []), item]
                                : (field.value ?? []).filter((v: string) => v !== item);
                              field.onChange(next);
                            }}
                          />
                          <span className="capitalize">{item}</span>
                        </label>
                      );
                    })}
                  </div>
                )}
              />
            </fieldset>
            <div className="space-y-2">
              <Label htmlFor="location">Training location</Label>
              <Input
                id="location"
                placeholder="e.g. home gym, commercial gym"
                {...register("location")}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="sleep_hours">Average sleep (hours)</Label>
              <Input
                id="sleep_hours"
                type="number"
                step="0.5"
                min={0}
                max={24}
                {...register("sleep_hours", { valueAsNumber: true })}
              />
              {errors.sleep_hours && (
                <p className="text-sm text-destructive">{errors.sleep_hours.message}</p>
              )}
            </div>
          </>
        )}

        {step === 3 && (
          <>
            <div className="space-y-2">
              <Label htmlFor="diet_preference">Diet preference</Label>
              <Select id="diet_preference" {...register("diet_preference")}>
                {enumOptions(DietPreferenceSchema).map((o) => (
                  <option key={o.value} value={o.value}>
                    {o.label}
                  </option>
                ))}
              </Select>
              {errors.diet_preference && (
                <p className="text-sm text-destructive">
                  {errors.diet_preference.message}
                </p>
              )}
            </div>
            <div className="space-y-2">
              <Label htmlFor="allergies">Allergies (comma-separated)</Label>
              <Textarea
                id="allergies"
                placeholder="peanuts, shellfish"
                value={allergiesText}
                onChange={(e) => setAllergiesText(e.target.value)}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="injuries">Injuries or limitations (comma-separated)</Label>
              <Textarea
                id="injuries"
                placeholder="knee pain, lower back"
                value={injuriesText}
                onChange={(e) => setInjuriesText(e.target.value)}
              />
            </div>
          </>
        )}

        {error && <p className="text-sm text-destructive">{error}</p>}

        <div className="flex gap-2 pt-2">
          {step > 0 && (
            <Button type="button" variant="outline" onClick={onBack}>
              Back
            </Button>
          )}
          {step < STEPS.length - 1 ? (
            <Button type="button" className="ml-auto" onClick={onNext}>
              Next
            </Button>
          ) : (
            <Button type="submit" className="ml-auto" disabled={isSubmitting}>
              {isSubmitting ? "Saving…" : "Complete onboarding"}
            </Button>
          )}
        </div>
      </form>
    </div>
  );
}
