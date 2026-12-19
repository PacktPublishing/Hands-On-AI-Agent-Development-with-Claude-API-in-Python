# Paste guide: "Build a Cited Web Search Answer" (Udemy coding exercise + quiz)

Place both items right after the lecture **Live Web Search with Claude**, in this order: lecture, then the examples resource (attached to the lecture), then this coding exercise, then the quiz. Nothing here needs network access or an API key.

## A. Coding exercise (Curriculum > + Curriculum item > Coding Exercise)

Language: **Python 3** (Udemy's Python 3.x runner, unittest).

| Udemy step / field | Paste from |
|---|---|
| Title | `title.txt` |
| Plan exercise > Learning objective | `learning_objective.txt` |
| Author solution > **Solution file** (name it `exercise.py`) | `solution/exercise.py` |
| Author solution > **Evaluation file** (`evaluate.py`) | `evaluate.py` |
| Guide learners > **Instructions** | `instructions.md` (paste as formatted text; the headings and code spans carry over) |
| Guide learners > **Hints** | `hints.md` |
| Guide learners > **Solution explanation** | `solution_explanation.md` |
| Guide learners > **Related lecture** | Live Web Search with Claude |
| Learner files > `exercise.py` (starter code) | `starter/exercise.py` |

Checks run on the box (Python 3, stdlib only): the solution passes 13/13 tests, and the starter fails 13/13 with NotImplementedError, as intended. `evaluate.py` imports `from exercise import ...`, so the learner file must be named `exercise.py`.

## B. Quiz (Curriculum > + Curriculum item > Quiz)

- Title: **Quiz: Live Web Search with Claude**
- Description: Four quick questions on the web search tool.
- Questions: `quiz.md`. For each question, paste the question text, the four answers (mark the one tagged "(correct)"), and paste the "Explanation" into the correct answer's explanation box. Related lecture: Live Web Search with Claude.

## C. Resource on the lecture (Lecture > Resources > Downloadable file)

- `live_web_search_examples.zip` (runnable examples, offline tests, README; `anthropic==2.12.0`; no keys)
- `Live_Web_Search_cheat_sheet.pdf`

Do not upload until Justin approves. Never submit the course for review.
