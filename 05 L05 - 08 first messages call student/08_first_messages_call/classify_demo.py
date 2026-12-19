"""Demo 3: a clean classification call. Small max_tokens, thinking off, one-word answers."""
import argparse

from common import MODEL, cost_usd, make_client, text_of

LABELS = ["shipping", "billing", "product", "other"]
SYSTEM = (f"Classify the customer message into exactly one label: {', '.join(LABELS)}. "
          "Reply with the label only, in lower case.")
TICKETS = [
    "My package was supposed to arrive Tuesday and the tracking hasn't moved.",
    "I was charged twice for the same order.",
    "The blender lid cracked the first time I used it.",
    "Why did my card get declined at checkout?",
    "Do you have a store in Toronto?",
]


def classify(client, text: str):
    msg = client.messages.create(
        model=MODEL,
        max_tokens=10,                         # a label is 1-2 tokens; 10 is plenty with thinking off
        thinking={"type": "disabled"},         # Haiku 5.5 thinks by default; a classifier doesn't need to
        system=SYSTEM,
        messages=[{"role": "user", "content": text}],
    )
    label = text_of(msg).strip().lower().rstrip(".")
    return (label if label in LABELS else "other"), msg


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fake", action="store_true")
    args = ap.parse_args()
    client = make_client(args.fake)
    total = 0.0
    for t in TICKETS:
        label, msg = classify(client, t)
        c = cost_usd(MODEL, msg.usage)
        total += c
        print(f"{label:9} in={msg.usage.input_tokens:<4} out={msg.usage.output_tokens:<3} {msg.stop_reason:9} {t[:52]}")
    print(f"\n{len(TICKETS)} tickets: ${total:.6f}   ->  1,000,000 tickets: ${total / len(TICKETS) * 1_000_000:,.2f}")
