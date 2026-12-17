# Status — ollama-chat-export-cli

## What was built

A small, local-first Python CLI (`ollama_export.py`) that exports Ollama
conversations to Markdown and JSON files on the local machine, plus a `list`
command that shows models installed in a local Ollama server.

Files:
- `idea.md` — product idea and verdict (VERDICT: BUILD)
- `ollama_export.py` — CLI: `export` and `list` commands, stdlib only
- `test_ollama_export.py` — pytest suite for export formatting and API handling
- `README.md` — usage, commands, output format, license, credit
- `LICENSE` — MIT, Copyright (c) 2026 Asdale Dynamics, LLC
- `STATUS.md` — this file
- `.gitignore` — excludes Python caches and editor files

## How to run

Python 3 required; no extra packages.

```bash
# List models installed in your local Ollama
python3 ollama_export.py list --url http://localhost:11434

# Export a conversation to Markdown and JSON
python3 ollama_export.py export --file conversation.json --out ./exports --format both
```

Example `conversation.json`:

```json
{"model": "llama3.2", "messages": [
  {"role": "user", "content": "Hello"},
  {"role": "assistant", "content": "Hi there!"}
]}
```

Run tests:

```bash
python3 -m pytest -q
```

## Verification results

- `python3 -m pytest -q`: 12 passed
- CLI smoke test: `--url` works before *and* after the subcommand; `list`
  connected to the local Ollama instance and printed installed models;
  `export` wrote `.md` and `.json` files with correct formatting
- Local-first: no API keys, no accounts, no secrets or personal data in files
- README contains a Usage section with copy-paste commands; LICENSE present
  with exact copyright line `Copyright (c) 2026 Asdale Dynamics, LLC`; README
  credits Asdale Dynamics, LLC

## Known gaps

- Ollama's server API does not store chat history, so `export` reads a
  conversation JSON file the user provides (Ollama message format) rather than
  pulling history from the server. This is inherent to Ollama: history is
  client-managed, not server-exposed.
- `list` requires a running local Ollama instance; `export` works offline.
