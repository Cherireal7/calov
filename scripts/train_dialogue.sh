#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 TOKENIZERS_PARALLELISM=false
training_root="$HOME/Library/Application Support/Calov/training"
.venv-tools/bin/python scripts/train_label_router.py \
 --model "$training_root/qwen3-4b-4bit" --train --data tooling/training/dialogue/data \
 --config tooling/training/dialogue/config.yaml \
 --adapter-path "$training_root/dialogue-qwen3-4b-v1"
