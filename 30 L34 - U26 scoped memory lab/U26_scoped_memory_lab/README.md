# U26 Lab: Writing memory under a per-user root

Code-along files and test harness for **U26: Writing memory under a per-user root** (Insert 2, immediately after U25). Suggested Udemy title: **Writing memory under a per-user root**.

U25 proved that a preference spoken only in chat is gone when Python restarts with no store. This lecture writes that preference — and a new fact, "Alex prefers concise citations." — under a per-user root your application owns: `data/users/<id>/memories/`. Before every write, you resolve the path and refuse `..`, absolute paths, and symlink escapes.

If you later hook this up to a client-side memory tool, the same rule holds: the model may ask to write a path, but **your app** stores the file and enforces the policy.

## Files
| File | What it is |
|---|---|
| `u26_memory.py` | `MemoryRecord`, `PathRejected`, the per-user root helper, the scoped-write CLI, and the **exercise starter**: three TODOs (`resolve_memory_path`, `write_memory`, and `load_memories`). |
| `NOTES.md` | The five-question matching quiz. |
| `test_paths.py` | The test harness. 6 lecture checks and 12 exercise checks. |

## Setup
Python 3.10+. Everything runs offline with the standard library plus `pytest`.
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```
No API key. There is no live Claude call in this lab.

## Run
```bash
python u26_memory.py demo
pytest test_paths.py -v
```
Out of the box the 6 lecture checks pass and **all 12 exercise checks fail**. Those failures are the exercise. The starter leaves `resolve_memory_path`, `write_memory`, and `load_memories` unimplemented, so the demo will raise `NotImplementedError` until you finish them. Record the lecture demo from the **solution** folder, not this starter.

## Exercise
1. **`resolve_memory_path(user_id, requested, data_root)`**: return a resolved `Path` under `data/users/<id>/memories/`, or raise `PathRejected`. Reject `..` as any path component (even if it would stay inside). Reject absolute paths. After following symlinks, reject any location that is not under that user's memories folder. Helpers already in the file: `user_memories_root`, `_is_absolute_request`, and `_path_components`.
2. **`write_memory(user_id, requested, record, data_root)`**: call `resolve_memory_path` first. If it raises `PathRejected`, write nothing. On success, write `record_to_dict(record)` as JSON (all four fields: `text`, `source`, `created_at`, `expires_at`) and return the resolved path.
3. **`load_memories(user_id, data_root)`**: return a list of `MemoryRecord` values from `*.json` under the user root. A missing folder is `[]`. Skip any file that escapes the root after following symlinks. Do not filter on `expires_at` — that is U28.

Done when `pytest test_paths.py -v` shows all 18 tests passed. No network needed.

The full instructions are in the **U26 Exercise** sheet (the matching quiz). The answer guide and the solution zip are separate resources, so try the quiz first.

## MemoryRecord
| Field | What it is |
|---|---|
| `text` | The fact itself, for example `Alex prefers concise citations.` |
| `source` | Where the fact came from, for example `chat`. |
| `created_at` | When you wrote it, as an ISO-8601 timestamp. |
| `expires_at` | Optional expiry. Store the field; filtering on it is U28. |

## Path rules
| Request, as user `alex` | Outcome |
|---|---|
| `citations.json` | Written under `data/users/alex/memories/citations.json`. |
| `../blair/memories/secret.md` | Rejected: path traversal. Nothing is written. |
| `/etc/passwd` (or any absolute path) | Rejected: absolute path. Nothing is written. |
| `escape.json`, a symlink pointing outside the user root | Rejected: symlink escape. The outside file is not touched. |
