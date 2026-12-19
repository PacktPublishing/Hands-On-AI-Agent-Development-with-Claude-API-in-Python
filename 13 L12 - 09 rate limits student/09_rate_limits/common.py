"""Shared bits. The key comes ONLY from the ANTHROPIC_API_KEY environment variable."""
import os
import sys

import anthropic

MODEL = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")

# Standard Messages API limits for Claude Haiku 5.5, from platform.claude.com/docs/en/api/rate-limits,
# checked 22 Nov 2026. Your org's real numbers: Console -> Rate limits (platform.claude.com/usage/limits).
HAIKU_55_TIERS = {
    "Start": {"rpm": 4_000,  "itpm": 2_000_000,  "otpm": 400_000,   "monthly_cap": 500},
    "Build": {"rpm": 10_000, "itpm": 5_000_000,  "otpm": 1_000_000, "monthly_cap": 1_000},
    "Scale": {"rpm": 13_000, "itpm": 10_000_000, "otpm": 2_000_000, "monthly_cap": 200_000},
}

RATE_HEADERS = [
    "anthropic-ratelimit-requests-limit", "anthropic-ratelimit-requests-remaining",
    "anthropic-ratelimit-input-tokens-limit", "anthropic-ratelimit-input-tokens-remaining",
    "anthropic-ratelimit-output-tokens-limit", "anthropic-ratelimit-output-tokens-remaining",
    "anthropic-ratelimit-requests-reset",
]


def make_client(fake: bool = False, script=None, **kwargs):
    if fake:
        import fake_claude
        return fake_claude.fake_client(script or default_script(), **kwargs)
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("Set ANTHROPIC_API_KEY in your shell first (off camera), or run with --fake.")
    return anthropic.Anthropic(**kwargs)


def default_script():
    import fake_claude as f
    hdr = {"anthropic-ratelimit-requests-limit": "4000", "anthropic-ratelimit-requests-remaining": "3999",
           "anthropic-ratelimit-input-tokens-limit": "2000000", "anthropic-ratelimit-input-tokens-remaining": "2000000",
           "anthropic-ratelimit-output-tokens-limit": "400000", "anthropic-ratelimit-output-tokens-remaining": "400000",
           "anthropic-ratelimit-requests-reset": "2026-11-22T19:00:01Z"}
    return lambda req, n: f.with_headers(f.message([f.text("pong")], input_tokens=12, output_tokens=4), hdr)
