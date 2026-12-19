"""Starter: retrieve, rerank, cite. Fill in each TODO, then run:  python ../evaluate.py starter"""


def two_stage(query, passages, retrieve, rerank, k=5, n=2):
    # TODO: candidates = retrieve(query, passages)[:k]; rescore ONLY those with rerank(query, p["text"]);
    #       sort best first (stable), return the top n as [(score, passage), ...]
    raise NotImplementedError


def to_search_results(ranked):
    # TODO: one {"type": "search_result", ...} block per passage, citations enabled
    raise NotImplementedError


def cited_sources(content):
    # TODO: unique citation sources across the text blocks, first-seen order
    raise NotImplementedError


def pack(ranked, budget, count_tokens):
    # TODO: keep passages in rank order while they fit in budget; skip any that don't fit
    raise NotImplementedError
