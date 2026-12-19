# Claude RAG pipeline pack (November 2026)

A from-scratch retrieval-augmented generation (RAG) pipeline for the Claude API course (Udemy 6004036), meant as a student resource for Lecture 24, "Building a RAG Pipeline from Scratch."

It follows the same steps as the lecture: load a corpus, chunk it, embed the chunks, retrieve the nearest passages, and ask a model to answer only from that evidence. Generation uses the official Anthropic Python SDK and the Messages API. There is no OpenAI client in this pack.

## Why this pack exists

The notebook attached to the lecture on Udemy is named `RAG_from_Scratch (1).ipynb`. The closest source on Google Drive, `RAG_from_Scratch.ipynb` (updated 19 April 2025), is a partial migration from an earlier OpenAI notebook. That Drive copy:

- Still installs `openai==0.28` and talks about "LLMs like GPT."
- Still has a heading "Set OPENAI API KEY," then assigns `os.environ["ANTHROPIC_API_KEY"]` in a cell (a placeholder string, not a real key — do not paste a real key there).
- Uses `client.messages.create(...)` but passes `model=model_name`, and `model_name` is still `"bert-base-uncased"` from the embedding cell. A live call would fail.
- Has a bug in the embedding loop (`embedder(chunks)` instead of `embedder(chunk)`).

This pack fixes those issues. It does not claim to match every line shown on screen in the 2024 recording. Library names in the video may differ from what you install today.

## Model id

The default model is `claude-sonnet-5-5`, the current Claude Sonnet Messages API id as of 19 November 2026 (America/New_York), from Anthropic's models overview:

https://platform.claude.com/docs/en/about-claude/models/overview

To use the cheaper, faster current Haiku id instead:

```bash
export CLAUDE_MODEL=claude-haiku-5-5
```

Re-check the official docs before you ship code; model ids change.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

For a live Claude call only, export a key in your shell. Never put a key in a file, notebook, or Q&A post.

```bash
export ANTHROPIC_API_KEY=...   # your key, not committed
python rag_pipeline.py --question "What is the issue date of the lease?"
```

The sample corpus at `data/sample_lease.txt` is a short fictional lease written for this exercise (issue date March 15, 2024). The lecture used a file named `lease.txt`; use your own corpus if you have it.

## Offline tests

The tests never call Anthropic. They use a fake client to check chunking, retrieval, prompt shape, and the Messages API payload (model id, system prompt, retrieved context).

```bash
pip install -r requirements.txt
pytest -q
```

Embeddings are a local hashed bag-of-words vector. That keeps the pack small and offline. The lecture used a Hugging Face BERT checkpoint plus LanceDB; the retrieval idea is the same, the libraries are lighter so you can run this without a model download.

## What "good" looks like

- Every factual claim in the answer should be supported by a retrieved chunk.
- Cite a chunk id such as `[chunk-2]`.
- If the passages do not contain the answer, the model should say it could not find it rather than guess.
