# Performance Reference

## Measured on Mac Mini M4 Pro (48GB)

**Inference (Gemma 4 26B, Q4_K_M)**

| Metric | Cold Start | Warm |
|--------|:-:|:-:|
| Model load | 10.6s | 0.17s |
| Tokens/sec | ~40 | **44** |
| 500-token response | ~22s | ~12s |
| RAM usage | 17GB | 17GB |

**LoRA Training (mlx-lm, 4-bit base)**

| Metric | 52 pairs | 273 pairs | 682 pairs |
|--------|:-:|:-:|:-:|
| Iterations | 400 | 600 | 800 |
| Training time | ~10 min | ~17 min | ~25 min |
| Peak memory | 18.7GB | 19.8GB | ~20GB |
| Train loss reduction | 99% | 97% | 93% |
| Val loss reduction | -- | 98.5% | 98.7% |
| Inference speed | 50 tok/s | 51 tok/s | 51 tok/s |

**Key insight:** Inference speed is constant regardless of LoRA adapter size. The adapter adds minimal overhead.

---
[<- Previous: Auto-Start & Reliability](12-auto-start-reliability.md) | [Home](../README.md) | [Next: Gotchas & Lessons Learned ->](14-gotchas-and-lessons.md)
