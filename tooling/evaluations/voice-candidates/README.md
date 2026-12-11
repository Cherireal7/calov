# Voice candidate review

Qwen3.5 4B Q4_K_M was downloaded and tested through the existing Ollama/Conversation integration. It passed 18/18 mechanical dialogue checks and 11/11 synthetic speech-pipeline steps. Every pipeline reply used VoiceStudio, verified through the response header; no native fallback was counted as a VoiceStudio success.

It is **not promoted**. Average dialogue latency on these samples was 2.41 seconds versus 1.83 seconds for Qwen3 4B. This was not a controlled repeated latency benchmark. The candidate also said file deletion could occur after approval, although this application cannot delete files at all. Both candidates still need semantic-quality improvements; mechanical checks are not accuracy scores. The configured model remains Qwen3 4B.

VoiceStudio candidates are installed separately from Calov. Downloaded does not mean activated. Tests use generated English recordings and never publish messages, change real tasks or capture a human microphone. No user files or personal conversations are included in these reports.

## Completed VoiceStudio downloads and benchmarks

Installed and verified through VoiceStudio's model registry:

- `mlx-community/Kokoro-82M-bf16`: 389,410,807 bytes including voice assets.
- `mlx-community/whisper-large-v3-turbo`: 1,613,979,758 bytes.
- Existing KittenTTS retained: 81,549,641 bytes.

The installed runtime already provided MLX-Audio, MLX Whisper and KittenTTS. Its package dependency check passed. Exact model revisions and engine versions are in `installed-models.json`. No other cloning, dubbing, CUDA or sound-effects models were needed for these tests. Model weights stay in the private local cache, outside Git.

### Speech output

All six requests produced nonempty 24 kHz WAV files through the actual VoiceStudio API, with no native fallback. KittenTTS took 0.718 / 1.724 / 2.990 seconds for the short/medium/long samples. Kokoro's first request took 10.387 seconds, including cold loading; subsequent requests took 0.670 / 1.327 seconds. These are single samples under current laptop load, not a controlled speed or subjective quality ranking. KittenTTS remains Calov's configured voice, and VoiceStudio's active-engine preference was not changed.

### Speech input

Two synthetic English speakers each read eight phrases, followed by a silent clip: 16 spoken cases and two silence cases. MLX Turbo transcribed all 16 spoken cases exactly after ignoring case/punctuation. Calov's existing path transcribed 14 exactly: Daniel's “Calov” in one phrase became “Calum” (already accepted by the wake filter), and “Cancel” became “Pencil”. MLX Turbo emitted “Thank you” on both silent clips; Calov's VAD rejected both correctly. Any future Turbo integration must retain VAD rather than sending silence directly to the recognizer.

Median warm spoken-case processing was 0.321 seconds for MLX versus 0.200 seconds for Calov. MLX's first call took 3.330 seconds. These paths differ: Calov includes conversion/VAD while MLX begins after decoding. This tiny synthetic test cannot establish real accent/noise, multilingual, or long-recording quality. Turbo is installed for VoiceStudio experiments, not activated as Calov's recognizer.

### Application update

Diagnostics now checks VoiceStudio reachability when that speech provider is selected and explains native fallback if it is unavailable. This check does not generate audio or prove synthesis readiness. Validation: 116 Python tests, 14 desktop checks, and browser wake/muting/recovery checks passed. Calov was restarted with the updated diagnostic.
