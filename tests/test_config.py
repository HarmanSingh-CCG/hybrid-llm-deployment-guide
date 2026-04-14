"""Tests for hybrid_router.config"""
import os
import pytest


def test_config_imports():
    """Config module should import without errors."""
    from hybrid_router.config import (
        OLLAMA_BASE_URL,
        DEFAULT_MODEL,
        ROUTE_TO_CLAUDE_THRESHOLD,
        ROUTE_TO_GEMMA_THRESHOLD,
        GEMMA_FALLBACK_TIMEOUT,
    )
    assert isinstance(OLLAMA_BASE_URL, str)
    assert isinstance(DEFAULT_MODEL, str)
    assert isinstance(ROUTE_TO_CLAUDE_THRESHOLD, (int, float))
    assert isinstance(ROUTE_TO_GEMMA_THRESHOLD, (int, float))
    assert isinstance(GEMMA_FALLBACK_TIMEOUT, (int, float))


def test_thresholds_are_valid():
    """Claude threshold must be higher than Gemma threshold."""
    from hybrid_router.config import ROUTE_TO_CLAUDE_THRESHOLD, ROUTE_TO_GEMMA_THRESHOLD
    assert ROUTE_TO_CLAUDE_THRESHOLD > ROUTE_TO_GEMMA_THRESHOLD


def test_timeout_is_positive():
    """Fallback timeout must be positive."""
    from hybrid_router.config import GEMMA_FALLBACK_TIMEOUT
    assert GEMMA_FALLBACK_TIMEOUT > 0


def test_high_complexity_keywords_exist():
    """Should have at least some high complexity keywords."""
    from hybrid_router.config import HIGH_COMPLEXITY_KEYWORDS
    assert len(HIGH_COMPLEXITY_KEYWORDS) > 0
    assert all(isinstance(kw, str) for kw in HIGH_COMPLEXITY_KEYWORDS)


def test_low_complexity_keywords_exist():
    """Should have at least some low complexity keywords."""
    from hybrid_router.config import LOW_COMPLEXITY_KEYWORDS
    assert len(LOW_COMPLEXITY_KEYWORDS) > 0
    assert all(isinstance(kw, str) for kw in LOW_COMPLEXITY_KEYWORDS)
