# Voice and recovery readiness review

These are synthetic fixtures, not user conversations. Tests use disposable stores and do not send messages or modify personal files.

- Python: 115 passing tests, including bounded context restoration, one-shot owner approval, voice-only approval rejection, and request result recovery without replay.
- Node: 14 passing checks covering wake filtering, echo gating, abort/timeouts, and selected-model shutdown.
- Browser: wake words and ordinary-name rejection, microphone release by voice, speech-output failure, recovery without replay, desktop-only approval, diagnostics, narrow layout, playback echo, capture timing and follow-up windows.
- Actual local speech pipeline: initial 10/11 steps. Daniel's isolated “Cancel” transcribed as “Pencil”; the pending change was discarded without execution. The second run with “Do not proceed” passed 11/11, including task creation, urgent follow-up, saved-history approval rejection and voice mute. Both reports are retained.
- Local Qwen3 4B: 18/18 mechanical conversation checks. These count nonempty bounded replies, no repeated text, and no unintended writes; they do not establish semantic accuracy. Review `conversation.json` for actual answers. Some answers remain generic or need correction.

Model weights are unchanged. The second QLoRA candidate was rejected; see `../../training/dialogue-v2/README.md`. Physical microphone performance, real speaker acoustics, Touch ID and noisy-room recognition still require a human trial. There is no zero-failure guarantee.

Command timing excludes the time spent speaking the request, the silence endpoint and audible response playback. Speech-generation timing is not total response latency. A wake word is an activation mechanism, not speaker authentication.
