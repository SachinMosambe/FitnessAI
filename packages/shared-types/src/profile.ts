import { z } from "zod";

export const FitnessGoalSchema = z.enum([
  "lose_fat",
  "build_muscle",
  "strength",
  "endurance",
  "general_fitness",
  "recomposition",
]);

export const ActivityLevelSchema = z.enum([
  "sedentary",
  "lightly_active",
  "moderately_active",
  "very_active",
  "extra_active",
]);

export const ExperienceLevelSchema = z.enum([
  "beginner",
  "intermediate",
  "advanced",
]);

export const DietPreferenceSchema = z.enum([
  "omnivore",
  "vegetarian",
  "vegan",
  "pescatarian",
  "keto",
  "paleo",
  "mediterranean",
  "other",
]);

export const GenderSchema = z.enum(["male", "female", "other", "prefer_not_to_say"]);

export const ProfileUpsertSchema = z.object({
  full_name: z.string().min(1).max(255),
  age: z.number().int().min(13).max(120),
  gender: GenderSchema,
  height_cm: z.number().positive().max(300),
  weight_kg: z.number().positive().max(500),
  target_weight_kg: z.number().positive().max(500),
  fitness_goal: FitnessGoalSchema,
  activity_level: ActivityLevelSchema,
  experience_level: ExperienceLevelSchema,
  location: z.string().max(255).optional().nullable(),
  equipment: z.array(z.string()).default([]),
  workout_days_per_week: z.number().int().min(1).max(7),
  workout_duration_minutes: z.number().int().min(15).max(180),
  diet_preference: DietPreferenceSchema,
  allergies: z.array(z.string()).default([]),
  injuries: z.array(z.string()).default([]),
  sleep_hours: z.number().min(0).max(24),
});

export const HealthMetricsSchema = z.object({
  bmi: z.number(),
  estimated_body_fat_pct: z.number().nullable(),
  bmr: z.number(),
  tdee: z.number(),
  daily_calories: z.number(),
  protein_g: z.number(),
  fat_g: z.number(),
  carbs_g: z.number(),
  water_ml: z.number(),
  goal_timeline_weeks: z.number().int().nullable(),
  initial_level: ExperienceLevelSchema,
});

export const ProfilePublicSchema = ProfileUpsertSchema.extend({
  id: z.string().uuid(),
  user_id: z.string().uuid(),
  metrics: HealthMetricsSchema,
  created_at: z.string(),
  updated_at: z.string(),
});

export type ProfileUpsert = z.infer<typeof ProfileUpsertSchema>;
export type HealthMetrics = z.infer<typeof HealthMetricsSchema>;
export type ProfilePublic = z.infer<typeof ProfilePublicSchema>;
