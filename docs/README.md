# VitalOS Documentation

> AI-Powered Personal Health & Fitness Operating System

This `docs/` folder is the **single source of truth** for VitalOS. If the architecture,
stack, or scope changes, the change lands here first. We do not start coding a phase
until its documentation exists.

## Reading order

1. [00-overview.md](./00-overview.md) - what VitalOS is, vision, principles, and scope.
2. [01-architecture.md](./01-architecture.md) - system architecture and data flows (with diagrams).
3. [02-tech-stack.md](./02-tech-stack.md) - every technology, version, and rationale.
4. [03-open-source-audit.md](./03-open-source-audit.md) - license audit for every dependency and dataset.
5. [04-multi-agent-system.md](./04-multi-agent-system.md) - the AI brain: agents, supervisor, MCP, RAG.
6. [05-roadmap.md](./05-roadmap.md) - phased roadmap with per-phase checklists (progress tracker).
7. [adr/](./adr/) - Architecture Decision Records, one per key decision.

## How we work

Every phase follows the same loop:

```
Plan -> Design -> Implement -> Validate -> Document -> Test
```

- We build **one phase at a time**. No skipping ahead.
- Progress is tracked in [05-roadmap.md](./05-roadmap.md) via checkboxes.
- Each significant decision gets an ADR in [adr/](./adr/).

## Current status

- **Phases 0–8: implemented.** See the roadmap checkboxes.
- Foundation through production hardening are in the monorepo; iterate with real datasets and live OpenRouter keys as needed.
