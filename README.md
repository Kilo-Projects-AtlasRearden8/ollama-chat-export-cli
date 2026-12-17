# Ollama Chat Export CLI

A tiny, local-first Python CLI that exports Ollama conversations to Markdown
and JSON files on your own machine. No accounts, no API keys, and nothing
leaves your computer except requests to your own local Ollama instance.

Made by Asdale Dynamics, LLC — beginner-friendly, plain-English AI tools.

## Who this is for

Ollama users who want to save, quote, or archive past conversations instead of
screenshoting them or copy-pasting them into notes. Especially readers of
_The Massive AI Manual_ and customers of Asdale Dynamics, LLC who want
polished, tested, local-first tools.

## Usage

Run from the folder containing `ollama_export.py`. Python 3 is required; no
extra packages need installing.

List the models installed in your local Ollama:

```bash
python3 ollama_export.py list
```

Export a conversation file to Markdown and JSON:

```bash
python3 ollama_export.py export --file conversation.json
```

Export to Markdown only, into a specific folder:

```bash
python3 ollama_export.py export --file conversation.json --out ./exports --format md
```

Export to JSON only:

```bash
python3 ollama_export.py export --file conversation.json --format json
```

Use a different Ollama URL:

```bash
python3 ollama_export.py --url http://localhost:11434 list
```

### Example conversation file (`conversation.json`)

```json
{
  "model": "llama3.2",
  "messages": [
    {"role": "user", "content": "Hello, how are you?"},
    {"role": "assistant", "content": "I'm doing well, thank you! How can I help you today?"}
  ]
}
```

Output files are named `<conversation>-export.md` and
`<conversation>-export.json` and are written to the current directory (or
`--out`).

## Commands

| Command | Purpose |
|---------|---------|
| `list` | Show models installed in your local Ollama (`/api/tags`) |
| `export` | Write a conversation file to Markdown and/or JSON |

Options:
- `--url` — Ollama base URL (default `http://localhost:11434`)
- `--file` — conversation JSON file to export (required for `export`)
- `--out` — output directory (default `.`)
- `--format` — `md`, `json`, or `both` (default `both`)

## Output format

Markdown includes a header with model, export time, and source, then one
section per message (`## user`, `## assistant`, ...). JSON includes model,
exported timestamp, source, and the message list.

## Local-first

This tool only talks to Ollama running on your machine. It sends no data to
any remote service, requires no API key, and creates no accounts. Your
conversations stay on your computer.

## Tests

Run the offline test suite:

```bash
python3 -m pytest -q
```

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See `LICENSE`.

## Credit

Built and published by Asdale Dynamics, LLC (Indiana, formed October 2026),
the LLC behind _The Massive AI Manual_ and dylanasdale.github.io — plain
English AI, explained like a friend would.
