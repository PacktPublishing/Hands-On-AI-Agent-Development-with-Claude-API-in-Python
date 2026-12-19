"""Demo 2: what a token is, measured. count_tokens is free (it has its own rate limit)."""
import argparse

from common import MODEL, PRICES, make_client

SAMPLES = [
    "Explain what an API is in one sentence.",
    "Tokenization",
    "def add(a, b): return a + b",
    "¿Dónde está la estación de tren?",
]


def count(client, text: str) -> int:
    return client.messages.count_tokens(model=MODEL, messages=[{"role": "user", "content": text}]).input_tokens


def price_line(model: str, input_tokens: int, output_tokens: int) -> str:
    p = PRICES[model]
    cost = (input_tokens * p["input"] + output_tokens * p["output"]) / 1_000_000
    return (f"{model:18} in ${p['input']:>5.2f}/MTok  out ${p['output']:>5.2f}/MTok  "
            f"-> {input_tokens:,} in + {output_tokens:,} out = ${cost:,.2f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fake", action="store_true")
    args = ap.parse_args()
    client = make_client(args.fake)
    for s in SAMPLES:
        n = count(client, s)
        print(f"{n:>3} tokens  {len(s):>3} chars  {s!r}")
    print("\nSame job, 1M input + 1M output tokens:")
    for m in PRICES:
        print(" ", price_line(m, 1_000_000, 1_000_000))
