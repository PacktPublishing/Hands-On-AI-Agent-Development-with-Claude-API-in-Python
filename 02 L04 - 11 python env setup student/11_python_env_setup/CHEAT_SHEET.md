# Cheat sheet: Set Up Your Python Environment (checked 22 Nov 2026)

```bash
python3 --version                         # 3.10 or later (Anthropic SDK requirement)
mkdir claude-course && cd claude-course
python3 -m venv .venv
source .venv/bin/activate                 # macOS / Linux
# .venv\Scripts\activate.bat              # Windows cmd
# .venv\Scripts\Activate.ps1              # Windows PowerShell
pip install anthropic==2.12.0 python-dotenv
cp .env.example .env                      # then put your real key in .env (never on screen)
python check_env.py                       # verifies setup; never prints the key
```
**.env** (git-ignored)
```
ANTHROPIC_API_KEY=sk-ant-XXXX             # placeholder: replace with your key, keep it out of git
```
**Python**
```python
from dotenv import load_dotenv
import anthropic
load_dotenv()                  # loads .env into the environment
client = anthropic.Anthropic() # reads ANTHROPIC_API_KEY; no key in code
```
**Rules**
- Key never in code, notebooks, screenshots or chat. `.env` is in `.gitignore`.
- Alternative: `export ANTHROPIC_API_KEY=...` (lasts for that terminal session).
- Leaked a key? Delete it in the Claude Console and create a new one. Removing it from git history is not enough.
- `deactivate` leaves the venv.

**Quiz (3 Qs)**
1. Minimum Python for the Anthropic SDK? **3.10.**
2. Where does the SDK look for your key? **The `ANTHROPIC_API_KEY` environment variable.**
3. A key showed up in a screen recording. What now? **Delete it and create a new one.**
