"""Solution: retrieve, rerank, cite."""


def two_stage(query, passages, retrieve, rerank, k=5, n=2):
    candidates = [p for _, p in retrieve(query, passages)[:k]]
    rescored = [(rerank(query, p["text"]), p) for p in candidates]
    rescored.sort(key=lambda x: -x[0])          # sort is stable: ties keep stage-1 order
    return rescored[:n]


def to_search_results(ranked):
    return [{"type": "search_result", "source": p["source"], "title": p["title"],
             "content": [{"type": "text", "text": p["text"]}], "citations": {"enabled": True}}
            for _, p in ranked]


def cited_sources(content):
    seen = []
    for block in content:
        if block.get("type") != "text":
            continue
        for c in block.get("citations") or []:
            if c["source"] not in seen:
                seen.append(c["source"])
    return seen


def pack(ranked, budget, count_tokens):
    kept, used = [], 0
    for score, p in ranked:
        cost = count_tokens(p["text"])
        if used + cost <= budget:
            kept.append((score, p))
            used += cost
    return kept
