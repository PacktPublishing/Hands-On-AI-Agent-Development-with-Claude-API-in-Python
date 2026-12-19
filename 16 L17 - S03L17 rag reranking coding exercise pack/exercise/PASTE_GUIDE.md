# Paste guide: "Retrieve, Rerank, and Cite" (Udemy coding exercise + quiz)

This lecture's hands-on item is a **coding exercise**, not a Udemy Lab (`+ Lab`). Place both items right after the new **RAG Reranking** lecture (replacement for L16 "RAG Reranking for Limited Context Windows"), in this order: lecture, then the student zip and cheat sheet on the lecture, then this coding exercise, then the quiz. Nothing in the exercise needs network access or an API key.

Do not upload to Udemy until Justin approves the lecture preview. Never submit the course for review.

## A. Coding exercise (Curriculum > + Curriculum item > Coding Exercise)

Language: **Python 3** (Udemy's Python 3.x runner, unittest). Standard library only. The lecture demo uses `anthropic==2.12.0` and Python 3.10+; the exercise itself has no third-party imports.

| Udemy step / field | Paste from |
|---|---|
| Title | `title.txt` |
| Plan exercise > Learning objective | `learning_objective.txt` |
| Author solution > **Solution file** (name it `exercise.py`) | `solution/exercise.py` |
| Author solution > **Evaluation file** (`evaluate.py`) | `evaluate.py` |
| Guide learners > **Instructions** | `instructions.md` (paste as formatted text; the headings and code spans carry over) |
| Guide learners > **Hints** | `hints.md` |
| Guide learners > **Solution explanation** | `solution_explanation.md` |
| Guide learners > **Related lecture** | RAG Reranking |
| Learner files > `exercise.py` (starter code) | `starter/exercise.py` |

Checks run on the box (Python 3.13, stdlib only for the exercise): the solution passes 8/8 tests, and the starter fails 8/8 with `NotImplementedError`, as intended. The Udemy `evaluate.py` imports `from exercise import ...`, so the learner file must be named `exercise.py`.

Local kit check (from `/workspace/claude_kits/14_rag_reranking`):

```bash
python exercise/evaluate.py starter    # 8 tests, all fail
python exercise/evaluate.py solution   # 8/8 OK
pytest -q                              # 6 offline tests (needs anthropic==2.12.0)
```

## B. Quiz (Curriculum > + Curriculum item > Quiz)

- Title: **Quiz: RAG Reranking**
- Description: Three quick questions on two-stage retrieval, what you send to the model, and citation sources.
- Questions: `quiz.md`. For each question, paste the question text, the four answers (mark the one tagged "(correct)"), and paste the "Explanation" into the correct answer's explanation box. Related lecture: RAG Reranking.

## C. Resources on the lecture (Lecture > Resources > Downloadable file)

- `resources/14_rag_reranking_student.zip` — lecture code, corpus, cheat sheet, exercise starter and tests. Excludes `exercise/solution/`, `exercise/ANSWER_GUIDE.md`, and the recording runsheet. No keys.
- `resources/CHEAT_SHEET.md` (render to PDF if you want a one-pager on the lecture).

The corpus is fictional, built so BM25 ranks the international per-diem rule first. A valid live `python rag_rerank.py` run answers `$68` and cites `kb://travel_policy.md#2`.
