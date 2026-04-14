# Intelligent Routing

## The Complexity Scoring Approach

Don't try to build a perfect classifier. A simple heuristic that's right 80% of the time with a fallback is better than a complex system that fails unpredictably.

```python
def assess_complexity(agent_name: str, message: str, conversation_depth: int) -> int:
    """Score request complexity from 1-10."""
    score = 5  # Default: medium

    # High complexity keywords → cloud API
    HIGH_KEYWORDS = [
        "estimate", "architect", "strategy", "compare",
        "analyze risks", "recommend approach", "trade-offs"
    ]
    # Low complexity keywords → local model
    LOW_KEYWORDS = [
        "summarize", "list", "format", "template",
        "clarify", "define", "what is"
    ]

    for kw in HIGH_KEYWORDS:
        if kw in message.lower():
            score += 2
            break

    for kw in LOW_KEYWORDS:
        if kw in message.lower():
            score -= 2
            break

    # Long messages tend to be more complex
    if len(message) > 500:
        score += 1
    elif len(message) < 50:
        score -= 1

    # Deep conversations accumulate complexity
    if conversation_depth > 10:
        score += 1

    # Per-agent overrides (strategic agents default to cloud)
    if agent_name in HIGH_TIER_AGENTS:
        score += 2

    return max(1, min(10, score))
```

## The Routing Decision

```python
async def route_request(agent, message, conversation):
    score = assess_complexity(agent.name, message, len(conversation))

    if score > 7:
        return await call_cloud_api(agent, message, conversation)

    try:
        # Give local model 45 seconds
        result = await asyncio.wait_for(
            call_local_model(agent, message, conversation),
            timeout=45.0
        )
        if result.get("error"):
            raise Exception(result["error"])
        result["backend"] = "local"
        return result
    except (asyncio.TimeoutError, Exception):
        # Graceful fallback to cloud
        result = await call_cloud_api(agent, message, conversation)
        result["backend"] = "cloud (local fallback)"
        return result
```

## Timeout Orchestration

These timeouts work together — get them wrong and users wait forever:

| Layer | Timeout | Purpose |
|-------|---------|---------|
| Hybrid router | **45s** | Force fallback decision |
| Ollama HTTP client | 120s | Allow slow cold-start |
| Reverse proxy | 120s | Match Ollama timeout |

**The 45s < 120s relationship is critical.** The router gives up on the local model before the HTTP client times out. This means the user gets a cloud response instead of a timeout error.

---
[<- Previous: Setting Up Ollama](04-ollama-setup.md) | [Home](../README.md) | [Next: Security Architecture ->](06-security-architecture.md)
