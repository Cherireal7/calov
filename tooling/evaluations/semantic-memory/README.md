# Local semantic memory verification

Calov now combines fuzzy/keyword retrieval with local sentence embeddings from `all-minilm:22m`. The downloaded Ollama model is 45,960,996 bytes; manifest digest `1b226e2802dbb772b5fc32a58f103ca1804ef7501331012de126ab22f67475ef`. Model source: https://ollama.com/library/all-minilm. API: https://docs.ollama.com/api/embed.

Vectors are normalized and stored in the existing private SQLite database, keyed by fact name, model and content hash. This is an exact cosine scan over at most 100 saved facts, not a separate vector-server deployment. The model unloads after embedding requests. No paid API, document crawling or personal training corpus is involved. Semantic retrieval currently targets English.

A fresh synthetic integration set passed **7/8** cases: it recovered branding and finished-film delivery matches missed by keyword search, and returned no memories for three unrelated questions. It missed “which channel handles holiday reservations”. The threshold was selected using earlier development probes, not tuned again to fix this final failure. This small sample is not a general accuracy benchmark.

A separate actual Qwen3 4B conversation answered a bridal-photography question with the synthetic client's two-reels/three-posts schedule without being given the client name in the question. The user's private facts were indexed separately and checked locally; their content and vectors are not included here.

Tests verify index persistence, update invalidation, deletion including a concurrent deletion during indexing, invalid vectors, unrelated-query rejection and outage fallback. Total Python suite: 132 passing tests. A failed local embed request uses a 30-second retry cooldown while lexical/fuzzy search remains available. Requests are bounded and redirect following is disabled.

Remaining limits: related does not always mean correct; vague phrasing can still miss or retrieve an adjacent fact. The generator can still produce weak answers. Spelling resolution never authorizes actions or changes file paths. If weights are replaced under the same model tag, rebuild the fact-vector cache before relying on the new model; the current cache identity includes the tag and fact hash, not live weight hashing.
