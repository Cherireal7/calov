# Audio workflows and Amharic trial — 14 December 2026

## Delivered

Calov now runs explicit local audio jobs in a serial background queue. Original source files are unchanged. Voice commands open the native file chooser or accept a local path. The compact Audio studio section in Preferences is a fallback, not a separate dashboard.

- **“Transcribe a recording”**: choose a recording, obtain text/JSON and a bounded model-generated summary, decisions, proposed tasks and questions. **“Review audio tasks”** previews tasks; **“Do it”** confirms the current preview through the existing transaction/expiry rules. Transcripts never execute their contents.
- **“Narrate a script”**: choose a UTF-8 `.txt`/`.md` script. Paragraphs become passages with configurable pauses, combined into one finished WAV suitable for importing into Tibeb. No video is automatically created. Speech style/emotion is not guaranteed by these presets.
- **“List narrator voices”**: Calov (KittenTTS male preset), Business (Kokoro `am_michael`), Documentary (Kokoro `bm_george`). Pacing is editable and persists in private SQLite. These are engine presets, not cloned people. They do not change the live assistant's speech preset.
- **“Check my audio job”**: status, summary, proposed items and authenticated artifact downloads.

Read-only file access must be enabled through the existing owner confirmation. Source paths must be unprotected files under the home folder, with no symlinks. Recordings are limited to 100 MB and 30 minutes. Narration is capped at 12,000 characters, 40 passages and 800 characters per passage. Up to five jobs may wait behind the active job. Jobs interrupted by shutdown are marked interrupted on the next service start, never automatically replayed. There is no individual running-job cancel yet; Stop Calov stops its worker with the service.

Files and normalized recording copies persist privately in `~/Library/Application Support/Calov/audio-jobs/`; they are not published to GitHub or automatically added to conversational memory. Extraction is bounded to 18,000 transcript characters; longer recordings still retain their transcript but skip extraction. Summaries/tasks need human review. Deadlines and owners are not automatically assigned. Silence filtering preserves original recording timing; if the VAD asset is unavailable, digital silence is still rejected but noisy non-speech is not guaranteed to be rejected.

VoiceStudio must already be running with local models. Calov verifies local target/model readiness and does not switch to a cloud provider, accept model terms, clone a voice or download missing weights on behalf of a job. The current recording route uses VoiceStudio's active recognizer (Faster-Whisper Small on this installation), not its optional MLX engine. A failed provider request is shown as a failed job, not silently substituted with another voice.

## Validation

Three live narrator jobs produced readable WAVs with inter-paragraph silence. A synthetic English meeting yielded its explicitly stated decision, task and open question, with no actual tasks created. The evaluator asserts those categories are populated, not merely that the HTTP request succeeded. See [English results](english.json).

Python tests cover source restrictions, disabled access, output timing, malformed audio, task preview/confirmation, silent input, wrong-script Amharic output, interrupted-job recovery, authentication and artifact allowlisting. A Chromium fixture checks file selection, saved pacing, completion, downloads and a narrow screen. Run:

```sh
.venv/bin/python -m pytest -q
node --test desktop/*.test.js
.venv/bin/python scripts/check_audio_studio.py
CALOV_SEMANTIC_MEMORY=0 .venv/bin/python -m scripts.evaluate_audio_workflows
```

## Amharic: listening samples, not production readiness

Two short Amharic WAVs were generated locally using [Meta MMS Amharic](https://huggingface.co/facebook/mms-tts-amh). These are **separate from VoiceStudio**, for personal noncommercial listening tests only; weights are CC-BY-NC-4.0. They were not installed as a business narrator. Audio and model weights stay private. The runnable offline experiment is `scripts/try_amharic_narration.py`, which requires a separately prepared environment and local weights.

[Sample text and timings](amharic-samples.json) and [recognition results](amharic-recognition.json) are retained. Both VoiceStudio's active small recognizer and Calov's existing multilingual small recognizer returned the wrong writing system for these synthetic samples. Calov skips action extraction when an explicitly Amharic audio job returns no Ethiopic characters; this is a basic failure check, not an accuracy guarantee.

The already-downloaded MLX Whisper Turbo trial was blocked by VoiceStudio 0.6.1 with `model_licence_required`. The owner must review that model's catalogue entry in VoiceStudio before it can run there. No bypass or automatic acceptance was used. Amharic voice quality still needs a native-speaker listening review, and input quality must be tested on a real Amharic recording. English remains the default.
