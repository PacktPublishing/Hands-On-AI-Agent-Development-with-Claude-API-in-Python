**two_stage** takes the top k from `retrieve`, then re-scores only those with `rerank(query, p["text"])`. It sorts by the new score, descending. Python's sort is stable, so equal scores keep the stage-1 order. A reranker never sees a passage stage 1 didn't retrieve.

**to_search_results** maps each ranked passage to a `search_result` block: the source and title you supplied, the passage text inside a text content item, and citations enabled. Those `source` strings are what come back on Claude's citation objects.

**cited_sources** walks text blocks only, then each citation's `source`, keeping first-seen order. An answer with no citations is a signal the passages may not have contained the fact.

**pack** walks the ranked list in order and keeps a passage when it still fits in the budget. It skips one that doesn't and continues, so a smaller lower-ranked passage can still make it in.
