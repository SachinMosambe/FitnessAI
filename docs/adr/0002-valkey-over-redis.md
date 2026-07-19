# ADR 0002 - Valkey instead of Redis

- Status: Accepted
- Date: 2026-07-19

## Context

We need an in-memory data store for caching and as the Celery broker/result backend. Redis was
the default choice, but its licensing changed:

- Redis <= 7.2: BSD-3-Clause (open source).
- Redis 7.4 - 7.8: RSALv2 / SSPLv1 (source-available, **not** OSI open source).
- Redis 8+: adds AGPLv3 (OSI-approved but **strong copyleft**, risky for a hosted SaaS).

Our commitment is that everything we ship is truly open source and commercially safe.

## Decision

Use **Valkey** (BSD-3-Clause), the Linux Foundation fork of Redis 7.2.4, backed by AWS, Google
Cloud, and Oracle. It is protocol-compatible and a drop-in replacement.

## Consequences

- Pros: permissive BSD license; same client libraries; same Celery configuration; managed
  offerings exist (e.g. AWS ElastiCache/MemoryDB for Valkey).
- Cons: proprietary Redis modules (RedisJSON, RediSearch) are not available - we do not rely on
  them. Core data structures we use are fully supported.
- We refer to the service as Valkey in code, config, and docs to avoid confusion.
