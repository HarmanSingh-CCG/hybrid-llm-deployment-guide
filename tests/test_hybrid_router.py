"""Tests for hybrid_router.hybrid_router"""
import pytest
from hybrid_router.config import ROUTE_TO_CLAUDE_THRESHOLD, ROUTE_TO_GEMMA_THRESHOLD


def test_threshold_relationship():
    """Claude threshold must be greater than Gemma threshold."""
    assert ROUTE_TO_CLAUDE_THRESHOLD > ROUTE_TO_GEMMA_THRESHOLD


def test_threshold_range():
    """Thresholds should be within the 1-10 scoring range."""
    assert 1 <= ROUTE_TO_GEMMA_THRESHOLD <= 10
    assert 1 <= ROUTE_TO_CLAUDE_THRESHOLD <= 10


def test_routing_logic():
    """Test the routing decision logic without live backends."""
    from hybrid_router.capability_assessor import CapabilityAssessor

    assessor = CapabilityAssessor()

    # Simple request → should route local
    simple = assessor.assess("general", "What is a database?", 1)

    # Complex request → should route cloud or fallback
    complex_req = assessor.assess("strategist", "Analyze the architectural trade-offs and estimate effort for migrating our monolith", 10)

    assert simple.score < complex_req.score
