from __future__ import annotations

import types
from pathlib import Path

import pytest

from rag_pipeline import (
    CHEAPER_MODEL,
    DEFAULT_MODEL,
    SYSTEM_PROMPT,
    answer_question,
    build_index,
    build_user_prompt,
    generate_answer,
    load_text,
    retrieve,
    split_text,
)

DATA = Path(__file__).resolve().parents[1] / "data" / "sample_lease.txt"


class FakeText:
    def __init__(self, text: str) -> None:
        self.text = text


class FakeMessage:
    def __init__(self, text: str) -> None:
        self.content = [FakeText(text)]


class FakeClient:
    def __init__(self) -> None:
        self.calls: list[dict] = []
        self.response_text = "The issue date is March 15, 2024 [chunk-2]."

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)

    @property
    def messages(self):
        return self

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return FakeMessage(self.response_text)


def test_default_model_id_is_current_sonnet():
    assert DEFAULT_MODEL == "claude-sonnet-5-5"
    assert CHEAPER_MODEL == "claude-haiku-5-5"


def test_split_text_keeps_issue_date_together():
    text = load_text(str(DATA))
    chunks = split_text(text, max_chars=400, overlap=80)
    assert len(chunks) >= 3
    assert any("March 15, 2024" in c for c in chunks)
    # overlap should copy some tail characters into a later chunk when a
    # paragraph is longer than the window; short sample still splits.
    assert all(len(c) <= 400 + 80 for c in chunks)


def test_retrieve_finds_issue_date_chunk():
    text = load_text(str(DATA))
    chunks = build_index(text, source_name="sample_lease.txt")
    hits = retrieve(chunks, "What is the issue date of the lease?", k=3)
    assert hits
    joined = " ".join(h.chunk.text for h in hits)
    assert "March 15, 2024" in joined
    assert hits[0].score >= hits[-1].score


def test_user_prompt_includes_chunk_ids_and_question():
    text = load_text(str(DATA))
    chunks = build_index(text)
    hits = retrieve(chunks, "What is the issue date of the lease?", k=2)
    prompt = build_user_prompt("What is the issue date of the lease?", hits)
    assert "Question: What is the issue date of the lease?" in prompt
    assert hits[0].chunk.id in prompt
    assert "Answer only from the context" in prompt


def test_generate_answer_sends_claude_messages_payload():
    text = load_text(str(DATA))
    chunks = build_index(text)
    hits = retrieve(chunks, "What is the issue date of the lease?", k=3)
    client = FakeClient()
    answer = generate_answer(
        "What is the issue date of the lease?", hits, client=client
    )
    assert answer == client.response_text
    assert len(client.calls) == 1
    call = client.calls[0]
    assert call["model"] == DEFAULT_MODEL
    assert call["max_tokens"] == 1024
    assert call["temperature"] == 0
    assert call["system"] == SYSTEM_PROMPT
    assert call["messages"][0]["role"] == "user"
    assert "March 15, 2024" in call["messages"][0]["content"]
    assert "ANTHROPIC_API_KEY" not in str(call)


def test_generate_answer_honors_claude_model_env(monkeypatch):
    text = load_text(str(DATA))
    chunks = build_index(text)
    hits = retrieve(chunks, "What is the security deposit?", k=2)
    client = FakeClient()
    monkeypatch.setenv("CLAUDE_MODEL", CHEAPER_MODEL)
    generate_answer("What is the security deposit?", hits, client=client)
    assert client.calls[0]["model"] == CHEAPER_MODEL


def test_generate_answer_requires_key_without_client(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="ANTHROPIC_API_KEY"):
        generate_answer("Anything", [], client=None)


def test_answer_question_offline_with_fake_client():
    text = load_text(str(DATA))
    client = FakeClient()
    result = answer_question(
        text,
        "What is the issue date of the lease?",
        client=client,
    )
    assert result["model"] == DEFAULT_MODEL
    assert "March 15, 2024" in result["answer"]
    assert result["retrieved"][0]["id"].startswith("chunk-")


def test_unsupported_question_prompt_tells_model_to_refuse():
    text = load_text(str(DATA))
    chunks = build_index(text)
    hits = retrieve(chunks, "What is the tenant's private Social Security number?", k=3)
    prompt = build_user_prompt(
        "What is the tenant's private Social Security number?", hits
    )
    assert "could not find" in prompt.lower()
    joined = " ".join(h.chunk.text for h in hits)
    assert "Social Security" not in joined
