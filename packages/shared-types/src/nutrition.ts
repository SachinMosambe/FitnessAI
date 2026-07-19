import { z } from "zod";

export const FoodItemSchema = z.object({
  id: z.string().uuid(),
  name: z.string(),
  brand: z.string().nullable().optional(),
  source: z.enum(["usda", "openfoodfacts", "curated"]),
  calories_per_100g: z.number(),
  protein_g: z.number(),
  fat_g: z.number(),
  carbs_g: z.number(),
  fiber_g: z.number().nullable().optional(),
});

export const MealPlanRequestSchema = z.object({
  days: z.number().int().min(1).max(14).default(7),
  meals_per_day: z.number().int().min(2).max(6).default(3),
  calorie_target: z.number().positive().optional(),
  diet_preference: z.string().optional(),
  allergies: z.array(z.string()).default([]),
});

export type FoodItem = z.infer<typeof FoodItemSchema>;
export type MealPlanRequest = z.infer<typeof MealPlanRequestSchema>;
