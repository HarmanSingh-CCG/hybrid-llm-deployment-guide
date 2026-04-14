"""
Hybrid LLM Kit — Capability Assessor

Scores request complexity (1-10) to determine whether a request should
be routed to the local model or to a cloud API.

Scoring factors:
- Keywords indicating high/low complexity
- Agent tier (strategic agents get +2 bias toward cloud API)
- Message length (proxy for task complexity)
- Conversation depth (longer = more context needed)
"""

from dataclasses import dataclass

from hybrid_router.config import (
    HIGH_COMPLEXITY_KEYWORDS,
    LOW_COMPLEXITY_KEYWORDS,
    HIGH_TIER_AGENTS,
    AGENT_GEMMA_CONFIG,
    ROUTE_TO_CLAUDE_THRESHOLD,
)


@dataclass
class ComplexityScore:
    """Result of complexity assessment."""
    score: int          # 1-10, higher = more complex
    reason: str         # Why this score was given
    recommended: str    # "gemma" or "claude"


def assess_complexity(
    agent_name: str,
    user_message: str,
    history_length: int = 0,
) -> ComplexityScore:
    """
    Score the complexity of a request on a 1-10 scale.

    Args:
        agent_name: Which agent is handling this request
        user_message: The latest user message
        history_length: Number of prior messages in conversation

    Returns:
        ComplexityScore with score, reason, and recommended backend
    """
    score = 5  # Default: medium complexity
    reasons = []
    msg_lower = user_message.lower()

    # --- Agent tier bias ---
    if agent_name.lower() in HIGH_TIER_AGENTS:
        score += 2
        reasons.append(f"Strategic tier agent ({agent_name})")

    # --- Per-agent threshold override ---
    agent_config = AGENT_GEMMA_CONFIG.get(agent_name.lower(), {})
    threshold_override = agent_config.get("complexity_threshold_override")

    # --- High complexity keyword detection ---
    matched_high = False
    for kw in HIGH_COMPLEXITY_KEYWORDS:
        if kw in msg_lower:
            score += 2
            reasons.append(f"Complex keyword: '{kw}'")
            matched_high = True
            break  # One match is enough to shift the score

    # --- Low complexity keyword detection ---
    if not matched_high:
        for kw in LOW_COMPLEXITY_KEYWORDS:
            if kw in msg_lower:
                score -= 2
                reasons.append(f"Simple keyword: '{kw}'")
                break

    # --- Message length heuristic ---
    if len(user_message) > 500:
        score += 1
        reasons.append("Long message (>500 chars)")
    elif len(user_message) < 50:
        score -= 1
        reasons.append("Short message (<50 chars)")

    # --- Conversation depth ---
    if history_length > 10:
        score += 1
        reasons.append(f"Deep conversation ({history_length} messages)")

    # --- Clamp to 1-10 ---
    score = max(1, min(10, score))

    # --- Determine recommendation ---
    effective_threshold = (
        threshold_override
        if threshold_override is not None
        else ROUTE_TO_CLAUDE_THRESHOLD
    )
    recommended = "claude" if score > effective_threshold else "gemma"

    return ComplexityScore(
        score=score,
        reason="; ".join(reasons) if reasons else "Default medium complexity",
        recommended=recommended,
    )
