# Why Hybrid?

Running a local LLM alongside a cloud API gives you three things no single approach provides:

| Benefit | Local Model | Cloud API | Hybrid |
|---------|:-:|:-:|:-:|
| Data sovereignty | ✅ | ❌ | ✅ |
| Cost per token | Free | $$$ | Low |
| Frontier reasoning | ❌ | ✅ | ✅ |
| Uptime independence | ✅ | ❌ | ✅ |
| Complex tasks | Weak | Strong | Strong |

**The philosophy:** Local is the destination; cloud is the bridge. Route simple tasks locally (fast, free, sovereign) and complex tasks to the cloud (quality). Over time, as local models improve and fine-tuning narrows the gap, more traffic shifts local.

**Realistic split:** Expect 40-60% of requests to route locally on day one. This grows as you fine-tune.

---
[<- Table of Contents](00-table-of-contents.md) | [Home](../README.md) | [Next: Hardware Requirements ->](02-hardware-guide.md)
