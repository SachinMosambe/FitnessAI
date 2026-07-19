# 05 - Roadmap (Progress Tracker)

This is the **single source of truth for progress**. We build one phase at a time and check
items off as they are completed. Do not start a phase before the previous one is done and its
documentation exists.

Every phase follows: **Plan -> Design -> Implement -> Validate -> Document -> Test.**

Quality gate for every feature: type safety, error handling, validation, logging, unit tests,
integration tests, responsive + accessible UI, security review, documentation. No placeholders,
no unfinished features, no unapproved TODOs.

---

## Phase 0 - Documentation + Foundation (current)

### 0.1 Documentation (do first)
- [x] `docs/00-overview.md`
- [x] `docs/01-architecture.md`
- [x] `docs/02-tech-stack.md`
- [x] `docs/03-open-source-audit.md`
- [x] `docs/04-multi-agent-system.md`
- [x] `docs/05-roadmap.md`
- [x] `docs/adr/*` (monorepo, Valkey, LLM abstraction, licensing, shared contracts)

### 0.2 Foundation
- [x] Monorepo scaffold (apps/web, apps/backend, packages/shared-types, infra, scripts, .github)
- [x] Docker Compose: Postgres, Valkey, Qdrant, API (hot reload), web, Celery worker
- [x] FastAPI core: settings, logging, error middleware, `/api/v1` router, health/readiness, OpenAPI
- [x] DB layer: async SQLAlchemy 2.0, session dependency, base models, Alembic + initial migration
- [x] Auth: User model, argon2 hashing, register/login, JWT access/refresh, `get_current_user`, protected route
- [x] `LLMProvider` interface + `OpenRouterProvider` + health check (no feature logic)
- [x] Multi-agent interfaces stubbed: `AgentState`, MCP tool interfaces (tests only)
- [x] Next.js: App Router + Tailwind + shadcn/ui + TanStack Query + dark mode + base layout
- [x] Frontend auth: login/register (RHF + Zod), token handling, protected dashboard placeholder
- [x] `packages/shared-types`: Zod schemas consumed by web
- [x] Quality gates: Ruff/Black/mypy + pytest; ESLint/Prettier/tsc + Vitest; pre-commit; GitHub Actions CI
- [x] Verify: `docker compose up` healthy; register/login/protected flow works; CI green

---

## Phase 1 - Onboarding + Health Math
- [x] Onboarding flow collecting: name, age, gender, height, weight, target weight, fitness goal,
      activity level, workout experience, location, equipment, workout days, duration, diet
      preference, allergies, injuries, sleep duration
- [x] Deterministic calculations (typed services, unit-tested): BMI, estimated body fat, BMR,
      TDEE, daily calories, protein/fat/carb targets, water intake, goal timeline, initial level
- [x] Persist profile; expose `/api/v1/profile`
- [x] Responsive, accessible multi-step onboarding UI

## Phase 2 - Exercise Domain
- [x] Ingest `free-exercise-db` (data only) into Postgres
- [x] Exercise catalog + search API
- [x] Workout program generation (strength/hypertrophy/fat loss/muscle gain/endurance, home/gym)
- [x] Tracking: reps, sets, weight, volume, progressive overload, PRs
- [x] Weekly program adaptation

## Phase 3 - Nutrition Domain
- [x] Ingest USDA FoodData Central + Open Food Facts
- [x] Food search + macro/meal targets
- [x] Meal plans + grocery lists
- [x] Micronutrients, fiber, water tracking

## Phase 4 - Multi-Agent AI Layer
- [x] RAG: bge-m3 embeddings + Qdrant + bge-reranker
- [x] LangGraph supervisor + shared `AgentState`
- [x] Specialist agents: Workout, Nutrition, Recipe, Grocery, Progress, Science, Analytics
- [x] Agents call typed services for deterministic math

## Phase 5 - Progress Analytics
- [x] Track weight, measurements, workout history, calories, macros, sleep, recovery, streaks, goals, PRs
- [x] Charts (Recharts) + trend analysis

## Phase 6 - Computer Vision
- [x] MediaPipe Pose + OpenCV pipeline
- [x] Pose detection, rep counting, form analysis, exercise recognition
- [x] Actionable feedback

## Phase 7 - MCP Servers
- [x] Exercise, Nutrition, Recipe, Science, Vision, Wearable MCP servers
- [x] Wearables: Apple Health, Google Health Connect, Garmin, Fitbit
- [x] Agents consume MCP tools

## Phase 8 - Hardening & Production
- [x] Monitoring + metrics, structured logging dashboards
- [x] Rate limiting, security review, dependency audit
- [x] AWS-ready deployment, load/scaling considerations
- [x] Performance passes, accessibility audit
