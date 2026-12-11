#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 TOKENIZERS_PARALLELISM=false
training_root="$HOME/Library/Application Support/Calov/training"
.venv-tools/bin/python scripts/train_label_router.py \
 --model "$training_root/qwen3-0.6b-4bit" --train --data tooling/training/data-v2 \
 --config tooling/training/router.yaml --iters 300 --steps-per-eval 100 --save-every 100 \
 --adapter-path "$training_root/router-label-adapter-v3"
.venv-tools/bin/python scripts/train_label_router.py \
 --model "$training_root/qwen3-0.6b-4bit" --train --data tooling/training/data-v2 \
 --config tooling/training/router.yaml --iters 700 --steps-per-eval 100 --save-every 100 \
 --resume-adapter-file "$training_root/router-label-adapter-v3/adapters.safetensors" \
 --adapter-path "$training_root/router-label-adapter-v4"
