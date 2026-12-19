"""Offline checks (no key, no network): real SDK + mocked transport."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import classify_demo  # noqa: E402
import fake_claude as f  # noqa: E402
import hello_messages  # noqa: E402
import tokens_demo  # noqa: E402
from common import MODEL, PRICES, cost_usd, default_script, text_of  # noqa: E402


def client():
    return f.fake_client(default_script())


def test_hello_skips_thinking_block():
    msg = hello_messages.ask(client())
    assert [b.type for b in msg.content] == ["thinking", "text"]
    assert text_of(msg).startswith("An API is a contract")


def test_request_shape():
    c = client()
    hello_messages.ask(c)
    req = c._fake_recorder.requests[0]
    assert req["model"] == "claude-haiku-5-5" and req["max_tokens"] == 1024
    assert req["messages"] == [{"role": "user", "content": hello_messages.PROMPT}]
    assert "temperature" not in req          # sampling params are a 400 on Claude 5.x


def test_output_costs_more_than_input_on_every_model():
    for m, p in PRICES.items():
        assert p["output"] == pytest.approx(5 * p["input"]), m


def test_cost_math():
    class U:
        input_tokens, output_tokens = 1_000_000, 1_000_000
    assert cost_usd("claude-haiku-5-5", U) == pytest.approx(0.60)
    assert cost_usd("claude-sonnet-5-5", U) == pytest.approx(12.00)


def test_count_tokens_endpoint():
    c = client()
    assert tokens_demo.count(c, "hello world") >= 1
    assert c._fake_recorder.paths[0].endswith("/v1/messages/count_tokens")


def test_classifier_disables_thinking_and_caps_output():
    c = client()
    label, msg = classify_demo.classify(c, classify_demo.TICKETS[0])
    req = c._fake_recorder.requests[0]
    assert req["thinking"] == {"type": "disabled"} and req["max_tokens"] == 10
    assert label in classify_demo.LABELS


def test_classifier_falls_back_to_other():
    c = f.fake_client([f.message([f.text("I think it's about shipping, probably.")])])
    label, _ = classify_demo.classify(c, "x")
    assert label == "other"
