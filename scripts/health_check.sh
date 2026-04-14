#!/bin/bash
# Hybrid LLM Kit — Stack Health Check
# Checks all services and reports status.

echo "=== Hybrid LLM Kit — Health Check ==="
echo ""

PASS=0
FAIL=0

check() {
    local name="$1"
    local result="$2"
    if [[ "$result" == "OK" ]]; then
        echo "  [OK]   $name"
        PASS=$((PASS + 1))
    else
        echo "  [FAIL] $name — $result"
        FAIL=$((FAIL + 1))
    fi
}

# Ollama
if curl -s http://localhost:11434/api/tags &>/dev/null; then
    MODEL_COUNT=$(curl -s http://localhost:11434/api/tags | python3 -c "import sys,json; print(len(json.load(sys.stdin).get('models',[])))" 2>/dev/null || echo "?")
    check "Ollama (port 11434, $MODEL_COUNT models)" "OK"
else
    check "Ollama (port 11434)" "Not responding"
fi

# Caddy (if running)
if curl -s -o /dev/null -w "%{http_code}" http://localhost:8443/ 2>/dev/null | grep -q "401"; then
    check "Caddy reverse proxy (port 8443)" "OK"
elif lsof -i :8443 &>/dev/null; then
    check "Caddy reverse proxy (port 8443)" "Listening but unexpected response"
else
    check "Caddy reverse proxy (port 8443)" "Not running (optional)"
fi

# MLX Server (if running)
if curl -s http://localhost:11435/health &>/dev/null; then
    MLX_MODEL=$(curl -s http://localhost:11435/health | python3 -c "import sys,json; print(json.load(sys.stdin).get('model','unknown'))" 2>/dev/null || echo "?")
    check "MLX inference server (port 11435, model: $MLX_MODEL)" "OK"
else
    check "MLX inference server (port 11435)" "Not running (optional)"
fi

# Open WebUI (if running)
if curl -s -o /dev/null -w "%{http_code}" http://localhost:3000/ 2>/dev/null | grep -qE "200|303"; then
    check "Open WebUI (port 3000)" "OK"
else
    check "Open WebUI (port 3000)" "Not running (optional)"
fi

# Tailscale (if installed)
if command -v tailscale &>/dev/null; then
    TS_IP=$(tailscale ip -4 2>/dev/null || echo "not connected")
    if [[ "$TS_IP" == "not connected" ]]; then
        check "Tailscale" "Installed but not connected"
    else
        check "Tailscale ($TS_IP)" "OK"
    fi
else
    check "Tailscale" "Not installed (optional)"
fi

# Python venv
if [[ -d .venv ]]; then
    check "Python virtual environment (.venv/)" "OK"
else
    check "Python virtual environment (.venv/)" "Not found — run setup.sh"
fi

# Logs directory
if [[ -d logs ]]; then
    check "Logs directory" "OK"
else
    check "Logs directory" "Not found — run mkdir -p logs"
fi

echo ""
echo "=== Results: $PASS passed, $FAIL failed ==="
