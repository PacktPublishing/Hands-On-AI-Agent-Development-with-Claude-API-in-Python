"""Demo 2: what a 429 looks like, and the three kinds you must tell apart.

  rate limit   -> has retry-after: wait that long, then retry (the SDK does this for you)
  ramp limit   -> error_code ramp_limit_exceeded: wait, then grow traffic one step per minute
  spend cap    -> error_code enforced_spend_limit_reached, NO retry-after: retrying cannot work
"""
import argparse
import time

import anthropic

from common import MODEL, make_client


def classify_429(err: anthropic.RateLimitError) -> str:
    details = ((err.body or {}).get("error") or {}).get("details") or {}
    code = details.get("error_code")
    if code == "enforced_spend_limit_reached":
        return "spend_cap"
    if code == "ramp_limit_exceeded":
        return "ramp"
    return "rate"


def call(client, sleep=time.sleep, max_attempts=3):
    """Our own policy on top of max_retries=0, so you can see every step."""
    for attempt in range(1, max_attempts + 1):
        try:
            return client.messages.create(model=MODEL, max_tokens=16,
                                          messages=[{"role": "user", "content": "Reply with: pong"}])
        except anthropic.RateLimitError as err:
            kind = classify_429(err)
            retry_after = err.response.headers.get("retry-after")
            print(f"attempt {attempt}: 429 {kind:9} retry-after={retry_after}")
            if kind == "spend_cap":
                raise SystemExit("Monthly spend cap reached. Retrying won't help: raise the limit in the Console.")
            sleep(float(retry_after or 2 ** attempt))
    raise SystemExit("Still rate limited after retries: slow down or spread the work.")


def scenario(name):
    import fake_claude as f
    ok = f.message([f.text("pong")], input_tokens=12, output_tokens=4)
    rate = f.error(429, "rate_limit_error", "Number of request tokens has exceeded your per-minute rate limit",
                   headers={"retry-after": "2"})
    ramp = f.error(429, "rate_limit_error", "Usage increased too quickly", headers={"retry-after": "1"},
                   details={"error_code": "ramp_limit_exceeded"})
    cap = f.error(429, "rate_limit_error", "You have reached your API usage limits",
                  details={"error_code": "enforced_spend_limit_reached"})
    return {"rate-limit": [rate, ok], "ramp": [ramp, ok], "spend-cap": [cap]}[name]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("case", choices=["rate-limit", "ramp", "spend-cap"])
    ap.add_argument("--fake", action="store_true", help="always on: you can't trigger these safely on demand")
    args = ap.parse_args()
    client = make_client(True, script=scenario(args.case), max_retries=0)
    msg = call(client, sleep=lambda s: print(f"           sleeping {s:.0f}s ..."))
    print("then:", msg.content[0].text, "  stop_reason=" + msg.stop_reason)
