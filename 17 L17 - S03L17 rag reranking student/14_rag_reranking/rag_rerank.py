"""Two-stage RAG: retrieve wide and fast, then rerank narrow and careful, then Claude answers WITH citations.

  stage 1  retrieve   BM25 keyword search over every chunk -> top K candidates (cheap, high recall)
  stage 2  rerank     re-score ONLY those K against the question -> keep the best N (precise)
  answer             the N passages go to Claude as search_result blocks, citations on

Reranking is a second pass over stage 1's results. It is not a parallel search.
The default reranker is a small deterministic scorer in plain Python (no downloads, no GPU).
--rerank claude asks Claude to grade the candidates instead (one extra, cheap call).

Run:  python rag_rerank.py --fake                       (offline: scripted Claude)
      python rag_rerank.py                              (real API, needs ANTHROPIC_API_KEY)
      python rag_rerank.py --rerank claude              (Claude as the reranker)
      python rag_rerank.py "your question" --k 5 --n 2
"""
import argparse
import json
import math
import os
import re
import sys
from collections import Counter

import anthropic

MODEL = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")
HERE = os.path.dirname(os.path.abspath(__file__))
CORPUS = os.path.join(HERE, "corpus")
QUESTION = "What is the per-diem for meals on domestic trips?"
STOP = set("a an and are as at be by can do does for from how i in is it of on or our the this to we what when "
           "which who why with you your".split())


# ---------- the corpus: one chunk per paragraph ----------
def load_chunks(folder=CORPUS):
    chunks = []
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".md"):
            continue
        text = open(os.path.join(folder, name), encoding="utf-8").read()
        title = text.splitlines()[0].lstrip("# ").strip()
        paras = [p.strip() for p in text.split("\n\n") if p.strip() and not p.startswith("#")]
        for i, p in enumerate(paras, 1):
            chunks.append({"id": f"{name}#{i}", "source": f"kb://{name}#{i}", "title": title, "text": p})
    return chunks


def tokens(text):
    return [t for t in re.findall(r"[a-z0-9$]+", text.lower()) if t not in STOP]


# ---------- stage 1: BM25 keyword retrieval ----------
def bm25(query, chunks, k=5, k1=1.5, b=0.75):
    docs = [tokens(c["text"]) for c in chunks]
    avg = sum(map(len, docs)) / len(docs)
    df = Counter(t for d in docs for t in set(d))
    n = len(docs)
    scored = []
    for c, d in zip(chunks, docs):
        tf = Counter(d)
        s = 0.0
        for t in set(tokens(query)):
            if tf[t]:
                idf = math.log(1 + (n - df[t] + 0.5) / (df[t] + 0.5))
                s += idf * tf[t] * (k1 + 1) / (tf[t] + k1 * (1 - b + b * len(d) / avg))
        scored.append((round(s, 3), c))
    scored.sort(key=lambda x: -x[0])
    return [(s, c) for s, c in scored[:k] if s > 0]


# ---------- stage 2a: a lightweight deterministic reranker ----------
def rerank_score(query, text):
    """Reward passages that cover ALL the question's terms, in phrases, close together.
    BM25 only adds up matches term by term; this looks at the passage as a whole."""
    q = list(dict.fromkeys(tokens(query)))
    words = tokens(text)
    if not q or not words:
        return 0.0
    present = [t for t in q if t in words]
    coverage = len(present) / len(q)
    pairs = set(zip(words, words[1:]))
    phrase = sum((a, b2) in pairs for a, b2 in zip(q, q[1:])) / max(len(q) - 1, 1)
    pos = [i for i, w in enumerate(words) if w in present]
    span = (max(pos) - min(pos) + 1) if pos else len(words)
    proximity = len(present) / span
    return round(3 * coverage + phrase + proximity, 3)


def rerank_lexical(query, candidates, n=2):
    rescored = [(rerank_score(query, c["text"]), c) for _, c in candidates]
    rescored.sort(key=lambda x: -x[0])
    return rescored[:n]


# ---------- stage 2b: Claude as the reranker (optional) ----------
RANK_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["scores"],
               "properties": {"scores": {"type": "array", "items": {
                   "type": "object", "additionalProperties": False, "required": ["id", "score"],
                   "properties": {"id": {"type": "integer"}, "score": {"type": "integer"}}}}}}


def rerank_claude(client, query, candidates, n=2):
    listing = "\n\n".join(f"[{i}] {c['text']}" for i, (_, c) in enumerate(candidates))
    try:
        r = client.messages.create(
            model=MODEL, max_tokens=300, thinking={"type": "disabled"},
            output_config={"format": {"type": "json_schema", "schema": RANK_SCHEMA}},
            messages=[{"role": "user", "content": f"Question: {query}\n\nScore each passage 0-10 for how well it "
                                                  f"answers the question. Passages:\n\n{listing}"}])
        scores = {s["id"]: s["score"] for s in json.loads(r.content[-1].text)["scores"]}
    except Exception as e:                       # never let the reranker break the answer
        print(f"(Claude rerank failed: {type(e).__name__}; using the local reranker)")
        return rerank_lexical(query, candidates, n)
    rescored = [(scores.get(i, 0), c) for i, (_, c) in enumerate(candidates)]
    rescored.sort(key=lambda x: -x[0])
    return rescored[:n]


# ---------- answer: Claude with citations ----------
def search_results(passages):
    """Each passage becomes a search_result block: Claude cites it by source and title."""
    return [{"type": "search_result", "source": c["source"], "title": c["title"],
             "content": [{"type": "text", "text": c["text"]}], "citations": {"enabled": True}}
            for _, c in passages]


def answer(client, query, passages):
    content = search_results(passages) + [{"type": "text", "text": (
        f"{query}\nAnswer only from the search results. If they don't contain the answer, say so.")}]
    r = client.messages.create(model=MODEL, max_tokens=500, messages=[{"role": "user", "content": content}])
    text, sources = "", []
    for block in r.content:
        if block.type != "text":
            continue
        text += block.text
        for cit in block.citations or []:
            if cit.source not in sources:
                sources.append(cit.source)
            text += f" [{sources.index(cit.source) + 1}]"
    return text.strip(), sources


def run(client, query=QUESTION, k=5, n=2, reranker="lexical", log=print):
    chunks = load_chunks()
    candidates = bm25(query, chunks, k)
    log(f"STAGE 1  BM25 over {len(chunks)} chunks -> top {len(candidates)}")
    for s, c in candidates:
        log(f"   {s:6.3f}  {c['id']:26} {c['text'][:58]}")
    top = rerank_claude(client, query, candidates, n) if reranker == "claude" else rerank_lexical(query, candidates, n)
    log(f"STAGE 2  rerank ({reranker}) -> keep {len(top)}")
    for s, c in top:
        log(f"   {s:6.3f}  {c['id']:26} {c['text'][:58]}")
    return answer(client, query, top)


def fake_client():
    import fake_claude as f
    cite = {"type": "search_result_location", "source": "kb://travel_policy.md#2", "title": "Travel policy",
            "cited_text": "The domestic per-diem for meals is $68 per day. Keep itemized receipts for any single "
                          "meal over $25.", "search_result_index": 0, "start_block_index": 0, "end_block_index": 1}
    return f.fake_client([f.message([
        {"type": "text", "text": "The domestic per-diem for meals is $68 per day.", "citations": [cite]},
        {"type": "text", "text": " Keep itemized receipts for any single meal over $25.", "citations": [cite]}])])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("question", nargs="?", default=QUESTION)
    ap.add_argument("--fake", action="store_true")
    ap.add_argument("--rerank", choices=["lexical", "claude"], default="lexical")
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--n", type=int, default=2)
    a = ap.parse_args()
    if a.fake:
        if a.rerank == "claude":
            sys.exit("--rerank claude needs the real API (drop --fake).")
        client = fake_client()
    else:
        if not os.environ.get("ANTHROPIC_API_KEY"):
            sys.exit("Set ANTHROPIC_API_KEY in your shell first (off camera), or run with --fake.")
        client = anthropic.Anthropic()
    print(f"Q: {a.question}\n")
    text, sources = run(client, a.question, a.k, a.n, a.rerank)
    print(f"\nA: {text}")
    for i, s in enumerate(sources, 1):
        print(f"   [{i}] {s}")
