"""Tests for hybrid_router.cloud_client"""
import os
import pytest


def test_cloud_client_requires_api_key():
    """CloudClient should raise ValueError if no API key is set."""
    # Temporarily clear the env var
    original = os.environ.pop("ANTHROPIC_API_KEY", None)
    try:
        from hybrid_router.cloud_client import CloudClient
        with pytest.raises(ValueError, match="ANTHROPIC_API_KEY"):
            CloudClient(api_key="")
    finally:
        if original:
            os.environ["ANTHROPIC_API_KEY"] = original


def test_cloud_client_accepts_explicit_key():
    """CloudClient should accept an explicit API key."""
    from hybrid_router.cloud_client import CloudClient
    # This will init the Anthropic client but won't make a real API call
    client = CloudClient(api_key="sk-ant-test-fake-key-for-testing")
    assert client is not None
    assert client.client is not None


def test_cloud_client_interface_matches_ollama():
    """CloudClient should have the same get_response method signature."""
    from hybrid_router.cloud_client import CloudClient
    from hybrid_router.ollama_client import OllamaClient
    import inspect

    cloud_sig = inspect.signature(CloudClient.get_response)
    ollama_sig = inspect.signature(OllamaClient.get_response)

    cloud_params = set(cloud_sig.parameters.keys())
    ollama_params = set(ollama_sig.parameters.keys())

    # Both should have the same core params
    expected = {"self", "system_prompt", "messages", "model", "temperature", "max_tokens"}
    assert expected.issubset(cloud_params), f"CloudClient missing: {expected - cloud_params}"
    assert expected.issubset(ollama_params), f"OllamaClient missing: {expected - ollama_params}"
