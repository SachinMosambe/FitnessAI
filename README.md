# VitalOS

AI-Powered Personal Health & Fitness Operating System.

## Quick start

```bash
cp .env.example .env
docker compose -f infra/compose/docker-compose.yml up --build
```

- Web: http://localhost:3001 (or 3000 if free)
- API docs: http://localhost:8000/docs
- Health: http://localhost:8000/health
- Metrics: http://localhost:8000/metrics

Seed sample data (after API is up):

```bash
docker compose -f infra/compose/docker-compose.yml exec api python scripts/ingest_exercises.py
docker compose -f infra/compose/docker-compose.yml exec api python scripts/ingest_nutrition.py
```

## Documentation

See [`docs/`](./docs/README.md) — the single source of truth for architecture, stack, and roadmap.

## Monorepo layout

```
apps/web          Next.js frontend
apps/backend      FastAPI backend + Celery worker
packages/shared-types   Zod contracts (FE)
infra/            Docker + Compose
scripts/          Data ingest & bootstrap
docs/             Architecture & roadmap
```

## License

Open source components are OSI-approved. OpenRouter is the sole proprietary gateway,
isolated behind `LLMProvider`. See `NOTICE` and `docs/03-open-source-audit.md`.
