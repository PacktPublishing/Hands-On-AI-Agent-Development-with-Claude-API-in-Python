# Quiz: RAG Reranking

Udemy quiz: 3 multiple-choice questions. The correct answer is marked (correct). Paste each explanation into that answer's explanation field.

---

**Q1. Does reranking search the whole corpus again?**

- A) Yes. Stage 2 is a second full search that is later merged with stage 1.
- B) No. Reranking only re-scores stage 1's top k candidates. (correct)
- C) Yes, but only with a vector index.
- D) No. Reranking sends every chunk straight to the model.

Explanation: Reranking is a second pass over the candidates stage 1 already retrieved. It is not another search running in parallel, and it cannot rescue a passage stage 1 never retrieved.

---

**Q2. Do embeddings go into Claude's prompt?**

- A) Yes. You send the embedding vectors so Claude can rerank them.
- B) No. You send the retrieved passage text, usually as search_result blocks. (correct)
- C) Yes, but only the top two vectors.
- D) No. You send only the filenames and Claude looks the files up.

Explanation: Claude reads the passage text. Citations are enabled on the search_result blocks, and the API returns citation objects whose source is the identifier you supplied.

---

**Q3. What citation field identifies your source?**

- A) The filename Claude invented in the answer text.
- B) `title`, which must match the document heading exactly.
- C) `source` — the identifier you supplied on the search_result block. (correct)
- D) `url`, which the API fills in automatically for local files.

Explanation: These are API citation objects, not filenames the model was asked to make up. Still check that a cited passage really supports the claim. A citation helps verification; it does not replace it.

---
