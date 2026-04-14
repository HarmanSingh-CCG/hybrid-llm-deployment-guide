"""
Hybrid LLM Kit — Cloud API Client (Anthropic Claude)

Drop-in cloud backend for the HybridRouter. Matches the same interface
as OllamaClient so the router can swap between local and cloud seamlessly.

Interface contract (same as OllamaClient):
    get_response(system_prompt, messages, model, temperature, max_tokens)
    -> {"text": str, "input_tokens": int, "output_tokens": int, "model": str}

Usage:
    from hybrid_router.cloud_client import CloudClient

    client = CloudClient()  # reads ANTHROPIC_API_KEY from environment
    result = await client.get_response(
        system_prompt="You are a helpful assistant.",
        messages=[{"role": "user", "content": "Hello"}],
    )
"""

import os
import logging
from typing import List, Optional

import anthropic

from hybrid_router.config import (
    ANTHROPIC_API_KEY,
    CLAUDE_DEFAULT_MODEL,
    CLAUDE_DEFAULT_TEMPERATURE,
    CLAUDE_DEFAULT_MAX_TOKENS,
)

logger = logging.getLogger(__name__)


class CloudClient:
    """
    Anthropic Claude API wrapper for cloud LLM inference.
    Interface matches OllamaClient for hot-swap capability.
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the Anthropic client.

        Args:
            api_key: Anthropic API key. If not provided, reads from
                     ANTHROPIC_API_KEY environment variable.

        Raises:
            ValueError: If no API key is found.
        """
        key = api_key or ANTHROPIC_API_KEY
        if not key:
            raise ValueError(
                "ANTHROPIC_API_KEY not set. "
                "Set it in .env or pass api_key to CloudClient()."
            )
        self.client = anthropic.Anthropic(api_key=key)

    async def get_response(
        self,
        system_prompt: str,
        messages: List[dict],
        model: str = CLAUDE_DEFAULT_MODEL,
        temperature: float = CLAUDE_DEFAULT_TEMPERATURE,
        max_tokens: int = CLAUDE_DEFAULT_MAX_TOKENS,
    ) -> dict:
        """
        Call the Claude API and return a response.

        Returns the same dict shape as OllamaClient.get_response():
            {
                "text": str,           # Model's response text
                "input_tokens": int,   # Tokens used for input
                "output_tokens": int,  # Tokens used for output
                "model": str,          # Model name used
            }

        Never raises exceptions — returns error text in the "text" field
        so the hybrid router can handle failures gracefully.
        """
        try:
            response = self.client.messages.create(
                model=model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_prompt,
                messages=messages,
            )

            # Extract text from content blocks
            response_text = ""
            for block in response.content:
                if hasattr(block, "text"):
                    response_text += block.text

            result = {
                "text": response_text,
                "input_tokens": response.usage.input_tokens,
                "output_tokens": response.usage.output_tokens,
                "model": model,
            }

            logger.info(
                f"Cloud API call — model={model} "
                f"input_tokens={result['input_tokens']} "
                f"output_tokens={result['output_tokens']}"
            )

            return result

        except anthropic.RateLimitError:
            logger.error("Cloud API rate limit exceeded")
            return {
                "text": "Cloud API rate limit exceeded. Please try again in a moment.",
                "input_tokens": 0,
                "output_tokens": 0,
                "model": model,
                "error": "rate_limit",
            }
        except anthropic.AuthenticationError:
            logger.error("Cloud API authentication failed — check ANTHROPIC_API_KEY")
            return {
                "text": "Cloud API authentication failed. Check your ANTHROPIC_API_KEY.",
                "input_tokens": 0,
                "output_tokens": 0,
                "model": model,
                "error": "auth_failed",
            }
        except anthropic.APIError as e:
            logger.error(f"Cloud API error: {e}")
            return {
                "text": "Cloud API encountered an error. Please try again.",
                "input_tokens": 0,
                "output_tokens": 0,
                "model": model,
                "error": str(e),
            }
        except Exception as e:
            logger.error(f"Unexpected error calling cloud API: {e}")
            return {
                "text": "An unexpected error occurred with the cloud API.",
                "input_tokens": 0,
                "output_tokens": 0,
                "model": model,
                "error": str(e),
            }
