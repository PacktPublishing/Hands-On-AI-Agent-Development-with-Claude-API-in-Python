"""Why the SHAPE of a job decides its cost: input-heavy vs output-heavy, and what Batch does.

No API key, no network: pure arithmetic on the list prices.
Prices: platform.claude.com/docs/en/about-claude/pricing, checked 22 Nov 2026 (USD per million tokens).
"""
PRICES = {
    "claude-haiku-5-5":  {"input": 0.10, "output": 0.50},   # prompts up to 100k tokens
    "claude-sonnet-5-5": {"input": 2.00, "output": 10.00},
    "claude-opus-5-5":   {"input": 4.00, "output": 20.00},
    "claude-fable-5-2":  {"input": 8.00, "output": 40.00},
}
BATCH_DISCOUNT = 0.50   # Message Batches API: half the standard price

JOBS = {   # tokens per request
    "Summarize a 20-page contract":        {"input": 15_000, "output": 300},
    "Classify a support ticket":           {"input": 200,    "output": 2},
    "Role-play dialogue scene":            {"input": 2_000,  "output": 3_000},
    "Draft a 1,500-word blog post":        {"input": 300,    "output": 2_000},
}


def cost(model, input_tokens, output_tokens, batch=False):
    p = PRICES[model]
    c = (input_tokens * p["input"] + output_tokens * p["output"]) / 1_000_000
    return c * (1 - BATCH_DISCOUNT) if batch else c


def output_share(model, input_tokens, output_tokens):
    p = PRICES[model]
    out = output_tokens * p["output"]
    return out / (input_tokens * p["input"] + out)


if __name__ == "__main__":
    model = "claude-haiku-5-5"
    print(f"{model}: per 10,000 requests  (output share of the bill)\n")
    for job, t in JOBS.items():
        c = cost(model, t["input"], t["output"]) * 10_000
        print(f"  {job:34} ${c:8.2f}   output = {output_share(model, t['input'], t['output']):4.0%}"
              f"   batch: ${cost(model, t['input'], t['output'], batch=True) * 10_000:8.2f}")
    print("\nSame role-play job (10,000 runs) on each model:")
    t = JOBS["Role-play dialogue scene"]
    for m in PRICES:
        print(f"  {m:18} ${cost(m, t['input'], t['output']) * 10_000:9.2f}")
