# Setting Up Ollama

## Install & Configure

```bash
# Install Ollama
brew install ollama

# Pull your chosen model
ollama pull gemma4:26b      # or llama3.1:8b, mistral:7b, etc.

# Create a custom model with tuned parameters
cat > Modelfile <<'EOF'
FROM gemma4:26b
PARAMETER temperature 0.3
PARAMETER top_p 0.9
PARAMETER num_ctx 32768
PARAMETER num_predict 4096
PARAMETER stop "<end_of_turn>"

SYSTEM """
You are a helpful AI assistant. Be concise and direct.
"""
EOF

ollama create my-model -f Modelfile
```

## Critical Ollama Settings

Create an environment config (e.g., `ollama_env.sh`):

```bash
# Listen on all interfaces (needed for remote access)
export OLLAMA_HOST="0.0.0.0:11434"

# Limit concurrent requests (prevent OOM on 48GB)
export OLLAMA_NUM_PARALLEL=2

# Only one model in memory at a time
export OLLAMA_MAX_LOADED_MODELS=1

# Keep model loaded for 24 hours (CRITICAL for performance)
export OLLAMA_KEEP_ALIVE="24h"
```

> **Why KEEP_ALIVE=24h?** Cold load is ~10 seconds. Warm inference is ~0.17 seconds. A 60x difference. If you let the model unload between requests, every first request feels broken.

## Verify

```bash
# Test inference
curl http://localhost:11434/api/chat -d '{
  "model": "my-model",
  "messages": [{"role": "user", "content": "Hello"}],
  "stream": false
}'

# Check loaded models
curl http://localhost:11434/api/tags
```

---
[<- Previous: Architecture Overview](03-architecture-overview.md) | [Home](../README.md) | [Next: Intelligent Routing ->](05-intelligent-routing.md)
