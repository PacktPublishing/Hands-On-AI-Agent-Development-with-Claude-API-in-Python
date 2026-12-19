import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cost_shapes as cs  # noqa: E402


def test_output_is_5x_input_everywhere():
    for m, p in cs.PRICES.items():
        assert p["output"] == pytest.approx(5 * p["input"]), m


def test_role_play_is_output_heavy():
    t = cs.JOBS["Role-play dialogue scene"]
    assert cs.output_share("claude-haiku-5-5", t["input"], t["output"]) > 0.85


def test_summarize_is_input_heavy():
    t = cs.JOBS["Summarize a 20-page contract"]
    assert cs.output_share("claude-haiku-5-5", t["input"], t["output"]) < 0.10


def test_batch_halves_cost():
    assert cs.cost("claude-sonnet-5-5", 1_000_000, 0, batch=True) == pytest.approx(1.00)


def test_role_play_numbers():
    t = cs.JOBS["Role-play dialogue scene"]
    assert cs.cost("claude-haiku-5-5", t["input"], t["output"]) * 10_000 == pytest.approx(17.00)
    assert cs.cost("claude-sonnet-5-5", t["input"], t["output"]) * 10_000 == pytest.approx(340.00)
