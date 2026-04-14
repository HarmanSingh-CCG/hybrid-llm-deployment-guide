"""
Hybrid LLM Kit — Hybrid Router

Routes agent requests to a local model or cloud API based on:
1. Task complexity score (from capability_assessor)
2. Agent tier and per-agent config
3. Ollama availability (auto-fallback to cloud if down)
4. User override (force_backend parameter)

Every routing decision is logged. Audit logging for all routing decisions.
"""

import logging
from datetime import datetime
from typing import Optional

from hybrid_router.ollama_client import OllamaClient
from hybrid_router.prompt_translator import translate_system_prompt, translate_messages
from hybrid_router.capability_assessor import assess_complexity
from hybrid_router.config import (
    ROUTE_TO_CLAUDE_THRESHOLD,
    ROUTE_TO_GEMMA_THRESHOLD,
    GEMMA_FALLBACK_TIMEOUT,
    AGENT_GEMMA_CONFIG,
    LOG_FILE,
    DEFAULT_MODEL,
    CLAUDE_DEFAULT_MODEL,
    CLAUDE_DEFAULT_TEMPERATURE,
    CLAUDE_DEFAULT_MAX_TOKENS,
)

logger = logging.getLogger(__name__)


class HybridRouter:
    """
    Routes agent requests to a local model or cloud API based on task complexity.

    Usage:
        from hybrid_router.hybrid_router import HybridRouter
        from hybrid_router.ollama_client import OllamaClient

        router = HybridRouter(
            claude_client=existing_cloud_client,
            ollama_client=OllamaClient(),
        )

        result = await router.route_request(
            agent_name="analyst",
            system_prompt=agent_config["system_prompt"],
            messages=conversation_history,
        )
        # result = {"text": "...", "input_tokens": N, "output_tokens": N,
        #           "model": "...", "backend": "gemma"|"claude"}
    """

    def __init__(self, claude_client, ollama_client: OllamaClient):
        """
        Args:
            claude_client: Existing cloud LLM client instance
            ollama_client: OllamaClient instance pointing to local Ollama
        """
        self.claude = claude_client
        self.ollama = ollama_client

    async def route_request(
        self,
        agent_name: str,
        system_prompt: str,
        messages: list,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        force_backend: Optional[str] = None,
    ) -> dict:
        """
        Route a request to local model or cloud API.

        Args:
            agent_name: Name of the agent handling this request
            system_prompt: The agent's full system prompt
            messages: Conversation history [{role, content}, ...]
            model: Override model name (optional)
            temperature: Override temperature (optional)
            max_tokens: Override max tokens (optional)
            force_backend: "claude" or "gemma" to bypass routing logic

        Returns:
            Same shape as cloud client get_response():
            {"text", "input_tokens", "output_tokens", "model", "backend"}
        """
        # --- User override ---
        if force_backend == "claude":
            result = await self._call_claude(
                system_prompt, messages, model, temperature, max_tokens
            )
            self._log_routing(agent_name, 0, "User forced Claude", result)
            return result

        if force_backend == "gemma":
            result = await self._call_gemma(
                agent_name, system_prompt, messages, model, temperature, max_tokens
            )
            self._log_routing(agent_name, 0, "User forced Gemma", result)
            return result

        # --- Check if agent supports local model ---
        agent_config = AGENT_GEMMA_CONFIG.get(agent_name.lower(), {})
        if not agent_config.get("gemma_capable", True):
            result = await self._call_claude(
                system_prompt, messages, model, temperature, max_tokens
            )
            self._log_routing(agent_name, 10, "Agent not local-model-capable", result)
            return result

        # --- Assess complexity ---
        user_message = messages[-1].get("content", "") if messages else ""
        if isinstance(user_message, list):
            # Handle multi-part content
            user_message = " ".join(
                p.get("text", "") for p in user_message if isinstance(p, dict)
            )
        complexity = assess_complexity(agent_name, user_message, len(messages))

        # --- Route based on score ---
        if complexity.score > ROUTE_TO_CLAUDE_THRESHOLD:
            # High complexity -> Claude
            logger.info(
                f"Routing to Claude — agent={agent_name} "
                f"score={complexity.score} reason={complexity.reason}"
            )
            result = await self._call_claude(
                system_prompt, messages, model, temperature, max_tokens
            )
            self._log_routing(
                agent_name, complexity.score, complexity.reason, result
            )
            return result

        elif complexity.score >= ROUTE_TO_GEMMA_THRESHOLD:
            # Medium complexity -> try local model with timeout, fall back to Claude
            logger.info(
                f"Routing to local model (medium) — agent={agent_name} "
                f"score={complexity.score} reason={complexity.reason}"
            )
            result = await self._call_gemma_with_fallback(
                agent_name, system_prompt, messages, model, temperature, max_tokens
            )
            self._log_routing(
                agent_name, complexity.score, complexity.reason, result
            )
            return result

        else:
            # Low complexity -> local model
            logger.info(
                f"Routing to local model — agent={agent_name} "
                f"score={complexity.score} reason={complexity.reason}"
            )
            result = await self._call_gemma_with_fallback(
                agent_name, system_prompt, messages, model, temperature, max_tokens
            )
            self._log_routing(
                agent_name, complexity.score, complexity.reason, result
            )
            return result

    async def _call_claude(
        self,
        system_prompt: str,
        messages: list,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> dict:
        """Call cloud API via existing client."""
        result = await self.claude.get_response(
            system_prompt=system_prompt,
            messages=messages,
            model=model or CLAUDE_DEFAULT_MODEL,
            temperature=temperature or CLAUDE_DEFAULT_TEMPERATURE,
            max_tokens=max_tokens or CLAUDE_DEFAULT_MAX_TOKENS,
        )
        result["backend"] = "claude"
        return result

    async def _call_gemma(
        self,
        agent_name: str,
        system_prompt: str,
        messages: list,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> dict:
        """Call local model via Ollama with prompt translation."""
        agent_config = AGENT_GEMMA_CONFIG.get(agent_name.lower(), {})
        gemma_model = model or agent_config.get("gemma_model", DEFAULT_MODEL)
        gemma_max_tokens = max_tokens or agent_config.get("gemma_max_tokens", 4096)

        translated_prompt = translate_system_prompt(system_prompt, agent_name)
        translated_msgs = translate_messages(messages)

        return await self.ollama.get_response(
            system_prompt=translated_prompt,
            messages=translated_msgs,
            model=gemma_model,
            temperature=temperature or 0.3,
            max_tokens=gemma_max_tokens,
        )

    async def _call_gemma_with_fallback(
        self,
        agent_name: str,
        system_prompt: str,
        messages: list,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> dict:
        """Try local model with timeout. Fall back to Claude on any error."""
        agent_config = AGENT_GEMMA_CONFIG.get(agent_name.lower(), {})
        gemma_model = model or agent_config.get("gemma_model", DEFAULT_MODEL)
        gemma_max_tokens = max_tokens or agent_config.get("gemma_max_tokens", 4096)

        translated_prompt = translate_system_prompt(system_prompt, agent_name)
        translated_msgs = translate_messages(messages)

        result = await self.ollama.get_response_with_timeout(
            timeout_seconds=GEMMA_FALLBACK_TIMEOUT,
            system_prompt=translated_prompt,
            messages=translated_msgs,
            model=gemma_model,
            temperature=temperature or 0.3,
            max_tokens=gemma_max_tokens,
        )

        if result.get("error"):
            logger.info(
                f"Local model failed ({result['error']}), falling back to Claude"
            )
            result = await self._call_claude(
                system_prompt, messages, model, temperature, max_tokens
            )
            result["backend"] = "claude (local fallback)"
            return result

        return result

    def _log_routing(
        self,
        agent_name: str,
        complexity_score: int,
        reason: str,
        result: dict,
    ) -> None:
        """
        Append routing decision to the adapter log.
        Audit logging for all routing decisions.
        """
        try:
            now = datetime.now().strftime("%Y-%m-%d %H:%M")
            backend = result.get("backend", "unknown")
            input_tokens = result.get("input_tokens", 0)
            output_tokens = result.get("output_tokens", 0)
            duration = result.get("duration_ms", "N/A")
            error = result.get("error", "")

            entry = (
                f"\n## {now} — Hybrid Router\n"
                f"**Agent:** {agent_name}\n"
                f"**Backend Used:** {backend}\n"
                f"**Complexity Score:** {complexity_score}\n"
                f"**Routing Reason:** {reason}\n"
                f"**Input Tokens:** {input_tokens}\n"
                f"**Output Tokens:** {output_tokens}\n"
                f"**Latency:** {duration}ms\n"
                f"**Security Notes:** {f'Error: {error}' if error else 'None'}\n"
                f"---\n"
            )

            with open(LOG_FILE, "a") as f:
                f.write(entry)

        except Exception as e:
            # Logging failure should never break the response
            logger.error(f"Failed to write hybrid router log: {e}")
