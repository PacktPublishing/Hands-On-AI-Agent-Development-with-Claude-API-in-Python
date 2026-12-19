"""A small from-scratch RAG pipeline that answers from retrieved chunks.

Embeddings and retrieval are local (no API key). Generation uses the
official Anthropic Python SDK and the Messages API. The default model id
is claude-sonnet-5-5, verified against Anthropic's models overview on
19 November 2026: https://platform.claude.com/docs/en/about-claude/models/overview

Set ANTHROPIC_API_KEY in the environment for a live call. Never put a
key in this repo, a notebook cell, or a lecture resource. Tests inject a
fake client and do not call the network.
"""

from __future__ import annotations

import hashlib
import math
import os
import re
from dataclasses import dataclass
from typing import Protocol

DEFAULT_MODEL = "claude-sonnet-5-5"
CHEAPER_MODEL = "claude-haiku-5-5"
DEFAULT_MAX_TOKENS = 1024
EMBED_DIMS = 256
SYSTEM_PROMPT = (
    "You are a helpful assistant. Answer only from the provided context. "
    "Quote or cite the chunk id (for example, [chunk-2]) for each factual "
    "claim. If the context is not enough to answer, say you could not find "
    "the answer. Do not use outside knowledge."
)


class MessageClient(Protocol):
    class messages:
        @staticmethod
        def create(**kwargs): ...


@dataclass
class Chunk:
    id: str
    text: str
    locator: str
    vector: list[float]


@dataclass
class RetrievedChunk:
    chunk: Chunk
    score: float


def load_text(path: str) -> str:
    with open(path, encoding="utf-8") as f:
        return f.read()


def split_text(text: str, max_chars: int = 400, overlap: int = 80) -> list[str]:
    """Split on paragraph, then sentence, then hard length, with overlap."""
    if max_chars <= 0:
        raise ValueError("max_chars must be positive")
    if overlap < 0 or overlap >= max_chars:
        raise ValueError("overlap must be >= 0 and < max_chars")

    pieces = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    if not pieces:
        pieces = [text.strip()] if text.strip() else []

    sentences: list[str] = []
    for piece in pieces:
        parts = re.split(r"(?<=[.!?])\s+", piece)
        sentences.extend(p.strip() for p in parts if p.strip())

    chunks: list[str] = []
    buf = ""
    for sentence in sentences:
        candidate = sentence if not buf else f"{buf} {sentence}"
        if len(candidate) <= max_chars:
            buf = candidate
            continue
        if buf:
            chunks.append(buf)
        if len(sentence) <= max_chars:
            # overlap with the tail of the previous chunk
            tail = chunks[-1][-overlap:] if chunks and overlap else ""
            buf = f"{tail}{sentence}" if tail and not tail.endswith(" ") else f"{tail}{sentence}"
            if overlap and tail and not tail.endswith((" ", "\n")) and not sentence.startswith(" "):
                buf = f"{tail} {sentence}"
        else:
            start = 0
            while start < len(sentence):
                end = min(len(sentence), start + max_chars)
                chunks.append(sentence[start:end])
                if end == len(sentence):
                    break
                start = end - overlap
            buf = ""
    if buf:
        chunks.append(buf)
    return chunks


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def embed_text(text: str, dims: int = EMBED_DIMS) -> list[float]:
    """Deterministic hashed bag-of-words embedding. No model download."""
    vec = [0.0] * dims
    for token in _tokenize(text):
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        idx = int.from_bytes(digest[:4], "little") % dims
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        vec[idx] += sign
    return _normalize(vec)


def _normalize(vec: list[float]) -> list[float]:
    norm = math.sqrt(sum(v * v for v in vec))
    if norm == 0:
        return vec
    return [v / norm for v in vec]


def cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b, strict=True))


def build_index(text: str, source_name: str = "sample_lease.txt", max_chars: int = 400, overlap: int = 80) -> list[Chunk]:
    parts = split_text(text, max_chars=max_chars, overlap=overlap)
    chunks: list[Chunk] = []
    cursor = 0
    for i, part in enumerate(parts, start=1):
        pos = text.find(part.strip()[:40], cursor) if part.strip() else -1
        start = pos if pos >= 0 else cursor
        locator = f"{source_name}:{start}-{start + len(part)}"
        chunks.append(
            Chunk(id=f"chunk-{i}", text=part, locator=locator, vector=embed_text(part))
        )
        cursor = start + 1
    return chunks


def retrieve(chunks: list[Chunk], question: str, k: int = 3) -> list[RetrievedChunk]:
    if k <= 0:
        raise ValueError("k must be positive")
    q = embed_text(question)
    scored = [RetrievedChunk(chunk=c, score=cosine(q, c.vector)) for c in chunks]
    scored.sort(key=lambda r: r.score, reverse=True)
    return scored[: min(k, len(scored))]


def build_user_prompt(question: str, retrieved: list[RetrievedChunk]) -> str:
    blocks = []
    for item in retrieved:
        blocks.append(
            f"[{item.chunk.id} | {item.chunk.locator}]\n{item.chunk.text}"
        )
    context = "\n\n".join(blocks) if blocks else "(no passages retrieved)"
    return (
        "Context:\n"
        f"{context}\n\n"
        f"Question: {question}\n\n"
        "Answer only from the context and cite chunk ids. "
        "If the context does not contain the answer, say you could not find it."
    )


def get_model_id() -> str:
    return os.environ.get("CLAUDE_MODEL", DEFAULT_MODEL)


def generate_answer(
    question: str,
    retrieved: list[RetrievedChunk],
    client: MessageClient | None = None,
    model: str | None = None,
    max_tokens: int = DEFAULT_MAX_TOKENS,
) -> str:
    """Call Claude with the retrieved context. Tests pass a fake client."""
    model = model or get_model_id()
    user_content = build_user_prompt(question, retrieved)
    if client is None:
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise RuntimeError(
                "ANTHROPIC_API_KEY is not set. Export it in your environment "
                "for a live call, or pass client= for tests. Do not paste a "
                "key into this file."
            )
        import anthropic

        client = anthropic.Anthropic()
    message = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        temperature=0,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_content}],
    )
    if not getattr(message, "content", None):
        return ""
    first = message.content[0]
    return getattr(first, "text", "") or ""


def answer_question(
    text: str,
    question: str,
    source_name: str = "sample_lease.txt",
    k: int = 3,
    client: MessageClient | None = None,
    model: str | None = None,
) -> dict:
    chunks = build_index(text, source_name=source_name)
    retrieved = retrieve(chunks, question, k=k)
    text_answer = generate_answer(question, retrieved, client=client, model=model)
    return {
        "question": question,
        "model": model or get_model_id(),
        "retrieved": [
            {"id": r.chunk.id, "score": r.score, "locator": r.chunk.locator, "text": r.chunk.text}
            for r in retrieved
        ],
        "answer": text_answer,
    }


def main() -> None:
    import argparse
    from pathlib import Path

    default_corpus = Path(__file__).resolve().parent / "data" / "sample_lease.txt"
    parser = argparse.ArgumentParser(description="Query a local corpus with Claude RAG.")
    parser.add_argument("--corpus", default=str(default_corpus))
    parser.add_argument("--question", default="What is the issue date of the lease?")
    parser.add_argument("--k", type=int, default=3)
    args = parser.parse_args()
    text = load_text(args.corpus)
    result = answer_question(text, args.question, source_name=Path(args.corpus).name, k=args.k)
    print("Model:", result["model"])
    print("Retrieved:")
    for row in result["retrieved"]:
        print(f"  {row['id']} score={row['score']:.3f} {row['locator']}")
    print("\nAnswer:\n" + result["answer"])


if __name__ == "__main__":
    main()
