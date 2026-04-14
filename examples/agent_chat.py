#!/usr/bin/env python3
"""
Agent Chat Example — Hybrid LLM Kit

Interactive chat with FULL hybrid routing. Simple requests go to the local
model, complex requests go to the cloud API, medium requests try local first
with cloud fallback on timeout.

Usage:
    source .venv/bin/activate
    python examples/agent_chat.py

Requires:
    - Ollama running with a model pulled
    - ANTHROPIC_API_KEY in .env (optional — runs local-only without it)
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from hybrid_router.ollama_client import OllamaClient
from hybrid_router.config import (
    OLLAMA_BASE_URL,
    DEFAULT_MODEL,
    ANTHROPIC_API_KEY,
    ROUTE_TO_CLAUDE_THRESHOLD,
    ROUTE_TO_GEMMA_THRESHOLD,
)

# --- Set up clients ---
ollama = OllamaClient(base_url=OLLAMA_BASE_URL)
cloud = None
router = None

if ANTHROPIC_API_KEY:
    try:
        from hybrid_router.cloud_client import CloudClient
        from hybrid_router.hybrid_router import HybridRouter

        cloud = CloudClient()
        router = HybridRouter(claude_client=cloud, ollama_client=ollama)
        HYBRID_MODE = True
    except Exception as e:
        print(f"  [Cloud client init failed: {e}. Running local-only.]")
        HYBRID_MODE = False
else:
    HYBRID_MODE = False


async def main():
    messages = []
    agent = "general"

    print("Hybrid LLM Kit — Interactive Chat")
    print(f"Local model: {DEFAULT_MODEL}")
    if HYBRID_MODE:
        print(f"Cloud API:   CONNECTED (hybrid routing active)")
        print(f"Routing:     <{ROUTE_TO_GEMMA_THRESHOLD}=local, "
              f">{ROUTE_TO_CLAUDE_THRESHOLD}=cloud, between=local+fallback")
    else:
        print(f"Cloud API:   NOT CONFIGURED (local-only mode)")
        print(f"  Set ANTHROPIC_API_KEY in .env to enable hybrid routing")
    print(f"Agent:       {agent}")
    print("Type 'quit' to exit, '/agent <name>' to switch agent")
    print("-" * 60)

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break

        if user_input.lower() == "quit":
            break

        if user_input.startswith("/agent "):
            agent = user_input.split(" ", 1)[1].strip()
            print(f"  Switched to agent: {agent}")
            continue

        if not user_input:
            continue

        messages.append({"role": "user", "content": user_input})
        system_prompt = f"You are a helpful {agent} assistant."

        if HYBRID_MODE:
            # --- Full hybrid routing ---
            result = await router.route_request(
                agent_name=agent,
                system_prompt=system_prompt,
                messages=messages,
            )
            backend = result.get("backend", "unknown")
        else:
            # --- Local-only mode ---
            try:
                result = await asyncio.wait_for(
                    ollama.get_response(
                        system_prompt=system_prompt,
                        messages=messages,
                        model=DEFAULT_MODEL,
                    ),
                    timeout=45.0,
                )
                backend = "local"
            except asyncio.TimeoutError:
                print(f"\n  [Timed out. Enable cloud fallback by setting ANTHROPIC_API_KEY]")
                continue
            except Exception as e:
                print(f"\n  [Error: {e}]")
                continue

        if result.get("error"):
            print(f"\n  [Error: {result['error']}]")
        else:
            text = result.get("text", "")
            tokens = result.get("output_tokens", 0)
            print(f"\nAssistant [{backend}, {tokens} tokens]:")
            print(f"  {text}")
            messages.append({"role": "assistant", "content": text})


if __name__ == "__main__":
    asyncio.run(main())
