# ADR 0001 - Monorepo structure

- Status: Accepted
- Date: 2026-07-19

## Context

VitalOS has a Next.js frontend, a FastAPI backend, background workers, shared type contracts,
infrastructure, and documentation. These need to evolve together with consistent tooling and
atomic cross-cutting changes.

## Decision

Use a single **monorepo** with clear top-level separation:

```
apps/web, apps/backend, packages/shared-types, docs, infra, scripts, .github
```

- `apps/` holds deployable applications.
- `packages/` holds shared code (starting with `shared-types`).
- `infra/` holds Docker/Compose and deployment config.
- `docs/` is the source of truth.

We do not add folders until a concrete need exists.

## Consequences

- Pros: atomic changes across FE/BE, shared contracts, one CI pipeline, consistent tooling.
- Cons: needs disciplined boundaries so apps do not import each other's internals.
- Frontend and backend still deploy independently (separate Docker images).
