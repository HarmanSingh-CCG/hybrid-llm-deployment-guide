#!/bin/bash
# Hybrid LLM Kit — Ollama Environment Configuration
# Source this file before starting Ollama, or set via launchctl.
#
# Usage (option 1 — launchctl, persistent across reboots):
#   launchctl setenv OLLAMA_HOST "0.0.0.0:11434"
#   launchctl setenv OLLAMA_NUM_PARALLEL "2"
#   launchctl setenv OLLAMA_MAX_LOADED_MODELS "1"
#   launchctl setenv OLLAMA_KEEP_ALIVE "24h"
#   brew services restart ollama
#
# Usage (option 2 — source this file):
#   source /path/to/hybrid-llm-kit/config/ollama_env.sh
#   ollama serve

# Listen on all interfaces (required for Tailscale remote access)
export OLLAMA_HOST="0.0.0.0:11434"

# Max 2 concurrent requests (prevents memory pressure on Apple Silicon Macs)
export OLLAMA_NUM_PARALLEL=2

# Keep only 1 model loaded (avoid OOM with multiple large models in memory)
export OLLAMA_MAX_LOADED_MODELS=1

# Keep model loaded for 24 hours (avoid reload latency)
export OLLAMA_KEEP_ALIVE="24h"

# Optional: Restrict to specific models directory
# export OLLAMA_MODELS="$HOME/.ollama/models"

echo "Ollama environment configured for Hybrid LLM Kit deployment."
echo "  OLLAMA_HOST=$OLLAMA_HOST"
echo "  OLLAMA_NUM_PARALLEL=$OLLAMA_NUM_PARALLEL"
echo "  OLLAMA_MAX_LOADED_MODELS=$OLLAMA_MAX_LOADED_MODELS"
echo "  OLLAMA_KEEP_ALIVE=$OLLAMA_KEEP_ALIVE"
