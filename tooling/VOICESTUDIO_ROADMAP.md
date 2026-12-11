# VoiceStudio download and workflow roadmap

Reviewed 2026-12-11 for a 16 GB Apple Silicon Mac. This is a proposed sequence, not a claim that every engine has been tested. Download one candidate at a time; keep only those that beat the current setup on real recordings. Download size is not working RAM.

## Recommended order

| Priority | Candidate | Intended use | Decision gate |
| --- | --- | --- | --- |
| 1 | Parakeet TDT v3 via MLX | English commands and dictation | Compare Ethiopian-accented English, names, noise, latency; not Amharic |
| 2 | Kokoro via MLX-Audio | Calov replies, English explainers and draft narration | Compare voice quality and first-audio delay with KittenTTS |
| 3 | Whisper large-v3 Turbo via MLX | Longer recordings, captions, multilingual transcription | Evaluate Amharic separately; do not assume language coverage means good accuracy |
| 4 | Qwen3-TTS VoiceDesign via MLX-Audio | Create a consistent original brand narrator | Short listening tests, model terms and RAM check |
| 5 | Qwen3-TTS Base or CSM via MLX-Audio | Reference-based narrator experiments | Choose one; use a voice you own or have permission to reproduce |
| 6 | Chatterbox via MLX-Audio | Expressive hooks and promotional reads | Compare emphasis and pacing with existing narrator |
| 7 | Dia via MLX-Audio | Dialogue, interviews and fictional podcast scenes | Test speaker consistency and memory use |
| 8 | WhisperX/alignment plus a diarization model | Speaker-labelled interviews and timed captions | Install when a real multi-speaker project needs it |
| 9 | VoxCPM2 via MLX-Audio | Higher-quality multilingual voice-production experiments | Run separately from the assistant and measure memory |

Parakeet's documentation estimates roughly 1.2 GB download and 2 GB unified memory; it targets 25 European languages. [Parakeet guide](https://github.com/debpalash/VoiceStudio/blob/main/docs/engines/parakeet-mlx.md).

The MLX adapter offers Kokoro, CSM, Qwen3-TTS Base/VoiceDesign, Dia, Chatterbox, MeloTTS, OuteTTS and VoxCPM2. Installing the adapter does not install all model weights. [MLX-Audio guide](https://github.com/debpalash/VoiceStudio/blob/main/docs/engines/mlx-audio.md).

## Other catalog choices

These are alternatives, not a shopping list:

- Speech generation: KittenTTS (already installed), OmniVoice/native GGUF/subprocess, CosyVoice 3/native GGUF, GPT-SoVITS, Sherpa-ONNX, IndexTTS 2.5, Supertonic-3, PocketTTS, MOSS-TTS-Nano, MOSS-TTS-v1.5, dots.tts, Confucius4-TTS, Ming-3.0-tts, audio.cpp Breeze-TTS-2/dots.tts, and the CUDA Qwen3-TTS adapter.
- Recognition: whisper.cpp (current Calov), Faster-Whisper/isolated mode, PyTorch Whisper, MLX Whisper, WhisperX, NeMo Parakeet, MLX Parakeet, Moonshine, FunASR/SenseVoice, Sherpa-ONNX and configured compatible endpoints.
- Sound effects: MOSS-SoundEffect v2.0 currently targets NVIDIA CUDA. Put it on a future suitable server, not this Mac.

My recommendation is to defer the large CPU-only and CUDA-only paths on this laptop. The same engine can have different acceleration support depending on its adapter. [Current engine catalog](https://github.com/debpalash/VoiceStudio/blob/main/docs/engines/README.md).

## Workflow features to adopt when needed

- Reusable voice profiles and pronunciation vocabulary for recurring brands and names.
- Batch narration and audiobook/story jobs for long scripts.
- Dubbing with translation, aligned timings and subtitle export for translated videos.
- Speaker separation/labels for interviews and meetings. Pyannote and Sortformer are choices to review, not both required.
- Local API/MCP and reusable jobs for handing finished scripts from Calov to the studio.
- Audio conversion/export and voice comparison before committing to a narrator.

These are workflows within the app, not all separate downloads. Extra language, alignment and speaker models depend on the specific workflow. [Project overview](https://github.com/debpalash/VoiceStudio), [speaker labels](https://github.com/debpalash/VoiceStudio/blob/main/docs/features/diarization.md).

## Licensing

VoiceStudio's app is open source under AGPL-3.0-only. Downloaded model weights have separate terms. In particular, the project identifies the default OmniVoice pretrained weights as non-commercial. Do not treat the app being open source as permission to use every model for client campaigns. Check the exact model revision before commercial deployment. [Publisher license notice](https://github.com/debpalash/VoiceStudio/blob/main/LICENSE-NOTICE.md).

## Current Calov measurements and changes

Three full local transcription API calls on one clean synthetic recording took 0.255, 0.248 and 0.246 seconds. An empty-task-list direct planning command took 0.002 seconds; one general model-backed request took 2.299 seconds. These are limited synthetic measurements, not accent/noise or sustained-load benchmarks.

The default silence wait is now 650 ms (previously 950 ms), with 950/1400 ms choices in Preferences. Talk starts recording immediately; another tap submits the recording without waiting for silence. Pending speech requests can be interrupted. Preferences displays last-turn pause/transcription/thinking/voice timings in memory, without storing audio or transcript telemetry. No new models were downloaded for these changes.


## Installed candidate update — 2026-12-11

Kokoro MLX and MLX Whisper large-v3 Turbo are now fully downloaded and tested. The required MLX engine packages were already installed and passed dependency checks. KittenTTS remains active in Calov; current whisper.cpp input remains active with Silero VAD. See the [actual outputs, timings, installed revisions and limitations](evaluations/voice-candidates/README.md).

Kokoro was faster on the two warm samples but had a roughly ten-second cold start. Turbo corrected the two observed speech-transcription differences but hallucinated on raw silence, reinforcing the need to preserve Calov's speech detector. Neither download automatically changes the assistant's active engine. Larger production tools remain optional; nothing from the full catalog is silently installed.
