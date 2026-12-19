# RAG Reranking — lecture code

Claude API in Python: Build AI Agents and RAG Apps (Udemy 6004036). `anthropic==2.12.0`, model `claude-haiku-5-5`.

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-XXXX            # placeholder: set your real key off camera
python rag_rerank.py                           # retrieve -> rerank -> Claude answer with native citations
python rag_rerank.py --rerank claude            # Claude as the reranker (one extra call; local fallback)
python rag_rerank.py --fake                     # offline; scripted Claude, real local retrieval + reranking
pytest -q                                       # 6 offline tests
```
- `corpus/`: 8 fictional policy files, split into 19 paragraph chunks. No downloads, no GPU, no Colab, no LangChain.
- `exercise/`: retrieve, rerank, build search_result blocks, collect citation sources and pack a budget (8 tests, stdlib only).
- The local reranker is a deterministic teaching baseline, not a neural model or a performance claim. You can substitute Voyage AI's rerank-3 / rerank-3-lite in production; assess against your own eval set.
- `--fake` is a fixed scripted response for the default question only. Use the real API for your own questions; don't use the fixture as a quality evaluation.
