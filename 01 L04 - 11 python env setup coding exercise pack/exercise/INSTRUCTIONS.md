# Coding Exercise: A Key Checker That Can't Leak Your Key

**Goes with:** Set Up Your Python Environment · **Time:** 10 min · **Python 3, standard library only. No API key, no network.**

In the lecture you put your key in a `.env` file, made sure `.env` is in `.gitignore`, and ran `check_env.py`, which tells you the key is set **without ever printing it**.
Now write the four helpers behind a checker like that.

Complete the four functions in `exercise.py`:

1. **`parse_env_line(line)`**: turn one `.env` line into `(name, value)`.
   - `ANTHROPIC_API_KEY=abc` -> `("ANTHROPIC_API_KEY", "abc")`
   - Also handle `export NAME=value` and values wrapped in matching quotes (`"..."` or `'...'`).
   - Split on the **first** `=` only: values can contain `=`.
   - Blank lines and lines starting with `#` -> `None`.
2. **`key_status(value)`**: check in this order and return
   `"missing"` (None or empty), `"placeholder"` (contains `XXXX`, like the `sk-ant-XXXX` in `.env.example`),
   `"whitespace"` (leading or trailing spaces, the classic copy-paste 401 bug) or `"ok"`.
3. **`safe_report(name, value)`**: one status line such as `ANTHROPIC_API_KEY: ok`.
   It must **never** contain any part of the value: not the first characters, not the last four, not the length.
4. **`gitignore_covers_env(text)`**: `True` if a `.gitignore` body has a line that is exactly `.env` (or `/.env`).
   `.envrc` is a different file, and a commented-out `# .env` doesn't count.

The tests use an obviously fake key. Never put a real key in code, tests, notebooks or screenshots.
In real projects, use `python-dotenv`'s `load_dotenv()` (as in the lecture); this exercise shows what it does for you.
Click **Run tests** when you're done. Pass all 8 tests to finish.
