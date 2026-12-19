import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rag_rerank as rr  # noqa: E402


def quiet(*a, **k):
    pass


def test_chunks_have_source_and_title():
    chunks = rr.load_chunks()
    assert len(chunks) == 19
    c = next(c for c in chunks if c["id"] == "travel_policy.md#2")
    assert c["source"] == "kb://travel_policy.md#2" and c["title"] == "Travel policy" and "$68" in c["text"]


def test_bm25_alone_ranks_the_wrong_passage_first():
    top = rr.bm25(rr.QUESTION, rr.load_chunks(), k=5)
    assert len(top) == 5
    assert top[0][1]["id"] == "international_travel.md#2"


def test_rerank_is_a_second_pass_that_fixes_the_order():
    candidates = rr.bm25(rr.QUESTION, rr.load_chunks(), k=5)
    top = rr.rerank_lexical(rr.QUESTION, candidates, n=2)
    assert [c["id"] for _, c in top][0] == "travel_policy.md#2"
    assert {c["id"] for _, c in top} <= {c["id"] for _, c in candidates}      # only re-scores stage 1's results


def test_claude_answers_with_citations_from_search_results():
    client = rr.fake_client()
    text, sources = rr.run(client, log=quiet)
    assert "$68" in text and sources == ["kb://travel_policy.md#2"]
    req = client._fake_recorder.requests[0]
    blocks = req["messages"][0]["content"]
    assert [b["type"] for b in blocks] == ["search_result", "search_result", "text"]
    assert all(b["citations"] == {"enabled": True} for b in blocks[:2])
    assert blocks[0]["source"] == "kb://travel_policy.md#2"                   # reranked order reaches Claude


def test_claude_reranker_falls_back_when_the_call_fails():
    import fake_claude as f
    client = f.fake_client([f.error(500, "api_error", "boom")])
    candidates = rr.bm25(rr.QUESTION, rr.load_chunks(), k=5)
    top = rr.rerank_claude(client, rr.QUESTION, candidates, n=1)
    assert top[0][1]["id"] == "travel_policy.md#2"


def test_claude_reranker_uses_its_scores():
    import fake_claude as f
    client = f.fake_client([f.message([f.text('{"scores": [{"id": 0, "score": 2}, {"id": 1, "score": 9}]}')])])
    candidates = rr.bm25(rr.QUESTION, rr.load_chunks(), k=2)
    top = rr.rerank_claude(client, rr.QUESTION, candidates, n=1)
    assert top[0][1]["id"] == "travel_policy.md#2"
    assert client._fake_recorder.requests[0]["output_config"]["format"]["type"] == "json_schema"
