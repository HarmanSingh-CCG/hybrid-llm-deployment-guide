# hybrid-llm-kit

Run a local LLM alongside a cloud API on Apple Silicon -- intelligent routing, security hardening, fine-tuning, and auto-start included.

![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)
![macOS](https://img.shields.io/badge/platform-macOS-lightgrey)
![Apple Silicon](https://img.shields.io/badge/Apple%20Silicon-M1%2FM2%2FM3%2FM4-black)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

---

## What This Is

A production-tested starter kit for deploying a **local LLM** (Gemma, Llama, Mistral via Ollama) next to a **cloud API** (Claude, GPT) on Apple Silicon Macs. A complexity-scoring router sends each request to the right backend automatically: simple tasks stay local (free, private, fast), complex tasks go to the cloud (frontier reasoning). If the local model is down, everything falls back to the cloud. If the cloud is down, local keeps working.

Based on a real deployment: **Gemma 4 26B on a Mac Mini M4 Pro (48GB) with Claude API fallback.**

| Capability           | Local Only | Cloud Only | Hybrid (this kit) |
|----------------------|:----------:|:----------:|:------------------:|
| Data sovereignty     | Yes        | No         | Yes                |
| Cost per token       | Free       | $$$        | Low                |
| Frontier reasoning   | No         | Yes        | Yes                |
| Uptime independence  | Yes        | No         | Yes                |

You get the benefits of both approaches with the downsides of neither. Client data never leaves your machine. Complex reasoning still reaches a frontier model. Your monthly API bill drops significantly.

---

## Architecture

### Request Routing

```
User Request
    |
    v
HybridRouter
    |
    v
assess_complexity()  -->  score 1-10
    |
    |-- Score < 4 ----> Local LLM (Q&A, summaries, templates)
    |-- Score 4-7 ----> Local LLM (with cloud fallback on error/timeout)
    |-- Score > 7 ----> Cloud API  (estimation, architecture, strategy)
    |
    v
If Ollama unreachable: all requests --> Cloud API
```

### Network Topology (Remote Access)

```
Remote Device
    |
    v
Tailscale (mesh VPN, no port forwarding)
    |
    v
Caddy :8443 (reverse proxy + API key auth + TLS)
    |
    v
Ollama :11434  /  MLX Server :11435
```

---

## Quick Start

### Prerequisites

- macOS on Apple Silicon (M1/M2/M3/M4)
- 32 GB+ unified memory (48 GB+ recommended for 26B+ models)
- Homebrew installed
- Python 3.11+

### Install

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/hybrid-llm-kit.git
cd hybrid-llm-kit

# Run the setup script (installs Ollama, pulls a model, creates venv)
bash setup.sh

# Activate the virtual environment
source .venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Pull a model and create the custom modelfile
ollama pull gemma4:26b
ollama create my-local-llm -f modelfiles/Modelfile.general

# Test the hybrid router
export ANTHROPIC_API_KEY=sk-ant-...
python examples/basic_routing.py
```

For the full walkthrough, see the [Table of Contents](docs/00-table-of-contents.md).

---

## Project Structure

```
hybrid-llm-kit/
├── config/                  # Ollama env, Caddy, firewall, launchd plists
├── docs/                    # All guides (security, fine-tuning, networking, etc.)
├── examples/                # Runnable examples (basic routing, chat, benchmarks)
├── hybrid_router/           # Core Python package
│   ├── config.py            # All configuration (env vars, defaults)
│   ├── cloud_client.py      # Anthropic Claude API wrapper
│   ├── ollama_client.py     # Ollama API wrapper (local backend)
│   ├── prompt_translator.py # Cloud-to-local prompt adaptation
│   ├── capability_assessor.py  # Complexity scoring (1-10)
│   └── hybrid_router.py     # Routes requests to local or cloud
├── modelfiles/              # Ollama Modelfiles (system prompts, params)
├── scripts/                 # Health check, API key generator
├── servers/                 # MLX inference server (FastAPI, Ollama-compatible)
├── tests/                   # Test suite
├── training/                # LoRA fine-tuning scripts and data generators
└── requirements.txt
```

---

## Documentation

All guides live in `docs/`. Start with the table of contents, then go deeper as needed.

1. [Why Hybrid?](docs/01-why-hybrid.md) -- Philosophy, cost/benefit, realistic expectations
2. [Hardware Guide](docs/02-hardware-guide.md) -- Apple Silicon requirements, model sizing
3. [Architecture Overview](docs/03-architecture-overview.md) -- Routing flow, network topology, design principles
4. [Ollama Setup](docs/04-ollama-setup.md) -- Installation, model pulling, critical settings
5. [Intelligent Routing](docs/05-intelligent-routing.md) -- Complexity scoring, thresholds, fallback logic
6. [Security Architecture](docs/06-security-architecture.md) -- Caddy, pf firewall, Tailscale (3-layer defense)
7. [Remote Access](docs/07-remote-access.md) -- Tailscale server/client setup, testing
8. [Fine-Tuning with LoRA](docs/08-fine-tuning-lora.md) -- MLX on Apple Silicon, data prep, training params
9. [Serving Fine-Tuned Models](docs/09-serving-fine-tuned-models.md) -- MLX inference server, adapter swapping
10. [Agent Personas](docs/10-agent-personas.md) -- Modelfile pattern, zero-cost agent creation
11. [Open WebUI](docs/11-open-webui.md) -- Docker setup, connecting multiple backends
12. [Auto-Start & Reliability](docs/12-auto-start-reliability.md) -- LaunchAgents, always-on, throttle fix
13. [Performance Reference](docs/13-performance-reference.md) -- Inference and training benchmarks
14. [Gotchas & Lessons Learned](docs/14-gotchas-and-lessons.md) -- 17 issues with fixes
15. [Cost Analysis](docs/15-cost-analysis.md) -- Break-even calculator, ROI beyond cost

---

## Performance

Benchmarked on a Mac Mini M4 Pro with 48 GB unified memory running Gemma 4 26B (Q4 quantized, 17 GB on disk).

### Inference

| Metric              | Value         |
|----------------------|--------------|
| Cold start (first request after idle) | ~10.6 s |
| Warm load time       | ~0.17 s      |
| Token generation     | ~44 tok/s    |
| Context window       | 32,768 tokens |

### LoRA Fine-Tuning (MLX)

| Metric              | Value         |
|----------------------|--------------|
| Training time (400-800 iterations) | 10-25 min |
| Peak memory          | ~19 GB       |
| Train loss reduction | 93-99%       |
| Inference after fine-tuning | ~50 tok/s |

Fine-tuning runs entirely on-device using Apple MLX. No GPU rental needed.

---

## Security

Three layers, all configured out of the box:

1. **Network isolation** -- macOS `pf` firewall blocks all LAN access to Ollama (port 11434). Only localhost and Tailscale IPs are allowed. No ports exposed to the internet.

2. **Authenticated reverse proxy** -- Caddy sits in front of Ollama and the MLX server, enforcing API key authentication and automatic TLS. No request reaches the model without a valid key.

3. **Mesh VPN** -- Tailscale provides encrypted, identity-aware access from remote devices. No port forwarding, no dynamic DNS, no attack surface.

See [Security Architecture](docs/06-security-architecture.md) for configuration details.

---

## Contributing

Contributions are welcome. Please open an issue first to discuss what you'd like to change.

1. Fork the repo
2. Create a feature branch (`git checkout -b feature/my-change`)
3. Commit your changes
4. Open a pull request

---

## License

[MIT](LICENSE)

---

## Acknowledgments

This project builds on excellent open-source tools:

- [Ollama](https://ollama.com) -- Local model serving
- [Apple MLX](https://github.com/ml-explore/mlx) -- On-device training and inference
- [Caddy](https://caddyserver.com) -- Reverse proxy with automatic TLS
- [Tailscale](https://tailscale.com) -- Mesh VPN
- [Open WebUI](https://github.com/open-webui/open-webui) -- Chat interface for local models
