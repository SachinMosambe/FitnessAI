# ADR 0004 - Open-source licensing policy

- Status: Accepted
- Date: 2026-07-19

## Context

VitalOS must be open source and safe to run as a commercial SaaS. Several popular fitness/nutrition
datasets and one dependency have licenses that conflict with this goal.

## Decision

Adopt the following policy (full details in [../03-open-source-audit.md](../03-open-source-audit.md)):

1. Only use OSI-approved permissive licenses (MIT/Apache/BSD/PostgreSQL/Unlicense) for code we
   link into our service. Avoid AGPL for our own hosted components.
2. Never import non-commercial datasets (CC-BY-NC). This rejects **RecipeNLG** and the common
   **Food.com/Recipe1M** datasets.
3. Data under weak copyleft (ODbL, CC-BY-SA) may be used with attribution and without publicly
   redistributing a derived DB dump. This covers **Open Food Facts** and **wger**.
4. The only proprietary component (**OpenRouter**) must stay behind the `LLMProvider` interface.

## Resulting swaps

- Redis -> **Valkey** (see ADR 0002).
- ExerciseDB (proprietary) -> **free-exercise-db** (Unlicense, data only; own media).
- RecipeNLG + Food.com (CC-BY-NC) -> **Open Food Facts** (ODbL) + **USDA FoodData Central**
  (public domain) + LLM-generated recipes.

## Consequences

- Every new dependency or dataset must be audited in the same PR that introduces it.
- We maintain a `NOTICE`/attribution file for datasets.
- Some convenient datasets are off-limits; we accept this for commercial safety.
