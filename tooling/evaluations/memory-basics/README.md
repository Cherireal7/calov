# Basic interaction and memory verification

Synthetic personal facts and a bakery-design conversation were tested through the real local Qwen3 4B model in two separate Python processes sharing a disposable SQLite database. The second process restored four messages, resumed the typography discussion, answered saved-name/editor questions without model inference, updated the editor preference, and repeated that confirmation without creating a task. Private owner data was not used.

Additional regressions cover idle context preservation, expiry of task targets and multi-action previews, incomplete memory commands, missing facts, contextless follow-ups, explicit fact deletion approval, and memory retention after clearing active dialogue. The suite has 122 passing Python tests.

A separate prompt-only experiment intended to reduce clarification questions did not demonstrate improvement and was reverted. General answer quality remains a model limitation; this update improves application-level continuity and deterministic memory behavior without claiming a newly trained model.
