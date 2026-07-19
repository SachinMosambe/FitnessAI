# VitalOS Backend Deployment (AWS-ready)

This document describes a production-oriented deployment layout for the VitalOS API (`apps/backend`).

## Architecture

- **API**: FastAPI on ECS Fargate or EKS behind an ALB
- **Database**: Amazon RDS PostgreSQL 16+ (asyncpg URL)
- **Cache / rate limit**: Amazon ElastiCache (Valkey/Redis) — optional; in-memory fallback exists
- **Workers**: Celery on ECS/EKS using the same container image as the API
- **Vector search**: Qdrant (self-hosted on ECS or Qdrant Cloud) — optional; local RAG chunks used if unavailable
- **LLM**: OpenRouter API key via Secrets Manager

## Environment variables

| Variable | Purpose |
|----------|---------|
| `DATABASE_URL` | `postgresql+asyncpg://...` RDS endpoint |
| `SECRET_KEY` | JWT signing key (long random string) |
| `CELERY_BROKER_URL` / `CELERY_RESULT_BACKEND` | Redis URLs |
| `VALKEY_URL` | Rate limiting backend (same Redis cluster is fine) |
| `OPENROUTER_API_KEY` | LLM completions/embeddings |
| `QDRANT_URL` / `QDRANT_COLLECTION` | Optional RAG vector store |
| `CORS_ORIGINS` | Comma-separated frontend origins |
| `APP_ENV` | Set to `production` in prod |

## Container build

```bash
cd apps/backend
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Worker process:

```bash
celery -A app.worker.celery_app worker --loglevel=info
```

## Database migrations

Run Alembic before serving traffic:

```bash
alembic upgrade head
```

Seed reference data:

```bash
python scripts/ingest_exercises.py
python scripts/ingest_nutrition.py
```

## AWS checklist

1. **RDS**: private subnets, security group allowing ECS tasks only
2. **Secrets Manager**: `SECRET_KEY`, `OPENROUTER_API_KEY`, DB credentials
3. **ALB**: HTTPS termination, health check on `/health` or `/readiness`
4. **ECS task definition**: CPU/memory for API; separate service for Celery workers
5. **CloudWatch**: ship JSON logs from Uvicorn/Celery; scrape `/metrics` via Prometheus adapter or CloudWatch agent
6. **WAF** (optional): rate-based rules complement app-level 120 req/min limit
7. **IAM**: task role with Secrets Manager read; no static keys in images

## Observability

- `GET /metrics` — Prometheus-style counters (`vitalos_http_requests_total`, by path/status)
- `GET /health`, `GET /readiness` — liveness/readiness (LLM configured flag on readiness)
- Correlation ID: `X-Correlation-ID` request/response header

## Security defaults

Middleware adds:

- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `Content-Security-Policy: default-src 'self'`
- Rate limit: 120 requests/minute per client IP (skipped for `/health`, `/metrics`)

## Optional dependencies

Install separately when needed:

```bash
pip install opencv-python-headless mediapipe
```

`qdrant-client`, `langgraph`, and `langchain-core` are listed in `requirements.txt` but the app runs without them using local fallbacks.

## Scaling notes

- Scale API tasks horizontally; ensure sticky sessions are **not** required (JWT stateless auth)
- Celery workers scale independently for vision pose tasks (`vitalos.analyze_pose`)
- Use RDS read replicas only for analytics/reporting queries, not writes
