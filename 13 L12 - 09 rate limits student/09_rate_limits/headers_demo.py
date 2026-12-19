"""Demo 1: every response tells you your limits. Read them from the headers."""
import argparse

from common import MODEL, RATE_HEADERS, make_client


def call_with_headers(client):
    raw = client.messages.with_raw_response.create(
        model=MODEL, max_tokens=16, messages=[{"role": "user", "content": "Reply with: pong"}])
    msg = raw.parse()                      # the same Message that messages.create() returns
    return msg, {h: raw.headers.get(h) for h in RATE_HEADERS}, raw.headers.get("request-id")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fake", action="store_true")
    args = ap.parse_args()
    msg, limits, req_id = call_with_headers(make_client(args.fake))
    for name, value in limits.items():
        print(f"{name.replace('anthropic-ratelimit-', ''):26} {value}")
    print(f"{'request-id':26} {req_id}")
