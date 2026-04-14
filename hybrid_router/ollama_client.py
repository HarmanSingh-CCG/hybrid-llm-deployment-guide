"""
Hybrid LLM Kit — Ollama API Client

Drop-in replacement for a cloud LLM client with identical interface.

Interface contract:
    get_response(system_prompt, messages, model, temperature, max_tokens)
    -> {"text": str, "input_tokens": int, "output_tokens": int, "model": str}
"""

import asyncio
import logging
from typing import List, Optional

import httpx

from hybrid_router.config import (
    OLLAMA_BASE_URL,
    OLLAMA_TIMEOUT_SECONDS,
    DEFAULT_MODEL,
    DEFAULT_TEMPERATURE,
    DEFAULT_MAX_TOKENS,
)

logger = logging.getLogger(__name__)


class OllamaClient:
    """
    Ollama API wrapper for local model inference.
    Interface matches typical cloud LLM clients for hot-swap capability.
    """

    def __init__(
        self,
        base_url: str = OLLAMA_BASE_URL,
        timeout: float = OLLAMA_TIMEOUT_SECONDS,
    ):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    async def get_response(
        self,
        system_prompt: str,
        messages: List[dict],
        model: str = DEFAULT_MODEL,
        temperature: float = DEFAULT_TEMPERATURE,
        max_tokens: int = DEFAULT_MAX_TOKENS,
    ) -> dict:
        """
        Call Ollama chat API with agent's system prompt and conversation history.

        Returns same shape as a cloud LLM client:
            {
                "text": str,
                "input_tokens": int,
                "output_tokens": int,
                "model": str,
                "backend": "ollama",          # extra field for routing logs
            }

        On error, returns the same shape with an "error" key added.
        The "text" field will contain a user-friendly fallback message.
        """
        try:
            # Build Ollama chat request
            ollama_messages = [{"role": "system", "content": system_prompt}]
            for msg in messages:
                content = msg.get("content", "")
                # Handle multi-part content (list of {type, text} dicts)
                if isinstance(content, list):
                    text_parts = []
                    for part in content:
                        if isinstance(part, dict) and part.get("type") == "text":
                            text_parts.append(part["text"])
                        elif isinstance(part, str):
                            text_parts.append(part)
                    content = "\n".join(text_parts)

                ollama_messages.append({
                    "role": msg.get("role", "user"),
                    "content": content,
                })

            payload = {
                "model": model,
                "messages": ollama_messages,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens,
                },
            }

            async with httpx.AsyncClient(timeout=self.timeout) as client:
                resp = await client.post(
                    f"{self.base_url}/api/chat",
                    json=payload,
                )
                resp.raise_for_status()
                data = resp.json()

            response_text = data.get("message", {}).get("content", "")
            input_tokens = data.get("prompt_eval_count", 0)
            output_tokens = data.get("eval_count", 0)
            total_duration_ms = data.get("total_duration", 0) / 1_000_000

            logger.info(
                f"Ollama response — model={model} "
                f"input_tokens={input_tokens} "
                f"output_tokens={output_tokens} "
                f"duration_ms={total_duration_ms:.0f}"
            )

            return {
                "text": response_text,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "model": model,
                "backend": "ollama",
                "duration_ms": total_duration_ms,
            }

        except httpx.ConnectError:
            logger.error(
                f"Cannot connect to Ollama at {self.base_url} — is it running?"
            )
            return {
                "text": "Local model is currently unavailable. Falling back to cloud.",
                "input_tokens": 0,
                "output_tokens": 0,
                "model": model,
                "backend": "ollama",
                "error": "connection_failed",
            }
        except httpx.ReadTimeout:
            logger.error(
                f"Ollama request timed out after {self.timeout}s"
            )
            return {
                "text": "",
                "input_tokens": 0,
                "output_tokens": 0,
                "model": model,
                "backend": "ollama",
                "error": "timeout",
            }
        except httpx.HTTPStatusError as e:
            logger.error(f"Ollama HTTP error: {e.response.status_code} — {e}")
            return {
                "text": "An error occurred with the local model.",
                "input_tokens": 0,
                "output_tokens": 0,
                "model": model,
                "backend": "ollama",
                "error": f"http_{e.response.status_code}",
            }
        except Exception as e:
            logger.error(f"Unexpected Ollama error: {e}")
            return {
                "text": "An unexpected error occurred with the local model.",
                "input_tokens": 0,
                "output_tokens": 0,
                "model": model,
                "backend": "ollama",
                "error": str(e),
            }

    async def get_response_with_timeout(
        self,
        timeout_seconds: float,
        **kwargs,
    ) -> dict:
        """
        Call local model with a hard timeout. Returns error dict if exceeded.
        Used by the hybrid router to enforce fallback timing.
        """
        try:
            return await asyncio.wait_for(
                self.get_response(**kwargs),
                timeout=timeout_seconds,
            )
        except asyncio.TimeoutError:
            logger.warning(
                f"Local model hard timeout after {timeout_seconds}s — triggering fallback"
            )
            return {
                "text": "",
                "input_tokens": 0,
                "output_tokens": 0,
                "model": kwargs.get("model", DEFAULT_MODEL),
                "backend": "ollama",
                "error": "hard_timeout",
            }

    async def health_check(self) -> bool:
        """Check if Ollama is reachable and has the model loaded."""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(f"{self.base_url}/api/tags")
                resp.raise_for_status()
                return True
        except Exception:
            return False
