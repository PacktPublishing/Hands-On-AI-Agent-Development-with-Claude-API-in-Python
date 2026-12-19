# Parallel Tool Calls and Tool Errors — lecture code

Claude API in Python (Udemy 6004036). `anthropic==2.12.0`, model `claude-haiku-5-5` (override with `CLAUDE_MODEL`).

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...         # set in your shell; never commit it
python agent.py                      # parallel calls, one results message
python agent.py --fail tokyo         # a tool fails -> is_error -> truthful answer
python agent.py --slow               # a slow tool times out after 2s
pytest -q                            # 5 offline tests, no key needed
```
Add `--fake` to any run for an offline dry run (real SDK + mock transport in `fake_claude.py`). All data is fictional.

`exercise/`: build the tool-results message and a history linter (starter, `evaluate.py`, exercise sheet). The full version is the lab that follows this lecture.
