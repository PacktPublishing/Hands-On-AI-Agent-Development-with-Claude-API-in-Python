"""Read a reply and price it: reference solution."""


def reply_text(response):
    return "".join(b.get("text", "") for b in response.get("content", []) if b.get("type") == "text")


def call_cost(usage, prices):
    return (usage.get("input_tokens", 0) * prices["input"]
            + usage.get("output_tokens", 0) * prices["output"]) / 1_000_000


def monthly_cost(calls_per_day, avg_input, avg_output, prices, days=30):
    per_call = call_cost({"input_tokens": avg_input, "output_tokens": avg_output}, prices)
    return per_call * calls_per_day * days


def was_cut_off(response):
    return response.get("stop_reason") == "max_tokens"
