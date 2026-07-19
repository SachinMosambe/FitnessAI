# ADR 0005 - Shared FE/BE contracts

- Status: Accepted
- Date: 2026-07-19

## Context

The Next.js frontend and FastAPI backend must agree on request/response shapes. Divergence causes
runtime bugs and duplicated validation logic.

## Decision

- The frontend validates with **Zod** schemas defined in `packages/shared-types`.
- The backend validates with **Pydantic** models.
- Both sides describe the same contract; the API's OpenAPI schema is the reference. Where helpful,
  TypeScript types are generated from Zod (and optionally cross-checked against the OpenAPI schema).
- Contracts are versioned under `/api/v1`.

## Consequences

- Pros: one clear definition of each payload; strong typing on both sides; runtime validation at
  the boundary.
- Cons: two schema definitions (Zod + Pydantic) to keep in sync. We mitigate by keeping payloads
  small, colocating schema changes with API changes, and adding contract tests.
- If drift becomes painful, we can add codegen from OpenAPI to Zod as a follow-up.
