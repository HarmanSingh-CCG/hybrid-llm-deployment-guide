"""
Hybrid LLM Kit — Configuration
All settings for Ollama, routing, and per-agent thresholds in one place.
"""

import os

# ---------------------------------------------------------------------------
# Ollama Server
# ---------------------------------------------------------------------------
OLLAMA_BASE_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
OLLAMA_TIMEOUT_SECONDS = float(os.environ.get("OLLAMA_TIMEOUT", "120"))

# ---------------------------------------------------------------------------
# Model Configuration
# ---------------------------------------------------------------------------
DEFAULT_MODEL = os.environ.get("DEFAULT_MODEL", "my-local-model")
FALLBACK_MODEL = os.environ.get("FALLBACK_MODEL", "gemma3:27b")
DEFAULT_TEMPERATURE = 0.3
DEFAULT_MAX_TOKENS = 4096

# Cloud API (Anthropic Claude) defaults
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
CLAUDE_DEFAULT_MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-4-20250514")
CLAUDE_DEFAULT_TEMPERATURE = 0.3
CLAUDE_DEFAULT_MAX_TOKENS = 8192

# ---------------------------------------------------------------------------
# Hybrid Router — Complexity Thresholds
# ---------------------------------------------------------------------------
# Requests scored 1-10. Higher = more complex.
ROUTE_TO_CLAUDE_THRESHOLD = 7    # Score > 7 -> always Claude
ROUTE_TO_GEMMA_THRESHOLD = 4     # Score < 4 -> always local model
# Score 4-7 -> try local model, fall back to Claude on error/timeout

# Timeout for local model before falling back to Claude (seconds)
GEMMA_FALLBACK_TIMEOUT = 45.0

# ---------------------------------------------------------------------------
# Complexity Scoring — Keywords
# ---------------------------------------------------------------------------
HIGH_COMPLEXITY_KEYWORDS = [
    "estimate", "estimation", "t-shirt", "rom", "rough order",
    "architecture", "solution architecture", "integration design",
    "proposal", "scope document", "scope of work",
    "strategy", "strategic", "synthesize", "synthesis",
    "full document", "complete document", "generate the",
    "performance review", "quarterly review",
    "architecture decision", "design decision",
    "monthly report", "health report", "trend analysis",
    "resource allocation", "capacity planning",
    "requirements document", "business requirements",
    "functional spec", "non-functional",
]

LOW_COMPLEXITY_KEYWORDS = [
    "summarize", "summary", "what is", "define", "explain",
    "list", "show me", "how many", "count",
    "format", "reformat", "clean up",
    "hello", "hi", "help", "switch",
    "clarify", "question", "what do you think",
    "pros and cons", "compare",
    "status", "update",
]

# ---------------------------------------------------------------------------
# Per-Agent Configuration
# ---------------------------------------------------------------------------
# Agents that default to higher complexity scores (strategic tier)
HIGH_TIER_AGENTS = ["strategist"]

# Per-agent overrides (agent_name -> settings dict)
AGENT_GEMMA_CONFIG = {
    "analyst": {
        "gemma_capable": True,
        "gemma_model": DEFAULT_MODEL,
        "gemma_max_tokens": 4096,
        "complexity_threshold_override": None,  # Use global defaults
    },
    "architect": {
        "gemma_capable": True,
        "gemma_model": DEFAULT_MODEL,
        "gemma_max_tokens": 4096,
        "complexity_threshold_override": None,
    },
    "reviewer": {
        "gemma_capable": True,
        "gemma_model": DEFAULT_MODEL,
        "gemma_max_tokens": 4096,
        "complexity_threshold_override": None,
    },
    "strategist": {
        "gemma_capable": True,
        "gemma_model": DEFAULT_MODEL,
        "gemma_max_tokens": 4096,
        "complexity_threshold_override": 5,  # Lower threshold = more goes to Claude
    },
}

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
LOG_FILE = os.environ.get(
    "HYBRID_LOG_FILE",
    "./logs/hybrid_router.log",
)
