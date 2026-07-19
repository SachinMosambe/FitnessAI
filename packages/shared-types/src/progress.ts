import { z } from "zod";

export const ProgressEntrySchema = z.object({
  recorded_at: z.string().datetime().optional(),
  weight_kg: z.number().positive().optional().nullable(),
  body_fat_pct: z.number().min(0).max(100).optional().nullable(),
  chest_cm: z.number().positive().optional().nullable(),
  waist_cm: z.number().positive().optional().nullable(),
  hips_cm: z.number().positive().optional().nullable(),
  sleep_hours: z.number().min(0).max(24).optional().nullable(),
  recovery_score: z.number().min(0).max(100).optional().nullable(),
  notes: z.string().max(2000).optional().nullable(),
});

export type ProgressEntry = z.infer<typeof ProgressEntrySchema>;
