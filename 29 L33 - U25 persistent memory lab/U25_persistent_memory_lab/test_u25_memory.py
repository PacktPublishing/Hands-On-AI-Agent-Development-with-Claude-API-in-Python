"""Test harness for U25: What persistent memory is (and is not).

Lecture checks pass out of the box (the restart-without-store demo,
helpers, the scenarios file, the CLI). Exercise checks fail until you
finish the three TODOs in u25_memory.py: classify(),
survives_restart(), and preferences_after_restart().

Run from this folder (no network, no API key):

    pytest test_u25_memory.py -v
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import u25_memory as u25

ROOT = Path(__file__).resolve().parent
SCENARIOS = ROOT / "scenarios.jsonl"
EXPECTED = ROOT / "expected_classifications.json"

REQUIRED_IDS = [
    "history_in_messages",
    "retrieved_policy_chunks",
    "saved_preference_file",
    "cache_control_prefix",
    "token_budget",
    "compacted_summary",
]


def scenarios_by_id():
    return {s["id"]: s for s in u25.load_scenarios(SCENARIOS)}


class TestLecture:
    """What the lecture provides. These pass in the starter too."""

    def test_scenarios_cover_all_five_buckets_and_the_trap(self):
        records = u25.load_scenarios(SCENARIOS)
        ids = [r["id"] for r in records]
        assert ids == REQUIRED_IDS
        expected = json.loads(EXPECTED.read_text())
        buckets = {row["bucket"] for row in expected if row["id"] != "compacted_summary"}
        assert buckets == set(u25.BUCKETS)
        compact = next(row for row in expected if row["id"] == "compacted_summary")
        assert compact["bucket"] == u25.CONVERSATION_HISTORY

    def test_load_scenarios_returns_six_records(self):
        assert len(u25.load_scenarios(SCENARIOS)) == 6

    def test_bucket_constants_are_the_five_names(self):
        assert u25.BUCKETS == (
            "conversation_history",
            "retrieved_snippets",
            "persistent_app_memory",
            "prompt_cache",
            "context_window",
        )

    def test_in_session_history_can_see_the_preference(self):
        messages = [
            {
                "role": "user",
                "content": "Please always format travel answers as a bullet list.",
            }
        ]
        reply = u25.mock_reply(messages, store=None)
        assert "bullet list" in reply.lower()
        assert "don't have a saved preference" not in reply.lower()

    def test_restart_without_store_forgets_the_preference(self):
        # A fresh process: empty history, no store. The earlier chat
        # is not passed in. This is the required lecture contrast.
        messages = [
            {"role": "user", "content": "How should you format travel answers?"}
        ]
        reply = u25.mock_reply(messages, store=None)
        assert reply == "I don't have a saved preference for that."

    def test_existing_store_is_visible_in_a_new_session(self):
        messages = [
            {"role": "user", "content": "How should you format travel answers?"}
        ]
        reply = u25.mock_reply(messages, store={"format": "bullet list"})
        assert reply == "Format travel answers as a bullet list."

    def test_restart_demo_cli_runs_offline_and_shows_the_contrast(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "u25_memory.py"), "demo"],
            cwd=str(ROOT),
            check=False,
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, result.stderr
        out = result.stdout
        assert "Store: none" in out
        assert "Session 1" in out
        assert "bullet list" in out.lower()
        assert "Restarting Python with no store" in out
        assert "Session 2" in out
        assert "I don't have a saved preference for that." in out
        assert "ANTHROPIC_API_KEY" not in out
        assert "sk-ant" not in out
        # The demo itself must not write a store.
        assert "wrote" not in out.lower()


class TestExercise:
    """The three TODOs. These fail in the starter and pass in the solution."""

    def test_classify_history_in_messages(self):
        rec = scenarios_by_id()["history_in_messages"]
        assert u25.classify(rec) == u25.CONVERSATION_HISTORY

    def test_classify_retrieved_snippets(self):
        rec = scenarios_by_id()["retrieved_policy_chunks"]
        assert u25.classify(rec) == u25.RETRIEVED_SNIPPETS

    def test_classify_saved_preference_is_persistent_memory(self):
        rec = scenarios_by_id()["saved_preference_file"]
        assert u25.classify(rec) == u25.PERSISTENT_APP_MEMORY

    def test_classify_prompt_cache(self):
        rec = scenarios_by_id()["cache_control_prefix"]
        assert u25.classify(rec) == u25.PROMPT_CACHE

    def test_classify_context_window(self):
        rec = scenarios_by_id()["token_budget"]
        assert u25.classify(rec) == u25.CONTEXT_WINDOW

    def test_compacted_summary_is_still_history_not_memory(self):
        rec = scenarios_by_id()["compacted_summary"]
        bucket = u25.classify(rec)
        assert bucket == u25.CONVERSATION_HISTORY
        assert bucket != u25.PERSISTENT_APP_MEMORY
        assert u25.survives_restart(bucket) is False

    def test_only_persistent_app_memory_survives_a_restart(self):
        for bucket in u25.BUCKETS:
            expected = bucket == u25.PERSISTENT_APP_MEMORY
            assert u25.survives_restart(bucket) is expected, bucket

    def test_preferences_after_restart_ignore_history_without_a_store(self):
        history = [
            {
                "role": "user",
                "content": "Please always format travel answers as a bullet list.",
            },
            {
                "role": "assistant",
                "content": "Got it. I'll format travel answers as a bullet list.",
            },
        ]
        # The tempting mistake: scan history after the process died.
        assert u25.preferences_after_restart(history, None) == {}
        assert u25.preferences_after_restart(history, {}) == {}

    def test_preferences_after_restart_return_only_the_store(self):
        history = [
            {
                "role": "user",
                "content": "Please always format travel answers as a bullet list.",
            }
        ]
        store = {"format": "bullet list", "currency": "USD"}
        got = u25.preferences_after_restart(history, store)
        assert got == store
        # History must not invent keys the store does not have.
        assert set(got) == {"format", "currency"}

    def test_classifications_match_expected(self):
        expected = json.loads(EXPECTED.read_text())
        by_id = scenarios_by_id()
        actual = []
        for row in expected:
            bucket = u25.classify(by_id[row["id"]])
            actual.append(
                {
                    "id": row["id"],
                    "bucket": bucket,
                    "survives_restart": u25.survives_restart(bucket),
                }
            )
        assert actual == expected
