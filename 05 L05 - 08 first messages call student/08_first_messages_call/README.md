# Your First Messages API Call — lecture code

Claude API in Python: Build AI Agents and RAG Apps (Udemy 6004036). `anthropic==2.12.0`, model `claude-haiku-5-5` (override with `CLAUDE_MODEL`).

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-XXXX   # placeholder: set your real key off camera; never commit it
python hello_messages.py               # one call: text, blocks, stop_reason, usage, cost
python tokens_demo.py                  # count_tokens on four strings + price table
python classify_demo.py                # 5-ticket classifier, thinking off, cost per million
pytest -q                              # 7 offline tests, no key needed
```
Every demo accepts `--fake` (offline: real SDK, mocked transport in `fake_claude.py`).
`exercise/`: read a reply and price it (starter, solution, `evaluate.py`, answer guide).
Prices in `common.py` are a dated snapshot (22 Nov 2026); check the pricing page before relying on them.
