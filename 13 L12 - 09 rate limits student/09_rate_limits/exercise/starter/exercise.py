"""Starter: plan for rate limits. Fill in the TODOs, then run:  python ../evaluate.py starter"""


def binding_limit(rpm, itpm, otpm, avg_input, avg_output, cache_hit=0.0):
    """Max requests/minute and which limit causes it. cache_hit is the share of input tokens read
    from the prompt cache (0.0-1.0); those don't count toward ITPM. Return (int, "RPM"|"ITPM"|"OTPM")."""
    # TODO
    raise NotImplementedError


def kind_of_429(body):
    """body looks like {"type": "error", "error": {"type": "rate_limit_error", "message": "...",
    "details": {"error_code": "..."}}}; details may be missing."""
    # TODO
    raise NotImplementedError


def wait_seconds(kind, retry_after, attempt):
    """kind from kind_of_429; retry_after is a number of seconds or None; attempt starts at 1."""
    # TODO
    raise NotImplementedError
