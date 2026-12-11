# Third-party code and models

## FRIDAY

`calov/vendor/friday/vad.py` adapts `friday_core/vad.py` from [debpalash/friday](https://github.com/debpalash/friday), commit `a2cf79205430fcc3a823ad4ee6ae8e25064763bd`, under Apache-2.0. Copyright remains with the upstream contributors. The [license](calov/vendor/friday/LICENSE) is retained. Changes replace Friday-specific ownership helpers with POSIX checks.

`PlaybackEchoGate` in `calov/web/echo-guard.js` is a JavaScript adaptation of `PlaybackEchoGate` from that commit's `friday_core/endpointing.py`; it adds an explicit reset for user interruption. No full FRIDAY runtime is bundled.

## Silero VAD

The optional ONNX speech detector is downloaded from `snakers4/silero-vad`, revision `7e30209a3e901f9842f81b225f3e93d8199902b1` (v6.2.1), and verified against the size and SHA-256 pinned by FRIDAY. Weights are stored outside the repository in Calov's private models directory. The upstream MIT license is stored beside the downloaded model and in `calov/vendor/friday/SILERO-LICENSE`. This is speech detection, not model training.
