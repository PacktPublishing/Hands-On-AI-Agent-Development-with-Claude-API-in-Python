"""Offline checks for examples/. Run: pytest -q  (no API key, no network)."""
import importlib.util
import json
import os
import sys

import pytest

HERE = os.path.dirname(__file__)
ROOT = os.path.dirname(HERE)
EX = os.path.join(ROOT, "examples")
sys.path[:0] = [HERE, ROOT, EX]

from mock_api import make_client, message  # noqa: E402

SAMPLE = json.load(open(os.path.join(EX, "sample_response.json"), encoding="utf-8"))


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace(".py", ""), os.path.join(EX, name))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_01_basic_request_shape(capsys):
    ex = load("01_basic_search.py")
    client, rec = make_client([message(SAMPLE["content"])])
    assert ex.main(["What", "is", "new?"], client) == 0
    body = rec.requests[0]["body"]
    assert body["model"] == "claude-haiku-5-5"
    assert body["tools"] == [{"type": "web_search_20250305", "name": "web_search", "max_uses": 3}]
    assert body["messages"] == [{"role": "user", "content": "What is new?"}]
    out = capsys.readouterr().out
    assert "[searched] Claude web search tool pricing max_uses" in out


def test_02_allowlist_and_blocklist():
    ex = load("02_domain_allowlist.py")
    client, rec = make_client([message(SAMPLE["content"]), message(SAMPLE["content"])])
    ex.main([], client)
    ex.main(["--blocked"], client)
    allow, block = (r["body"]["tools"][0] for r in rec.requests)
    assert allow["allowed_domains"] == ["platform.claude.com"] and "blocked_domains" not in allow
    assert block["blocked_domains"] == ["reddit.com"] and "allowed_domains" not in block


def test_02_rejects_both_lists_and_schemes():
    ex = load("02_domain_allowlist.py")
    with pytest.raises(ValueError):
        ex.web_search_tool(allowed=["a.com"], blocked=["b.com"])
    with pytest.raises(ValueError):
        ex.web_search_tool(allowed=["https://a.com"])


def test_03_offline_prints_numbered_sources(capsys):
    ex = load("03_citations.py")
    assert ex.main(["--offline"]) == 0
    out = capsys.readouterr().out
    assert "costs.[1]" in out and "request.[2][1]" in out
    assert out.count("  [1] ") == 1 and out.count("  [2] ") == 1


def test_04_max_uses_error_and_pause_turn(capsys):
    ex = load("04_max_uses_and_errors.py")
    err_block = {"type": "web_search_tool_result", "tool_use_id": "srvtoolu_02",
                 "content": {"type": "web_search_tool_result_error", "error_code": "max_uses_exceeded"}}
    paused = message(SAMPLE["content"][:3], stop_reason="pause_turn")
    final = message(SAMPLE["content"] + [err_block], usage={"server_tool_use": {"web_search_requests": 1}})
    client, rec = make_client([paused, final])
    assert ex.main([], client) == 0
    assert rec.requests[0]["body"]["tools"][0]["max_uses"] == 1
    resent = rec.requests[1]["body"]["messages"][-1]
    assert resent["role"] == "assistant"
    assert resent["content"][2]["content"][0]["encrypted_content"].startswith("EqgfC")
    out = capsys.readouterr().out
    assert "web_search_requests: 1" in out and "max_uses_exceeded" in out


def test_no_key_in_sources():
    for dirpath, _, files in os.walk(ROOT):
        for f in files:
            if f.endswith((".py", ".md", ".txt", ".json")):
                assert ("sk-" + "ant-") not in open(os.path.join(dirpath, f), encoding="utf-8").read()
