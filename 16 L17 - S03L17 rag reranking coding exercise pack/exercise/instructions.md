## Retrieve, Rerank, and Cite

In the lecture, a retriever can find the right passage and still rank it second. This exercise is the four helpers behind that pipeline: two-stage retrieve-then-rerank, Claude `search_result` blocks, citation sources, and packing into a budget. Everything works on plain dicts, so the tests run offline: no API key, no network, standard library only.

A passage is a dict: `{"source": "kb://travel_policy.md#2", "title": "Travel policy", "text": "..."}`. Ranked lists are `[(score, passage), ...]`, best first.

Complete the four functions in `exercise.py`.

### 1. `two_stage(query, passages, retrieve, rerank, k, n)`

- Call `retrieve(query, passages)`. It returns a ranked list `[(score, passage), ...]`.
- Keep only the top `k` passages.
- Call `rerank(query, text)` on **only those k** passages, using each passage's `"text"`.
- Return the best `n` as `[(rerank_score, passage), ...]`, best first.
- Ties keep the stage-1 order (Python's sort is stable).

### 2. `to_search_results(ranked)`

Return one Claude `search_result` block per passage, in the same order:

`{"type": "search_result", "source", "title", "content": [{"type": "text", "text"}], "citations": {"enabled": True}}`

Use the passage's `source`, `title`, and `text`.

### 3. `cited_sources(content)`

`content` is the reply's list of block dicts. Return the unique `source` of every citation on the **text** blocks, in first-seen order. Skip non-text blocks. A missing or `None` `citations` list counts as empty.

### 4. `pack(ranked, budget, count_tokens)`

Walk the ranked list in order. Keep each passage whose `count_tokens(text)` still fits in `budget`. Skip one that doesn't fit and keep going. Return the kept `[(score, passage), ...]` list.

You're done when all eight tests pass.
