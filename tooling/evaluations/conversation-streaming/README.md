# Conversation, selected notes and streaming — 12 December 2026

## Implemented and verified

- 144 Python tests and 16 Node tests pass, including selected-note provenance, access restrictions, stale-source exclusion, embedding fallback, deletion cascade, cached-answer redaction, request replay protection and chat-only streaming.
- Chromium fixtures pass for early sentence playback, queued-speech interruption, speech failure recovery, duplicate-request avoidance, echo rejection and follow-up capture across expiry. These use synthetic input and mocked playback, not a physical microphone/acoustic test.
- The final Qwen3 4B dialogue run passes 18/18 structural checks. These cover response presence, conversation-only actions, repetition, bounded length and absence of unintended task writes; they do not prove factual correctness.
- Added broader advice routing and guidance to accept corrections, offer a useful starting point and avoid unnecessary repeated questions. This is prompt/application work, not weight fine-tuning.
- Selected-note retrieval uses the existing local MiniLM encoder and SQLite. No external vector service is required. Private project documents and indexes are not committed.

## Honest quality limits

Held-out correction trials improved deadline prioritization and topic correction, but still produced errors: a password-reset confirmation suggested another reset step, and a database timeout example contradicted its own timing. The saved held-out report records those mistakes. A stricter spoken-length instruction was added afterward; it does not establish that these reasoning errors are fixed.

An intermediate streaming run produced first sentences in 1.13–2.40 seconds, complete text in 2.33–3.77 seconds, and first VoiceStudio WAV audio in 4.05–7.03 seconds. These are three synthetic prompts, not a controlled before/after latency benchmark. One earlier VoiceStudio request timed out; the repeated run succeeded. Synthesis and hardware contention still affect responsiveness. The stream transports only public reply content, never model thinking.

Qwen3 8B Q4_K_M was selected as the larger-model candidate and its approximately 5.2 GB download started. It was still incomplete when this report was written, so no 8B comparison or promotion is claimed. Qwen3 4B remains the default. Once installed, run the same dialogue/correction scripts with `--model qwen3:8b-q4_K_M`, review the actual answers, and measure latency/memory before changing runtime configuration.

## Reproduce

```sh
.venv/bin/python -m pytest -q
node --test desktop/*.test.js
CALOV_SEMANTIC_MEMORY=0 .venv/bin/python -m scripts.evaluate_conversation_basics
CALOV_SEMANTIC_MEMORY=0 .venv/bin/python -m scripts.evaluate_corrections
CALOV_SEMANTIC_MEMORY=0 .venv/bin/python -m scripts.evaluate_streaming
.venv/bin/python scripts/check_streaming.py
```

The live scripts require local Ollama; streaming audio additionally uses the running VoiceStudio service with macOS fallback. Generated audio is not played. Browser scripts require the Calov server and Chrome. Reports use synthetic conversations and disposable databases. Public results: [dialogue](dialogue.json), [held-out corrections](heldout.json), [stream timings](latency.json).

Update, 14 December: the larger-model download and evaluation are complete. See the [8B review](../qwen8-review/README.md); 4B remains the default after the comparison.
