# 02 - Technology Stack

Every technology below is chosen for a reason and, unless explicitly noted, is OSI-approved
open source. Versions are pinned in the respective dependency files; this document records the
intent and the "why". License details live in [03-open-source-audit.md](./03-open-source-audit.md).

## Frontend

| Technology | Role | Why |
|---|---|---|
| Next.js (latest stable) | React framework, App Router | SSR/SSG, routing, great DX, production-proven |
| TypeScript | Language | Type safety across the app |
| Tailwind CSS | Styling | Utility-first, consistent, fast |
| shadcn/ui | Component library | Accessible, unstyled-by-default, you own the code |
| TanStack Query | Server state | Caching, background refetch, mutations |
| React Hook Form | Forms | Performant, minimal re-renders |
| Zod | Validation/schemas | Shared contracts FE/BE, runtime + static types |
| Framer Motion | Animation | Polished, declarative UI motion |
| Recharts | Charts | Progress/analytics visualizations |

## Backend

| Technology | Role | Why |
|---|---|---|
| FastAPI | Web framework | Async, typed, auto OpenAPI docs |
| Python 3.12 | Language | Ecosystem for AI/CV/data |
| SQLAlchemy 2.0 (async) | ORM | Mature, typed, async support |
| Alembic | Migrations | Versioned schema changes |
| PostgreSQL | Primary database | Reliable, relational, JSONB when needed |
| Valkey | Cache + Celery broker | BSD-licensed, drop-in Redis-compatible (see ADR 0002) |
| Celery | Background jobs | Mature task queue for AI/CV/ingest workloads |
| Pydantic v2 | Validation/settings | Fast validation, pydantic-settings for config |
| PyJWT | Auth tokens | JWT access/refresh |
| argon2-cffi | Password hashing | Modern, memory-hard hashing |

## AI

| Technology | Role | Why |
|---|---|---|
| LangGraph | Multi-agent orchestration | Graph-based, supervisor pattern, stateful agents |
| OpenRouter | LLM gateway (behind interface) | Access to many open-weight models; isolated + swappable |
| bge-m3 | Embeddings | Strong multilingual retrieval, MIT |
| bge-reranker | Reranking | Improves RAG precision, MIT |
| Qdrant | Vector database | Apache-2.0, fast, filterable vector search |

Note: OpenRouter is the one proprietary component. It sits behind the `LLMProvider` interface
so it can be replaced with self-hosted Ollama/vLLM without touching business logic
(see [adr/0003-llm-provider-abstraction.md](./adr/0003-llm-provider-abstraction.md)).

## Computer Vision

| Technology | Role | Why |
|---|---|---|
| MediaPipe Pose | Pose detection | On-device, accurate, Apache-2.0 |
| OpenCV | Image/video processing | Standard CV toolkit, Apache-2.0 |

The CV subsystem is designed so more models can be added later.

## Infrastructure & tooling

| Technology | Role | Why |
|---|---|---|
| Docker + Docker Compose | Local + prod parity | Reproducible environments |
| GitHub Actions | CI/CD | Lint, type-check, test, build |
| Ruff + Black | Python lint/format | Fast, consistent |
| mypy | Python typing | Static type checks |
| pytest | Python tests | Standard test runner |
| ESLint + Prettier | Web lint/format | Consistent frontend code |
| Vitest | Web tests | Fast unit testing |
| pre-commit | Git hooks | Enforce quality before commit |

## Open datasets (feature phases)

| Dataset | Use | License note |
|---|---|---|
| free-exercise-db | Exercise catalog | Unlicense (public domain) - data only, own media |
| USDA FoodData Central | Nutrition data | US public domain |
| Open Food Facts | Product/food data | ODbL (attribution + share-alike) |
| wger (optional) | Supplemental exercises | CC-BY-SA data |

Replaced for licensing correctness: ExerciseDB (proprietary), RecipeNLG + Food.com
(CC-BY-NC, non-commercial). See the audit for details.
