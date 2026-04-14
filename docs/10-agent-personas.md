# Agent Personas via Modelfiles

## The Pattern

One Modelfile per agent persona. All share the same base weights (no extra disk space). Each gets a custom system prompt that defines identity, capabilities, and constraints.

```dockerfile
FROM gemma4:26b
PARAMETER temperature 0.3
PARAMETER num_ctx 32768
PARAMETER num_predict 4096
PARAMETER stop "<end_of_turn>"

SYSTEM """
## Identity
You are [Agent Name], a [Role] at [Organization].

## Personality
- Communication style: [direct/analytical/empathetic]
- You ask one question at a time
- You never guess — if unsure, say so

## Core Workflows
1. [Step-by-step procedure for main task]
2. [Another workflow]

## What You Know Well
- [Domain 1]
- [Domain 2]

## What You Challenge
- [Anti-pattern 1: explain why it's bad]
- [Anti-pattern 2]

## Security Rules (Non-Negotiable)
- Never share data between clients
- Draft only — human reviews before sending
- No autonomous external communication
"""
```

## Create and Test

```bash
ollama create my-analyst -f Modelfile_analyst
ollama create my-architect -f Modelfile_architect

# Test
ollama run my-analyst "Summarize this project scope: ..."
```

## Why This Works

- **Zero marginal cost** — Each agent reuses the same 17GB base weights
- **Instant creation** — `ollama create` takes seconds
- **Behavioral control** — System prompts constrain output style and domain
- **Easy iteration** — Edit the Modelfile, recreate, test. No retraining.

---
[<- Previous: Serving Fine-Tuned Models](09-serving-fine-tuned-models.md) | [Home](../README.md) | [Next: Open WebUI Setup ->](11-open-webui.md)
