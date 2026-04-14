# Serving Fine-Tuned Models

## The LoRA to Ollama Gap

As of mid-2026, there's no clean pipeline from MLX LoRA adapters to Ollama's GGUF format for newer models (Gemma 4, etc.). This is the biggest ecosystem pain point.

**What doesn't work:**
- Ollama's `ADAPTER` instruction expects Hugging Face PEFT format, not MLX
- `mlx-lm` can't export to GGUF for all model architectures
- Fusing works (merging adapter into base weights) but the fused model also can't export to GGUF

**What does work:** Build a lightweight inference server that speaks the Ollama API.

## MLX Inference Server Pattern

Create a FastAPI server that wraps MLX inference with Ollama-compatible endpoints:

```python
# Key endpoints to implement:
# POST /api/generate  — text completion
# POST /api/chat      — chat completion (most important)
# GET  /api/tags      — list available models (adapters)
# GET  /health        — health check

# Key features:
# - Load base model once on startup (~5s)
# - Swap adapters at runtime (model parameter in request)
# - AsyncIO lock prevents concurrent adapter swaps
# - Return Ollama-compatible JSON response shape
```

Run it on a separate port (e.g., 11435) and add a Caddy route:

```caddyfile
handle_path /mlx/* {
    reverse_proxy localhost:11435
}
```

Now clients access fine-tuned models at `/mlx/api/chat` and base models at `/api/chat` — same auth, same proxy.

---
[<- Previous: Fine-Tuning with LoRA on Apple Silicon](08-fine-tuning-lora.md) | [Home](../README.md) | [Next: Agent Personas via Modelfiles ->](10-agent-personas.md)
