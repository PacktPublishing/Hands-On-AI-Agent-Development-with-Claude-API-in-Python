"""Offline checks (no key, no network): real SDK + mocked transport."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import backoff_demo  # noqa: E402
import headers_demo  # noqa: E402
import throughput  # noqa: E402
from common import HAIKU_55_TIERS, make_client  # noqa: E402


def test_headers_are_read():
    msg, limits, req_id = headers_demo.call_with_headers(make_client(True))
    assert limits["anthropic-ratelimit-requests-limit"] == "4000"
    assert req_id.startswith("req_") and msg.content[0].text == "pong"


def test_rate_limit_waits_retry_after_then_succeeds():
    slept = []
    c = make_client(True, script=backoff_demo.scenario("rate-limit"), max_retries=0)
    msg = backoff_demo.call(c, sleep=slept.append)
    assert slept == [2.0] and msg.content[0].text == "pong"


def test_ramp_is_recognised():
    slept = []
    c = make_client(True, script=backoff_demo.scenario("ramp"), max_retries=0)
    backoff_demo.call(c, sleep=slept.append)
    assert slept == [1.0]


def test_spend_cap_does_not_retry():
    c = make_client(True, script=backoff_demo.scenario("spend-cap"), max_retries=0)
    with pytest.raises(SystemExit, match="spend cap"):
        backoff_demo.call(c, sleep=lambda s: pytest.fail("must not sleep/retry on a spend cap"))
    assert len(c._fake_recorder.requests) == 1


def test_binding_limit_otpm_for_long_answers():
    n, which = throughput.max_requests_per_minute(HAIKU_55_TIERS["Start"], 3_000, 400)
    assert (n, which) == (666, "ITPM")
    n, which = throughput.max_requests_per_minute(HAIKU_55_TIERS["Start"], 500, 2_000)
    assert (n, which) == (200, "OTPM")


def test_cache_raises_ceiling():
    n0, _ = throughput.max_requests_per_minute(HAIKU_55_TIERS["Start"], 3_000, 100)
    n1, which = throughput.max_requests_per_minute(HAIKU_55_TIERS["Start"], 3_000, 100, cache_hit=0.8)
    assert (n0, n1, which) == (666, 3333, "ITPM")   # 5x the throughput from caching


def test_tier_table_matches_docs_snapshot():
    assert [t["monthly_cap"] for t in HAIKU_55_TIERS.values()] == [500, 1_000, 200_000]
    assert HAIKU_55_TIERS["Start"]["rpm"] == 4_000
