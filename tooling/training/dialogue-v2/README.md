# Second dialogue training experiment

This experiment uses **104 synthetic training examples**, **14 validation examples**, and **12 new final scenarios**. Previous assistant replies are plain spoken text, and the training prompts are captured from Calov's actual conversation code. No private profile, real conversation, email, or local document was used.

The pinned Qwen3 4B MLX model completed **120 QLoRA updates**. Validation selected step 120: loss decreased from **4.299 to 1.091**. The candidate remains **not deployed**. Full outputs and the review are included here.

The adapter still produced an invalid reminder argument (`minutes` as `00:05`), omitted a timer title, and sometimes answered task requests as conversation. Better formatting is insufficient evidence of reliable execution. The automatic smoke checks do not validate every argument; do not treat their pass count as a task-success or general intelligence score.

The final scenarios are frozen separately in `final-eval.jsonl` and `final-manifest.json`. Owner-approval policy was supplied in final inference prompts after the training corpus was frozen. Final-test failures were not used for another training pass. The runtime regression probe uses greedy MLX inference without Ollama's constrained decoding and is not a production accuracy estimate.

Use the committed dataset files to reproduce this run. The builders capture the *current* application prompts and should generate a new experiment when those prompts change; they are not a substitute for the frozen files and hashes.

```sh
HF_HUB_OFFLINE=1 .venv-tools/bin/python scripts/train_label_router.py \
  --model "$HOME/Library/Application Support/Calov/training/qwen3-4b-4bit" \
  --train --data tooling/training/dialogue-v2/data \
  --config tooling/training/dialogue-v2/config.yaml \
  --adapter-path "$HOME/Library/Application Support/Calov/training/dialogue-qwen3-4b-v2"
.venv-tools/bin/python -m scripts.select_dialogue_checkpoint --version v2
```

Models and adapters stay outside Git. Selection refuses to overwrite an existing selected-adapter directory. Runtime model upgrades are evaluated separately; these adapters are never automatically enabled.
