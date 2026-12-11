# Calov routing experiment

This directory contains a Qwen3 0.6B MLX QLoRA experiment setup and a completed offline classifier baseline. The QLoRA run has not completed: the model download stalled and a direct attempt transferred only tens of kilobytes per second, so it was stopped. It is not an update to the production Ollama/Qwen3 4B model. The candidate predicts one of 13 routing labels; it does not extract tool arguments, converse, transcribe speech or execute actions.

The model is `mlx-community/Qwen3-0.6B-4bit`, pinned to revision `73e3e38d981303bc594367cd910ea6eb48349da8`. The download manifest records file sizes and SHA-256 hashes (LFS files) or Git blob hashes. Downloads contain only model/tokenizer data and the model card; remote Python code is not enabled. This is a community MLX conversion of Qwen3, not a model authored by Calov. See the upstream [model card](https://huggingface.co/mlx-community/Qwen3-0.6B-4bit) and [Qwen3 license](https://huggingface.co/Qwen/Qwen3-0.6B/blob/main/LICENSE).

Data: 173 synthetic train examples, 13 validation examples and 26 test examples. Test and validation templates/subjects are separate from training and no exact command crosses splits. Existing Calov evaluation fixtures are not fed into training. The small, template-based corpus is only a pilot: a higher score does not establish broad natural-language or real-world voice reliability. No private files, conversations, email or Telegram messages are used.

Configuration: four adapter layers, rank 8, batch size 1, 100 iterations, learning rate 0.0001, prompt masking, maximum sequence length 256, gradient checkpointing, seed 42. All computation is local; no cloud trainer or telemetry logger is configured.

```sh
.venv-tools/bin/python -m scripts.build_router_v2
.venv-tools/bin/python scripts/download_training_model.py --workers 8
HF_HUB_OFFLINE=1 .venv-tools/bin/python scripts/evaluate_router_training.py --dataset tooling/training/data-v2/test.jsonl --output tooling/results/router-base-v2.json
./scripts/train_router.sh
HF_HUB_OFFLINE=1 .venv-tools/bin/python scripts/evaluate_router_training.py \
  --adapter "$HOME/Library/Application Support/Calov/training/router-adapter-v2" \
  --dataset tooling/training/data-v2/test.jsonl --output tooling/results/router-trained-v2.json
```

The base model and adapter are stored under `~/Library/Application Support/Calov/training/`; generated evaluation output belongs in ignored `tooling/results/`. The training runner stays in the foreground and can be stopped with Ctrl-C. It is separate from Calov's Stop button and is not a background service. Run one training experiment at a time; do not overwrite an adapter while evaluating it. Re-running this pilot overwrites its checkpoints.

Promotion requires broader unseen commands, argument-level validation, zero unsafe actions in adversarial tests, and measured end-to-end latency/memory improvements. The runtime continues to use the established model until those gates pass. Training labels alone do not justify automatic execution.

Official training reference: [MLX LM LoRA guide](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/LORA.md).

## Completed offline baseline — 2026-12-11

Run `.venv-tools/bin/python scripts/train_offline_router.py` to train a small MLX linear classifier from scratch on word/bigram/character TF-IDF features. This is real parameter training, **not Qwen fine-tuning**. Vocabulary and IDF use training data only. The checkpoint is chosen using validation loss; the held-out test is evaluated only after that selection. It runs completely offline with no pretrained weights.

Result: **15/26 test commands correct (57.7%)**, with **6/13 validation commands correct**. The selected checkpoint was epoch 10 of 200; later training reduced training loss but did not improve validation loss. This is evidence of inadequate generalization, not a successful production model. It remains disabled. The existing Ollama/Qwen3 4B runtime is unchanged.

Artifacts live in `~/Library/Application Support/Calov/training/offline-router/` and the private generated report in `tooling/results/offline-router.json`. The sanitized synthetic report is included as [baseline-report.json](baseline-report.json). Reported MLX allocation was 1.29 MB; this excludes Python, NumPy and overall process memory.

Before a future experiment, expand the training corpus with independently written paraphrases and ambiguous/negated requests. Treat this test set as known after inspecting the report; reserve a fresh blind set for future promotion decisions. Do not train on these failed test examples and then claim improved held-out accuracy on the same set.

## Second offline classifier experiment

The v2 corpus adds independently written phrasing and retains the original test set as development evidence. Training uses 251 examples, inverse-frequency class weighting, the same 13-example validation set, and a new 26-example test split frozen before the run. Both frozen checkpoints were evaluated on that **same new test set**: v1 scored **11/26**, v2 scored **21/26** (80.8%). The original v1 15/26 score was on a different test set and is not directly comparable. These results do not measure the production Qwen model.

The v2 classifier remains disabled: a small synthetic label-only evaluation with five errors is insufficient for action execution. It has no argument extraction or tool authority. The reused validation set is small; this is an exploratory experiment, not a production certification. Weights remain private local artifacts under `Calov/training/offline-router-v2/`.

```sh
.venv-tools/bin/python -m scripts.build_router_v2
.venv-tools/bin/python scripts/train_offline_router.py --dataset tooling/training/data-v2 --run-name offline-router-v2 --balanced
.venv-tools/bin/python -m scripts.evaluate_saved_router
```

The model downloader now resumes incomplete transfers. `--workers 8` optionally fetches bounded ranges concurrently, requires partial-content responses and expected lengths, and still verifies the whole file against the pinned manifest before accepting it. Cached ranges are retained for retry; run only one downloader per target at a time. Downloads and training do not run automatically when Calov opens.
