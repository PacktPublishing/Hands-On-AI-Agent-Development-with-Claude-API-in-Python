"""Offline checks. Run: pytest -q  (no API key, no network)."""
import json
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

import pytest

import json_schema_demo
import pydantic_parse_demo
import strict_tool_demo
from mock_api import make_client, message

TICKETS = [
    {"customer_name": "Dana Ortiz", "category": "outage", "priority": "urgent", "people_affected": 40,
     "summary": "500 error on checkout"},
    {"customer_name": "Sam", "category": "billing", "priority": "low", "people_affected": 0,
     "summary": "Change invoice email"},
    {"customer_name": "Lee", "category": "bug", "priority": "normal", "people_affected": 0,
     "summary": "Dark mode toggle broken on Firefox"},
]


def as_text(t):
    return message([{"type": "text", "text": json.dumps(t)}])


def test_raw_schema_goes_in_output_config_format(capsys):
    client, rec = make_client([as_text(t) for t in TICKETS])
    assert json_schema_demo.main(client) == 0
    fmt = rec.requests[0]["body"]["output_config"]["format"]
    assert fmt["type"] == "json_schema"
    assert fmt["schema"]["additionalProperties"] is False
    assert '"people_affected": 40' in capsys.readouterr().out


def test_refusal_is_handled():
    client, _ = make_client([message([{"type": "text", "text": "I can't help"}], stop_reason="refusal")])
    with pytest.raises(RuntimeError):
        json_schema_demo.extract(client, "x")


def test_parse_with_pydantic_sends_schema_and_returns_typed_object(capsys):
    client, rec = make_client([as_text(t) for t in TICKETS])
    assert pydantic_parse_demo.main(client) == 0
    body = rec.requests[0]["body"]
    assert "output_format" not in body  # SDK helper converts it
    fmt = body["output_config"]["format"]
    assert fmt["type"] == "json_schema"
    assert set(fmt["schema"]["required"]) == {"customer_name", "category", "priority", "people_affected", "summary"}
    out = capsys.readouterr().out.splitlines()
    assert out[0].startswith("[urgent]")


def test_strict_tool_definition(capsys):
    calls = [message([{"type": "tool_use", "id": f"toolu_{i}", "name": "create_ticket",
                       "input": {k: t[k] for k in ("customer_name", "priority", "people_affected", "summary")}}],
                     stop_reason="tool_use") for i, t in enumerate(TICKETS)]
    client, rec = make_client(calls)
    assert strict_tool_demo.main(client) == 0
    tool = rec.requests[0]["body"]["tools"][0]
    assert tool["strict"] is True
    assert tool["input_schema"]["additionalProperties"] is False
    assert "tool_choice" not in rec.requests[0]["body"]  # forced tool use 400s on Opus/Sonnet 5.5
    assert "TCK-" in capsys.readouterr().out
