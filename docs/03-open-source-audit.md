# 03 - Open-Source License Audit

Goal: **everything we ship is open source** (OSI-approved), with one documented, isolated
exception (the OpenRouter LLM gateway). This document records the license of every major
dependency and dataset, and the swaps we made to stay truly open and commercially safe.

License categories used below:
- **Permissive**: MIT / Apache-2.0 / BSD / PostgreSQL / Unlicense - safe for commercial SaaS.
- **Weak copyleft (data)**: ODbL / CC-BY-SA - usable, requires attribution/share-alike of the data.
- **Strong copyleft**: AGPL - avoid for our own hosted service unless we open our source.
- **Non-commercial**: CC-BY-NC - NOT usable in a commercial SaaS. Rejected.
- **Proprietary**: closed. Avoided, or isolated behind an interface.

## Frontend (all permissive)

| Package | License |
|---|---|
| Next.js | MIT |
| TypeScript | Apache-2.0 |
| Tailwind CSS | MIT |
| shadcn/ui | MIT |
| TanStack Query | MIT |
| React Hook Form | MIT |
| Zod | MIT |
| Framer Motion | MIT |
| Recharts | MIT |

## Backend (all permissive)

| Package | License |
|---|---|
| FastAPI | MIT |
| Python (CPython) | PSF (permissive) |
| SQLAlchemy | MIT |
| Alembic | MIT |
| PostgreSQL | PostgreSQL License (permissive) |
| Celery | BSD-3-Clause |
| Pydantic | MIT |
| PyJWT | MIT |
| argon2-cffi | MIT |

## AI / Vector (all permissive, except the gateway)

| Component | License |
|---|---|
| LangGraph | MIT |
| Qdrant | Apache-2.0 |
| bge-m3 (BAAI) | MIT |
| bge-reranker (BAAI) | MIT |
| **OpenRouter** | **Proprietary (accepted, isolated)** |

## Computer Vision (all permissive)

| Component | License |
|---|---|
| MediaPipe | Apache-2.0 |
| OpenCV (4.x) | Apache-2.0 |

## Changes we made for open-source / licensing correctness

### 1. Redis -> Valkey
- **Why**: Redis 7.4+ is source-available (RSALv2 / SSPLv1), which is **not** OSI open source.
  Redis 8+ adds AGPLv3 (strong copyleft), which is risky for a hosted SaaS.
- **Decision**: Use **Valkey** (BSD-3-Clause, Linux Foundation fork of Redis 7.2.4). It is a
  drop-in replacement; the same client libraries and Celery broker configuration work unchanged.
- See [adr/0002-valkey-over-redis.md](./adr/0002-valkey-over-redis.md).

### 2. ExerciseDB -> free-exercise-db
- **Why**: The popular ExerciseDB is distributed via RapidAPI as a proprietary/freemium API.
- **Decision**: Use **`yuhonas/free-exercise-db`** - 800+ exercises in JSON under the
  **Unlicense (public domain)**. Caveat: the repo's exercise **images** have unclear provenance,
  so we ingest the **data only** and source/generate our own media. `wger` data (CC-BY-SA) is an
  optional supplement with attribution.

### 3. RecipeNLG + Food.com -> Open Food Facts + curated data
- **Why**: RecipeNLG is **CC-BY-NC 4.0** and the common Food.com/Recipe1M datasets carry
  **non-commercial** restrictions. These **cannot** be used in a commercial SaaS.
- **Decision**: Use **Open Food Facts** (ODbL) for product/ingredient data, **USDA FoodData
  Central** (US public domain) for nutrition, and generate recipes via the LLM at runtime plus a
  small, permissively-licensed/curated seed set. We do not ship a restricted recipe dataset.

## Kept with a caveat

- **Open Food Facts**: ODbL (share-alike for the database). We attribute it and avoid publicly
  redistributing a derived database dump. Using it inside the product is fine.
- **USDA FoodData Central**: US Government public domain - ideal, no restrictions.
- **OpenRouter**: proprietary gateway. Accepted because we use **open-weight models** through it,
  and it is fully isolated behind the `LLMProvider` interface so we can move to self-hosted
  Ollama/vLLM with no business-logic changes.

## Compliance rules we follow

1. Keep a `NOTICE`/attribution file listing datasets (Open Food Facts, wger, free-exercise-db)
   and their licenses.
2. Never import a CC-BY-NC or otherwise non-commercial dataset into the product.
3. Prefer permissive (MIT/Apache/BSD) over copyleft for anything we link into our service.
4. Re-audit this list whenever a dependency or dataset is added, in the same PR.
