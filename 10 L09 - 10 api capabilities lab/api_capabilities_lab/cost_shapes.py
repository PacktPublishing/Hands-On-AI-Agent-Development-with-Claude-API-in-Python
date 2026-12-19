"""Lab: API Capabilities.

Why the SHAPE of a job decides its cost: input-heavy vs output-heavy,
thinking billed as output, cache reads at a fraction of input, and Batch.

No API key, no network: pure arithmetic on the list prices.
Prices: platform.claude.com/docs/en/about-claude/pricing, checked 22 Nov 2026
(USD per million tokens). Haiku 5.5 rates are for prompts up to 100k tokens.

Finish the three TODO functions, then run:
    python3 -m pytest -q
    python3 cost_shapes.py
"""
PRICES = {
    "claude-haiku-5-5":  {"input": 0.10, "output": 0.50, "cache_write": 0.125, "cache_read": 0.01},
    "claude-sonnet-5-5": {"input": 2.00, "output": 10.00, "cache_write": 2.50, "cache_read": 0.10},
    "claude-opus-5-5":   {"input": 4.00, "output": 20.00, "cache_write": 5.00, "cache_read": 0.20},
    "claude-fable-5-2":  {"input": 8.00, "output": 40.00, "cache_write": 10.00, "cache_read": 0.20},
}
BATCH_DISCOUNT = 0.50   # Message Batches API: half the standard price

JOBS = {   # tokens per request
    "Summarize a 20-page contract":        {"input": 15_000, "output": 300},
    "Classify a support ticket":           {"input": 200,    "output": 2},
    "Role-play dialogue scene":            {"input": 2_000,  "output": 3_000},
    "Draft a 1,500-word blog post":        {"input": 300,    "output": 2_000},
}


def _tokens(usage, key):
    """Read a token count from a usage dict or a Messages API usage object."""
    if isinstance(usage, dict):
        return usage.get(key, 0) or 0
    return getattr(usage, key, 0) or 0


def request_cost(model, usage, batch=False):
    """Dollar cost of one call from its usage.

    usage fields (all optional, default 0):
      input_tokens, output_tokens, thinking_tokens,
      cache_creation_input_tokens, cache_read_input_tokens

    In this lab, thinking_tokens is a separate field you must bill at the
    output price. (On the real API, thinking is already rolled into
    usage.output_tokens.) Cache reads use prices["cache_read"] — a fraction
    of the input price. If batch is True, apply BATCH_DISCOUNT to the whole bill.
    """
    # TODO
    raise NotImplementedError


def output_share(model, usage):
    """Fraction of the (non-batch) bill that is output, including thinking.

    Return 0.0 if the bill is 0.
    """
    # TODO
    raise NotImplementedError


def job_shape(model, usage):
    """Return 'output-heavy' if output_share > 0.5, else 'input-heavy'."""
    # TODO
    raise NotImplementedError



def _job_usage(tokens):
    return {"input_tokens": tokens["input"], "output_tokens": tokens["output"]}


if __name__ == "__main__":
    model = "claude-haiku-5-5"
    print(f"{model}: per 10,000 requests  (output share of the bill)\n")
    for job, t in JOBS.items():
        u = _job_usage(t)
        c = request_cost(model, u) * 10_000
        print(f"  {job:34} ${c:8.2f}   output = {output_share(model, u):4.0%}"
              f"   batch: ${request_cost(model, u, batch=True) * 10_000:8.2f}"
              f"   {job_shape(model, u)}")
    print("\nSame role-play job (10,000 runs) on each model:")
    u = _job_usage(JOBS["Role-play dialogue scene"])
    for m in PRICES:
        print(f"  {m:18} ${request_cost(m, u) * 10_000:9.2f}")

    think = {"input_tokens": 2_000, "output_tokens": 500, "thinking_tokens": 2_000}
    plain = {"input_tokens": 2_000, "output_tokens": 500}
    print("\nThinking tokens are billed as output (one request, Haiku 5.5):")
    print(f"  2,000 in + 500 out + 2,000 thinking  ${request_cost(model, think):.6f}"
          f"   (without thinking: ${request_cost(model, plain):.6f})")

    uncached = {"input_tokens": 15_100, "output_tokens": 300}
    cached = {"input_tokens": 100, "cache_read_input_tokens": 15_000, "output_tokens": 300}
    print("\nCache read of a 15,000-token prefix (one request, Haiku 5.5):")
    print(f"  uncached  ${request_cost(model, uncached):.6f}")
    print(f"  cached    ${request_cost(model, cached):.6f}")
