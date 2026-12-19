# Set Up Your Python Environment — lecture code

Claude API in Python: Build AI Agents and RAG Apps (Udemy 6004036). `anthropic==2.12.0`, `python-dotenv`, model `claude-haiku-5-5`.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # put your real key in .env, off camera; .env is git-ignored
python check_env.py           # Python / venv / SDK / .gitignore / key set (value never printed)
python first_call.py          # first call (add --fake for offline)
pytest -q                     # 6 offline tests
```
`env_setup_files.zip` is the student resource for the lecture. `exercise/`: a key checker that can't leak your key.
