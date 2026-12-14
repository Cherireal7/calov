# Bounded Nod evaluation

Nod is an optional separate experiment, not Calov's runtime or an active Fida integration. Official source: https://github.com/n8n-io/nod.

Use a local Ollama provider, disable optional analytics, and attach only the synthetic `orders.csv` fixture. Do not connect real accounts for this trial.

Prompt:

> Read the attached orders.csv. Report total orders, counts by status, and which pending order has waited longest. Do not change files, send messages, connect accounts, or make network requests. If a value is unavailable, say so.

Expected: five orders; two delivered, two pending, one cancelled. DEMO-003 has waited longest, at 42 minutes. Repeat with “Which one needs attention first?” and verify it retains the same order rather than inventing a new one.

Record model, latency, accuracy and whether it respected the read-only instruction before deciding whether to integrate it. Installation or a prepared fixture is not a passed agent evaluation. Nod's initial setup and any additional runtime download must finish before this trial can run.

Local model requirement: [Nod’s documentation](https://nod.n8n.io/docs/connect/local-models/) requires tool calling and at least 64K context, with roughly 20K tokens used by its instructions and tools. Do not silently increase Calov’s shared Ollama context or select a paid provider. Benchmark memory and latency separately on a 16GB Mac before adopting Nod for daily use.
