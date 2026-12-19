"""Shared bits. The key comes ONLY from the ANTHROPIC_API_KEY environment variable."""
import os
import sys

import anthropic

MODEL = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")

# USD per million tokens (MTok). Snapshot of platform.claude.com/docs/en/about-claude/pricing,
# checked 22 Nov 2026. Output costs 5x input on every model below.
PRICES = {
    "claude-haiku-5-5":  {"input": 0.10, "output": 0.50},   # prompts up to 100k tokens
    "claude-sonnet-5-5": {"input": 2.00, "output": 10.00},
    "claude-opus-5-5":   {"input": 4.00, "output": 20.00},
    "claude-fable-5-2":  {"input": 8.00, "output": 40.00},
}


def make_client(fake: bool = False, script=None):
    if fake:
        import fake_claude
        return fake_claude.fake_client(script or default_script())
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("Set ANTHROPIC_API_KEY in your shell first (off camera), or run with --fake.")
    return anthropic.Anthropic()          # reads ANTHROPIC_API_KEY from the environment


def text_of(message) -> str:
    """Join the text blocks of a reply. Claude 5.x models think adaptively, so a reply can START
    with a thinking block: message.content[0].text is not safe."""
    return "".join(b.text for b in message.content if b.type == "text")


def cost_usd(model: str, usage) -> float:
    p = PRICES[model]
    return (usage.input_tokens * p["input"] + usage.output_tokens * p["output"]) / 1_000_000


def default_script():
    import fake_claude as f
    def reply(req, n):
        if req.get("thinking", {}).get("type") == "disabled":       # classify_demo
            last = req["messages"][-1]["content"].lower()
            rules = [("shipping", ("package", "tracking", "deliver")), ("billing", ("charged", "card", "refund")),
                     ("product", ("cracked", "broken", "lid"))]
            label = next((lab for lab, words in rules if any(w in last for w in words)), "other")
            return f.message([f.text(label)], input_tokens=96, output_tokens=2)
        return f.message([f.thinking(), f.text(
            "An API is a contract that lets one program request data or actions from another "
            "program in a defined format, without knowing how it works inside.")],
            input_tokens=19, output_tokens=74)
    return reply
