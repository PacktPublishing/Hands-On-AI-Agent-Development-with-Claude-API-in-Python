"""Demo 1: one Messages API call, read the reply, read the usage, price it."""
import argparse

from common import MODEL, cost_usd, make_client, text_of

PROMPT = "Explain what an API is in one sentence."


def ask(client, prompt: str = PROMPT, max_tokens: int = 1024):
    return client.messages.create(
        model=MODEL,
        max_tokens=max_tokens,                       # cap on OUTPUT tokens, thinking included
        messages=[{"role": "user", "content": prompt}],
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fake", action="store_true", help="offline dry run, no API key")
    args = ap.parse_args()
    msg = ask(make_client(args.fake))
    print(text_of(msg))
    print()
    print("blocks:       ", [b.type for b in msg.content])
    print("stop_reason:  ", msg.stop_reason)
    print("input_tokens: ", msg.usage.input_tokens)
    print("output_tokens:", msg.usage.output_tokens)
    print(f"cost:          ${cost_usd(MODEL, msg.usage):.6f}")
