# 04 - Multi-Agent System (The AI Brain of VitalOS)

This is the core differentiator of VitalOS. It is **designed and documented now**, scaffolded
as interfaces in Phase 0, and fully implemented in Phase 4. It is built on **LangGraph** using a
**supervisor (orchestrator) pattern**.

## Design goals

- **Collaboration, not silos**: agents work together toward one coherent answer.
- **Extensibility**: add a new agent without modifying existing agents.
- **Correctness**: deterministic math (calories, macros, BMR/TDEE) is computed by typed backend
  services, never hallucinated by the LLM.
- **Reusability**: every agent capability is exposed as an MCP tool, reusable by any agent and by
  external MCP clients.
- **Swappable models**: all LLM calls go through the `LLMProvider` interface.

## Topology

```mermaid
flowchart TD
  user["User request"] --> supervisor["Supervisor / Router agent (LangGraph)"]
  supervisor --> workout["Workout Coach"]
  supervisor --> nutrition["Nutrition Coach"]
  supervisor --> recipe["Recipe Assistant"]
  supervisor --> grocery["Grocery Planner"]
  supervisor --> progress["Progress Coach"]
  supervisor --> science["Science Assistant"]
  supervisor --> analytics["Analytics Assistant"]
  workout --> tools["Shared tools via MCP servers"]
  nutrition --> tools
  recipe --> tools
  grocery --> tools
  progress --> tools
  science --> tools
  analytics --> tools
  tools --> mcpEx["Exercise MCP"]
  tools --> mcpNut["Nutrition MCP"]
  tools --> mcpRec["Recipe MCP"]
  tools --> mcpSci["Science MCP"]
  tools --> mcpVis["Vision MCP"]
  tools --> mcpWear["Wearable MCP"]
  workout -.retrieval.-> rag["RAG: Qdrant + bge-m3 + reranker"]
  science -.retrieval.-> rag
  supervisor -.completions.-> llm["LLMProvider -> OpenRouter"]
```

## The agents

| Agent | Responsibility | Primary tools (MCP) |
|---|---|---|
| Supervisor / Router | Interpret intent, delegate, aggregate, ensure a single coherent response | (routing only) |
| Workout Coach | Program design, adaptation, progressive overload, form guidance | Exercise MCP, Vision MCP, RAG |
| Nutrition Coach | Daily targets, meal plans, macro balancing | Nutrition MCP |
| Recipe Assistant | Recipe suggestions matching diet/allergies/budget | Recipe MCP, Nutrition MCP |
| Grocery Planner | Turn meal plans into grocery lists | Recipe MCP, Nutrition MCP |
| Progress Coach | Interpret trends, motivation, adjust goals | Analytics + Wearable MCP |
| Science Assistant | Evidence-based answers with citations | Science MCP, RAG |
| Analytics Assistant | Summaries, insights, anomaly detection | Analytics MCP |

## Supervisor pattern rules

- Specialists **never call each other directly**. They collaborate through the supervisor and a
  **shared state object**.
- The supervisor decides which specialist(s) to invoke, in what order, and how to merge results.
- Adding a new agent = register a node + routing rule. Existing agents are untouched (Open/Closed).

## Shared state

A single typed state object flows through the graph. Conceptually:

```python
class AgentState(TypedDict):
    user_profile: UserProfile        # goals, metrics, constraints
    messages: list[Message]          # conversation history
    retrieved_context: list[Chunk]   # RAG results
    tool_results: dict[str, Any]     # outputs from MCP tool calls
    plan: RoutingPlan                # supervisor's delegation plan
    final_response: str | None
```

Agents **read from and write to** this state rather than passing ad hoc arguments. This keeps
data flow explicit and testable.

## RAG (Retrieval-Augmented Generation)

- **Embeddings**: bge-m3 encodes fitness/nutrition/science content into vectors.
- **Store**: Qdrant holds vectors with metadata filters (source, topic, evidence level).
- **Reranker**: bge-reranker reorders candidates for precision before they enter the prompt.
- Used primarily by the **Science Assistant** and **Workout Coach** to ground answers in
  evidence rather than model memory.

```mermaid
flowchart LR
  q["Agent query"] --> emb["bge-m3 embed"]
  emb --> search["Qdrant top-k search"]
  search --> rerank["bge-reranker"]
  rerank --> ctx["Context injected into prompt"]
  ctx --> llm["LLMProvider"]
```

## MCP servers (tool layer)

Each domain capability is exposed as an MCP server, so agents (and external clients) share the
same tools. Interfaces are designed so new MCP servers can be added without changing business logic.

| MCP server | Example tools |
|---|---|
| Exercise MCP | `search_exercises`, `exercise_details`, `alternatives` |
| Nutrition MCP | `search_food`, `calculate_macros`, `meal_analysis` |
| Recipe MCP | `search_recipe`, `grocery_generation` |
| Science MCP | `search_research`, `summarize_paper`, `evidence_based_answers` |
| Vision MCP | `analyze_pose`, `count_reps`, `detect_exercise` |
| Wearable MCP | Apple Health, Google Health Connect, Garmin, Fitbit sync |

## LLM provider abstraction

All completions/embeddings requests go through a single interface:

```python
class LLMProvider(Protocol):
    async def complete(self, messages: list[Message], **opts) -> Completion: ...
    async def embed(self, texts: list[str]) -> list[Vector]: ...
```

`OpenRouterProvider` implements it today. `OllamaProvider` / `VLLMProvider` can be dropped in
later with zero changes to agents or services. See
[adr/0003-llm-provider-abstraction.md](./adr/0003-llm-provider-abstraction.md).

## Phasing

- **Phase 0**: define `LLMProvider`, `AgentState`, and MCP tool interfaces (stubs + tests). No
  live agents yet.
- **Phase 4**: implement RAG + the supervisor + specialist agents.
- **Phase 7**: implement the MCP servers as standalone processes.

## Adaptive learning (later)

Over time, the Progress Coach and Analytics Assistant feed outcomes (adherence, PRs, weight
trend) back into program/nutrition adaptation, so recommendations improve with real user data.
