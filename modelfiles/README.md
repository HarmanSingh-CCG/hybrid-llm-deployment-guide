# Agent Personas via Modelfiles

## What's a Modelfile?

An Ollama Modelfile defines a custom model by combining a base model with tuned parameters and a system prompt. Think of it as a "persona wrapper" around a foundation model.

## The Pattern

```dockerfile
FROM gemma4:26b              # Base model (reused — no extra disk space)
PARAMETER temperature 0.3    # Tuned for consistency
PARAMETER num_ctx 32768      # Context window
PARAMETER num_predict 4096   # Max output tokens
PARAMETER stop "<end_of_turn>" # Stop sequence

SYSTEM """
[Your agent's identity, personality, workflows, knowledge, and security rules]
"""
```

## Key Insight: Zero Marginal Cost

Every persona reuses the same base model weights. Creating a new agent takes seconds and costs zero additional disk space. The only difference between agents is the system prompt.

## Included Templates

| Template | Use Case | Key Pattern |
|----------|----------|-------------|
| `Modelfile.general` | General-purpose assistant | Simple identity + knowledge + security rules |
| `Modelfile.analyst` | Business analyst | 4-step methodology (Summarize → Confirm → Fill Gaps → Produce) |

## Creating Your Own

```bash
# 1. Copy a template
cp Modelfile.analyst Modelfile.my-agent

# 2. Edit the system prompt
#    - Replace [AGENT NAME], [YOUR ORGANIZATION]
#    - Add domain-specific knowledge
#    - Define workflows and templates
#    - Set security rules

# 3. Create the model in Ollama
ollama create my-agent -f Modelfile.my-agent

# 4. Test it
ollama run my-agent "Hello, what can you help me with?"
```

## System Prompt Structure

A good agent system prompt has these sections:

1. **Identity** — Who the agent is and their role
2. **Personality** — Communication style and behavioral rules
3. **Core Workflows** — Step-by-step procedures (the agent's "methodology")
4. **Templates** — What deliverables the agent produces
5. **Domain Knowledge** — What the agent knows well (and what it doesn't)
6. **Challenge Patterns** — Anti-patterns the agent pushes back on
7. **Security Rules** — Non-negotiable constraints

## Tips

- **"One question at a time"** — Include this in every analyst persona. Models naturally dump 5 questions at once; this constraint produces better conversations.
- **"Before you recommend, research"** — Prevents hallucination by telling the model to verify before answering.
- **Start with the general template** and add specificity. Over-constrained prompts can make the model rigid and unhelpful.
- **Temperature 0.3-0.4** for professional agents. Higher (0.7+) for creative tasks.
