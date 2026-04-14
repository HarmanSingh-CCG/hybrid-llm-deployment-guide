"""Tests for hybrid_router.capability_assessor"""
import pytest
from hybrid_router.capability_assessor import CapabilityAssessor


@pytest.fixture
def assessor():
    return CapabilityAssessor()


def test_score_is_in_range(assessor):
    """Score should always be between 1 and 10."""
    result = assessor.assess("general", "Hello world", 1)
    assert 1 <= result.score <= 10


def test_simple_request_scores_low(assessor):
    """Simple requests with low-complexity keywords should score low."""
    result = assessor.assess("general", "Summarize this document for me", 1)
    assert result.score <= 5


def test_complex_request_scores_high(assessor):
    """Complex requests with high-complexity keywords should score high."""
    result = assessor.assess("general", "Analyze the risks and estimate the effort required", 1)
    assert result.score >= 5


def test_short_message_lowers_score(assessor):
    """Very short messages should score lower."""
    result_short = assessor.assess("general", "Hi", 1)
    result_long = assessor.assess("general", "x" * 600, 1)
    assert result_short.score <= result_long.score


def test_deep_conversation_raises_score(assessor):
    """Deep conversations should score higher."""
    result_shallow = assessor.assess("general", "Tell me about databases", 1)
    result_deep = assessor.assess("general", "Tell me about databases", 15)
    assert result_deep.score >= result_shallow.score


def test_score_has_reason(assessor):
    """Assessment result should include a reason."""
    result = assessor.assess("general", "Hello", 1)
    assert isinstance(result.reason, str)
    assert len(result.reason) > 0


def test_score_clamped_at_boundaries(assessor):
    """Score should never go below 1 or above 10."""
    # Very simple + short + shallow → should be clamped at 1
    result = assessor.assess("general", "Hi", 0)
    assert result.score >= 1

    # Try to push score high
    result = assessor.assess("strategist", "Estimate and analyze the complex architecture risks for this proposal", 20)
    assert result.score <= 10
