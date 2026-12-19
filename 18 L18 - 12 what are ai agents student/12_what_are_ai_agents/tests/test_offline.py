import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import agent_loop as al  # noqa: E402


def quiet(*a, **k):
    pass


def test_finishes_in_three_calls():
    c = al.fake_client()
    answer = al.run_agent(c, log=quiet)
    assert "A1001" in answer and "A1002" in answer
    assert len(c._fake_recorder.requests) == 3


def test_every_tool_use_gets_one_result_in_one_turn():
    c = al.fake_client()
    al.run_agent(c, log=quiet)
    second = c._fake_recorder.requests[1]["messages"]
    assert [m["role"] for m in second] == ["user", "assistant", "user"]
    ids = [b["tool_use_id"] for b in second[2]["content"]]
    assert ids == ["toolu_1", "toolu_2"]


def test_thinking_block_is_passed_back_unchanged():
    c = al.fake_client()
    al.run_agent(c, log=quiet)
    assistant = c._fake_recorder.requests[1]["messages"][1]["content"]
    assert assistant[0]["type"] == "thinking"


def test_cap_gives_honest_partial():
    c = al.fake_client()
    answer = al.run_agent(c, max_steps=2, log=quiet)
    assert answer.startswith("I stopped after 2 steps") and "get_order" in answer
    assert len(c._fake_recorder.requests) == 2


def test_bad_tool_input_is_error_not_crash():
    out, is_error = al.run_tool("get_order", {"order_id": "ZZZ"})
    assert is_error and "Unknown" in out
