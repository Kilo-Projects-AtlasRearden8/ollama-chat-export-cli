import json
from pathlib import Path
from unittest import mock

import pytest
import urllib.error

import ollama_export


def test_format_markdown_structure():
    messages = [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hi there!"},
    ]
    text = ollama_export.format_markdown(messages, model="llama3.2")
    assert "# Ollama Chat Export" in text
    assert "Model: llama3.2" in text
    assert "## user" in text
    assert "## assistant" in text
    assert "Hello" in text
    assert "Hi there!" in text


def test_format_markdown_empty_conversation():
    text = ollama_export.format_markdown([], model="llama3.2")
    assert "# Ollama Chat Export" in text
    assert "Model: llama3.2" in text


def test_format_json_roundtrip():
    messages = [{"role": "user", "content": "Hello"}]
    text = ollama_export.format_json(messages, model="llama3.2", source="http://localhost:11434")
    data = json.loads(text)
    assert data["model"] == "llama3.2"
    assert data["source"] == "http://localhost:11434"
    assert data["messages"] == messages
    assert "exported_at" in data


def test_export_writes_md_and_json(tmp_path):
    messages = [{"role": "user", "content": "Hello"}]
    written = ollama_export.export_conversation(messages, tmp_path, "test", model="llama3.2")
    assert len(written) == 2
    assert (tmp_path / "test.md").exists()
    assert (tmp_path / "test.json").exists()
    md = (tmp_path / "test.md").read_text(encoding="utf-8")
    assert "# Ollama Chat Export" in md
    data = json.loads((tmp_path / "test.json").read_text(encoding="utf-8"))
    assert data["messages"] == messages


def test_export_json_only(tmp_path):
    messages = [{"role": "user", "content": "Hello"}]
    written = ollama_export.export_conversation(messages, tmp_path, "test", formats=("json",))
    assert len(written) == 1
    assert (tmp_path / "test.json").exists()
    assert not (tmp_path / "test.md").exists()


def test_fetch_models(monkeypatch):
    payload = json.dumps(
        {"models": [{"name": "llama3.2", "size": 123, "digest": "abc", "modified_at": "2026-01-01"}]}
    ).encode()
    fake = mock.Mock(read=mock.Mock(return_value=payload))
    fake.__enter__ = mock.Mock(return_value=fake)
    fake.__exit__ = mock.Mock(return_value=False)
    monkeypatch.setattr(ollama_export.urllib.request, "urlopen", mock.Mock(return_value=fake))
    models = ollama_export.fetch_models("http://localhost:11434")
    assert models == [
        {
            "name": "llama3.2",
            "modified_at": "2026-01-01",
            "size": 123,
            "digest": "abc",
        }
    ]


def test_fetch_models_connection_error(monkeypatch):
    monkeypatch.setattr(
        ollama_export.urllib.request,
        "urlopen",
        mock.Mock(side_effect=urllib.error.URLError("refused")),
    )
    with pytest.raises(ollama_export.OllamaExportError):
        ollama_export.fetch_models("http://localhost:11434")


def test_cli_list(monkeypatch, capsys):
    payload = json.dumps({"models": []}).encode()
    fake = mock.Mock(read=mock.Mock(return_value=payload))
    fake.__enter__ = mock.Mock(return_value=fake)
    fake.__exit__ = mock.Mock(return_value=False)
    monkeypatch.setattr(ollama_export.urllib.request, "urlopen", mock.Mock(return_value=fake))
    code = ollama_export.main(["--url", "http://localhost:11434", "list"])
    assert code == 0
    assert "No models found" in capsys.readouterr().out


def test_cli_export(tmp_path):
    conv = tmp_path / "conv.json"
    conv.write_text(
        json.dumps({"model": "llama3.2", "messages": [{"role": "user", "content": "Hi"}]}),
        encoding="utf-8",
    )
    code = ollama_export.main(["export", "--file", str(conv), "--out", str(tmp_path), "--format", "both"])
    assert code == 0
    assert (tmp_path / "conv-export.md").exists()
    assert (tmp_path / "conv-export.json").exists()


def test_cli_export_missing_file(capsys):
    code = ollama_export.main(["export", "--file", "/nonexistent-conversation.json"])
    assert code == 1
    assert "Error" in capsys.readouterr().err


def test_cli_export_invalid_json(tmp_path, capsys):
    conv = tmp_path / "bad.json"
    conv.write_text("not json", encoding="utf-8")
    code = ollama_export.main(["export", "--file", str(conv)])
    assert code == 1


def test_cli_list_url_after_subcommand(monkeypatch, capsys):
    payload = json.dumps({"models": []}).encode()
    fake = mock.Mock(read=mock.Mock(return_value=payload))
    fake.__enter__ = mock.Mock(return_value=fake)
    fake.__exit__ = mock.Mock(return_value=False)
    monkeypatch.setattr(ollama_export.urllib.request, "urlopen", mock.Mock(return_value=fake))
    code = ollama_export.main(["list", "--url", "http://localhost:11434"])
    assert code == 0
    assert "No models found" in capsys.readouterr().out
