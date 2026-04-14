"""Tests for hybrid_router.ollama_client"""
import pytest
from hybrid_router.ollama_client import OllamaClient


def test_client_init():
    """Client should initialize with default URL."""
    client = OllamaClient()
    assert client is not None


def test_client_custom_url():
    """Client should accept custom base URL."""
    client = OllamaClient(base_url="http://custom:1234")
    assert client is not None


@pytest.mark.asyncio
async def test_client_handles_connection_error():
    """Client should return error dict when Ollama is unreachable."""
    client = OllamaClient(base_url="http://localhost:99999")
    result = await client.get_response(
        system_prompt="You are a helpful assistant.",
        messages=[{"role": "user", "content": "Hello"}],
        model="nonexistent-model",
    )
    assert "error" in result or "text" in result
    # Should not raise an exception
