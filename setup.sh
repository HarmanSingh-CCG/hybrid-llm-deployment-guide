#!/bin/bash
# Hybrid LLM Kit — Setup Script
# Installs dependencies, pulls a model, generates an API key, and creates directories.
# Idempotent: safe to run multiple times.
#
# Usage: bash setup.sh

set -e

echo "=================================="
echo " Hybrid LLM Kit — Setup"
echo "=================================="
echo ""

# --- 1. Check prerequisites ---
echo "[1/8] Checking prerequisites..."

if [[ "$(uname)" != "Darwin" ]]; then
    echo "  WARNING: This kit is designed for macOS. Some features (LaunchAgents, pf firewall) are macOS-specific."
fi

if ! command -v brew &>/dev/null; then
    echo "  ERROR: Homebrew not found. Install from https://brew.sh"
    exit 1
fi
echo "  Homebrew: OK"

if ! command -v python3 &>/dev/null; then
    echo "  ERROR: Python 3 not found. Install with: brew install python"
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
echo "  Python: $PYTHON_VERSION"

# --- 2. Install Ollama ---
echo ""
echo "[2/8] Installing Ollama..."

if command -v ollama &>/dev/null; then
    echo "  Ollama already installed: $(ollama --version 2>/dev/null || echo 'unknown version')"
else
    echo "  Installing Ollama via Homebrew..."
    brew install ollama
fi

# --- 3. Start Ollama ---
echo ""
echo "[3/8] Starting Ollama..."

if curl -s http://localhost:11434/api/tags &>/dev/null; then
    echo "  Ollama already running on port 11434"
else
    echo "  Starting Ollama..."
    ollama serve &>/dev/null &
    sleep 3
    if curl -s http://localhost:11434/api/tags &>/dev/null; then
        echo "  Ollama started successfully"
    else
        echo "  WARNING: Ollama did not start. You may need to run 'ollama serve' manually."
    fi
fi

# --- 4. Pull a model ---
echo ""
echo "[4/8] Pulling a model..."
echo "  Available options:"
echo "    1) gemma4:26b   — 17GB, best for 48GB+ RAM (recommended)"
echo "    2) llama3.1:8b  — 5GB, works on 16GB+ RAM"
echo "    3) mistral:7b   — 4GB, works on 16GB+ RAM"
echo "    4) skip          — I'll pull my own model later"
echo ""
read -p "  Choose [1-4]: " MODEL_CHOICE

case $MODEL_CHOICE in
    1) MODEL="gemma4:26b" ;;
    2) MODEL="llama3.1:8b" ;;
    3) MODEL="mistral:7b" ;;
    4) MODEL="skip" ;;
    *) MODEL="gemma4:26b" ;;
esac

if [[ "$MODEL" != "skip" ]]; then
    echo "  Pulling $MODEL (this may take a few minutes)..."
    ollama pull "$MODEL"
    echo "  Done."
else
    echo "  Skipped model pull."
    MODEL="my-local-model"
fi

# --- 5. Create custom Modelfile ---
echo ""
echo "[5/8] Creating custom model..."

if [[ "$MODEL" != "my-local-model" ]]; then
    # Create a basic Modelfile with the pulled model
    sed "s/gemma4:26b/$MODEL/" modelfiles/Modelfile.general > Modelfile.tmp
    CUSTOM_NAME="my-model"
    ollama create "$CUSTOM_NAME" -f Modelfile.tmp
    rm Modelfile.tmp
    echo "  Created custom model: $CUSTOM_NAME"
else
    CUSTOM_NAME="my-model"
    echo "  Skipped (no model pulled)."
fi

# --- 6. Generate API key ---
echo ""
echo "[6/8] Generating API key..."

if [[ -f .api_key ]]; then
    echo "  API key already exists in .api_key"
else
    API_KEY=$(openssl rand -hex 32)
    echo "$API_KEY" > .api_key
    echo "  Generated API key: $API_KEY"
    echo "  Saved to .api_key"
fi

# --- 7. Create directories and .env ---
echo ""
echo "[7/8] Creating directories and config..."

mkdir -p logs training/data

if [[ -f .env ]]; then
    echo "  .env already exists"
else
    cp .env.example .env
    # Set the model name in .env
    if [[ "$CUSTOM_NAME" != "my-model" ]] || [[ "$MODEL" != "my-local-model" ]]; then
        sed -i '' "s/DEFAULT_MODEL=my-local-model/DEFAULT_MODEL=$CUSTOM_NAME/" .env 2>/dev/null || true
    fi
    echo "  Created .env from .env.example"
fi

# --- 8. Install Python dependencies ---
echo ""
echo "[8/8] Installing Python dependencies..."

if [[ -d .venv ]]; then
    echo "  Virtual environment already exists"
else
    python3 -m venv .venv
    echo "  Created virtual environment at .venv/"
fi

source .venv/bin/activate
pip install -q -r requirements.txt
echo "  Dependencies installed"

# --- Done ---
echo ""
echo "=================================="
echo " Setup Complete!"
echo "=================================="
echo ""
echo "Next steps:"
echo "  1. Activate the venv:        source .venv/bin/activate"
echo "  2. Run the basic example:    python examples/basic_routing.py"
echo "  3. Set your cloud API key:   Edit .env → ANTHROPIC_API_KEY=sk-..."
echo "  4. Production hardening:     See docs/ for Caddy, Tailscale, firewall setup"
echo ""
