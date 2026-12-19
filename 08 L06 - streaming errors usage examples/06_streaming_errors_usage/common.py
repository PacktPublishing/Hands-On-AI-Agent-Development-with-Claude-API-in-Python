"""Shared bits. The key comes ONLY from the ANTHROPIC_API_KEY environment variable."""
import os
import sys

import anthropic

MODEL = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")

# USD per million tokens. Snapshot from platform.claude.com/docs/en/about-claude/pricing,
# checked 21 Nov 2026. Haiku 5.5 is priced by prompt length (over 100k tokens costs more).
PRICES = {
    "claude-haiku-5-5": {"input": 0.10, "output": 0.50, "cache_write": 0.125, "cache_read": 0.01,
                         "long_input": 0.50, "long_output": 2.50, "long_threshold": 100_000},
    "claude-sonnet-5-5": {"input": 2.00, "output": 10.00, "cache_write": 2.50, "cache_read": 0.10},
}


def make_client(fake: bool = False, script=None, **kwargs) -> anthropic.Anthropic:
    if fake:
        import fake_claude
        return fake_claude.fake_client(script or default_script(), **kwargs)
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("Set ANTHROPIC_API_KEY in your shell first (off camera), or run with --fake.")
    return anthropic.Anthropic(**kwargs)


def default_script():
    import fake_claude as f
    answer = ("- Users see words in under a second instead of waiting for the whole reply.\n"
              "- You can show progress and let people cancel long answers.\n"
              "- Long outputs avoid HTTP timeouts because data keeps flowing.")
    return lambda req, n: f.message([f.text(answer)], input_tokens=31, output_tokens=58)


def cost_usd(model: str, usage) -> float:
    """Dollar cost of one call from its usage object (or dict)."""
    u = usage if isinstance(usage, dict) else usage.model_dump()
    p = PRICES[model]
    inp = u.get("input_tokens", 0) or 0
    cw = u.get("cache_creation_input_tokens", 0) or 0
    cr = u.get("cache_read_input_tokens", 0) or 0
    out = u.get("output_tokens", 0) or 0
    long_ctx = "long_threshold" in p and (inp + cw + cr) > p["long_threshold"]
    in_rate = p["long_input"] if long_ctx else p["input"]
    out_rate = p["long_output"] if long_ctx else p["output"]
    scale = in_rate / p["input"]
    return (inp * in_rate + cw * p["cache_write"] * scale + cr * p["cache_read"] * scale + out * out_rate) / 1_000_000
