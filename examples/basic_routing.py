#!/usr/bin/env python3
"""
Basic Routing Example — Hybrid LLM Kit

Demonstrates the simplest possible hybrid routing:
send a request, let the router decide local vs cloud.

Usage:
    source .venv/bin/activate
    python examples/basic_routing.py
"""

import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from hybrid_router.capability_assessor import CapabilityAssessor
from hybrid_router.config import ROUTE_TO_CLAUDE_THRESHOLD, ROUTE_TO_GEMMA_THRESHOLD


async def main():
    assessor = CapabilityAssessor()

    # Test different request types
    test_messages = [
        ("analyst", "Summarize the meeting notes from yesterday"),
        ("analyst", "What are the key risks in this project proposal?"),
        ("architect", "Compare REST vs GraphQL for our new microservice"),
        ("general", "What is a load balancer?"),
    ]

    print("Hybrid LLM Kit — Routing Demo")
    print("=" * 60)
    print(f"Cloud threshold: > {ROUTE_TO_CLAUDE_THRESHOLD}")
    print(f"Local threshold: < {ROUTE_TO_GEMMA_THRESHOLD}")
    print(f"Between: try local first, fall back to cloud")
    print("=" * 60)

    for agent, message in test_messages:
        result = assessor.assess(agent_name=agent, message=message, conversation_depth=1)

        if result.score > ROUTE_TO_CLAUDE_THRESHOLD:
            route = "CLOUD API"
        elif result.score < ROUTE_TO_GEMMA_THRESHOLD:
            route = "LOCAL MODEL"
        else:
            route = "LOCAL (cloud fallback)"

        print(f"\n  Agent: {agent}")
        print(f"  Message: {message[:60]}...")
        print(f"  Score: {result.score}/10 — {result.reason}")
        print(f"  Route: {route}")

    print("\n" + "=" * 60)
    print("To send actual requests, set OLLAMA_URL and ANTHROPIC_API_KEY in .env")
    print()
    print("Full hybrid wiring example:")
    print("  from hybrid_router.cloud_client import CloudClient")
    print("  from hybrid_router.ollama_client import OllamaClient")
    print("  from hybrid_router.hybrid_router import HybridRouter")
    print()
    print("  router = HybridRouter(")
    print("      claude_client=CloudClient(),   # reads ANTHROPIC_API_KEY from env")
    print("      ollama_client=OllamaClient(),  # reads OLLAMA_URL from env")
    print("  )")
    print("  result = await router.route_request(agent_name='analyst', ...)")
    print("  print(result['backend'])  # 'local', 'claude', or 'claude (local fallback)'")


if __name__ == "__main__":
    asyncio.run(main())
