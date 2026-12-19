"""Demo 3: log every call (model, tokens, cost, latency) without logging secrets or prompts."""
import argparse
import json
import os
import time
from datetime import datetime, timezone

from common import MODEL, cost_usd, make_client

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs", "calls.jsonl")


def logged_create(client, log_path: str = LOG, **kwargs):
    """messages.create + one JSON line per call. Never logs the key or message text."""
    pre = client.messages.count_tokens(model=kwargs["model"], messages=kwargs["messages"],
                                       **({"system": kwargs["system"]} if "system" in kwargs else {}))
    start = time.perf_counter()
    msg = client.messages.create(**kwargs)
    row = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "request_id": getattr(msg, "_request_id", None),
        "model": msg.model,
        "estimated_input_tokens": pre.input_tokens,
        "input_tokens": msg.usage.input_tokens,
        "output_tokens": msg.usage.output_tokens,
        "stop_reason": msg.stop_reason,
        "latency_s": round(time.perf_counter() - start, 3),
        "cost_usd": round(cost_usd(kwargs["model"], msg.usage), 8),
    }
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    with open(log_path, "a") as fh:
        fh.write(json.dumps(row) + "\n")
    return msg, row


def report(log_path: str = LOG) -> dict:
    rows = [json.loads(line) for line in open(log_path)] if os.path.exists(log_path) else []
    return {"calls": len(rows),
            "input_tokens": sum(r["input_tokens"] for r in rows),
            "output_tokens": sum(r["output_tokens"] for r in rows),
            "cost_usd": round(sum(r["cost_usd"] for r in rows), 6),
            "max_tokens_hits": sum(r["stop_reason"] == "max_tokens" for r in rows)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "report"], nargs="?", default="run")
    ap.add_argument("--fake", action="store_true")
    args = ap.parse_args()
    if args.cmd == "run":
        client = make_client(args.fake)
        for q in ["Name one use for embeddings.", "What does stop_reason max_tokens mean?",
                  "Give me a one-line haiku about logs."]:
            _, row = logged_create(client, model=MODEL, max_tokens=120,
                                   messages=[{"role": "user", "content": q}])
            print(json.dumps(row))
    print(json.dumps(report(), indent=2))
