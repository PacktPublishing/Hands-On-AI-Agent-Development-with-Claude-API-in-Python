"""JSON outputs with a raw JSON schema in output_config.format.

The response's text block is valid JSON that matches the schema
(constrained decoding). Read it with json.loads.

Needs ANTHROPIC_API_KEY.   python json_schema_demo.py
"""
from __future__ import annotations

import json
import os

import anthropic

from tickets import EMAILS

MODEL = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")

TICKET_SCHEMA = {
    "type": "object",
    "properties": {
        "customer_name": {"type": "string"},
        "category": {"type": "string", "enum": ["outage", "billing", "bug", "other"]},
        "priority": {"type": "string", "enum": ["low", "normal", "urgent"]},
        "people_affected": {"type": "integer"},
        "summary": {"type": "string"},
    },
    "required": ["customer_name", "category", "priority", "people_affected", "summary"],
    "additionalProperties": False,
}


def extract(client: anthropic.Anthropic, email: str) -> dict:
    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        messages=[{"role": "user", "content": "Turn this support email into a ticket. "
                   "Use 0 for people_affected if it is not stated.\n\n" + email}],
        output_config={"format": {"type": "json_schema", "schema": TICKET_SCHEMA}},
    )
    if response.stop_reason in ("refusal", "max_tokens"):
        # The only two cases where the output may not match the schema.
        raise RuntimeError(f"No valid ticket: stop_reason={response.stop_reason}")
    text = next(b.text for b in response.content if b.type == "text")
    return json.loads(text)


def main(client: anthropic.Anthropic | None = None) -> int:
    client = client or anthropic.Anthropic()
    for email in EMAILS:
        print(json.dumps(extract(client, email), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
