import { z } from "zod";

export const ExerciseSchema = z.object({
  id: z.string().uuid(),
  slug: z.string(),
  name: z.string(),
  force: z.string().nullable().optional(),
  level: z.string().nullable().optional(),
  mechanic: z.string().nullable().optional(),
  equipment: z.string().nullable().optional(),
  primary_muscles: z.array(z.string()),
  secondary_muscles: z.array(z.string()),
  instructions: z.array(z.string()),
  category: z.string().nullable().optional(),
});

export const WorkoutSetSchema = z.object({
  reps: z.number().int().positive(),
  weight_kg: z.number().min(0).nullable().optional(),
  rpe: z.number().min(1).max(10).nullable().optional(),
});

export const WorkoutLogCreateSchema = z.object({
  exercise_id: z.string().uuid(),
  program_day_id: z.string().uuid().nullable().optional(),
  sets: z.array(WorkoutSetSchema).min(1),
  notes: z.string().max(2000).optional().nullable(),
  performed_at: z.string().datetime().optional(),
});

export const ProgramGenerateSchema = z.object({
  goal: z.enum([
    "strength",
    "hypertrophy",
    "fat_loss",
    "muscle_gain",
    "endurance",
  ]),
  location: z.enum(["home", "gym"]),
  days_per_week: z.number().int().min(2).max(6),
  duration_minutes: z.number().int().min(30).max(120),
  equipment: z.array(z.string()).default([]),
});

export type Exercise = z.infer<typeof ExerciseSchema>;
export type WorkoutLogCreate = z.infer<typeof WorkoutLogCreateSchema>;
export type ProgramGenerate = z.infer<typeof ProgramGenerateSchema>;
