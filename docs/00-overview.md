# 00 - Project Overview

## What is VitalOS?

VitalOS is an **AI-Powered Personal Health & Fitness Operating System**. It is not a demo
or a single-purpose app - it is a scalable SaaS platform designed to eventually serve
thousands of users, each with a personalized, adaptive fitness and nutrition experience.

The goal is to make it feel like every user has a professional coach available 24/7.

## Vision

Combine, in one coherent product:

- Personalized workout generation
- Personalized nutrition planning
- AI coaching (multi-agent)
- Scientific, evidence-based fitness knowledge (RAG)
- Computer vision for form and rep tracking
- Progress analytics and trend analysis
- Recipe recommendations and grocery planning
- Wearable integrations
- Adaptive AI that learns from user progress over time

The AI continuously learns from user progress and improves recommendations.

## Target users

- Beginners who need guidance and structure.
- Intermediate/advanced lifters who want adaptive programming and analytics.
- People with dietary constraints (allergies, vegetarian/vegan, budget, regional cuisines).
- Users who want home or gym workouts based on available equipment.

## Core principles

Every decision prioritizes:

- Clean Architecture and SOLID principles
- Modular, feature-based design
- Scalability and maintainability
- Security and accessibility
- Performance and production readiness
- Excellent developer experience

Explicitly avoided: messy code, duplicated logic, giant files, magic values, hardcoded
config, tight coupling, and unfinished/placeholder features.

## Open-source commitment

Everything we ship is open source, with a small, documented exception for the LLM gateway
(OpenRouter), which is isolated behind a swappable provider interface. See
[03-open-source-audit.md](./03-open-source-audit.md) for the full license review, including
the swaps we made for licensing correctness (Redis -> Valkey, ExerciseDB -> free-exercise-db,
RecipeNLG/Food.com -> Open Food Facts + curated data).

## What "done" means

VitalOS is successful when it is a maintainable, production-ready platform that could
realistically evolve into a commercial SaaS product - with type safety, error handling,
validation, logging, tests, responsive and accessible UI, a security review, and
documentation for every major feature.

## Scope of the first build (Phase 0)

The first build delivers the **foundation only**: a runnable monorepo (Docker Compose infra,
FastAPI backend, Next.js frontend, auth, CI) plus this documentation suite and stubbed
multi-agent interfaces. Feature phases follow one at a time. See [05-roadmap.md](./05-roadmap.md).
