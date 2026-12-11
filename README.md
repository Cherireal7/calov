# Calov

A local, voice-first personal assistant for macOS. An Electron companion with an audio-reactive botanical form, light/dark/system appearance, and a Python service for tasks, reminders and local conversation.

## Development setup

Requires Apple Silicon macOS, Python 3.12, Node.js/npm and Homebrew. This is a development build, not a signed installer.

```sh
brew install ollama whisper-cpp ffmpeg
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.lock
npm --prefix desktop ci
ollama pull qwen3:4b
```

Download `ggml-base.en.bin` using the official [whisper.cpp model instructions](https://github.com/ggml-org/whisper.cpp/tree/master/models) into `~/Library/Application Support/Calov/models/`. Optional Amharic/auto transcription uses `ggml-small-q5_1.bin` in the same directory. Quality varies; multilingual support is experimental.

```sh
npm --prefix desktop start
```

Allow microphone permission, enable the microphone icon, and say “Hey Calov”. Press **⌘⇧Space** to talk or interrupt. Preferences contains appearance, speech language, quiet mode and **Stop Calov**. Stopping unloads the configured model and stops owned services; a separately running Ollama server may remain idle.

## Capabilities and limits

- Local tasks, focus sessions, reminders, conversational command handling and bounded conversation recall.
- Multi-action plans use a spoken confirmation before executing supported local actions.
- Ollama/Qwen handles language; whisper.cpp transcribes; macOS voices speak responses. No paid cloud model fallback.
- Read-only Google, Telegram bot identity and business KPI adapters require separate credentials. Sending email, publishing posts and whole-account Telegram access are not implemented.
- Wake recognition uses local transcription; interruption is experimental. The assistant does not learn model weights automatically.
- The botanical visualization currently uses procedural Canvas2D. Three.js is a possible future renderer, not a current dependency.

## Privacy

Runtime records stay in `~/Library/Application Support/Calov`, outside the source tree. Connector secrets use the local credential store. Personal planning documents, recordings, models and evaluation outputs are excluded from this repository. The service binds to `127.0.0.1:8765`; it is a single-user local service and must not be exposed publicly. Calendar day boundaries currently use Africa/Addis_Ababa.

## Tests

```sh
.venv/bin/pip install -r requirements-dev.lock
.venv/bin/python -m pytest -q
node --test desktop/shutdown.test.js
```

## Customization resources

- [MLX LM](https://github.com/ml-explore/mlx-lm): Apple Silicon inference and LoRA fine-tuning.
- [Promptfoo](https://github.com/promptfoo/promptfoo): repeatable prompt and agent evaluations.
- [LlamaIndex](https://github.com/run-llama/llama_index): document retrieval tools; optional, not a Calov dependency.
- [whisper.cpp](https://github.com/ggml-org/whisper.cpp): local speech recognition runtime.

Start with curated command examples, retrieval and measured tests. Fine-tune only after identifying failures that those changes cannot resolve.
