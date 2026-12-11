#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export HF_HUB_DISABLE_TELEMETRY=1
export HF_HUB_OFFLINE=1
export TOKENIZERS_PARALLELISM=false
training_root="$HOME/Library/Application Support/Calov/training"
mkdir -p "$training_root/router-adapter" tooling/results
.venv-tools/bin/python -m mlx_lm lora \
 --model "$training_root/qwen3-0.6b-4bit" \
 --train --data tooling/training/data \
 --config tooling/training/router.yaml \
 --adapter-path "$training_root/router-adapter"
