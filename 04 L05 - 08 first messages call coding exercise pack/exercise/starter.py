"""Read a reply and price it. Fill in every TODO.
Standard library only: the tests need no API key and no network."""


def reply_text(response):
    """Join the text of every {"type": "text"} block in response["content"], in order.
    Skip thinking / tool_use / any other block. Don't rely on content[0]."""
    # TODO
    raise NotImplementedError


def call_cost(usage, prices):
    """Dollars for one call.
    usage  = {"input_tokens": int, "output_tokens": int}   (a missing key counts as 0)
    prices = {"input": $ per million tokens, "output": $ per million tokens}"""
    # TODO
    raise NotImplementedError


def monthly_cost(calls_per_day, avg_input, avg_output, prices, days=30):
    """Dollars per month for calls_per_day calls averaging avg_input / avg_output tokens each."""
    # TODO
    raise NotImplementedError


def was_cut_off(response):
    """True only if the reply stopped because it hit max_tokens."""
    # TODO
    raise NotImplementedError
