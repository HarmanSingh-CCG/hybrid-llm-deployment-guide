# Fine-Tuning Training Data

## Data Format

Training data uses JSONL (JSON Lines) format with a `messages` array for chat-style fine-tuning:

```json
{"messages": [{"role": "user", "content": "Your question"}, {"role": "assistant", "content": "Expected answer"}]}
```

Each line is one training example. The model learns to produce the assistant response given the user prompt.

## Directory Structure

```
training/
├── README.md              # This file
├── example_train.jsonl    # Example training data (8 pairs)
├── example_valid.jsonl    # Example validation data (2 pairs)
└── data/                  # Your actual training data (create this)
    ├── train.jsonl         # 90% of your data
    └── valid.jsonl         # 10% of your data
```

## How to Prepare Your Data

1. **Identify your knowledge sources** — internal docs, FAQs, process guides, client deliverables
2. **Extract Q&A pairs** — for each document, create 5-15 question-answer pairs
3. **Split 90/10** — training (90%) and validation (10%)
4. **Clean your data:**
   - Remove PII (names, emails, phone numbers, tax IDs)
   - Remove sensitive financial data (unless the model needs it)
   - Normalize formatting (consistent capitalization, punctuation)
   - Deduplicate similar questions

## Training Commands

```bash
# Activate the MLX training environment
source .venv-training/bin/activate

# Run LoRA fine-tuning
mlx_lm.lora \
  --model mlx-community/gemma-4-26b-a4b-it-4bit \
  --data ./training/data/ \
  --train \
  --batch-size 1 \
  --lora-layers 16 \
  --iters 600 \
  --learning-rate 1e-4 \
  --steps-per-eval 50 \
  --adapter-path ./training/my_adapter \
  --seq-length 4096 \
  --grad-checkpoint
```

## Parameter Guide

| Dataset Size | Learning Rate | Iterations | Expected Time (M4 Pro) |
|:---:|:---:|:---:|:---:|
| < 100 pairs | 2e-4 | 400 | ~10 min |
| 100-400 pairs | 1e-4 | 600 | ~17 min |
| 400+ pairs | 8e-5 | 800 | ~25 min |

## Testing Your Fine-Tuned Model

```bash
mlx_lm.generate \
  --model mlx-community/gemma-4-26b-a4b-it-4bit \
  --adapter-path ./training/my_adapter \
  --prompt "What services does our company provide?"
```

## Tips

- **Always use `--grad-checkpoint`** — reduces peak memory 30-40%
- **Watch validation loss** — training loss will always drop; val loss proves generalization
- **Separate adapters per domain** — one for general knowledge, one for financial, one for technical
- **Start small** — 50 high-quality pairs beats 500 noisy ones
- **PII scrubbing is non-negotiable** — regex patterns for emails, phones, SSNs before training

See [docs/08-fine-tuning-lora.md](../docs/08-fine-tuning-lora.md) for the full guide.
