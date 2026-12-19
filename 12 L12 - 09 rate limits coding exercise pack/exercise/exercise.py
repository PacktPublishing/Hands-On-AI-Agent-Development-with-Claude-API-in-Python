"""Plan for your rate limits. Fill in every TODO.
Standard library only: the tests need no API key, no network and no sleeping."""


def binding_limit(rpm, itpm, otpm, avg_input, avg_output, cache_hit=0.0):
    """Max requests per minute for this traffic, and which limit causes it.
    rpm / itpm / otpm  = your tier's requests, input tokens and output tokens per minute
    avg_input / avg_output = average tokens per request
    cache_hit = share of input tokens read from the prompt cache (0.0-1.0); those do NOT count toward ITPM.
    Return (int, "RPM" | "ITPM" | "OTPM")."""
    # TODO
    raise NotImplementedError


def kind_of_429(body):
    """body is the JSON of a 429, e.g.
    {"type": "error", "error": {"type": "rate_limit_error", "message": "...",
                                "details": {"error_code": "..."}}}
    "details" may be missing. Return "spend_cap", "ramp" or "rate"."""
    # TODO
    raise NotImplementedError


def wait_seconds(kind, retry_after, attempt):
    """Seconds to wait before retrying, or None for "don't retry".
    kind comes from kind_of_429; retry_after is the retry-after header in seconds, or None;
    attempt starts at 1."""
    # TODO
    raise NotImplementedError
