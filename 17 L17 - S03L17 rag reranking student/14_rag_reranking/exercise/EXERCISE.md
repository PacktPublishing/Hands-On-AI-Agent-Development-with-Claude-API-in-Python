# Exercise: Retrieve, rerank, cite

**Goes with:** RAG Reranking. **Time:** 15 min. **Standard library only, no API key.**

A passage is a dict: `{"source": "kb://travel_policy.md#2", "title": "Travel policy", "text": "..."}`. Ranked lists are `[(score, passage), ...]`, best first.

1. `two_stage(query, passages, retrieve, rerank, k, n)`: call `retrieve(query, passages)` (it returns a ranked list), keep the top `k`, then call `rerank(query, text)` on **only those k** passages and return the best `n` as `[(rerank_score, passage), ...]`, best first. Ties keep stage-1 order.
2. `to_search_results(ranked)`: one Claude `search_result` block per passage: `{"type": "search_result", "source", "title", "content": [{"type": "text", "text"}], "citations": {"enabled": True}}`.
3. `cited_sources(content)`: given Claude's reply `content` (a list of block dicts), return the unique `source` of every citation on the text blocks, in first-seen order.
4. `pack(ranked, budget, count_tokens)`: walk the ranked list in order and keep each passage whose token count still fits in `budget`; skip one that doesn't fit and keep going. Return the kept list.

```bash
cd exercise
python evaluate.py starter    # 8 tests, all fail
python evaluate.py solution   # 8/8 OK
```
