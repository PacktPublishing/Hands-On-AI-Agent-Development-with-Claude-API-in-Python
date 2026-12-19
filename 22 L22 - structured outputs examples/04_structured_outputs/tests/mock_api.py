"""Offline stand-in for the Claude API, used only by the tests.

Builds a real anthropic.Anthropic client whose HTTP transport is an
httpx.MockTransport, so the official SDK serializes each request exactly as
it would for the live API. The tests then inspect the JSON bodies.
No network. No real key.
"""
from __future__ import annotations

import json

import anthropic
import httpx2 as httpx  # anthropic 2.x ships its HTTP client as httpx2


class Recorder:
    def __init__(self, responses):
        self.responses = list(responses)
        self.requests = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content) if request.content else None
        self.requests.append({"method": request.method, "path": request.url.path, "body": body,
                              "headers": dict(request.headers)})
        if not self.responses:
            raise AssertionError("unexpected extra request to " + request.url.path)
        payload = self.responses.pop(0)
        return httpx.Response(200, json=payload)


def make_client(responses):
    rec = Recorder(responses)
    client = anthropic.Anthropic(
        api_key="test-key-not-real",
        http_client=httpx.Client(transport=httpx.MockTransport(rec)),
        max_retries=0,
    )
    return client, rec


def message(content, *, stop_reason="end_turn", usage=None, model="claude-haiku-5-5"):
    u = {"input_tokens": 10, "output_tokens": 20}
    u.update(usage or {})
    return {
        "id": "msg_test",
        "type": "message",
        "role": "assistant",
        "model": model,
        "content": content,
        "stop_reason": stop_reason,
        "stop_sequence": None,
        "usage": u,
    }
