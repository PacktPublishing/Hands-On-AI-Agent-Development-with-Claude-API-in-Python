"""Offline stand-in for the Claude API, for dry runs and tests.

It plugs a mock HTTP transport into the REAL anthropic SDK (2.12.0), so the
SDK builds and parses requests exactly as it would live. No network, no key.
The dummy key below is not a real credential.
"""
from __future__ import annotations

import json
from typing import Callable, Iterable

import anthropic
import httpx2

DUMMY_KEY = "offline-dummy-not-a-real-key"


def message(content: list[dict], stop_reason: str = "end_turn", *, model: str = "claude-haiku-5-5",
            input_tokens: int = 120, output_tokens: int = 40, cache_write: int = 0, cache_read: int = 0,
            msg_id: str = "msg_fake") -> dict:
    """Build a Messages API response body."""
    return {
        "id": msg_id, "type": "message", "role": "assistant", "model": model,
        "content": content, "stop_reason": stop_reason, "stop_sequence": None,
        "usage": {"input_tokens": input_tokens, "output_tokens": output_tokens,
                  "cache_creation_input_tokens": cache_write, "cache_read_input_tokens": cache_read},
    }


def text(t: str) -> dict:
    return {"type": "text", "text": t}


def thinking(summary: str = "") -> dict:
    """A thinking block. On Claude 5.x models display defaults to "omitted", so the text is empty."""
    return {"type": "thinking", "thinking": summary, "signature": "fake-signature"}


def tool_use(tid: str, name: str, inp: dict) -> dict:
    return {"type": "tool_use", "id": tid, "name": name, "input": inp}


def error(status: int, etype: str, msg: str, headers: dict | None = None, details: dict | None = None) -> dict:
    body = {"__status__": status, "type": "error", "error": {"type": etype, "message": msg}}
    if details:
        body["error"]["details"] = details
    if headers:
        body["__headers__"] = headers
    return body


def with_headers(body: dict, headers: dict) -> dict:
    """Attach response headers (e.g. anthropic-ratelimit-*) to a scripted response."""
    return dict(body, __headers__=headers)


def timeout() -> dict:
    """Simulate the request timing out."""
    return {"__timeout__": True}


def _sse(body: dict) -> bytes:
    """Turn a full message body into the server-sent events the API streams."""
    def ev(name, data):
        return f"event: {name}\ndata: {json.dumps(data)}\n\n"
    start = dict(body, content=[], stop_reason=None)
    start["usage"] = dict(body["usage"], output_tokens=1)
    out = [ev("message_start", {"type": "message_start", "message": start})]
    for i, block in enumerate(body["content"]):
        if block["type"] == "text":
            out.append(ev("content_block_start", {"type": "content_block_start", "index": i,
                                                  "content_block": {"type": "text", "text": ""}}))
            words = block["text"].split(" ")
            for j, w in enumerate(words):
                chunk = w if j == 0 else " " + w
                out.append(ev("content_block_delta", {"type": "content_block_delta", "index": i,
                                                      "delta": {"type": "text_delta", "text": chunk}}))
        elif block["type"] == "tool_use":
            out.append(ev("content_block_start", {"type": "content_block_start", "index": i,
                                                  "content_block": dict(block, input={})}))
            out.append(ev("content_block_delta", {"type": "content_block_delta", "index": i,
                                                  "delta": {"type": "input_json_delta",
                                                            "partial_json": json.dumps(block["input"])}}))
        out.append(ev("content_block_stop", {"type": "content_block_stop", "index": i}))
    out.append(ev("message_delta", {"type": "message_delta",
                                    "delta": {"stop_reason": body["stop_reason"], "stop_sequence": None},
                                    "usage": {"output_tokens": body["usage"]["output_tokens"]}}))
    out.append(ev("message_stop", {"type": "message_stop"}))
    return "".join(out).encode()


class Recorder:
    """Keeps every request the SDK sent, so tests can inspect them."""
    def __init__(self):
        self.requests: list[dict] = []
        self.paths: list[str] = []


def fake_client(script: Callable[[dict, int], dict] | Iterable[dict], recorder: Recorder | None = None,
                **client_kwargs) -> anthropic.Anthropic:
    """Return a real anthropic.Anthropic client wired to a scripted fake server.

    script: a list of response bodies (served in order), or a function
            (request_json, call_number) -> response body.
    """
    rec = recorder or Recorder()
    queue = None if callable(script) else list(script)
    n = {"i": 0}

    def handler(request: httpx2.Request) -> httpx2.Response:
        payload = json.loads(request.content or b"{}")
        rec.requests.append(payload)
        rec.paths.append(request.url.path)
        n["i"] += 1
        if request.url.path.endswith("/count_tokens"):
            words = len(json.dumps(payload.get("messages", [])) + json.dumps(payload.get("system", ""))) // 4
            return httpx2.Response(200, json={"input_tokens": max(words, 1)})
        body = script(payload, n["i"]) if queue is None else queue.pop(0)
        if body.get("__timeout__"):
            raise httpx2.ReadTimeout("simulated timeout", request=request)
        body = dict(body)
        headers = {"request-id": f"req_fake_{n['i']:03d}", **body.pop("__headers__", {})}
        if "__status__" in body:
            status = body.pop("__status__")
            return httpx2.Response(status, json=body, headers=headers)
        if payload.get("stream"):
            return httpx2.Response(200, content=_sse(body), headers={"content-type": "text/event-stream", **headers})
        return httpx2.Response(200, json=body, headers=headers)

    client_kwargs.setdefault("max_retries", 0)
    client = anthropic.Anthropic(api_key=DUMMY_KEY, http_client=httpx2.Client(transport=httpx2.MockTransport(handler)),
                                 **client_kwargs)
    client._fake_recorder = rec  # type: ignore[attr-defined]
    return client
