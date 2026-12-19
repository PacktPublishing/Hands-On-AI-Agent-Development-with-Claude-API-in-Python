"""Plan for your rate limits: reference solution."""


def binding_limit(rpm, itpm, otpm, avg_input, avg_output, cache_hit=0.0):
    counted_in = avg_input * (1 - cache_hit)
    caps = {"RPM": rpm,
            "ITPM": itpm / counted_in if counted_in else float("inf"),
            "OTPM": otpm / avg_output if avg_output else float("inf")}
    which = min(caps, key=caps.get)
    return int(caps[which]), which


def kind_of_429(body):
    code = (((body or {}).get("error") or {}).get("details") or {}).get("error_code")
    return {"enforced_spend_limit_reached": "spend_cap", "ramp_limit_exceeded": "ramp"}.get(code, "rate")


def wait_seconds(kind, retry_after, attempt):
    if kind == "spend_cap":
        return None
    if retry_after is not None:
        return float(retry_after)
    return float(min(30, 2 ** (attempt - 1)))
