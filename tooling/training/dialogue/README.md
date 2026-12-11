# Dialogue reliability experiment

This experiment targets basic spoken conversation before adding integrations or features. The live assistant remains Qwen3 4B in Ollama until a candidate is evaluated and explicitly promoted in code/configuration. Training a candidate is not deployment.

## Completed run and decision

The run completed **160 QLoRA updates**. Validation selected **step 140**, with loss **1.081**, versus **4.149** initially and **1.226** at the final step. Roughly 1.835 million parameters were trainable. The selected adapter is **not deployed**.

The frozen final set's smoke checks rose from **10/17 to 13/17**, largely reflecting better JSON formatting. Manual review found weaker corrections, generic rephrasing, and inaccurate capability explanations. This is not enough to replace the working assistant. See [selection](selection.json), [full review and limitations](review.json), [base outputs](dialogue-base.json), and [adapter outputs](dialogue-adapter.json).

A second development check used the actual `Conversation` class, disposable stores, and plain spoken history with MLX inference substituted for HTTP. It exposed repetitive/failure replies in the adapter too. The unconstrained MLX base often failed JSON parsing; production Ollama uses constrained JSON and passed the mechanical live-runtime checks. Do not compare those format failures as a production quality score. Both runtime output files are included for inspection.

The exact-minute smoke rule also penalized a valid ISO-timestamp reminder from the base model. That is an evaluation limitation, not evidence of improved reminder understanding. The raw outputs remain available; no final-test failures were fed back into training.

## Baseline evidence

- [Live runtime conversation report](runtime-baseline.json): 18 synthetic turns through the actual Ollama-backed `Conversation` class, using disposable databases. Mechanical checks passed; manual review found inaccurate examples and weak clarification behavior. This is not 100% conversation accuracy.
- [Transcription report](transcription-baseline.json): synthesized English speech and silence through the running transcription endpoint. Includes raw and normalized word errors. This does not measure human accents, noisy rooms, or microphone hardware.
- [Speech-output report](speech-output.json): actual VoiceStudio responses validated as WAV audio. Timing excludes playback; subjective naturalness was not scored.
- The observed transcription “Hey Calum, show my tasks” motivated a bounded wake-phrase correction. A name without “Hey” does not activate the assistant.

## Data and isolation

The curriculum contains 58 synthetic dialogue training examples across 20 scenarios, plus 12 action-retention examples. Validation contains 10 dialogue examples across 6 separate scenarios and 4 action examples. The final set contains 12 different dialogue scenarios and 5 action-retention requests. Generic follow-up expressions can recur, but complete scenarios are separated. No user profile, actual conversation, local file, email, or credential is included.

Training and validation use assistant-completion-only loss with thinking disabled, matching the intended spoken response mode. The tokenizer preflight verified all 84 training/validation examples: the longest is 1,285 tokens, below the 2,048-token cap. Only the final assistant completion contributes to loss. The final evaluation is frozen before training and must not be used to choose a checkpoint or tune the curriculum.

The model is the pinned `mlx-community/Qwen3-4B-4bit` conversion in [model-manifest.json](model-manifest.json). Downloads validate ranges and whole-file hashes. Models and adapters stay in the local Calov application-support directory and are excluded from Git.

## Reproduce

Install the optional MLX tools as described in [the tooling guide](../../README.md). From the repository root:

```sh
.venv-tools/bin/python -m scripts.download_dialogue_model
.venv/bin/python -m scripts.build_dialogue_training
.venv/bin/python -m scripts.build_dialogue_final_eval
.venv-tools/bin/python -m scripts.evaluate_dialogue_training --output tooling/results/dialogue-base.json
sh scripts/train_dialogue.sh
```

The run uses four LoRA layers, rank 8, batch size 1, gradient checkpointing, learning rate 0.00002, and 160 updates. Run `.venv-tools/bin/python -m scripts.select_dialogue_checkpoint` to choose a saved checkpoint only from validation loss, then evaluate that frozen candidate once using `scripts.evaluate_dialogue_training --adapter /path/to/selected-adapter --output tooling/results/dialogue-adapter.json`.

The evaluator records JSON validity, response length and lexical cues, but those are **smoke checks, not semantic accuracy**. Review both models' full responses against the same rubrics. Do not fine-tune on final-set failures and then describe a rerun as an unseen evaluation.

An MLX adapter cannot simply be copied into Ollama. Runtime compatibility and regression checks remain separate deployment requirements. Fine-tuning also cannot grant file access, enforce authorization, connect services, or replace application-level safety checks.

## Repeat the application tests

```sh
.venv/bin/python -m pytest -q
node --test desktop/*.test.js
.venv/bin/python -m scripts.evaluate_workflows
.venv/bin/python -m scripts.evaluate_conversation_basics --output tooling/results/conversation-repeat.json
.venv/bin/python -m scripts.evaluate_transcription
```

Browser checks require the running local backend, Chrome, and a synthetic `/tmp/calov-voice-loop.wav` fixture. They mock action endpoints and never send real messages or create production tasks:

```sh
.venv/bin/python scripts/check_echo.py
.venv/bin/python scripts/check_voice_latency.py
.venv/bin/python scripts/check_conversation_window.py
.venv/bin/python scripts/check_wake_phrase.py
```
