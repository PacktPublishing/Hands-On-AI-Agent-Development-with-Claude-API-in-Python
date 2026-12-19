# Paste guide: "Bridge MCP to Claude Tool Use" (Udemy coding exercise)

This lecture's first hands-on item is a **coding exercise**, not a Udemy Lab (`+ Lab`). Place it right after the new **What is MCP** lecture (replacement for L43), then attach the lecture resources, then this coding exercise, then the separate lab (see `../lab/LAB_PASTE_GUIDE.md`). Nothing in the exercise needs network access, an API key, or the MCP SDK.

Do not upload to Udemy until Justin approves the lecture preview. Never submit the course for review.

## A. Coding exercise (Curriculum > + Curriculum item > Coding Exercise)

Language: **Python 3** (Udemy's Python 3.x runner, unittest). Standard library only. The lecture demo uses `anthropic==2.12.0`, `mcp==2.3.0`, and Python 3.10+; the exercise itself has no third-party imports.

| Udemy step / field | Paste from |
|---|---|
| Title | `title.txt` |
| Plan exercise > Learning objective | `learning_objective.txt` |
| Author solution > **Solution file** (name it `exercise.py`) | `solution/exercise.py` |
| Author solution > **Evaluation file** (`evaluate.py`) | `evaluate.py` |
| Guide learners > **Instructions** | `instructions.md` (paste as formatted text; the headings and code spans carry over) |
| Guide learners > **Hints** | `hints.md` |
| Guide learners > **Solution explanation** | `solution_explanation.md` |
| Guide learners > **Related lecture** | What is MCP |
| Learner files > `exercise.py` (starter code) | `starter/exercise.py` |

Checks run on the box (Python 3.13, stdlib only for the exercise): the solution passes 8/8 tests, and the starter fails 8/8 with `NotImplementedError`, as intended. The Udemy `evaluate.py` imports `from exercise import ...`, so the learner file must be named `exercise.py`.

Local kit check (from `/workspace/claude_kits/13_what_is_mcp`):

```bash
python exercise/evaluate.py starter    # 8 tests, all fail
python exercise/evaluate.py solution   # 8/8 OK
```

## B. Lab (separate paste pack)

The IT-ops MCP lab is not this coding exercise. Use `../lab/LAB_PASTE_GUIDE.md` after the exercise is in place. Keep the lab as a draft until the workspace is confirmed to run Python 3.10 or newer.

## C. Resources on the lecture (Lecture > Resources > Downloadable file)

- `../lab/13_what_is_mcp_student.zip` — lecture code, cheat sheet, exercise starter and tests. No keys, and it should exclude the exercise solution and answer guide.
