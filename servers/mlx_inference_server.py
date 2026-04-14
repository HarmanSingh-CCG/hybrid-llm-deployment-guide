#!/usr/bin/env python3
"""
Hybrid LLM Kit — MLX LoRA Inference Server

Serves fine-tuned models via an Ollama-compatible API.
Supports LoRA adapter swapping at runtime.

Endpoints (Ollama-compatible):
  POST /api/generate   — Text completion
  POST /api/chat       — Chat completion
  GET  /api/tags       — List available models
  GET  /api/version    — Server version
  GET  /health         — Health check

Usage:
  source .venv/bin/activate
  python servers/mlx_inference_server.py

  # Or with custom port/adapter:
  MLX_PORT=11435 MLX_ADAPTER=training/my_adapter python servers/mlx_inference_server.py

Env vars:
  MLX_PORT         — Server port (default: 11435)
  MLX_BASE_MODEL   — Base model path (default: mlx-community/gemma-4-26b-a4b-it-4bit)
  MLX_ADAPTER      — LoRA adapter path (default: training/my_adapter)
  MLX_MODEL_NAME   — Model name exposed via API (default: my-finetuned-model)
"""

import json
import os
import time
import asyncio
from pathlib import Path

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse, JSONResponse
from pydantic import BaseModel
from typing import Optional

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
PORT = int(os.environ.get("MLX_PORT", "11435"))
BASE_MODEL = os.environ.get("MLX_BASE_MODEL", "mlx-community/gemma-4-26b-a4b-it-4bit")
ADAPTER_PATH = os.environ.get("MLX_ADAPTER", str(PROJECT_ROOT / "training" / "my_adapter"))
MODEL_NAME = os.environ.get("MLX_MODEL_NAME", "my-finetuned-model")

# Available adapters for runtime swapping.
# Add your own adapters here. Each key is the model name exposed via the API,
# and the value is the path to the LoRA adapter directory.
# Example:
#   "my-finetuned-model":    latest fine-tuned adapter
#   "my-finetuned-model-v1": previous version for comparison
#   "my-base-adapter":       general-purpose adapter
ADAPTERS = {
    "my-finetuned-model": str(PROJECT_ROOT / "training" / "my_adapter"),
    # "my-finetuned-model-v1": str(PROJECT_ROOT / "training" / "my_adapter_v1"),
    # "my-base-adapter": str(PROJECT_ROOT / "training" / "base_adapter"),
}

# ---------------------------------------------------------------------------
# Global model state
# ---------------------------------------------------------------------------
_model = None
_tokenizer = None
_current_adapter = None
_lock = asyncio.Lock()


def load_model(adapter_path: str = None):
    """Load or reload the model with a specific adapter."""
    global _model, _tokenizer, _current_adapter
    from mlx_lm import load

    adapter = adapter_path or ADAPTER_PATH
    print(f"Loading model: {BASE_MODEL}")
    print(f"  Adapter: {adapter}")

    start = time.time()
    _model, _tokenizer = load(BASE_MODEL, adapter_path=adapter)
    _current_adapter = adapter
    elapsed = time.time() - start
    print(f"  Loaded in {elapsed:.1f}s")


def generate_text(messages: list[dict], max_tokens: int = 512, temperature: float = 0.3,
                  top_p: float = 0.9, stop: list[str] = None) -> tuple[str, dict]:
    """Generate text using the loaded model. Returns (text, usage_stats)."""
    from mlx_lm import generate

    # Use tokenizer's chat template for proper formatting
    if hasattr(_tokenizer, 'apply_chat_template'):
        prompt = _tokenizer.apply_chat_template(
            messages, add_generation_prompt=True, tokenize=False
        )
    else:
        # Fallback manual formatting (Gemma-style)
        parts = []
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            if role == "system":
                parts.append(f"<start_of_turn>user\n{content}<end_of_turn>")
            elif role == "user":
                parts.append(f"<start_of_turn>user\n{content}<end_of_turn>")
            elif role == "assistant":
                parts.append(f"<start_of_turn>model\n{content}<end_of_turn>")
        parts.append("<start_of_turn>model\n")
        prompt = "\n".join(parts)

    # Build a sampler with temperature/top_p if non-default
    from mlx_lm.sample_utils import make_sampler
    sampler = make_sampler(temp=temperature, top_p=top_p)

    start = time.time()
    response = generate(
        _model,
        _tokenizer,
        prompt=prompt,
        max_tokens=max_tokens,
        sampler=sampler,
    )
    elapsed = time.time() - start

    # Handle None response
    if response is None:
        response = ""

    # Apply stop sequences
    if stop:
        for s in stop:
            if s in response:
                response = response[:response.index(s)]

    # Estimate tokens (rough)
    prompt_tokens = len(prompt.split()) * 1.3
    completion_tokens = len(response.split()) * 1.3

    stats = {
        "prompt_tokens": int(prompt_tokens),
        "completion_tokens": int(completion_tokens),
        "total_duration_ns": int(elapsed * 1e9),
        "eval_duration_ns": int(elapsed * 1e9),
    }
    return response, stats


# ---------------------------------------------------------------------------
# FastAPI App
# ---------------------------------------------------------------------------
app = FastAPI(title="Hybrid LLM Kit - MLX Inference Server", version="1.0.0")


@app.on_event("startup")
async def startup():
    """Load model on server start."""
    load_model()


@app.get("/health")
async def health():
    return {"status": "ok", "model": MODEL_NAME, "adapter": _current_adapter}


@app.get("/api/version")
async def version():
    return {"version": "0.20.3-mlx"}  # Mimic Ollama version format


@app.get("/api/tags")
async def tags():
    """List available models (Ollama-compatible)."""
    models = []
    for name, adapter_path in ADAPTERS.items():
        if Path(adapter_path).exists():
            models.append({
                "name": name,
                "model": name,
                "size": 17_000_000_000,  # ~17GB base model
                "digest": "mlx-lora-adapter",
                "details": {
                    "format": "mlx-safetensors",
                    "family": "gemma4",
                    "parameter_size": "26B",
                    "quantization_level": "4bit",
                },
            })
    return {"models": models}


@app.post("/api/generate")
async def api_generate(request: Request):
    """Ollama-compatible generate endpoint."""
    body = await request.json()

    model_name = body.get("model", MODEL_NAME)
    prompt = body.get("prompt", "")
    system = body.get("system", "")
    stream = body.get("stream", False)
    options = body.get("options", {})

    max_tokens = options.get("num_predict", body.get("num_predict", 512))
    temperature = options.get("temperature", body.get("temperature", 0.3))
    top_p = options.get("top_p", body.get("top_p", 0.9))
    stop = options.get("stop", body.get("stop", ["<end_of_turn>"]))

    # Switch adapter if needed
    async with _lock:
        target_adapter = ADAPTERS.get(model_name)
        if target_adapter and target_adapter != _current_adapter:
            load_model(target_adapter)

    # Build messages list for chat template
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    response_text, stats = generate_text(
        messages, max_tokens=max_tokens,
        temperature=temperature, top_p=top_p, stop=stop,
    )

    if stream:
        async def stream_response():
            # Send full response as a single chunk (mlx doesn't stream natively)
            chunk = {
                "model": model_name,
                "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "response": response_text,
                "done": False,
            }
            yield json.dumps(chunk) + "\n"
            # Final done message
            done = {
                "model": model_name,
                "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "response": "",
                "done": True,
                "total_duration": stats["total_duration_ns"],
                "eval_count": stats["completion_tokens"],
            }
            yield json.dumps(done) + "\n"
        return StreamingResponse(stream_response(), media_type="application/x-ndjson")
    else:
        return {
            "model": model_name,
            "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "response": response_text,
            "done": True,
            "total_duration": stats["total_duration_ns"],
            "eval_count": stats["completion_tokens"],
        }


@app.post("/api/chat")
async def api_chat(request: Request):
    """Ollama-compatible chat endpoint."""
    body = await request.json()

    model_name = body.get("model", MODEL_NAME)
    messages = body.get("messages", [])
    stream = body.get("stream", False)
    options = body.get("options", {})

    max_tokens = options.get("num_predict", 512)
    temperature = options.get("temperature", 0.3)
    top_p = options.get("top_p", 0.9)
    stop = options.get("stop", ["<end_of_turn>"])

    # Switch adapter if needed
    async with _lock:
        target_adapter = ADAPTERS.get(model_name)
        if target_adapter and target_adapter != _current_adapter:
            load_model(target_adapter)

    response_text, stats = generate_text(
        messages, max_tokens=max_tokens,
        temperature=temperature, top_p=top_p, stop=stop,
    )

    result = {
        "model": model_name,
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "message": {
            "role": "assistant",
            "content": response_text,
        },
        "done": True,
        "total_duration": stats["total_duration_ns"],
        "eval_count": stats["completion_tokens"],
    }

    if stream:
        async def stream_response():
            chunk = dict(result)
            chunk["done"] = False
            yield json.dumps(chunk) + "\n"
            done = {
                "model": model_name,
                "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "message": {"role": "assistant", "content": ""},
                "done": True,
                "total_duration": stats["total_duration_ns"],
                "eval_count": stats["completion_tokens"],
            }
            yield json.dumps(done) + "\n"
        return StreamingResponse(stream_response(), media_type="application/x-ndjson")
    else:
        return result


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print(f"Hybrid LLM Kit - MLX Inference Server")
    print(f"  Port: {PORT}")
    print(f"  Base model: {BASE_MODEL}")
    print(f"  Adapter: {ADAPTER_PATH}")
    print(f"  Available adapters: {list(ADAPTERS.keys())}")
    print()
    uvicorn.run(app, host="0.0.0.0", port=PORT, log_level="info")
