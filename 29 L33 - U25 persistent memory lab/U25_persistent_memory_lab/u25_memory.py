"""U25: What persistent memory is (and is not).

Sort five ideas people casually call memory: conversation history,
retrieved snippets, persistent app memory, the prompt cache, and the
context window. Then run the restart-without-store demo: a preference
spoken only in chat is gone when the process dies.

Everything runs offline. No API key is used. This lecture does not
write a store (that is U26).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCENARIOS = ROOT / "scenarios.jsonl"

# The five buckets this lecture sorts. Use these exact strings.
CONVERSATION_HISTORY = "conversation_history"
RETRIEVED_SNIPPETS = "retrieved_snippets"
PERSISTENT_APP_MEMORY = "persistent_app_memory"
PROMPT_CACHE = "prompt_cache"
CONTEXT_WINDOW = "context_window"

BUCKETS = (
    CONVERSATION_HISTORY,
    RETRIEVED_SNIPPETS,
    PERSISTENT_APP_MEMORY,
    PROMPT_CACHE,
    CONTEXT_WINDOW,
)

# The preference used in the restart-without-store demo.
FORMAT_PREF = "bullet list"
FORMAT_PHRASE = "format travel answers as a bullet list"


def content_text(message):
    """Flatten a message's content to a lowercase string."""
    if not message:
        return ""
    content = message.get("content", "")
    if isinstance(content, str):
        return content
    parts = []
    for block in content or []:
        if isinstance(block, dict):
            parts.append(str(block.get("text") or block.get("content") or ""))
        else:
            parts.append(str(block))
    return " ".join(parts)


def extract_format_from_history(messages):
    """If this conversation mentioned a bullet-list preference, return it.

    This only looks at the current process's messages list. It is not a
    store. After a restart with no store, this must not be consulted.
    """
    for message in messages or []:
        text = content_text(message).lower()
        if "bullet list" in text:
            return {"format": FORMAT_PREF}
    return {}


def load_store(store):
    """Normalize a store argument to a dict.

    store may be None, a dict, or a path to a JSON object. A missing
    file is treated as no store. This lecture does not write stores.
    """
    if store is None:
        return {}
    if isinstance(store, dict):
        return dict(store)
    path = Path(store)
    if not path.is_file():
        return {}
    data = json.loads(path.read_text())
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return data


def mock_reply(messages, store=None):
    """Offline stand-in for a model reply. No network, no API key.

    During a live session, a preference may be visible in the current
    messages list. A store (if one already exists) is also visible.
    After a process restart with no store and empty history, the
    preference is gone.
    """
    prefs = {}
    prefs.update(load_store(store))
    prefs.update(extract_format_from_history(messages))
    last_user = ""
    for message in messages or []:
        if message.get("role") == "user":
            last_user = content_text(message)
    ask = last_user.lower()

    if "always format travel answers as a bullet list" in ask or (
        "please always" in ask and "bullet list" in ask
    ):
        return "Got it. I'll format travel answers as a bullet list."

    if "how should you format" in ask or "what format" in ask or "preferred format" in ask:
        if prefs.get("format") == FORMAT_PREF:
            return "Format travel answers as a bullet list."
        return "I don't have a saved preference for that."

    if "per-diem" in ask or "per diem" in ask:
        if prefs.get("format") == FORMAT_PREF:
            return (
                "- I don't have a figure in this offline demo.\n"
                "- Format noted in this conversation: bullet list."
            )
        return "I don't have a figure in this offline demo."

    if prefs.get("format") == FORMAT_PREF:
        return "Format travel answers as a bullet list."
    return "I don't have a saved preference for that."


def run_restart_demo(store=None):
    """Required lecture demo: a preference spoken only in chat is lost.

    Session 1 keeps history in this process (no writes). Then the
    process is restarted with no store: history is discarded and
    nothing is loaded from disk. Session 2 asks for the preference
    and it is gone. Pass a store only if you already have one; this
    lecture does not create one.
    """
    loaded = load_store(store)
    store_label = "loaded" if loaded else "none"
    lines = [
        "U25 restart-without-store demo",
        f"Store: {store_label}",
        "",
        "=== Session 1 (this process) ===",
    ]
    session1 = []
    turn1_user = "Please always format travel answers as a bullet list."
    session1.append({"role": "user", "content": turn1_user})
    turn1_asst = mock_reply(session1, store=store)
    session1.append({"role": "assistant", "content": turn1_asst})
    lines.append(f"User: {turn1_user}")
    lines.append(f"Assistant: {turn1_asst}")
    lines.append("")
    turn2_user = "What's the domestic per-diem for meals?"
    session1.append({"role": "user", "content": turn2_user})
    turn2_asst = mock_reply(session1, store=store)
    session1.append({"role": "assistant", "content": turn2_asst})
    lines.append(f"User: {turn2_user}")
    lines.append(f"Assistant: {turn2_asst}")
    lines.append("")
    lines.append("=== Restarting Python with no store ===")
    lines.append("(history discarded, no store file loaded)")
    lines.append("")
    lines.append("=== Session 2 (fresh process, store=none) ===")
    # A real restart: empty history, no store. Do not reuse session1.
    session2 = []
    turn3_user = "How should you format travel answers?"
    session2.append({"role": "user", "content": turn3_user})
    turn3_asst = mock_reply(session2, store=None)
    session2.append({"role": "assistant", "content": turn3_asst})
    lines.append(f"User: {turn3_user}")
    lines.append(f"Assistant: {turn3_asst}")
    return "\n".join(lines) + "\n"


def load_scenarios(path=None):
    """Load scenarios.jsonl. One JSON object per line."""
    path = Path(path) if path else SCENARIOS
    records = []
    for line_no, line in enumerate(path.read_text().splitlines(), start=1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{line_no}: invalid JSON ({exc})") from exc
    return records


def classify(record):
    """EXERCISE (1): return the bucket for one scenarios.jsonl record.

    Return exactly one of:
      conversation_history
      retrieved_snippets
      persistent_app_memory
      prompt_cache
      context_window

    Read record["id"] and record["text"]. A compacted summary placed
    back into the messages array is still conversation_history, not
    persistent_app_memory. Compaction is lossy, not memory (see U24).
    """
    # TODO (exercise 1). Right now every scenario is unclassified, so a
    # compacted summary is not sorted and the five-row quiz has no answers.
    return ""


def survives_restart(bucket):
    """EXERCISE (2): True only if this bucket outlives a process exit.

    The lecture test: if the process dies, only what you persisted
    remains. Of the five buckets, that is persistent_app_memory.
    Conversation history in RAM, snippets in this prompt, a prompt
    cache entry, and the context window do not survive a restart.
    """
    # TODO (exercise 2). Right now nothing is treated as persistent, so
    # a saved preference file is scored the same as a chat message.
    return False


def preferences_after_restart(history, store):
    """EXERCISE (3): return preferences that survive a process restart.

    After Python exits, the in-memory messages list is gone. Return
    only what is in the store (a dict or a JSON path). If store is
    None, missing, or empty, return {}. Do not read history: that
    list belongs to a process that already died. The history argument
    is passed so a common mistake is tempting — treating chat as
    memory.
    """
    # TODO (exercise 3). Right now a preference found only in history
    # is treated as if it had been persisted. That is the bug this
    # lecture is about.
    prefs = dict(load_store(store))
    prefs.update(extract_format_from_history(history))
    return prefs


def _format_classification(record, bucket):
    rid = record.get("id") or "?"
    mark = bucket if bucket else "(unclassified)"
    return f"{rid:<28} {mark}"


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="U25 persistent-memory lab (offline, no API key)."
    )
    parser.add_argument(
        "command",
        nargs="?",
        default="demo",
        choices=["demo", "classify"],
        help="run the restart-without-store demo (default) or classify scenarios",
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=None,
        help="optional store JSON (demo) or scenarios.jsonl (classify)",
    )
    args = parser.parse_args(argv)

    if args.command == "demo":
        sys.stdout.write(run_restart_demo(store=args.path))
        return 0

    print(f"{'id':<28} bucket")
    print("-" * 52)
    for record in load_scenarios(args.path):
        print(_format_classification(record, classify(record)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
