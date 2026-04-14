# Gotchas & Lessons Learned

## Infrastructure

| Gotcha | Impact | Fix |
|--------|--------|-----|
| **Caddy defaults to IPv6 on macOS** | Tailscale (IPv4) connections timeout silently | Add `bind 0.0.0.0` to Caddyfile |
| **Ollama has zero authentication** | Anyone on LAN can use your models | Wrap with Caddy + API key |
| **Cold load is 60x slower than warm** | First request after idle feels broken | Set `OLLAMA_KEEP_ALIVE=24h` |
| **Tailscale userspace mode** | `tailscale ping` works but `curl` doesn't | Run `sudo tailscaled` without `--tun=userspace-networking` |
| **LaunchAgent throttling (exit 78)** | Service won't restart after crash loop | `launchctl kickstart -kp` or wait ~10 min |
| **Spaces in file paths** | XML plists and shell scripts break silently | Quote everything; test paths manually |
| **pf firewall needs anchor reload** | Rules appear installed but aren't active | Must add anchor to `/etc/pf.conf` AND run `pfctl -f` |

## Fine-Tuning

| Gotcha | Impact | Fix |
|--------|--------|-----|
| **MLX LoRA to Ollama GGUF blocked** | Can't serve fine-tuned model via Ollama | Build custom MLX inference server |
| **Batch size > 1 causes OOM** | Training crashes mid-run | Always use `batch_size=1` on Apple Silicon |
| **Without `--grad-checkpoint`** | Peak memory spikes 30-40% higher | Always enable gradient checkpointing |
| **Keyword routing is naive** | "estimate" in "underestimate" triggers high complexity | Fallback path is the safety valve |
| **Document extraction noise** | DocuSign metadata, page markers pollute training data | Regex-based cleaning before Q&A generation |
| **Validation loss >> training loss** | Looks alarming but is normal for LoRA | Focus on validation loss trend, not absolute value |

## Operational

| Lesson | Detail |
|--------|--------|
| **Log every routing decision** | Agent, backend, score, tokens, latency — you'll need this for debugging and trust |
| **Interface parity matters** | Local client and cloud client must return identical response shapes |
| **45s timeout < 120s HTTP timeout** | Forces early fallback; user gets a response instead of a timeout error |
| **One adapter per domain** | Don't train one giant adapter; specialize and swap at runtime |
| **System prompts > training data for identity** | Bake persona, rules, and constraints into the system prompt. Use fine-tuning for knowledge. |
| **PII scrubbing is non-negotiable** | Strip emails, phones, tax IDs before training. Regex patterns for common formats. |
| **Test from the actual remote device** | What works on localhost doesn't prove Tailscale + Caddy + firewall work end-to-end |

---
[<- Previous: Performance Reference](13-performance-reference.md) | [Home](../README.md) | [Next: Cost Analysis ->](15-cost-analysis.md)
