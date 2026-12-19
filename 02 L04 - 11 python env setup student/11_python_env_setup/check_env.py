"""Check your setup WITHOUT ever printing your API key.

    python check_env.py

Checks: Python 3.10+, a virtual environment is active, anthropic 2.12.0 is installed,
.env is git-ignored, and ANTHROPIC_API_KEY is set (from the shell or from .env) and isn't the placeholder.
"""
import os
import sys
from pathlib import Path

PLACEHOLDER_MARK = "XXXX"
OK, BAD = "OK ", "!! "


def key_status(value):
    """Describe the key without revealing any of it."""
    if not value:
        return False, "not set. Put it in .env (copy .env.example) or export it, off camera."
    if PLACEHOLDER_MARK in value:
        return False, "still the placeholder from .env.example. Paste your real key into .env, off camera."
    if value != value.strip() or value.startswith(("'", '"')):
        return False, "has spaces or quotes around it. Remove them."
    return True, "set (value hidden)"


def in_venv():
    return sys.prefix != getattr(sys, "base_prefix", sys.prefix)


def gitignore_covers_env(path=".gitignore"):
    p = Path(path)
    return p.exists() and any(line.strip() in (".env", "/.env", ".env*") for line in p.read_text().splitlines())


def checks():
    try:
        from dotenv import load_dotenv
        load_dotenv()                     # reads .env into the environment if the file exists
    except ImportError:
        pass
    try:
        import anthropic
        sdk = anthropic.__version__
    except ImportError:
        sdk = None
    v = sys.version_info
    key_ok, key_msg = key_status(os.environ.get("ANTHROPIC_API_KEY"))
    return [
        (v >= (3, 10), f"Python {v.major}.{v.minor}.{v.micro} (needs 3.10+)"),
        (in_venv(), "virtual environment active" if in_venv() else "no virtual environment: run  source .venv/bin/activate"),
        (sdk == "2.12.0", f"anthropic {sdk}" if sdk else "anthropic not installed: pip install -r requirements.txt"),
        (gitignore_covers_env(), ".env is in .gitignore" if gitignore_covers_env() else ".env is NOT in .gitignore"),
        (key_ok, "ANTHROPIC_API_KEY " + key_msg),
    ]


if __name__ == "__main__":
    results = checks()
    for ok, msg in results:
        print((OK if ok else BAD) + msg)
    sys.exit(0 if all(ok for ok, _ in results) else 1)
