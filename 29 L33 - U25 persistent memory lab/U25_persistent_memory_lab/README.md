# U25 Lab: What persistent memory is (and is not)

Code-along files and test harness for **U25: What persistent memory is (and is not)** (Insert 2, immediately after U24). Suggested Udemy title: **What persistent memory is (and is not)**.

U24 showed that compaction is lossy, not memory. This lecture sorts five ideas people casually call memory: conversation history, retrieved snippets, persistent app memory, the prompt cache, and the context window. The test is one sentence: **if the process dies, only what you persisted remains.**

The required demo restarts Python without a store and shows that a preference spoken only in chat is gone. This lab does not write a store. Writes are U26.

## Files
| File | What it is |
|---|---|
| `u25_memory.py` | Helpers, the restart-without-store CLI, and the **exercise starter**: three TODOs (`classify`, `survives_restart`, and `preferences_after_restart`). |
| `scenarios.jsonl` | Six records: one for each of the five buckets, plus a compacted-summary trap that is still conversation history. |
| `expected_classifications.json` | The answer key for those six records (bucket and whether it survives a restart). |
| `NOTES.md` | The five-row matching quiz (plus the compacted-history watch-out). |
| `test_u25_memory.py` | The test harness. 7 lecture checks and 10 exercise checks. |

## Setup
Python 3.10+. Everything runs offline with the standard library plus `pytest`.
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```
No API key. There is no live Claude call in this lab.

## Run
```bash
python u25_memory.py demo
python u25_memory.py classify scenarios.jsonl
pytest test_u25_memory.py -v
```
Out of the box the demo prints two sessions (the preference is kept in Session 1 and gone in Session 2), the 7 lecture checks pass, and **9 of the 10 exercise checks fail**. Those failures are the exercise. The starter leaves every scenario unclassified, treats nothing as persistent, and still reads preferences out of history after a restart. (The check that a populated store is returned already passes, because the starter copies the store and then incorrectly adds history on top.)

## Exercise
1. **`classify(record)`**: return exactly one bucket string: `conversation_history`, `retrieved_snippets`, `persistent_app_memory`, `prompt_cache`, or `context_window`. A compacted summary placed back into the `messages` array is still `conversation_history`, not memory.
2. **`survives_restart(bucket)`**: return `True` only for `persistent_app_memory`. The other four do not outlive a process exit with no store.
3. **`preferences_after_restart(history, store)`**: return only what is in the store. If `store` is `None` or empty, return `{}`. Do not read `history`. That list belonged to a process that already died.

Done when `pytest test_u25_memory.py -v` shows all 17 tests passed and your classifications match `expected_classifications.json`. No network needed.

The full instructions are in the **U25 Exercise** sheet (the matching quiz). The answer guide and the solution zip are separate resources, so try the quiz first.

## The five buckets
| Bucket | One sentence | Survives a restart with no store? |
|---|---|---|
| `conversation_history` | The `messages` array you resend on every call. If it only lives in this process, it dies with the process. | No |
| `retrieved_snippets` | Chunks you fetched from a corpus and inserted into this turn's prompt. Retrieving is not remembering a preference. | No |
| `persistent_app_memory` | Facts your application stored and can reload in a new process (a file, a database, or the client-side memory tool whose `/memories` files you execute). | Yes |
| `prompt_cache` | A cost and latency optimization: the API reuses an exact prompt prefix for a short TTL (default 5 minutes; optional 1-hour cache). Cached tokens still count toward the window. | No |
| `context_window` | The model's token budget for one request (input plus output). A capacity limit, not a store. | No |
