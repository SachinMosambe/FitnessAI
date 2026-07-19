# ADR 0003 - LLM provider abstraction

- Status: Accepted
- Date: 2026-07-19

## Context

VitalOS uses LLMs for the multi-agent system, RAG, and content generation. The requested gateway
is OpenRouter, which is a proprietary hosted service (though it serves open-weight models). Our
open-source commitment and long-term flexibility require that we are not locked to any single
provider, and that we can move to self-hosted models (Ollama/vLLM) later.

## Decision

Define a single `LLMProvider` interface and route **all** model calls through it:

```python
class LLMProvider(Protocol):
    async def complete(self, messages: list[Message], **opts) -> Completion: ...
    async def embed(self, texts: list[str]) -> list[Vector]: ...
```

- `OpenRouterProvider` is the initial implementation.
- Business logic, agents, and services depend only on the interface (dependency injection).
- Configuration (model name, base URL, API key) comes from environment variables.

## Consequences

- Pros: OpenRouter is fully isolated; swapping to `OllamaProvider`/`VLLMProvider` requires no
  business-logic changes; easy to mock in tests.
- Cons: we must keep the interface minimal and provider-agnostic (no leaking OpenRouter-specific
  concepts).
- This is the single, documented exception to "100% open source": the gateway is proprietary,
  but replaceable.
