# Exercise: A key checker that can't leak your key

**Goes with:** Set Up Your Python Environment. **Time:** 10 min. **Standard library only, no API key.**

1. `parse_env_line(line)`: turn one `.env` line into `(name, value)`, or `None` for blanks and `# comments`. Handle `export NAME=value` and values wrapped in quotes.
2. `key_status(value)`: `"missing"`, `"placeholder"` (contains `XXXX`), `"whitespace"` (leading/trailing spaces) or `"ok"`.
3. `safe_report(name, value)`: a one-line status like `ANTHROPIC_API_KEY: ok`. It must **never** contain any part of the value.
4. `gitignore_covers_env(text)`: True if a `.gitignore` body ignores `.env`.

```bash
cd exercise
python evaluate.py starter    # 8 tests
python evaluate.py solution   # 8/8 OK
```
The tests use an obviously fake key. Never put a real key in code, tests, or a screenshot.
