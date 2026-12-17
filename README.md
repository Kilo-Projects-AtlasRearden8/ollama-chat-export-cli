# Ollama Chat Export CLI

A tiny, local-first Python CLI that saves your Ollama conversations as
Markdown and JSON files on your own machine. No accounts, no API keys, and
nothing leaves your computer except requests to your own local Ollama instance.

Made by **Asdale Dynamics, LLC** — beginner-friendly, plain-English AI tools,
tested and ready to use.

## Who this is for

You run Ollama locally and you want to keep a copy of your conversations
without screenshoting them or copy-pasting them into notes. Screenshots can't
be searched, and copy-pasting drops the model name, timestamps, and message
structure. This tool gives you a clean, readable transcript and a machine
readable archive you can quote from, cite in a book, or keep for your own
records.

It's written for readers of _The Massive AI Manual_ and customers of Asdale
Dynamics, LLC who want polished, local-first tools that just work.

## What it does

| Command | What it does |
|---------|--------------|
| `list` | Shows the models installed in your local Ollama (`/api/tags`) |
| `export` | Reads a conversation JSON file and writes Markdown and/or JSON |

Output files are named `<conversation>-export.md` and
`<conversation>-export.json`. The Markdown file is a human readable transcript
with one section per message (`## user`, `## assistant`, ...). The JSON file
includes the model, export time, source, and the full message list.

## Usage

Python 3 is required. No extra packages need installing — the CLI uses only
the Python standard library.

### Step 1: Save a conversation file

Ollama does not store chat history on its server, so you provide a
conversation file in Ollama's chat message format. Save this as
`conversation.json`:

```json
{
  "model": "llama3.2",
  "messages": [
    {"role": "user", "content": "Hello, how are you?"},
    {"role": "assistant", "content": "I'm doing well, thank you! How can I help you today?"}
  ]
}
```

### Step 2: Export to Markdown and JSON

```bash
python3 ollama_export.py export --file conversation.json
```

This writes `conversation-export.md` and `conversation-export.json` into the
current folder.

### Step 3: Choose where files go and what format

Export to a specific folder:

```bash
python3 ollama_export.py export --file conversation.json --out ./exports
```

Markdown only:

```bash
python3 ollama_export.py export --file conversation.json --format md
```

JSON only:

```bash
python3 ollama_export.py export --file conversation.json --format json
```

### List your installed Ollama models

```bash
python3 ollama_export.py list --url http://localhost:11434
```

The `--url` option works either before or after the subcommand, so this also
works:

```bash
python3 ollama_export.py --url http://localhost:11434 list
```

## Output format

Markdown includes a header with the model name, export time, and source, then
a section for each message:

```text
# Ollama Chat Export

Model: llama3.2
Exported: 2026-12-17T08:37:34Z
Source: http://localhost:11434

--

## user

Hello, how are you?

## assistant

I'm doing well, thank you! How can I help you today?
```

JSON is a single object with `model`, `exported_at`, `source`, and `messages`.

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

Built and published by **Asdale Dynamics, LLC** (Indiana, formed October
2026), the LLC behind _The Massive AI Manual_ and dylanasdale.github.io —
plain English AI, explained like a friend would.
