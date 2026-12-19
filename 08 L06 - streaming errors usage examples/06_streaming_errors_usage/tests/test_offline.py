"""Offline checks (no key, no network): real SDK + mocked transport."""
import io
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import call_logger  # noqa: E402
import errors_demo  # noqa: E402
import fake_claude as f  # noqa: E402
from common import MODEL, cost_usd, default_script  # noqa: E402
from stream_demo import stream_answer  # noqa: E402


def test_stream_collects_text_and_usage():
    c = f.fake_client(default_script())
    buf = io.StringIO()
    msg, ttft, total = stream_answer(c, out=lambda s, end="", flush=False: buf.write(s))
    assert buf.getvalue().startswith("- Users see words")
    assert msg.stop_reason == "end_turn" and msg.usage.output_tokens == 58
    assert c._fake_recorder.requests[0]["stream"] is True
    assert ttft <= total


@pytest.mark.parametrize("case,expect", [("ok", "OK"), ("bad-model", "404"),
                                         ("rate-limit", "429"), ("overloaded", "529"),
                                         ("timeout", "TIMEOUT")])
def test_error_cases_are_handled(case, expect):
    assert errors_demo.run(case, fake=True).startswith(expect)


def test_cost_math_haiku():
    usage = {"input_tokens": 50_000, "output_tokens": 50_000}
    assert cost_usd("claude-haiku-5-5", usage) == pytest.approx(0.03)  # 50k*$0.10/M + 50k*$0.50/M


def test_cost_long_prompt_tier():
    usage = {"input_tokens": 200_000, "output_tokens": 0}
    assert cost_usd("claude-haiku-5-5", usage) == pytest.approx(0.10)  # 200k * $0.50/M


def test_logger_writes_no_secrets(tmp_path):
    c = f.fake_client(default_script())
    log = tmp_path / "calls.jsonl"
    _, row = call_logger.logged_create(c, log_path=str(log), model=MODEL, max_tokens=50,
                                       messages=[{"role": "user", "content": "secret question text"}])
    line = log.read_text()
    assert "secret question text" not in line and f.DUMMY_KEY not in line
    assert row["output_tokens"] == 58 and row["estimated_input_tokens"] > 0
    assert call_logger.report(str(log))["calls"] == 1
