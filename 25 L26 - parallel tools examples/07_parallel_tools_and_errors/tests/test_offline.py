"""Offline checks (no key, no network): real SDK + mocked transport."""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import agent  # noqa: E402
import fake_claude as f  # noqa: E402
import travel_tools as tt  # noqa: E402


def quiet(*a, **k):
    pass


def test_all_results_in_one_user_message():
    c = f.fake_client(agent.fake_script())
    out = agent.run_agent(c, "Paris and Tokyo?", log=quiet)
    assert out["status"] == "answered" and out["steps"] == 2
    second = c._fake_recorder.requests[1]["messages"]
    last = second[-1]
    assert last["role"] == "user"
    assert [b["type"] for b in last["content"]] == ["tool_result"] * 4
    assert [b["tool_use_id"] for b in last["content"]] == ["toolu_1", "toolu_2", "toolu_3", "toolu_4"]


def test_failure_becomes_is_error_not_crash():
    tt.FAIL.add("tokyo")
    try:
        c = f.fake_client(agent.fake_script("tokyo"))
        out = agent.run_agent(c, "Paris and Tokyo?", log=quiet)
    finally:
        tt.FAIL.clear()
    results = c._fake_recorder.requests[1]["messages"][-1]["content"]
    errs = [r for r in results if r.get("is_error")]
    assert len(errs) == 1 and "unavailable" in errs[0]["content"]
    assert "couldn't get" in out["text"]


def test_timeout_is_reported_and_parallel():
    tt.SLOW_SECONDS = 1.0
    blocks = [{"type": "tool_use", "id": "a", "name": "get_flight_status", "input": {"flight": "AF276"}},
              {"type": "tool_use", "id": "b", "name": "get_weather", "input": {"city": "Lima"}}]
    t0 = time.perf_counter()
    res = tt.run_all(blocks, timeout_s=0.2)
    assert time.perf_counter() - t0 < 0.9
    assert res[0]["is_error"] and "timed out" in res[0]["content"]
    assert res[1]["content"].startswith("Lima")


def test_unknown_tool_refused():
    r = tt.run_one({"type": "tool_use", "id": "x", "name": "delete_bookings", "input": {}})
    assert r["is_error"] and "not allowed" in r["content"]


def test_step_limit_gives_partial():
    def always_tool(req, n):
        return f.message([f.tool_use(f"t{n}", "get_weather", {"city": "Paris"})], "tool_use")
    c = f.fake_client(always_tool)
    out = agent.run_agent(c, "loop", max_steps=3, log=quiet)
    assert out["status"] == "partial" and out["steps"] == 3
