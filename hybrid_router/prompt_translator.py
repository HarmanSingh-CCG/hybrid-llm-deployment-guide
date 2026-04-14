"""
Hybrid LLM Kit — Prompt Translator

Adapts cloud-API-optimized system prompts for local models.
Preserves security rules verbatim while adjusting formatting
guidance for the local model's output characteristics.
"""

import re
from typing import List


# Local models tend to be more verbose than cloud frontier models.
# This prefix is prepended to all system prompts to enforce conciseness.
GEMMA_CONCISENESS_PREFIX = (
    "IMPORTANT OUTPUT RULES: "
    "Be concise and precise. Use markdown formatting. "
    "Lead with the most important information. "
    "Do not repeat the question back to the user. "
    "Do not add unnecessary preambles or caveats. "
    "Do not say 'Great question!' or similar filler. "
    "Get straight to the answer.\n\n"
)


def translate_system_prompt(claude_prompt: str, agent_name: str = "") -> str:
    """
    Translate a cloud-API-optimized system prompt to work well with a local model.

    Adaptations:
    1. Prepend conciseness instructions (local models are more verbose)
    2. Replace cloud-specific file output hints with generic formatting
    3. Preserve security rules verbatim (non-negotiable)
    4. Keep all domain expertise, templates, and workflow instructions
    """
    prompt = claude_prompt

    # Replace cloud-specific file generation hints.
    # These reference platform-specific file generators the local model won't use.
    # Replace with generic output formatting guidance.
    prompt = re.sub(
        r"FILE OUTPUT:.*?(?=\n\n[A-Z]|\Z)",
        (
            "OUTPUT FORMAT: Format all responses as clean markdown. "
            "For full documents, include proper headers, sections, and tables. "
            "Structure output so it can be easily converted to PDF or HTML."
        ),
        prompt,
        flags=re.DOTALL,
    )

    return GEMMA_CONCISENESS_PREFIX + prompt


def translate_messages(messages: List[dict]) -> List[dict]:
    """
    Translate cloud API message format to Ollama/local model format.

    Handles:
    - Multi-part content (list of {type: "text", text: "..."} dicts)
    - Standard {role, content} messages (passed through as-is)
    """
    translated = []
    for msg in messages:
        role = msg.get("role", "user")
        content = msg.get("content", "")

        # Flatten multi-part content to plain text
        if isinstance(content, list):
            text_parts = []
            for part in content:
                if isinstance(part, dict) and part.get("type") == "text":
                    text_parts.append(part["text"])
                elif isinstance(part, str):
                    text_parts.append(part)
            content = "\n".join(text_parts)

        translated.append({"role": role, "content": content})

    return translated
