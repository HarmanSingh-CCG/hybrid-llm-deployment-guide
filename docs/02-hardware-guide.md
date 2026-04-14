# Hardware Requirements

## Minimum Viable Setup

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| Chip | Apple M1/M2 | M4 Pro or better |
| RAM | 32GB | **48GB+** |
| Storage | 50GB free | 100GB+ free |
| OS | macOS Ventura+ | macOS Sequoia+ |

## Why Apple Silicon?

- **Unified memory** — GPU and CPU share the same RAM pool. A 26B parameter model at 4-bit quantization needs ~17GB. On a discrete GPU setup, you'd need a $1,000+ GPU just for VRAM.
- **MLX framework** — Apple's native ML framework is optimized for M-series. LoRA fine-tuning peaks at ~20GB on a 48GB machine.
- **Power efficiency** — A Mac Mini draws 10-40W vs. 300W+ for a GPU workstation. Always-on is practical.

## Model Sizing Guide

| Model Size | 4-bit Quantized | RAM Needed | Tokens/sec (M4 Pro) |
|------------|:-:|:-:|:-:|
| 7-9B | ~5GB | 16GB+ | 60-80 |
| 13-14B | ~8GB | 24GB+ | 50-65 |
| 26-27B | ~17GB | 48GB+ | 40-50 |
| 31-34B | ~20GB | 48GB+ | 10-15 |
| 70B+ | ~40GB | 96GB+ | 5-10 |

**Sweet spot for 48GB RAM:** 26B MoE (Mixture of Experts) models like Gemma 4 26B. Only 3.8B parameters are active per inference, giving you 26B-class knowledge at 7B-class speed.

---
[<- Previous: Why Hybrid?](01-why-hybrid.md) | [Home](../README.md) | [Next: Architecture Overview ->](03-architecture-overview.md)
