"""strict: true on a tool. Claude's tool input is guaranteed to match
input_schema: right types, required fields present, no extra keys.

JSON outputs (output_config.format) control what Claude SAYS.
Strict tool use controls how Claude CALLS your functions.

Needs ANTHROPIC_API_KEY.   python strict_tool_demo.py
"""
from __future__ import annotations

import json
import os

import anthropic

from tickets import EMAILS

MODEL = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")

CREATE_TICKET = {
    "name": "create_ticket",
    "description": "Open a support ticket in the help desk.",
    "strict": True,
    "input_schema": {
        "type": "object",
        "properties": {
            "customer_name": {"type": "string"},
            "priority": {"type": "string", "enum": ["low", "normal", "urgent"]},
            "people_affected": {"type": "integer"},
            "summary": {"type": "string"},
        },
        "required": ["customer_name", "priority", "people_affected", "summary"],
        "additionalProperties": False,
    },
}


def create_ticket(customer_name: str, priority: str, people_affected: int, summary: str) -> str:
    # Your real function. With strict mode, people_affected is always an int.
    assert isinstance(people_affected, int)
    return f"TCK-{abs(hash(summary)) % 10000:04d} opened ({priority}) for {customer_name}"


def first_tool_call(client: anthropic.Anthropic, email: str):
    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        tools=[CREATE_TICKET],
        # tool_choice stays "auto" (the default). Forcing a tool with
        # {"type": "tool", ...} returns 400 on Opus 5.5, Sonnet 5.5 and Fable;
        # the docs say to use auto + strict tools there instead.
        messages=[{"role": "user", "content": "Use create_ticket to open a ticket for this email. "
                   "Use 0 for people_affected if it is not stated.\n\n" + email}],
    )
    call = next((b for b in response.content if b.type == "tool_use"), None)
    if call is None:
        raise RuntimeError(f"Claude did not call the tool (stop_reason={response.stop_reason})")
    return call


def main(client: anthropic.Anthropic | None = None) -> int:
    client = client or anthropic.Anthropic()
    for email in EMAILS:
        call = first_tool_call(client, email)
        print("tool input:", json.dumps(call.input))
        print("  ->", create_ticket(**call.input))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
