"use client";

import { useCallback, useState } from "react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select } from "@/components/ui/select";
import { useRequireAuth } from "@/hooks/use-require-auth";
import { apiFetch } from "@/lib/api";

type FoodItem = {
  id: string;
  name: string;
  brand?: string | null;
  serving_g: number;
  calories: number;
  protein_g: number;
  carbs_g: number;
  fat_g: number;
  fiber_g: number;
};

type FoodSearchResponse = {
  items: FoodItem[];
  total: number;
};

type MealPlan = {
  id: string;
  name: string;
  target_calories: number;
  target_protein_g: number;
  target_carbs_g: number;
  target_fat_g: number;
  plan: Record<string, unknown>;
  start_date: string;
};

type GroceryList = {
  id: string;
  name: string;
  items: Array<{ name?: string; quantity?: string; category?: string } | string>;
  notes?: string | null;
};

export default function NutritionPage() {
  const { loading } = useRequireAuth();
  const [query, setQuery] = useState("");
  const [foods, setFoods] = useState<FoodItem[]>([]);
  const [searching, setSearching] = useState(false);
  const [mealPlans, setMealPlans] = useState<MealPlan[]>([]);
  const [groceryList, setGroceryList] = useState<GroceryList | null>(null);
  const [generating, setGenerating] = useState(false);
  const [loadingGrocery, setLoadingGrocery] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [dietPreference, setDietPreference] = useState("balanced");
  const [dailyCalories, setDailyCalories] = useState<number | "">("");

  const searchFoods = useCallback(async () => {
    setSearching(true);
    setError(null);
    try {
      const params = new URLSearchParams({ limit: "20" });
      if (query.trim()) params.set("q", query.trim());
      const data = await apiFetch<FoodSearchResponse>(
        `/api/v1/nutrition/foods?${params}`,
      );
      setFoods(data.items);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Food search failed");
    } finally {
      setSearching(false);
    }
  }, [query]);

  const generateMealPlan = async () => {
    setGenerating(true);
    setError(null);
    setGroceryList(null);
    try {
      const payload: Record<string, unknown> = {
        diet_preference: dietPreference,
      };
      if (dailyCalories !== "") payload.daily_calories = dailyCalories;
      const plan = await apiFetch<MealPlan>("/api/v1/nutrition/meal-plans/generate", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      setMealPlans((prev) => [plan, ...prev]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Meal plan generation failed");
    } finally {
      setGenerating(false);
    }
  };

  const loadMealPlans = async () => {
    setError(null);
    try {
      const data = await apiFetch<MealPlan[]>("/api/v1/nutrition/meal-plans");
      setMealPlans(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load meal plans");
    }
  };

  const createGroceryList = async (mealPlanId: string) => {
    setLoadingGrocery(true);
    setError(null);
    try {
      const list = await apiFetch<GroceryList>(
        `/api/v1/nutrition/grocery-lists/${mealPlanId}`,
        { method: "POST" },
      );
      setGroceryList(list);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Grocery list failed");
    } finally {
      setLoadingGrocery(false);
    }
  };

  if (loading) {
    return <p className="text-muted-foreground">Loading…</p>;
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="font-display text-3xl">Nutrition</h1>
        <p className="text-muted-foreground">
          Search foods, generate meal plans, and build grocery lists.
        </p>
      </div>

      {error && <p className="text-sm text-destructive">{error}</p>}

      <section className="space-y-4 rounded-lg border border-border bg-card/60 p-5">
        <h2 className="font-medium">Food search</h2>
        <div className="flex gap-2">
          <Input
            aria-label="Search foods"
            placeholder="e.g. chicken breast, oats"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && searchFoods()}
          />
          <Button type="button" onClick={searchFoods} disabled={searching}>
            {searching ? "Searching…" : "Search"}
          </Button>
        </div>
        {foods.length > 0 && (
          <ul className="divide-y divide-border text-sm">
            {foods.map((food) => (
              <li key={food.id} className="py-3">
                <p className="font-medium">{food.name}</p>
                <p className="text-muted-foreground">
                  {food.calories} kcal · P {food.protein_g}g · C {food.carbs_g}g · F{" "}
                  {food.fat_g}g
                  {food.brand ? ` · ${food.brand}` : ""}
                </p>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="space-y-4 rounded-lg border border-border bg-card/60 p-5">
        <h2 className="font-medium">Generate meal plan</h2>
        <div className="grid gap-4 sm:grid-cols-2">
          <div className="space-y-2">
            <Label htmlFor="diet-preference">Diet preference</Label>
            <Select
              id="diet-preference"
              value={dietPreference}
              onChange={(e) => setDietPreference(e.target.value)}
            >
              <option value="balanced">Balanced</option>
              <option value="vegetarian">Vegetarian</option>
              <option value="vegan">Vegan</option>
              <option value="keto">Keto</option>
              <option value="mediterranean">Mediterranean</option>
            </Select>
          </div>
          <div className="space-y-2">
            <Label htmlFor="daily-calories">Daily calories (optional)</Label>
            <Input
              id="daily-calories"
              type="number"
              min={800}
              placeholder="Auto from profile"
              value={dailyCalories}
              onChange={(e) =>
                setDailyCalories(e.target.value ? Number(e.target.value) : "")
              }
            />
          </div>
        </div>
        <div className="flex gap-2">
          <Button type="button" onClick={generateMealPlan} disabled={generating}>
            {generating ? "Generating…" : "Generate meal plan"}
          </Button>
          <Button type="button" variant="outline" onClick={loadMealPlans}>
            Load saved plans
          </Button>
        </div>
      </section>

      {mealPlans.length > 0 && (
        <section className="space-y-4 rounded-lg border border-border bg-card/60 p-5">
          <h2 className="font-medium">Meal plans</h2>
          <ul className="space-y-3 text-sm">
            {mealPlans.map((plan) => (
              <li key={plan.id} className="rounded-md border border-border p-3">
                <p className="font-medium">{plan.name}</p>
                <p className="text-muted-foreground">
                  {Math.round(plan.target_calories)} kcal · P {Math.round(plan.target_protein_g)}g
                  · C {Math.round(plan.target_carbs_g)}g · F {Math.round(plan.target_fat_g)}g
                </p>
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  className="mt-2"
                  disabled={loadingGrocery}
                  onClick={() => createGroceryList(plan.id)}
                >
                  {loadingGrocery ? "Building…" : "Grocery list"}
                </Button>
              </li>
            ))}
          </ul>
        </section>
      )}

      {groceryList && (
        <section className="space-y-4 rounded-lg border border-border bg-card/60 p-5">
          <h2 className="font-medium">{groceryList.name}</h2>
          <ul className="list-inside list-disc space-y-1 text-sm">
            {groceryList.items.map((item, i) => (
              <li key={i}>
                {typeof item === "string"
                  ? item
                  : [item.name, item.quantity].filter(Boolean).join(" — ")}
              </li>
            ))}
          </ul>
          {groceryList.notes && (
            <p className="text-sm text-muted-foreground">{groceryList.notes}</p>
          )}
        </section>
      )}
    </div>
  );
}
