"""Demo 2: the errors you will actually hit, and what to do about each."""
import argparse

import anthropic

import fake_claude as f
from common import MODEL, make_client

CASES = ["ok", "bad-model", "timeout", "rate-limit", "overloaded"]


def call(client, model: str = MODEL) -> str:
    try:
        msg = client.messages.create(model=model, max_tokens=50,
                                     messages=[{"role": "user", "content": "Say hi in five words."}])
        return f"OK      stop_reason={msg.stop_reason} text={msg.content[0].text!r}"
    except anthropic.APITimeoutError:
        return "TIMEOUT the call took longer than our timeout. Retry later or raise the timeout."
    except anthropic.RateLimitError as e:
        return f"429     rate limited. SDK already retried; back off and retry. ({e.status_code})"
    except anthropic.NotFoundError as e:
        return f"404     not_found: check the model name. Don't retry. ({e.status_code})"
    except anthropic.BadRequestError as e:
        return f"400     invalid request: fix the request. Don't retry. ({e.status_code})"
    except anthropic.AuthenticationError:
        return "401     bad or missing API key. Check ANTHROPIC_API_KEY (never print it)."
    except anthropic.APIStatusError as e:  # 5xx, 529 overloaded, ...
        return f"{e.status_code}     server-side problem; the SDK retries these automatically."
    except anthropic.APIConnectionError:
        return "NETWORK could not reach the API."


def fake_for(case):
    if case == "bad-model":
        return [f.error(404, "not_found_error", "model: claude-haiku-9-9")]
    if case == "rate-limit":
        return [f.error(429, "rate_limit_error", "Number of request tokens has exceeded your rate limit")]
    if case == "overloaded":
        return [f.error(529, "overloaded_error", "Overloaded")]
    return [f.message([f.text("Hi there, nice to meet!")])]


def run(case: str, fake: bool) -> str:
    if case == "timeout":
        script = [f.timeout()] if fake else None
        client = make_client(fake, script=script, timeout=0.001, max_retries=0)  # absurdly short on purpose
        return call(client)
    if fake:
        client = make_client(True, script=fake_for(case))
    else:
        client = make_client(max_retries=3)  # default is 2; 408/409/429/5xx retried with backoff
    model = "claude-haiku-9-9" if case == "bad-model" else MODEL
    return call(client, model)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("case", choices=CASES + ["all"], nargs="?", default="all")
    ap.add_argument("--fake", action="store_true")
    args = ap.parse_args()
    for c in (CASES if args.case == "all" else [args.case]):
        if not args.fake and c in ("rate-limit", "overloaded"):
            print(f"{c:<11} (simulated only: run with --fake)")
            continue
        print(f"{c:<11} {run(c, args.fake)}")
