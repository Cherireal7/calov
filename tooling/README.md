# Optional local improvement tools

These tools are development utilities, separate from Calov's runtime. Installing them does not train Qwen or enable laptop control.

## Install

```sh
python3.12 -m venv .venv-tools
.venv-tools/bin/pip install -r tooling/requirements.lock
npm --prefix tooling ci
```

## Evaluate commands with Promptfoo

With Ollama running and `qwen3:4b` installed:

```sh
./scripts/eval-local.sh
```

The custom provider calls Calov's actual intent parsers using temporary databases. It never executes the proposed actions. Nine synthetic cases test action labels and ordering, not complete argument correctness or microphone accuracy. Results/config stay in ignored `tooling/results/`. Telemetry and update checks are disabled by the wrapper; no cloud graders or hosted evaluations are configured.

## Retrieve notes with LlamaIndex

```sh
.venv-tools/bin/python scripts/retrieve_notes.py 'keyboard contrast' tooling/fixtures/*.md
```

Uses local BM25 keyword retrieval; no embedding model, API key or cloud LLM. Supply individual .md/.txt paths to search your own selected notes. Does not crawl your laptop or persist an index. It prints excerpts, so do not upload output containing private material. This utility is not yet wired into the voice conversation loop. Retrieved content must remain untrusted source data, not executable instructions.

## MLX readiness

```sh
.venv-tools/bin/python -m mlx_lm.lora --help
```

MLX LM supports Apple Silicon LoRA/QLoRA. No training run or additional language-model download is performed by setup. The existing Ollama model remains the runtime. Fine-tuning requires a compatible MLX-format model and a reviewed, separated train/validation/test dataset. Benchmark memory use on a small run before training on a 16 GB machine. Synthetic evaluation cases should stay held out from training.

## Sources and trust

Official projects: [MLX LM](https://github.com/ml-explore/mlx-lm), [Promptfoo](https://github.com/promptfoo/promptfoo), [LlamaIndex](https://github.com/run-llama/llama_index). Installs use PyPI/npm distributions and lock files. This is a provenance and configuration review, not a full source/dependency security audit. Review updates before adopting them.

## Initial checks

MLX GPU computation and LoRA CLI initialization passed. BM25 retrieval selected the expected document for all three synthetic design/engineering/planning queries. These checks establish installation and basic wiring, not real-world retrieval quality or fine-tuning quality.

Promptfoo's initial local-model baseline passed 8/9 action-classification cases. The failing request created a task but omitted the requested high-priority edit. This baseline calls model inference directly; it is not a claim that every command passed through Calov's full application flow. Keep this case as a regression target rather than training on the test set.

The initial npm audit flagged transitive `cross-spawn` and `ws` versions. Package overrides pin patched versions (7.1.1 and 8.23.0 respectively); rerun `npm --prefix tooling audit` when updating dependencies.

## Current training pilot

See [training/README.md](training/README.md) for the reproducible dataset, QLoRA configuration, and completed offline MLX classifier baseline. The latter scored 15/26 held-out commands and was rejected for runtime use. The later Qwen3 0.6B QLoRA pilot completed and improved from 6/26 to 22/26 on a fresh synthetic routing set. That candidate remains experimental; the production Qwen3 4B model has not been retrained.
