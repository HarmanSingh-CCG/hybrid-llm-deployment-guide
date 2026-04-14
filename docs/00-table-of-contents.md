# Table of Contents

**Hybrid LLM Deployment Guide: Local Models + Cloud API on Apple Silicon**

A practical guide to running a local LLM (Gemma, Llama, etc.) alongside a cloud API (Claude, GPT) with intelligent routing, fine-tuning, and production-grade security.

*Based on a real production deployment: Gemma 4 26B on Mac Mini M4 Pro (48GB RAM) with Claude API fallback.*

---

1. [Why Hybrid?](01-why-hybrid.md)
2. [Hardware Requirements](02-hardware-guide.md)
3. [Architecture Overview](03-architecture-overview.md)
4. [Setting Up Ollama](04-ollama-setup.md)
5. [Intelligent Routing](05-intelligent-routing.md)
6. [Security Architecture](06-security-architecture.md)
7. [Remote Access with Tailscale](07-remote-access.md)
8. [Fine-Tuning with LoRA on Apple Silicon](08-fine-tuning-lora.md)
9. [Serving Fine-Tuned Models](09-serving-fine-tuned-models.md)
10. [Agent Personas via Modelfiles](10-agent-personas.md)
11. [Open WebUI Setup](11-open-webui.md)
12. [Auto-Start & Reliability](12-auto-start-reliability.md)
13. [Performance Reference](13-performance-reference.md)
14. [Gotchas & Lessons Learned](14-gotchas-and-lessons.md)
15. [Cost Analysis](15-cost-analysis.md)

---
[Home](../README.md) | [Next: Why Hybrid? ->](01-why-hybrid.md)
