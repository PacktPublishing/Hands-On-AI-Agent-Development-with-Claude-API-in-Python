"""U28 secret filter.

Block memory writes that would store a secret. The only token this
course ever uses is the synthetic dummy in data/synthetic_secrets/dummy.env.
Never paste a real credential into a memory record, a fixture, or a test.
"""
from __future__ import annotations

import re
from pathlib import Path

DUMMY_SECRET = "sk-ant-dummy-not-real"
DUMMY_ENV_NAME = "dummy.env"

# Anthropic-style secret pattern. The course only ever uses the dummy token.
SECRET_RE = re.compile(r"sk-ant-[A-Za-z0-9_-]+")


class SecretRejected(ValueError):
    """Raised when a memory write would store a secret."""


def contains_secret(text: str) -> bool:
    """EXERCISE (3): return True if text contains a secret.

    Detect the synthetic dummy token DUMMY_SECRET, and any sk-ant- token
    (SECRET_RE is already compiled for you). Empty or missing text is
    not a secret.
    """
    # TODO: inspect text for DUMMY_SECRET or SECRET_RE.
    raise NotImplementedError("contains_secret")


def assert_safe_to_write(text: str) -> None:
    """EXERCISE (3): raise SecretRejected if text contains a secret."""
    # TODO: call contains_secret, and raise SecretRejected with a clear message.
    raise NotImplementedError("assert_safe_to_write")


def dummy_env_path(root: str | Path | None = None) -> Path:
    """Return the path to the synthetic dummy.env fixture."""
    base = Path(root) if root is not None else Path(__file__).resolve().parent
    return Path(base) / "data" / "synthetic_secrets" / DUMMY_ENV_NAME


def read_dummy_env(root: str | Path | None = None) -> str:
    """Return the dummy.env fixture text (synthetic only)."""
    path = dummy_env_path(root)
    return path.read_text(encoding="utf-8")
