# Cheat sheet: RAG Reranking (anthropic 2.12.0, checked 22 Nov 2026)

**Two stages, then the answer**
1. **Retrieve** over the whole corpus: BM25, vectors or hybrid -> top k (wide, cheap, high recall).
2. **Rerank** only those k candidates -> best n (careful, high precision). A second pass, NOT a parallel search.
3. **Answer**: send the n passages' TEXT to Claude and enable citations.

**The pipeline**
```python
chunks = load_chunks()                          # 8 files, 19 paragraphs
candidates = bm25(query, chunks, k=5)
top = rerank_lexical(query, candidates, n=2)     # or rerank_claude(...)
answer, sources = answer(client, query, top)
```
**Citations**: send each passage as a `search_result` block with `source`, `title`, `content: [{"type": "text", "text": passage}]`, and `citations: {"enabled": True}`. Claude's reply text blocks carry `.citations`; each citation has `.source`. These are API objects, not filenames you asked the model to invent.

**Why rerank with a 1M-token window?** Every current Claude model (Haiku 5.5 included) has a 1M-token context window by default. Older models vary (e.g. Sonnet 4.5: 200k). But more input costs money, adds latency and degrades accuracy/recall ("context rot"). Send focused evidence.

**Options**
- Local deterministic scorer (coverage, phrases, proximity): free, reliable baseline in this kit.
- Claude as reranker: structured-output call, one extra round trip; fallback to local on failure.
- Dedicated reranker: Voyage AI `rerank-3` or `rerank-3-lite` (per Anthropic's current embeddings guide).

**Guardrails**
- A reranker can't rescue a passage stage 1 never retrieved. Improve recall or raise k first.
- Ask for an honest no-answer when passages don't contain it. Test unanswerable questions.
- Verify cited passages really support claims. Citations help verification, not a guarantee.
- Keep a fallback; log the stage-1 and stage-2 order to diagnose failures.

**Quiz (3 Qs)**
1. Does reranking search the whole corpus again? **No: only stage 1's top k.**
2. Do embeddings go into Claude's prompt? **No: the retrieved passage TEXT does.**
3. What citation field identifies your source? **`source` (the identifier you supplied).**
