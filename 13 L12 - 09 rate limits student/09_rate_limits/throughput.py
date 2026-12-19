"""Demo 3: which limit do you hit first? RPM, input tokens/min, or output tokens/min."""
import argparse

from common import HAIKU_55_TIERS


def max_requests_per_minute(tier: dict, avg_in: int, avg_out: int, cache_hit: float = 0.0):
    """Cached input tokens don't count toward ITPM, so caching raises your effective ceiling."""
    counted_in = avg_in * (1 - cache_hit)
    caps = {"RPM": tier["rpm"],
            "ITPM": tier["itpm"] / counted_in if counted_in else float("inf"),
            "OTPM": tier["otpm"] / avg_out if avg_out else float("inf")}
    which = min(caps, key=caps.get)
    return int(caps[which]), which


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", type=int, default=3_000)
    ap.add_argument("--output", type=int, default=400)
    ap.add_argument("--cache-hit", type=float, default=0.0)
    a = ap.parse_args()
    print(f"Haiku 5.5, {a.input:,} input + {a.output:,} output tokens per request, cache hit {a.cache_hit:.0%}")
    for name, tier in HAIKU_55_TIERS.items():
        n, which = max_requests_per_minute(tier, a.input, a.output, a.cache_hit)
        print(f"  {name:6} up to {n:>6,} requests/min   (limited by {which})   spend cap ${tier['monthly_cap']:,}/month")
