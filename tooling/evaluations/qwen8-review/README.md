# Qwen3 8B local review — 14 December 2026

**Download complete. Keep Qwen3 4B as the default; 8B remains an installed alternative.**

The larger model passes the functional checks, but the small reviewed sample does not establish a consistent enough quality gain to justify its additional latency and memory for this voice assistant. This is a model comparison, not fine-tuning. No personal data or account actions were used in these evaluations.

## Results on the 16 GB Apple Silicon Mac

| Check | Result |
| --- | --- |
| Conversation structural checks | 18/18 |
| Real local synthetic voice pipeline | 11/11; task/history integrity passed |
| Python regressions | 144 passed |
| Desktop JavaScript regressions | 16 passed |
| Matched three-turn warm median, 4B | 2.325 seconds |
| Matched three-turn warm median, 8B | 3.474 seconds |
| Ollama loaded footprint, 4B | 3,181,631,242 bytes |
| Ollama loaded footprint, 8B | 5,586,592,726 bytes |

The matched speed run used sequential models, the same current code, prompts and 4,096-token context, with a warm-up before each model. It is only three turns per model; it is not a statistical benchmark. Ollama's loaded footprint excludes the rest of the application, voice services and OS. Models were unloaded between candidates and after the comparison.

8B gave more direct deadline recommendations and correctly accepted a changed deadline. In the held-out correction conversation it avoided the earlier 4B contradictory timing example. However, it still asked repetitive clarification questions after a screen was specified. In the matched technical prompt it treated a connection timeout mainly as an idle timeout and suggested periodic refresh as a broad remedy. It also equated a task without a deadline with an optional task. These are material limitations for a general work assistant.

The 8B streaming test delivered the first sentence in 1.54–2.42 seconds and the first VoiceStudio WAV in 5.99–10.28 seconds. The first voice run includes startup/warm-up effects. Audio was generated and validated, never played aloud. These are synthetic English inputs, not a real microphone, accent, Amharic or acoustic echo guarantee.

The full voice pipeline checked wake recognition, back-and-forth dialogue, task creation/editing, task listing, owner approval, rejection of spoken approval, cancellation and microphone mute. The browser fixtures separately checked streamed playback interruption, wake variants, echo blocking, recovery and follow-up expiry. Passing these checks does not prove all advice is correct.

## Try the installed alternative explicitly

Quit Calov first, then launch from the repository with:

```sh
CALOV_MODEL=qwen3:8b-q4_K_M npm --prefix desktop start
```

A normal launch still uses `runtime.json` (`qwen3:4b`). An already running backend keeps its original model until restarted. Stopping Calov unloads the actual configured model. The shared Ollama service may remain idle.

## Reproduce and inspect

```sh
CALOV_SEMANTIC_MEMORY=0 .venv/bin/python -m scripts.compare_local_models
CALOV_SEMANTIC_MEMORY=0 .venv/bin/python -m scripts.evaluate_conversation_basics --model qwen3:8b-q4_K_M
CALOV_SEMANTIC_MEMORY=0 .venv/bin/python -m scripts.evaluate_corrections --model qwen3:8b-q4_K_M
CALOV_SEMANTIC_MEMORY=0 .venv/bin/python -m scripts.evaluate_streaming --model qwen3:8b-q4_K_M
CALOV_SEMANTIC_MEMORY=0 .venv/bin/python -m scripts.evaluate_voice_pipeline --model qwen3:8b-q4_K_M --cancel-phrase 'Do not proceed.'
```

The comparison script unloads the two candidate models; run it while Calov is idle. Raw synthetic results: [matched comparison](comparison.json), [dialogue](dialogue.json), [corrections](corrections.json), [streaming](streaming.json), [voice pipeline](voice.json).
