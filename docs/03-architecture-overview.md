# Architecture Overview

```
User Request
    │
    ▼
Hybrid Router (Python)
    │
    ├── assess_complexity() → score 1-10
    │
    ├── Score > 7 ──────────────────────► Cloud API (Claude/GPT)
    │                                      Complex reasoning, strategy,
    │                                      architecture, estimation
    │
    ├── Score 4-7 ──► Local Model ──┐
    │                  (try first)   ├──► If error/timeout → Cloud API
    │                                │    (graceful fallback)
    │
    └── Score < 4 ──► Local Model ──┘
                      Q&A, summaries,
                      template filling
```

## Network Architecture

```
Remote Device ──► Tailscale VPN ──► Caddy Reverse Proxy (:8443)
                  (encrypted)        (API key auth)
                                         │
                                    ┌────┴────┐
                                    ▼         ▼
                               Ollama     MLX Server
                              (:11434)    (:11435)
                              Base models  Fine-tuned models
                                    │
                                    ▼
                              Open WebUI (:3000)
                              (browser chat UI)
```

## Key Design Principles

1. **Interface parity** — Your local model client should have the exact same method signature and return shape as your cloud client. Calling code shouldn't know which backend it's talking to.
2. **Graceful degradation** — If the local model is down, everything falls back to the cloud API. The system never breaks; it just costs more.
3. **Timeout orchestration** — Local model gets 45 seconds. If it doesn't respond, cloud API takes over. User never waits longer than necessary.
4. **Every decision logged** — Agent name, backend used, complexity score, tokens, latency. You can always answer "why did this use the cloud?"

---
[<- Previous: Hardware Requirements](02-hardware-guide.md) | [Home](../README.md) | [Next: Setting Up Ollama ->](04-ollama-setup.md)
