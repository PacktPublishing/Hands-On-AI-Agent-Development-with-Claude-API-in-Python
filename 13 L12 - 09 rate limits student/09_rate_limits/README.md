# Rate Limits — lecture code

Claude API in Python: Build AI Agents and RAG Apps (Udemy 6004036). `anthropic==2.12.0`, model `claude-haiku-5-5`.

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-XXXX       # placeholder: set your real key off camera
python headers_demo.py                     # your live rate-limit headers (add --fake for offline)
python throughput.py [--cache-hit 0.8]     # which limit binds first, per tier (no API call)
python backoff_demo.py rate-limit --fake   # simulated 429s: rate-limit | ramp | spend-cap
pytest -q                                  # 7 offline tests
```
Tier numbers in `common.py` are a dated snapshot of the docs (22 Nov 2026).
`exercise/`: plan for your rate limits (starter, solution, `evaluate.py`, answer guide).
