#!/usr/bin/env python3
"""Export Ollama conversations to Markdown and JSON files on the local machine.

Reads a conversation file (Ollama chat message format) and writes a
human-readable Markdown transcript plus a machine-readable JSON archive.
Optionally queries a local Ollama server (http://localhost:11434) to list
installed models. Nothing is sent over the network except requests to your
own Ollama instance; no accounts, no API keys.
"""

import argparse
import datetime as _dt
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

DEFAULT_URL = "http://localhost:11434"


class OllamaExportError(Exception):
    """Raised when the exporter cannot complete its work."""


def utc_now_iso():
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def fetch_models(base_url):
    """Return installed models from Ollama's /api/tags endpoint."""
    url = base_url.rstrip("/") + "/api/tags"
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise OllamaExportError(f"Cannot reach Ollama at {base_url}: {exc}")
    except json.JSONDecodeError as exc:
        raise OllamaExportError(f"Invalid response from Ollama: {exc}")
    models = data.get("models", []) if isinstance(data, dict) else []
    return [
        {
            "name": m.get("name"),
            "modified_at": m.get("modified_at"),
            "size": m.get("size"),
            "digest": m.get("digest"),
        }
        for m in models
    ]


def load_conversation(path):
    """Load a conversation file, returning (model, messages)."""
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    if isinstance(data, list):
        return None, data
    if isinstance(data, dict):
        return data.get("model"), data.get("messages", [])
    raise OllamaExportError("Conversation file must contain a JSON object or list")


def format_markdown(messages, model=None, exported_at=None, source=None):
    lines = ["# Ollama Chat Export", ""]
    if model:
        lines.append(f"Model: {model}")
    if exported_at:
        lines.append(f"Exported: {exported_at}")
    if source:
        lines.append(f"Source: {source}")
    lines.append("")
    lines.append("--")
    lines.append("")
    for message in messages:
        role = message.get("role", "unknown")
        content = message.get("content", "")
        lines.append(f"## {role}")
        lines.append("")
        lines.append(content)
        lines.append("")
    return "\n".join(lines)


def format_json(messages, model=None, exported_at=None, source=None):
    payload = {
        "model": model,
        "exported_at": exported_at or utc_now_iso(),
        "source": source,
        "messages": messages,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def export_conversation(messages, out_dir, base_name, model=None, source=None, formats=("md", "json")):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    exported_at = utc_now_iso()
    written = []
    if "md" in formats:
        md_path = out_dir / f"{base_name}.md"
        md_path.write_text(format_markdown(messages, model, exported_at, source) + "\n", encoding="utf-8")
        written.append(md_path)
    if "json" in formats:
        json_path = out_dir / f"{base_name}.json"
        json_path.write_text(format_json(messages, model, exported_at, source) + "\n", encoding="utf-8")
        written.append(json_path)
    return written


def build_parser():
    parser = argparse.ArgumentParser(description="Export Ollama conversations to Markdown and JSON files.")
    parser.add_argument("--url", default=DEFAULT_URL, help="Ollama base URL (default: http://localhost:11434)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="List models installed in Ollama")
    p_list.add_argument("--url", default=DEFAULT_URL, help="Ollama base URL (default: http://localhost:11434)")
    p_list.set_defaults(func=cmd_list)

    p_export = sub.add_parser("export", help="Export a conversation file to Markdown/JSON")
    p_export.add_argument("--url", default=DEFAULT_URL, help="Ollama base URL (default: http://localhost:11434)")
    p_export.add_argument("--file", required=True, help="Path to conversation JSON file")
    p_export.add_argument("--out", default=".", help="Output directory (default: current directory)")
    p_export.add_argument("--format", choices=("md", "json", "both"), default="both")
    p_export.set_defaults(func=cmd_export)
    return parser


def cmd_list(args):
    try:
        models = fetch_models(args.url)
    except OllamaExportError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    if not models:
        print("No models found.")
        return 0
    for m in models:
        print(f"{m['name'] or '<unknown>'}  size={m.get('size')}  modified={m.get('modified_at') or '-'}")
    return 0


def cmd_export(args):
    formats = {"md": ("md",), "json": ("json",), "both": ("md", "json")}[args.format]
    try:
        model, messages = load_conversation(args.file)
    except (OllamaExportError, OSError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    base_name = Path(args.file).stem + "-export"
    written = export_conversation(
        messages, args.out, base_name, model=model, source=args.url, formats=formats
    )
    for path in written:
        print(f"Wrote {path}")
    return 0


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
