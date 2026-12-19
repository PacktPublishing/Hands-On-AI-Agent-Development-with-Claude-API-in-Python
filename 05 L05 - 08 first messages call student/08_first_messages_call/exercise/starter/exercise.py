"""Starter: read a reply and price it. Fill in the TODOs, then run:  python ../evaluate.py starter"""


def reply_text(content):
    """content is a list of block dicts like {"type": "text", "text": "..."} or {"type": "thinking", ...}.
    Return the text blocks joined together, in order. Ignore every other block type."""
    # TODO
    raise NotImplementedError


def call_cost(usage, prices):
    """usage: {"input_tokens": int, "output_tokens": int}; prices: {"input": $/MTok, "output": $/MTok}."""
    # TODO
    raise NotImplementedError


def monthly_cost(calls_per_day, avg_input, avg_output, prices, days=30):
    """Dollars per month for calls_per_day calls averaging avg_input / avg_output tokens."""
    # TODO
    raise NotImplementedError


def was_cut_off(stop_reason):
    """True if the model stopped because it ran out of max_tokens."""
    # TODO
    raise NotImplementedError
