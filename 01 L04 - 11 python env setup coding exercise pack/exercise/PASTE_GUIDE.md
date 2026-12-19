# PASTE GUIDE: Coding Exercise: A Key Checker That Can't Leak Your Key

Course 6004036, Section 1, directly after the new lecture "Set Up Your Python Environment" (replaces the old Section 1 L4). The lecture's closing slide ("YOUR TURN: A key checker that can't leak. parse_env_line, key_status, safe_report, gitignore_covers_env. 8 tests.") introduces it, so the names and count match what's on screen.
Pattern: lecture -> coding exercise (same as CE1-CE7). Curriculum > + Curriculum item > Coding Exercise.
Language: **Python 3** (unittest). Udemy names the learner file `exercise.py` and the test file `evaluate.py`; keep those names (the tests `from exercise import ...`).
Leave it unpublished until the new lecture is live and Justin approves.
Verified on the box: starter 8/8 fail (NotImplementedError), solution 8/8 pass, stdlib only, no key and no network (ANTHROPIC_API_KEY unset). Mutation check: a safe_report that appends the last 4 characters of the value fails test 6. Reproduce with `./run_tests.sh starter` / `./run_tests.sh solution` (`starter.py` is an identical copy of `exercise.py` for the script).

Each block below is plain text for one field.

==================================================================
FIELD: Exercise title
==================================================================
Coding Exercise: A Key Checker That Can't Leak Your Key

==================================================================
FIELD: Learning objective
==================================================================
Parse a .env file safely, detect a missing, placeholder or whitespace-damaged API key, report key status without leaking any part of the key, and confirm .env is git-ignored.

==================================================================
FIELD: Instructions (Step 1 > Instructions, markdown)
==================================================================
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

==================================================================
FIELD: Solution file  exercise.py  (Step 2 > Author solution, left pane)
==================================================================
"""Solution: a key checker that can't leak your key. Standard library only."""


def parse_env_line(line):
    line = line.strip()
    if not line or line.startswith("#") or "=" not in line:
        return None
    if line.startswith("export "):
        line = line[len("export "):]
    name, value = line.split("=", 1)
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
        value = value[1:-1]
    return name.strip(), value


def key_status(value):
    if not value:
        return "missing"
    if "XXXX" in value:
        return "placeholder"
    if value != value.strip():
        return "whitespace"
    return "ok"


def safe_report(name, value):
    return f"{name}: {key_status(value)}"     # built only from the status, never from the value


def gitignore_covers_env(text):
    return any(line.strip() in (".env", "/.env") for line in text.splitlines())

==================================================================
FIELD: Evaluation file  evaluate.py  (Step 2 > Author solution, right pane)
==================================================================
import unittest

from exercise import gitignore_covers_env, key_status, parse_env_line, safe_report

FAKE = "test-only-fake-key-1234567890abcdef"   # obviously not a real key: never put a real key in code or tests


class Evaluate(unittest.TestCase):
    def test_1_parse_basic(self):
        self.assertEqual(parse_env_line("ANTHROPIC_API_KEY=abc"), ("ANTHROPIC_API_KEY", "abc"))
        self.assertEqual(parse_env_line("TOKEN=ab=cd"), ("TOKEN", "ab=cd"),
                         "Split on the FIRST '=' only: values can contain '='.")

    def test_2_parse_export_and_quotes(self):
        self.assertEqual(parse_env_line('export ANTHROPIC_API_KEY="abc"'), ("ANTHROPIC_API_KEY", "abc"),
                         "Drop a leading 'export ' and strip matching quotes around the value.")
        self.assertEqual(parse_env_line("NAME='hello world'"), ("NAME", "hello world"))

    def test_3_parse_skips_blanks_and_comments(self):
        self.assertIsNone(parse_env_line("# a comment"), "Lines starting with # are comments: return None.")
        self.assertIsNone(parse_env_line("   "), "Blank lines: return None.")

    def test_4_key_status(self):
        self.assertEqual(key_status(None), "missing")
        self.assertEqual(key_status(""), "missing")
        self.assertEqual(key_status("sk-ant-XXXX"), "placeholder",
                         "The .env.example placeholder contains XXXX.")
        self.assertEqual(key_status(FAKE + " "), "whitespace",
                         "A trailing space from copy-paste is the classic 401 bug.")
        self.assertEqual(key_status(FAKE), "ok")

    def test_5_report_format(self):
        self.assertEqual(safe_report("ANTHROPIC_API_KEY", FAKE), "ANTHROPIC_API_KEY: ok")
        self.assertEqual(safe_report("ANTHROPIC_API_KEY", ""), "ANTHROPIC_API_KEY: missing")

    def test_6_report_never_leaks(self):
        for v in (FAKE, FAKE + " ", "sk-ant-XXXX"):
            r = safe_report("ANTHROPIC_API_KEY", v).replace("ANTHROPIC_API_KEY", "")
            for i in range(0, len(v) - 5):
                piece = v[i:i + 6].strip() or "zzzzzz"
                self.assertNotIn(piece, r, "safe_report leaked part of the value. Build it from the status only.")
            self.assertNotIn(str(len(v)), r, "Don't print the key's length either.")

    def test_7_gitignore_yes(self):
        self.assertTrue(gitignore_covers_env(".venv/\n.env\n"))
        self.assertTrue(gitignore_covers_env("__pycache__/\n/.env\n"))

    def test_8_gitignore_no(self):
        self.assertFalse(gitignore_covers_env(".venv/\n.envrc\n"), ".envrc is a different file.")
        self.assertFalse(gitignore_covers_env(".venv/\n# .env\n"), "A commented-out line doesn't ignore anything.")


if __name__ == "__main__":
    unittest.main(verbosity=2)

==================================================================
FIELD: Learner starter file  exercise.py  (Step 3 > Learner's file)
==================================================================
"""A key checker that can't leak your key. Fill in every TODO.
Standard library only: the tests need no API key and no network."""


def parse_env_line(line):
    """One .env line -> (name, value).
    'NAME=value' -> ('NAME', 'value'). Also handle 'export NAME=value' and NAME="quoted value".
    Split on the FIRST '=' only (values can contain '=').
    Blank lines and lines starting with # -> None."""
    # TODO
    raise NotImplementedError


def key_status(value):
    """Return 'missing' (None or ''), 'placeholder' (contains XXXX),
    'whitespace' (leading/trailing spaces) or 'ok'. Check in that order."""
    # TODO
    raise NotImplementedError


def safe_report(name, value):
    """One status line, e.g. 'ANTHROPIC_API_KEY: ok'.
    It must NEVER contain the value or any part of it (no length, no first or last characters)."""
    # TODO
    raise NotImplementedError


def gitignore_covers_env(text):
    """True if a .gitignore body has a line that is exactly .env (or /.env)."""
    # TODO
    raise NotImplementedError

==================================================================
FIELD: Hints
==================================================================
- parse_env_line: line.strip(); return None for "" or lines starting with "#"; drop a leading "export "; name, value = line.split("=", 1); strip matching quotes when value[0] == value[-1] and it is ' or ".
- key_status: if not value -> "missing"; "XXXX" in value -> "placeholder"; value != value.strip() -> "whitespace"; else "ok".
- safe_report: build the string from name and key_status(value) only. Never slice, measure or format the value itself.
- gitignore_covers_env: any(line.strip() in (".env", "/.env") for line in text.splitlines()).

==================================================================
FIELD: Solution explanation
==================================================================
parse_env_line does what python-dotenv does for one line: skip blanks and comments, drop "export ", split on the first "=" (keys and tokens can contain "="), and strip matching quotes.

key_status checks the common failures in order. A trailing space from copy-paste is the most common "my key doesn't work" bug and shows up as a 401 authentication error.

safe_report is built only from the status, never from the value. Printing the length, the first characters or the last four still leaks information, and anything printed ends up in logs, screenshots and screen recordings.

gitignore_covers_env needs an exact .env (or /.env) line: .envrc is a different file and "# .env" is a comment. If a key ever appears on screen or in a commit, delete it in the Claude Console and create a new one; removing the commit isn't enough.

==================================================================
FIELD: Related lecture
==================================================================
Set Up Your Python Environment

