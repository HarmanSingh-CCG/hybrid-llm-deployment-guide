# Cost Analysis

## Assumptions

- Mac Mini M4 Pro 48GB: ~$1,800 one-time
- Electricity: ~$15/month (always-on, 20W average)
- Cloud API: ~$0.003/1K input tokens, ~$0.015/1K output tokens (Claude Sonnet-class)

## Break-Even Calculation

| Monthly Cloud Spend | Break-Even | Annual Savings After |
|:---:|:---:|:---:|
| $50/month | 3 years | $350 |
| $200/month | 10 months | $2,000 |
| $500/month | 4 months | $5,400 |
| $1,000/month | 2 months | $11,600 |

**The real ROI isn't just cost.** Data sovereignty (no third-party data processing), reduced API dependency (uptime), and fine-tuning capability (domain expertise) are the multipliers.

---

## Quick-Start Checklist

```
[ ] Install Ollama + pull model
[ ] Create custom Modelfile with tuned parameters
[ ] Install Caddy + create Caddyfile with API key auth and bind 0.0.0.0
[ ] Configure macOS pf firewall rules
[ ] Install Tailscale + authenticate
[ ] Set up LaunchAgents for auto-start (Caddy + any custom servers)
[ ] Configure always-on (pmset)
[ ] Deploy Open WebUI via Docker
[ ] Test remote access from another device
[ ] (Optional) Fine-tune with LoRA via MLX
[ ] (Optional) Build MLX inference server for fine-tuned models
[ ] Build hybrid router in your application code
```

---

## Further Reading

- [Ollama Documentation](https://github.com/ollama/ollama)
- [MLX Framework](https://github.com/ml-explore/mlx)
- [mlx-lm (LoRA training)](https://github.com/ml-explore/mlx-examples/tree/main/llms/mlx_lm)
- [Caddy Server](https://caddyserver.com/docs/)
- [Tailscale](https://tailscale.com/kb/)
- [Open WebUI](https://docs.openwebui.com/)
- [macOS pf Firewall](https://developer.apple.com/documentation/security)

---

*This guide is based on a real deployment running in production since April 2026. All performance numbers, gotchas, and lessons were discovered through hands-on implementation.*

---
[<- Previous: Gotchas & Lessons Learned](14-gotchas-and-lessons.md) | [Home](../README.md) | [Table of Contents](00-table-of-contents.md)
