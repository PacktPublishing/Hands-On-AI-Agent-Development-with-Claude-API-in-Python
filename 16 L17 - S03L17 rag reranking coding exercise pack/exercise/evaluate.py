import unittest

from exercise import two_stage, to_search_results, cited_sources, pack


def P(i, text):
    return {"source": f"kb://doc{i}.md", "title": f"Doc {i}", "text": text}


DOCS = [P(1, "international per-diem meals"), P(2, "domestic per-diem for meals is $68"), P(3, "hotel cap"),
        P(4, "security basics"), P(5, "benefits")]


def retrieve(query, passages):              # stage 1 stand-in: fixed order, doc1 wrongly on top
    return [(10 - i, p) for i, p in enumerate(passages)]


SEEN = []


def rerank(query, text):                    # stage 2 stand-in: rewards "domestic"
    SEEN.append(text)
    return 5 if "domestic" in text else 1


class Tests(unittest.TestCase):
    def setUp(self):
        SEEN.clear()

    def test_rerank_fixes_the_order(self):
        top = two_stage("domestic per-diem", DOCS, retrieve, rerank, k=3, n=2)
        self.assertEqual([p["source"] for _, p in top], ["kb://doc2.md", "kb://doc1.md"])
        self.assertEqual(top[0][0], 5)

    def test_rerank_sees_only_the_top_k(self):
        two_stage("q", DOCS, retrieve, rerank, k=3, n=2)
        self.assertEqual(len(SEEN), 3)

    def test_ties_keep_stage_one_order(self):
        top = two_stage("q", DOCS, retrieve, lambda q, t: 1, k=4, n=4)
        self.assertEqual([p["source"] for _, p in top], [d["source"] for d in DOCS[:4]])

    def test_search_result_blocks(self):
        b = to_search_results([(5, DOCS[1])])[0]
        self.assertEqual(b, {"type": "search_result", "source": "kb://doc2.md", "title": "Doc 2",
                             "content": [{"type": "text", "text": DOCS[1]["text"]}], "citations": {"enabled": True}})

    def test_cited_sources_unique_in_order(self):
        content = [{"type": "thinking", "thinking": ""},
                   {"type": "text", "text": "A", "citations": [{"source": "kb://b"}, {"source": "kb://a"}]},
                   {"type": "text", "text": "B", "citations": [{"source": "kb://b"}]},
                   {"type": "text", "text": "C", "citations": None}]
        self.assertEqual(cited_sources(content), ["kb://b", "kb://a"])

    def test_no_citations(self):
        self.assertEqual(cited_sources([{"type": "text", "text": "I don't know."}]), [])

    def test_pack_keeps_rank_order_within_budget(self):
        ranked = [(9, P(1, "a " * 50)), (8, P(2, "b " * 30)), (7, P(3, "c " * 10))]
        kept = pack(ranked, 65, lambda t: len(t.split()))
        self.assertEqual([p["source"] for _, p in kept], ["kb://doc1.md", "kb://doc3.md"])

    def test_pack_nothing_fits(self):
        self.assertEqual(pack([(9, P(1, "a " * 50))], 10, lambda t: len(t.split())), [])


if __name__ == "__main__":
    unittest.main(verbosity=1)
