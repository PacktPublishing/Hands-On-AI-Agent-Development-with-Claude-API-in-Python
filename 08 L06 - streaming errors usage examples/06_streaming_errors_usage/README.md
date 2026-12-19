# Streaming, Errors, and Usage — lecture code

Claude API in Python (Udemy 6004036). `anthropic==2.12.0`, model `claude-haiku-5-5` (override with `CLAUDE_MODEL`).

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...        # set in your shell; never commit it
python stream_demo.py               # stream + time to first token + usage/cost
python errors_demo.py               # ok / bad-model / timeout (live); add --fake for 429 and 529
python call_logger.py               # JSONL call log in logs/calls.jsonl + report
pytest -q                           # 9 offline tests, no key needed
```
All demos accept `--fake` (offline, uses `fake_claude.py` with the real SDK and a mock transport).
The practice exercise (retry policy + cost meter) is in the lab that follows this lecture.
Prices in `common.py` are a dated snapshot (21 Nov 2026); check the pricing page before relying on them.
