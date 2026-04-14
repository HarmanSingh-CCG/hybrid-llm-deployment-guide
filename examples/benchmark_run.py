#!/usr/bin/env python3
"""
Benchmark Example — Hybrid LLM Kit

Runs the same prompts against the local model and measures latency,
token counts, and routing decisions. Useful for tuning thresholds.

Usage:
    source .venv/bin/activate
    python examples/benchmark_run.py
"""

import asyncio
import time
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from hybrid_router.ollama_client import OllamaClient
from hybrid_router.capability_assessor import CapabilityAssessor
from hybrid_router.config import OLLAMA_BASE_URL, DEFAULT_MODEL


BENCHMARK_PROMPTS = {
    "general": [
        {"name": "Simple Q&A", "prompt": "What is a reverse proxy?", "difficulty": "easy"},
        {"name": "Definition", "prompt": "Define microservices architecture in 3 sentences.", "difficulty": "easy"},
        {"name": "Comparison", "prompt": "Compare SQL and NoSQL databases. When would you use each?", "difficulty": "medium"},
    ],
    "analyst": [
        {"name": "Summary", "prompt": "Summarize the key risks of migrating a legacy system to the cloud.", "difficulty": "medium"},
        {"name": "Requirements", "prompt": "What questions should I ask before writing requirements for a new authentication system?", "difficulty": "medium"},
    ],
    "architect": [
        {"name": "Architecture", "prompt": "Design a high-level architecture for a real-time notification system that handles 10,000 concurrent users.", "difficulty": "hard"},
        {"name": "Trade-offs", "prompt": "Compare event-driven vs request-response architecture for an e-commerce checkout flow. Include pros, cons, and recommendation.", "difficulty": "hard"},
    ],
}


async def main():
    client = OllamaClient(base_url=OLLAMA_BASE_URL)
    assessor = CapabilityAssessor()

    print("Hybrid LLM Kit — Benchmark")
    print(f"Model: {DEFAULT_MODEL}")
    print("=" * 70)

    results = []

    for agent, tests in BENCHMARK_PROMPTS.items():
        print(f"\n--- Agent: {agent} ---")

        for test in tests:
            score = assessor.assess(agent, test["prompt"], 1)

            start = time.perf_counter()
            try:
                response = await asyncio.wait_for(
                    client.get_response(
                        system_prompt=f"You are a helpful {agent} assistant.",
                        messages=[{"role": "user", "content": test["prompt"]}],
                        model=DEFAULT_MODEL,
                    ),
                    timeout=60.0,
                )
                latency = time.perf_counter() - start
                error = response.get("error")
                output_tokens = response.get("output_tokens", 0)
                text_preview = response.get("text", "")[:80]
            except asyncio.TimeoutError:
                latency = 60.0
                error = "timeout"
                output_tokens = 0
                text_preview = "[TIMEOUT]"
            except Exception as e:
                latency = time.perf_counter() - start
                error = str(e)
                output_tokens = 0
                text_preview = f"[ERROR: {e}]"

            result = {
                "agent": agent,
                "test": test["name"],
                "difficulty": test["difficulty"],
                "score": score.score,
                "latency_ms": int(latency * 1000),
                "tokens": output_tokens,
                "error": error,
            }
            results.append(result)

            status = "OK" if not error else f"ERR: {error}"
            print(f"  {test['name']:20s} | Score: {score.score}/10 | "
                  f"{result['latency_ms']:5d}ms | {output_tokens:4d} tok | {status}")
            if not error:
                print(f"    Preview: {text_preview}...")

    # Summary
    print("\n" + "=" * 70)
    print("Summary:")
    ok_results = [r for r in results if not r["error"]]
    if ok_results:
        avg_latency = sum(r["latency_ms"] for r in ok_results) / len(ok_results)
        avg_tokens = sum(r["tokens"] for r in ok_results) / len(ok_results)
        print(f"  Successful: {len(ok_results)}/{len(results)}")
        print(f"  Avg latency: {avg_latency:.0f}ms")
        print(f"  Avg tokens: {avg_tokens:.0f}")
    else:
        print("  No successful responses. Is Ollama running?")


if __name__ == "__main__":
    asyncio.run(main())
