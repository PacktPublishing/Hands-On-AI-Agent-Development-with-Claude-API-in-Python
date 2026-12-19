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
