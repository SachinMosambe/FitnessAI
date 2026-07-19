# 01 - Architecture

VitalOS is a **clean monorepo** with a clear separation between the web frontend, the API
backend, background workers, and shared contracts. It is built around Clean Architecture
principles: business logic does not depend on frameworks or external services; those are
injected behind interfaces.

## Repository structure

```
vitalos/
  apps/
    web/                 # Next.js (App Router, TypeScript)
    backend/             # FastAPI (Python 3.12)
  packages/
    shared-types/        # Zod schemas + generated TS types shared FE/BE
  docs/                  # source of truth (this folder)
  infra/
    docker/              # Dockerfiles
    compose/             # docker-compose.yml (postgres, valkey, qdrant, api, web, worker)
  scripts/               # data ingest, dev bootstrap
  .github/workflows/     # CI (lint, type-check, test, build)
```

We do not introduce folders we do not yet need.

## System context

```mermaid
flowchart LR
  user["User (browser)"] --> web["Next.js web app"]
  web -->|REST + JWT| api["FastAPI backend"]
  api --> pg["(PostgreSQL)"]
  api --> valkey["(Valkey cache/broker)"]
  api --> qdrant["(Qdrant vectors)"]
  worker["Celery worker"] --> valkey
  worker --> pg
  api -.provider iface.-> llm["LLMProvider -> OpenRouter"]
```

## Backend layering (Clean Architecture)

```mermaid
flowchart TD
  routes["API routes (FastAPI)"] --> services["Domain services (business logic)"]
  services --> repos["Repositories (data access)"]
  repos --> db["(PostgreSQL via SQLAlchemy)"]
  services -.interfaces.-> providers["External providers (LLM, vectors, cache)"]
  routes --> schemas["Pydantic schemas (validation)"]
```

- **Routes**: thin. Parse/validate input, call a service, shape the response.
- **Services**: pure business logic. Depend on repository and provider *interfaces*, not
  concrete implementations. Deterministic calculations (health math) live here, never in the LLM.
- **Repositories**: the only place that talks to the database.
- **Providers**: adapters for external systems (LLM gateway, Qdrant, Valkey), injected via
  dependencies so they are swappable and testable.

## Frontend structure

- Next.js App Router with feature-based folders.
- Server state via TanStack Query; forms via React Hook Form + Zod.
- UI from shadcn/ui + Tailwind; animations via Framer Motion; charts via Recharts.
- Shared request/response types come from `packages/shared-types` (Zod), so the frontend and
  backend agree on contracts. See [adr/0005-shared-contracts.md](./adr/0005-shared-contracts.md).

## Data flow: authenticated request (foundation)

```mermaid
sequenceDiagram
  participant U as User
  participant W as Next.js
  participant A as FastAPI
  participant D as PostgreSQL
  U->>W: Submit login form
  W->>A: POST /api/v1/auth/login
  A->>D: Look up user, verify argon2 hash
  A-->>W: access + refresh JWT
  W->>A: GET /api/v1/users/me (Bearer access)
  A->>A: Decode/verify JWT (get_current_user)
  A->>D: Load user
  A-->>W: User profile
```

## Async / background work

- **Celery** workers (broker + result backend on Valkey) handle long-running jobs: data
  ingestion, embedding generation, program adaptation, and AI pipelines.
- The API enqueues jobs; workers process them. This keeps request latency low and lets the
  AI/CV workloads scale independently.

## AI subsystem (summary)

The multi-agent system (LangGraph supervisor + specialist agents), RAG (Qdrant + bge-m3 +
reranker), and MCP tool servers are detailed in
[04-multi-agent-system.md](./04-multi-agent-system.md). All model calls go through a single
`LLMProvider` interface so the underlying model/gateway is swappable.

## Configuration & environments

- All configuration comes from environment variables (via pydantic-settings on the backend,
  and `NEXT_PUBLIC_*` / server env on the web). No secrets or hostnames are hardcoded.
- `.env.example` documents every variable. Local dev uses Docker Compose; the architecture is
  AWS-ready (stateless API/web, managed Postgres/cache/vector store).

## Cross-cutting concerns

- **Logging**: structured JSON logs with request correlation IDs.
- **Errors**: centralized exception handling maps domain errors to consistent HTTP responses.
- **Security**: JWT auth, argon2 password hashing, input validation everywhere, rate limiting
  (Phase 8), least-privilege config.
- **Observability**: health/readiness endpoints now; metrics + monitoring in Phase 8.
