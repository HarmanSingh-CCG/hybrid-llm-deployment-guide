# Fine-Tuning with LoRA on Apple Silicon

## Why LoRA?

Full fine-tuning of a 26B model needs 100GB+ RAM. LoRA (Low-Rank Adaptation) trains only a small adapter (~700MB) that modifies the base model's behavior. On a 48GB Mac, peak memory during LoRA training is ~20GB.

## Setup

```bash
# Create a separate venv for training (MLX deps can conflict)
python3 -m venv .venv-training
source .venv-training/bin/activate
pip install mlx-lm
```

## Prepare Training Data

Format: JSONL with `messages` array (chat format):

```jsonl
{"messages": [{"role": "user", "content": "What services does ACME provide?"}, {"role": "assistant", "content": "ACME provides software development, cloud migration, and AI implementation services."}]}
{"messages": [{"role": "user", "content": "Who is the CEO of ACME?"}, {"role": "assistant", "content": "Jane Smith is the CEO and co-founder of ACME Corp."}]}
```

Split into `train.jsonl` (90%) and `valid.jsonl` (10%).

## Training Parameters That Work

| Dataset Size | Learning Rate | Iterations | Expected Time (M4 Pro) |
|:---:|:---:|:---:|:---:|
| < 100 pairs | 2e-4 | 400 | ~10 min |
| 100-400 pairs | 1e-4 | 600 | ~17 min |
| 400+ pairs | 8e-5 | 800 | ~25 min |

```bash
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

## Critical Training Tips

1. **Always use `--grad-checkpoint`** — Reduces peak memory 30-40% with minimal speed penalty. Without it, you'll OOM on 48GB with a 26B model.

2. **Batch size 1 is the default on Apple Silicon** — Unified memory is shared between CPU, GPU, and system. Even 48GB leaves little headroom for batch_size > 1 with large models.

3. **Watch validation loss, not just training loss** — Training loss will drop 95%+. Validation loss dropping is what proves the model actually learned, not just memorized.

4. **Learning rate decreases as data complexity increases** — Synthetic Q&A (2e-4) vs. real document extraction (8e-5). Higher rates on complex data cause overfitting.

5. **Separate adapters per domain** — Train one adapter for general knowledge, another for financial data, another for technical docs. Swap at inference time.

## Test Your Fine-Tuned Model

```bash
mlx_lm.generate \
  --model mlx-community/gemma-4-26b-a4b-it-4bit \
  --adapter-path ./training/my_adapter \
  --prompt "What services does ACME provide?"
```

---
[<- Previous: Remote Access with Tailscale](07-remote-access.md) | [Home](../README.md) | [Next: Serving Fine-Tuned Models ->](09-serving-fine-tuned-models.md)
