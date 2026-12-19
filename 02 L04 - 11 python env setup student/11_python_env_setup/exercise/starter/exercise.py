"""Starter: a key checker that can't leak your key. Fill in the TODOs, then: python ../evaluate.py starter"""


def parse_env_line(line):
    """'NAME=value' -> ('NAME', 'value'). Also 'export NAME=value' and NAME="quoted value".
    Blank lines and lines starting with # -> None."""
    # TODO
    raise NotImplementedError


def key_status(value):
    """'missing' | 'placeholder' | 'whitespace' | 'ok'"""
    # TODO
    raise NotImplementedError


def safe_report(name, value):
    """e.g. 'ANTHROPIC_API_KEY: ok'. Must not contain the value or any slice of it."""
    # TODO
    raise NotImplementedError


def gitignore_covers_env(text):
    """True if one of the lines is .env (or /.env)."""
    # TODO
    raise NotImplementedError
