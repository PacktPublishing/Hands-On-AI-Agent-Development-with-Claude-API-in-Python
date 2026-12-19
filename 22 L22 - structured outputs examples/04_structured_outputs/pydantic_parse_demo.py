"""The same extraction with a Pydantic model and client.messages.parse().

parse() turns the model into a JSON schema, sends it as
output_config.format, validates the reply, and gives you a typed object
in response.parsed_output.

Needs ANTHROPIC_API_KEY.   python pydantic_parse_demo.py
"""
from __future__ import annotations

import os
from typing import Literal

import anthropic
from pydantic import BaseModel

from tickets import EMAILS

MODEL = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")


class Ticket(BaseModel):
    customer_name: str
    category: Literal["outage", "billing", "bug", "other"]
    priority: Literal["low", "normal", "urgent"]
    people_affected: int
    summary: str


def extract(client: anthropic.Anthropic, email: str) -> Ticket:
    response = client.messages.parse(
        model=MODEL,
        max_tokens=1024,
        messages=[{"role": "user", "content": "Turn this support email into a ticket. "
                   "Use 0 for people_affected if it is not stated.\n\n" + email}],
        output_format=Ticket,
    )
    if response.stop_reason in ("refusal", "max_tokens"):
        raise RuntimeError(f"No valid ticket: stop_reason={response.stop_reason}")
    return response.parsed_output


def main(client: anthropic.Anthropic | None = None) -> int:
    client = client or anthropic.Anthropic()
    tickets = [extract(client, e) for e in EMAILS]
    for t in sorted(tickets, key=lambda t: ["urgent", "normal", "low"].index(t.priority)):
        print(f"[{t.priority:>6}] {t.category:<7} {t.customer_name:<12} "
              f"affected={t.people_affected:<3} {t.summary}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
