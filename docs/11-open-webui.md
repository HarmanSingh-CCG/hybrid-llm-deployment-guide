# Open WebUI Setup

## Deploy

```bash
docker run -d \
  --name open-webui \
  -p 3000:8080 \
  -v open-webui-data:/app/backend/data \
  -e OLLAMA_BASE_URL=http://host.docker.internal:11434 \
  --restart always \
  ghcr.io/open-webui/open-webui:main
```

## Add Fine-Tuned Models

If you're running an MLX inference server on port 11435, add it as a second Ollama endpoint in Open WebUI settings:

```
Settings → Connections → Add Ollama Connection
URL: http://host.docker.internal:11435
```

Open WebUI will discover your fine-tuned models via `/api/tags`.

## Remote Access via Caddy

Add a second site block to your Caddyfile (Open WebUI has its own login, so no API key needed at the proxy level):

```caddyfile
:3001 {
    bind 0.0.0.0
    reverse_proxy localhost:3000
}
```

Access from any device on your Tailscale network: `http://YOUR_TAILSCALE_IP:3001/`

---
[<- Previous: Agent Personas via Modelfiles](10-agent-personas.md) | [Home](../README.md) | [Next: Auto-Start & Reliability ->](12-auto-start-reliability.md)
