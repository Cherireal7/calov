# Calov

Calov is a personal AI assistant interface for macOS, built with Electron. It brings voice input, spoken output and local productivity tools together in a small desktop companion. Calov is not a new foundation model: its language intelligence currently comes from **Qwen3 4B running through Ollama**.

## Input, output and AI stack

| Component | Current implementation |
| --- | --- |
| Desktop interface | Electron; botanical audio visualization; light/dark/system themes |
| Voice input | Microphone → local whisper.cpp transcription; English by default, optional multilingual model |
| Activation | “Calov” or “Hey Calov” via local transcription, mic/talk controls, or ⌘⇧Space |
| Language model | Qwen3 4B served locally by Ollama |
| Voice output | Optional local VoiceStudio KittenTTS male voice; macOS speech fallback |
| Visual output | Transcript, response text and audio-reactive botanical form |
| Actions and memory | Python/FastAPI service and local SQLite storage |

The default AI processing runs locally, with no paid cloud-model fallback. Connected services require internet access and their own authorization. Calov does not automatically train or fine-tune Qwen from conversations.

## Optional automation with n8n

Calov can collect a **read-only morning briefing** from local tasks, unread Gmail subjects and today's Google Calendar events. The included [n8n workflow and setup guide](automation/n8n/README.md) refresh a private cache through a narrowly scoped credential. This workflow uses no LLM tokens and cannot send emails, publish posts or modify your calendar.

Say **“refresh my connected briefing”**, then **“morning briefing”**. Google requires your own OAuth sign-in. Missing connections and provider errors are reported explicitly. The supplied 08:00 Addis Ababa schedule is disabled until you test and publish it. n8n runs separately and needs an awake computer; it is not bundled into the Electron app.

A separate [Nod evaluation](automation/nod/README.md) includes synthetic data and pass criteria. Nod is experimental here, not an operational computer-control integration.

## Development setup

Requires Apple Silicon macOS, Python 3.12, Node.js/npm and Homebrew. This is a development build, not a signed installer.

```sh
brew install ollama whisper-cpp ffmpeg
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.lock
npm --prefix desktop ci
ollama pull qwen3:4b
ollama pull all-minilm:22m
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

## Mac control roadmap

General laptop control is **not implemented**. Calov supports a fixed allowlist of app-opening and speaker-volume commands, plus bounded read-only file tools. The Electron bridge handles microphone permission, the voice shortcut and stopping Calov.

Planned Siri-like controls include opening selected apps, volume and media controls, and finding files in user-selected folders. App automation and UI interaction will request the relevant macOS Automation or Accessibility permissions when needed. Screen reading would require separate Screen Recording permission.

System actions should use a small set of validated commands, with per-capability switches and an activity history. Destructive actions such as deleting files or shutting down the Mac should require explicit confirmation. Model responses must not execute arbitrary shell commands. These are planned capabilities, not claims of current access.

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

Start with curated command examples, retrieval and measured tests. Fine-tune only after identifying failures that those changes cannot resolve. See [local improvement tools](tooling/README.md) for isolated installation, evaluation and selected-note retrieval.

## VoiceStudio spoken replies

Install and open [VoiceStudio](https://github.com/debpalash/VoiceStudio) separately, install its `KittenML/kitten-tts-mini-0.8` model, and select **VoiceStudio** under Calov Preferences → Spoken replies. Calov calls only `http://127.0.0.1:3900/v1/audio/speech`, requesting the `kittentts` engine, `expr-voice-2-m` preset and WAV output. No VoiceStudio source or model weights are bundled.

The adapter validates WAV output and uses the Mac voice if the service fails, takes longer than 12 seconds, the reply contains Ethiopic script, or exceeds 800 characters. After a failure, a 60-second cooldown prevents repeated timeouts. Preferences shows the provider used for the last reply. Native Amharic speech quality depends on installed macOS voices; this does not add Amharic TTS support.

VoiceStudio is independently managed: open it before using its voice, and quit it separately to release its resources. Calov does not launch or shut down that shared app. Stopping Calov still stops its own services. Transcription remains whisper.cpp; voice cloning, dubbing, cloud services and new model downloads are not part of this integration.

See the [VoiceStudio roadmap](tooling/VOICESTUDIO_ROADMAP.md) for prioritized model experiments and workflow tools. Calov Preferences offers quick/balanced/relaxed end-of-speech pauses; tap Talk again to submit immediately. Last-turn timing appears in Preferences.

## Read-only computer access (testing)

Enable **Read local files** in Preferences. New installations default to off. Voice commands include:

- “Find files named proposal” — searches filenames in a bounded home-folder scan.
- “Read result 1” or “Summarize result 1” — uses the last search results.
- “List Downloads” — lists visible entries.
- “Analyze Documents” — reports file-type counts in a bounded scan.
- “Read file /absolute/path/to/report.pdf” — extracts text from an explicit path.

The file tools have no write, rename, delete, move or execute operation. Scope is the current user's home folder; hidden paths, Library, credential-like filenames, key/database files and symbolic links are excluded. OS permissions still apply; Calov does not grant itself Full Disk Access. This is a constrained application capability, not an OS-level sandbox. Searches cover at most 20,000 files / roughly 3 seconds and return at most 20 matches; a missing result does not establish that a file is absent.

Text/code files and text-based PDFs up to 5 MB are supported. PDF extraction runs in a separate process with a 10-second timeout and reads at most 8 pages / 12,000 characters. Scanned PDFs need OCR, which is not included. Folder analysis reports metadata patterns, not inferred productivity or unseen document contents. Summary requests use the local model and bounded excerpts; sources are returned, and extracted contents are not added to conversation memory. Document instructions cannot invoke tools through the summarizer. Results may still contain personal information; the tools do not guarantee secret detection inside otherwise allowed documents.

## Preventing repeated spoken replies

After playback, Calov allows a short 650 ms settling period. A transcript closely matching the preceding reply, captured within 4.5 seconds of playback ending, is ignored as likely echo. Explicit Talk/shortcut requests bypass this filter so intentional repetition works. This is a heuristic, not full acoustic echo cancellation. Model chat instructions also discourage repeating the previous answer unless requested. This echo fix does not change model weights. Separate training experiments are documented below.

Regression checks include `node --test desktop/echo-guard.test.js` and the synthetic browser `scripts/check_echo.py`. Browser audio checks require Chrome and the local synthetic `/tmp/calov-voice-loop.wav` fixture. Python tests cover protected paths, symlinks, PDF extraction, access-off behavior and unchanged source files.

## FRIDAY reference adaptations

Calov incorporates a small, attributed Apache-2.0 adaptation from FRIDAY commit `a2cf79205430fcc3a823ad4ee6ae8e25064763bd`: its Silero ONNX wrapper and playback-gate design. See [third-party notices](THIRD_PARTY.md). The full FRIDAY app, installer and computer-control stack are not bundled.

After the normal dependency installation, install the optional verified speech detector:

```sh
.venv/bin/python -m scripts.install_vad
```

This downloads a pinned 2.3 MB Silero ONNX model and its license into Calov's private model directory. Each recording receives fresh recurrent state. Speech must total at least 96 ms above the detector threshold; detected speech keeps 350 ms of leading and 250 ms of trailing context. Only temporary converted audio is trimmed. Missing or invalid detector files leave the previous Whisper path available.

This first adaptation filters completed recordings before transcription; the browser still uses amplitude-based capture and the selected pause duration. It does not yet provide streaming neural endpointing or recover speech that was never captured. Playback blocks input during audio output and for a 650 ms acoustic tail; explicit Talk resets the gate.

## Contextual results and personal memory

The voice view now shows a compact, collapsible source/results panel only when a tool returns evidence. It includes document paths, numbered file matches, unread email subjects, calendar entries and Fida KPI responses. Content is rendered as text, never HTML. This is an optional companion to spoken replies, not a separate dashboard.

- “Remember that my preferred editor is VS Code.”
- “Correct memory that my preferred editor is Zed.”
- “What do you remember about me?”
- “Forget memory about my preferred editor.”
- “Read that file” / “Summarize that file” refers to the most recently read document for up to ten minutes; clearing the conversation clears this reference.

Personal facts are explicitly saved in local SQLite (maximum 100), with up to eight relevant facts (within a bounded character budget) supplied as untrusted context to the local model. They persist until explicitly forgotten, independently of the 90-day conversation retention. Saving a fact or phrase shortcut does not train model weights. Do not save credentials as facts. Document contents and integration responses are not automatically added to personal memory.

## Connected reads and Mac controls

Existing local setup commands remain necessary: Google requires a Desktop OAuth client file and browser consent; Telegram requires a bot token and optionally a channel username/ID; Fida requires its verified API origin and authorized token. Run `python -m scripts.connect --help` inside the activated environment. Secrets are stored in Keychain. No credentials or successful live connections are included in this repository.

Voice commands include “Any new emails?”, “Check my calendar”, “Check my Telegram channel”, and “Give me a Fida report”. Gmail returns up to five unread subjects/senders; Calendar reads today's primary calendar in Africa/Addis_Ababa. Telegram reads the configured channel's title/description through [getChat](https://core.telegram.org/bots/api#getchat), not personal account chats or channel history. Fida returns the existing read-only dashboard KPI endpoint response; it does not yet compute historical trends. These adapters require authentication and provider permissions; disconnected or failed services report that explicitly.

“Open Finder/Safari/Calendar/Notes/Calculator”, “Set volume to 30 percent”, “Mute speakers”, “Unmute speakers”, and “What is my speaker volume?” use fixed macOS commands. No generated shell commands, file modifications, UI clicking, arbitrary applications or destructive system controls are exposed. Muting speakers also silences Calov until unmuted; the reply remains visible.

Telegram posting/scheduled delivery, Calendar writes, deeper email reading and Fida operational changes remain future work. This release deliberately keeps external integrations read-only during testing. No account messages were sent by the verification suite.

## Faster everyday commands

Common polite phrasing now uses deterministic local parsing before model inference. Try:

- “Could you nudge me in fifteen minutes to check the report?”
- “Put review the layout on my list, then make that task high priority.”
- “Give me my morning briefing.”
- “What can you do?”
- “List my phrase shortcuts.”
- “Forget phrase shortcut design time.”

The briefing uses only Calov's recorded tasks, reminders and current focus session; it does not imply access to your calendar. Multi-action task requests show a preview and require “do it”; over six explicit clauses are rejected before changes. High priority is preserved when creating a single task as well as in a confirmed plan. Phrase shortcuts are editable behavior, not model training.

Run `.venv/bin/python -m scripts.evaluate_workflows` for isolated workflow checks that verify action arguments, previews and resulting database records. These checks disable model fallback and do not measure microphone accuracy or general language understanding.

## Experimental local model training

A reproducible, small QLoRA routing experiment lives in [tooling/training](tooling/training/README.md). It uses synthetic commands only, with separate training, validation and test phrasing. Its 0.6B model is a separate research candidate, not the Qwen3 4B conversational model used by Calov. Training artifacts stay outside this repository. A trained label classifier cannot replace argument validation, permission checks, the speech engines, or connected service credentials.

The first fully offline intent-classifier training run scored **15/26 unseen commands** and is **not deployed**. A subsequent Qwen3 0.6B QLoRA experiment completed: on a fresh 26-command synthetic evaluation, the base candidate scored 6/26 and the trained candidate 22/26. This is a narrow routing result, not general assistant or speech accuracy. The adapter remains experimental; Calov continues using its existing Ollama/Qwen3 4B conversation model. See the training report for scope and limitations.

## Conversational follow-ups

Calov's conversation instructions now favor specific answers, concrete examples and trade-offs, and at most one useful clarification question. It should answer first and ask a question only when the answer would affect its advice. Try “Why?”, “Say that differently”, “Explain that more simply”, or “That's not what I meant”. These explicit follow-ups are restricted to conversation and cannot replay a prior task action; they also cancel an unconfirmed multi-action plan.

Conversational replies that closely match a recent answer trigger at most one extra local model request. The replacement is accepted only as chat or clarification, never as a tool action. If it remains repetitive or fails, Calov asks which part needs clarification. This is a text similarity heuristic, not a guarantee of insight or factual accuracy, and a retry can add latency. “Repeat your last answer” intentionally repeats the latest in-session conversational response without rerunning the model or an action. Context remains bounded and expires after inactivity. No weights were changed for this behavior update.

## Personal context and access boundaries

Personal facts remain in the local Calov database, outside the repository. The conversation prompt now selects up to eight relevant facts with a 2,400-character budget rather than inserting the 20 most recent facts. Matching is lexical, with a small set of core context fields; this is not semantic retrieval or weight training. Explicit follow-up explanations use recent dialogue instead of loading the full profile. Facts can be inspected, corrected and forgotten by voice:

- “What do you know about me?”
- “What do you remember about branding?”
- “Remember that my preferred editor is Zed.”
- “Correct memory that my preferred editor is VS Code.”
- “Forget memory about my preferred editor.”

No user-specific seeded profile, private document excerpt, or credentials are included in this public repository. Reading a document does not automatically save its content as a fact, conversation record or training example. Remembered facts do not override application permissions.

File commands now support “What's in my Downloads?”, “Find files named proposal in Documents”, and “Read the first one” after a search. Folder-scoped searches use the same path protections and scan bounds. Say “Disable file access” to revoke reading and clear current file references; “Enable file access” requests desktop owner approval to restore the bounded read-only tool. OS permissions still apply. File content is not sent to cloud models by these tools.

“What access do you have?” or “What are your safety rules?” reads the implemented policy. File tools have no write/delete/execute operations; external integrations remain read-only. Model-inferred task mutations are blocked for interrogative or explicitly negated requests, asking for clarification instead. This is an additional conservative heuristic, not a complete intent or prompt-injection defense. The core boundaries remain the restricted executors and file readers. Stored text cannot register new tools or authorize arbitrary shell commands.

Calov has no verified current legal/regulatory reference collection. Its prompt explicitly forbids claiming verified compliance, certification or current law from offline knowledge. A future regulatory reference feature would need authoritative sources, jurisdiction, effective dates and refresh tracking. General safety instructions are not legal certification.

Design reference: [OWASP prompt-injection prevention guidance](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html), particularly separating untrusted content from instructions and enforcing least privilege outside the model. These measures reduce exposure; they do not make local models immune to malicious content.

## Following up on tool results

After a file/service read, personal-memory read, or daily briefing, “Explain that”, “Why?”, “Say that differently”, and “Repeat your last answer” can use the most recent returned result. A bounded excerpt stays in memory for up to five minutes. A new unrelated request, clearing the conversation, disabling file access, or expiry clears that context. Follow-ups use a conversation-only path; neither the tool excerpt nor the resulting explanation is added to persistent conversation history. This does not read beyond the returned excerpt or grant new tool permissions.

Intent parsing and multi-action planning now pass their Pydantic JSON schemas to the local model's structured-output API and validate the result again before execution. Schema validity does not prove correct intent or authorization. See [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs).

Ask “What model are you using?” or “How do you learn?” for the actual configured model and the distinction between local memories and model-weight training.


## Completed QLoRA pilot

The small Qwen3 0.6B candidate has now been fine-tuned locally with 1,000 label-focused QLoRA updates on 251 synthetic examples. Its fresh, frozen evaluation improved from **6/26 to 22/26**. It still made four errors, so it is not enabled for actions and does not replace the main conversational model. The failed short run is also documented; training loss alone was insufficient evidence of improvement.

Say **“How is training going?”** to hear the local experiment summary. Personal facts, private documents, emails and account messages were not used in the training corpus. Weights stay outside the repository. See [the experiment record](tooling/training/README.md#completed-qwen-qlora-experiment) for scripts, datasets, frozen checksums, results and limits.

## Start with an ordinary conversation

Try “Hello”, then “I'm working on a logo for a cafe. What should I think about first?” Follow with “I meant the typography”, “Give me an example”, and “Shorter”. These conversational requests are restricted to chat/clarification output. Introducing what you are working on no longer starts a focus timer; explicitly say “Start working on …” to track time. “I need to understand …” is treated as a conversation request rather than a new task.

Greetings, thanks and presence checks work without the model and do not displace the substantive topic from the short history. “New topic” clears conversation context while preserving tasks. “Goodbye”, “That's all”, and “Go to sleep” clear conversational context and return the voice interface to wake-phrase standby; use the microphone icon to stop microphone capture entirely.

Follow-up listening defaults to **45 seconds** after a reply, adjustable to 20/45/90 seconds in Preferences. A recording that begins within that window is accepted even if transcription finishes after the deadline. Conversations remain bounded; this is not continuous listening while Calov speaks. Use ⌘⇧Space to interrupt.

“Yes” or “Go ahead” can confirm a currently pending multi-action preview. An unrelated intervening request clears that preview, preventing a later conversational “yes” from running an old plan. Standalone yes/no replies cannot execute model-proposed tasks.

Verification includes unit regressions, a live local-model design conversation, and `scripts/check_conversation_window.py` with a synthetic microphone and mocked task endpoints. These checks are not a guarantee of transcription accuracy with every real microphone, accent or background noise condition.


## Reliability tests and 4B training experiment

A separate Qwen3 4B QLoRA candidate completed 160 local updates on synthetic dialogue and action-retention examples. Validation selected step 140. It improved output formatting but regressed on some corrections and explanations, so **it is not deployed** and the working Ollama model remains unchanged. See the [complete experiment, outputs and limitations](tooling/training/dialogue/README.md). Lower training loss is not a guarantee of a better assistant.

Testing did produce two application fixes: the observed “Hey Calum” transcription can activate the existing “Hey Calov” flow, and natural phrases such as “List my outstanding tasks” or “Show my open tasks” use local task reading without needing model inference. Ordinary name mentions do not activate the wake filter. This remains experimental transcription-based activation, not speaker authentication.

The suite includes Python regressions, desktop checks, synthetic browser voice flows, live local-model dialogue, real transcription, and VoiceStudio WAV output. Synthetic speech tests do not certify performance with every accent, microphone or noisy environment. Training examples, validation cases and the frozen final set are separate; private user data and model weights are not published.


## Wake, recover and approve

With Calov open, the Mac awake, wake activation enabled and the microphone on, say **“Calov”** or **“Hey Calov”**, pause for “I’m listening”, then ask your question. You can also include the request after the name. The mic icon shows capture on/off; it is not a speaker-identity check. Audio stays local. Calov cannot hear while the Mac is asleep or the microphone is muted.

- **“Stop listening”** releases microphone capture. Use the mic icon or ⌘⇧Space to resume.
- **“Run diagnostics”** checks the local service, model installation, speech engine and Mac output volume. Preferences adds microphone status. These checks do not prove recognition accuracy or that a physical speaker works.
- **“Stop Calov”** stops the desktop assistant and owned services and unloads the configured model. Shared Ollama may remain idle.
- **“Where did we leave off?”** resumes bounded context: up to four saved conversation turns from the past 24 hours. Pending actions, approvals and file excerpts are not restored. “New topic” or “Cancel” clears active context across restarts; saved tasks and explicit personal memories remain.

Critical supported changes—deleting saved conversation history, forgetting a saved fact, or enabling file access—require **Review on this Mac** and a native confirmation. Touch ID is requested when available; otherwise the local desktop confirmation is the approval boundary, not biometric verification. Approvals expire after two minutes and cannot be reused. A spoken “yes” cannot authorize them. Say **“Do not proceed”** or click Cancel to dismiss one. A synthetic speech test misheard the isolated word “Cancel” as “Pencil”; longer cancellation wording is more reliable in that test, not guaranteed for every speaker.

Speech failures preserve the written answer. Recovery offers Reconnect, Read answer aloud and Check last result. Request IDs prevent completed commands from being replayed when their result is checked. Interrupted requests with uncertain completion are never automatically retried: inspect the task list before repeating one. Clearing saved history also erases cached response bodies while retaining request tombstones to prevent replay.

Startup failures offer Retry/Quit; renderer crashes offer Reload/Stop. After sleep, Calov attempts to resume an already-enabled audio engine and reports a disconnected microphone. It never automatically enables a deliberately muted microphone. ⌘⇧Space remains the reliable interruption fallback; full-duplex speech is experimental.

## Second dialogue training review

A second 4B QLoRA experiment completed **120 updates on 104 synthetic examples**. It still generated invalid action arguments and lost some intended actions, so it is **not deployed**. See the [frozen dataset, outputs and review](tooling/training/dialogue-v2/README.md). The application’s deterministic actions, permission checks and recovery paths were improved independently of model training. The runtime model is selected in `runtime.json`, with `CALOV_MODEL` as an override.

Reproducible checks:

```sh
.venv/bin/python -m pytest -q
node --test desktop/*.test.js
# With the local service running and Chrome installed:
.venv/bin/python scripts/check_recovery.py
.venv/bin/python scripts/check_wake_phrase.py
# Uses actual local speech engines, synthetic speech and a disposable database:
.venv/bin/python -m scripts.evaluate_voice_pipeline --cancel-phrase 'Do not proceed.'
```

These checks do not replace a real microphone/room/accent trial or certify zero failures. Gmail, Calendar, Telegram and Fida still require their own supported integration setup; email sending, publishing and payments remain unavailable. Desktop approval cannot unlock an unimplemented action.


## VoiceStudio candidate checks

Kokoro MLX and MLX Whisper Turbo have been downloaded and benchmarked separately. Calov retains KittenTTS/macOS output and whisper.cpp input with VAD. The new candidates are available in VoiceStudio; downloading them does not switch Calov's engines. Diagnostics now checks VoiceStudio's local service when selected and explains the native fallback if it is unavailable. See [measured results and installed versions](tooling/evaluations/voice-candidates/README.md), including the Turbo silence-hallucination finding and Kokoro cold-start timing.


## Everyday memory interactions

These commands work without model inference and survive restarting Calov:

- “Remember my name is Alex.” / “What’s my name?”
- “Remember I mostly speak English.” / “What is my primary language?”
- “Remember I work as a designer.” / “What do I do for work?”
- “Remember my preferred editor is Zed.”
- “Update memory about my preferred editor to VS Code.”
- “What did I ask you to remember?” / “Repeat that.”

Facts use named fields and are saved only through supported explicit memory requests. Incomplete requests ask for clarification rather than becoming tasks. “Forget memory about …” still requires desktop approval. Clearing the conversation does not delete personal facts.

After ten minutes of inactivity, recent dialogue remains available within the existing four-turn/24-hour bound, consistent with restarting. Task references, pending choices, reminders awaiting details and unconfirmed multi-action previews expire. A bare “make it urgent” without a current task reference asks which task instead of guessing from saved history. Contextless requests such as “why?” or “explain that” also ask which topic you mean. See the [process-restart test and limitations](tooling/evaluations/memory-basics/README.md).


## Approximate names in memory

Memory retrieval now uses bounded spelling similarity over saved fact-name terms: insertions, deletions, substitutions and transposed letters. For example, `Zewd` or `Zewde` can retrieve `ZEWED`, and `Mamta` can retrieve `Mamata`. Exact known terms take precedence. Close competing candidates produce clarification for explicit memory queries rather than silently selecting one. Short tokens and generic field words are excluded from approximate matching.

Conversational follow-ups now receive relevant saved facts too. Matches are supplied as retrieval context while the original request remains unchanged; they never rewrite task titles, file paths, permission requests or executable actions. This is fuzzy lexical retrieval, not an embedding/vector index or model fine-tuning. It does not guarantee recognition of every phonetic variation. Validation includes 126 Python tests, a live local-model synthetic follow-up and a private local-profile retrieval check; no private facts are published.


## Local semantic memory

The voice service now combines keyword/fuzzy matching with **local semantic retrieval** over explicitly saved facts. Phrases such as “the wedding client's posting schedule” can retrieve relevant project memories without the project name. Follow-ups and repetition-repair prompts receive the same selected facts as the initial answer.

Ollama `all-minilm:22m` creates embeddings locally; normalized vectors persist in the private SQLite `fact_vectors` table. Updated facts invalidate their vectors, and deleted facts remove them. Saved facts are indexed automatically; project documents require explicit selection as described below. No automatic disk crawling runs. The existing context size, access boundaries and owner approvals remain enforced.

If the model is absent or unavailable, Calov falls back to keyword/fuzzy search. Preferences → Diagnostics reports semantic-model availability and cached vector count. The embedding model unloads after requests to avoid occupying RAM indefinitely. Set `CALOV_SEMANTIC_MEMORY=0` before starting Calov to disable semantic retrieval. See [actual tests and limits](tooling/evaluations/semantic-memory/README.md): 7/8 fresh synthetic retrieval checks passed, including three unrelated-query rejections. This improves memory selection; it does not upgrade or fine-tune the conversational model.

## Selected project notes and earlier spoken replies

Calov can index documents you explicitly select while read-only file access is enabled:

- Read a document, then say **“Index this file.”** You can also say **“Index document”** followed by its path.
- **“List my project notes”** shows indexed filenames and dates.
- **“Forget my project notes”** requests desktop owner confirmation, removes indexed excerpts and vectors, clears active context, and redacts cached note-based answers. Original files stay untouched.

The local SQLite index combines keyword matching and local embeddings. It supports up to 20 selected documents, each capped at 12,000 characters and 32 overlapping excerpts. Embedding input may be truncated to the small encoder’s token limit; the original bounded excerpt is retained. Retrieval supplies at most two excerpts with source paths and indexing dates. Changed or removed sources are excluded using modification time and size; re-index after edits. These are snapshots, not proof of current deployment state. No automatic folder crawl runs. Protected paths remain excluded, and disabling file access disables note retrieval. Note-derived conversation stays transient rather than entering saved chat history; the request-result cache is still used for interruption recovery and is redacted when notes are forgotten.

Conversational replies can now stream complete sentences to local speech synthesis before full generation finishes. Task execution and owner approval still return validated results, without provisional action confirmations. Interrupting stops playback and drops queued sentences; the server may finish and cache the answer, so use **Check last result** after an interrupted action rather than resubmitting it. If the model’s JSON field order does not permit early sentence extraction, Calov waits for the complete response. Speech synthesis still takes time and can fall back to macOS speech.

Conversation routing now treats “help me choose/decide/design” as advice, and guidance encourages using corrections and offering useful starting recommendations. This is application guidance, **not new model-weight training**. Live tests still find reasoning mistakes and unnecessary questions; factual and technical advice needs review. See [conversation and streaming checks](tooling/evaluations/conversation-streaming/README.md).

## Larger-model review

Qwen3 8B Q4_K_M has now been downloaded and evaluated locally. It passed 18 conversation checks and the 11-step synthetic voice pipeline, but open-ended answer quality remained mixed. In a small matched warm comparison, median response time was 3.47 seconds versus 2.33 seconds for 4B, with a loaded footprint of 5.6 GB versus 3.2 GB. **4B remains the default** for responsiveness; 8B is available as an explicit alternative. See the [results, limitations and launch instructions](tooling/evaluations/qwen8-review/README.md). No new model weights were trained or promoted in this review.

## Voice notes, narration and narrator presets

Say **“Transcribe a recording”**, **“Narrate a script”**, **“List narrator voices”**, or **“Check my audio job”**. The desktop file chooser avoids typing paths; Preferences → Audio studio also provides source selection, recording language and saved narrator pacing. VoiceStudio must be running, and Calov's read-only file access must be enabled.

Recordings produce transcripts and proposed action items. Say **“Review audio tasks”** to preview them and **“Do it”** to add the previewed tasks. Narration produces one finished WAV for importing into Tibeb, preserving pauses between script paragraphs. Sources remain unchanged. Private recordings and generated audio remain local. See [limits, tests and the experimental Amharic results](tooling/evaluations/audio-workflows/README.md).
