# U28 Lab: Expiry, deletion, and secret filtering

Code-along files and test harness for **U28: Expiring, deleting, and filtering memory** (Insert 2, immediately after U27). Suggested Udemy title: **Expiring, deleting, and filtering memory**.

U27 left `expires_at` on the MemoryRecord and did not filter on it. This lecture asks three follow-up questions. If `expires_at` is in the past, is the record still loaded? Can you delete a memory file so it is actually gone? And if a write would store a secret, is the file created anyway? Expiry means a past `expires_at` is not loaded — the file may still be on disk. Delete removes the file. The filter blocks the synthetic dummy token `sk-ant-dummy-not-real` from being written. The required failure case is a filter miss that would write that dummy token — `scan_for_secrets` catches it.

## Files
| File | What it is |
|---|---|
| `u28_memory.py` | The U27 store (already complete), the demo, and the **exercise starter**: three TODOs (`is_expired` plus `list_memories`, `delete_memory`, and the secret filter). |
| `filter.py` | `SecretRejected`, the dummy-token constant, and TODOs for `contains_secret` and `assert_safe_to_write`. |
| `data/synthetic_secrets/dummy.env` | Synthetic fixture. It is not a real key. Do not paste real credentials. |
| `NOTES.md` | The four-question matching quiz. |
| `test_store.py` | The test harness. 6 lecture checks and 12 exercise checks. |

## Setup
Python 3.10+. Everything runs offline with the standard library plus `pytest`.
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```
No API key. There is no live Claude call in this lab. Never paste a real credential into a memory record or into `dummy.env`.

## Run
```bash
python u28_memory.py demo
pytest test_store.py -v
```
Out of the box the 6 lecture checks pass and **all 12 exercise checks fail**. Those failures are the exercise. The starter leaves `is_expired`, `delete_memory`, and the secret filter unimplemented, so the demo will raise `NotImplementedError` until you finish them. Record the lecture demo from the **solution** folder, not this starter.

## Exercise
1. **`is_expired(record, now=None)`** and **`MemoryStore.list_memories()`**: return `True` when `expires_at` is in the past (or equal to `now`). `None` or a date in the future is not expired. `list_memories` must omit expired records. The expired file stays on disk until you delete it. `parse_utc()` is already written.
2. **`delete_memory(user_id, requested, data_root)`** (and `MemoryStore.delete`): resolve the path with `resolve_memory_path` first, return `True` if a file was removed, and return `False` if it was already missing. Do not touch another user's files.
3. **`contains_secret(text)`**, **`assert_safe_to_write(text)`**, and the call in **`write_memory`**: detect the synthetic dummy token and any `sk-ant-` token, raise `SecretRejected`, and write nothing. The fixture is `data/synthetic_secrets/dummy.env`. It is not a real key.

`write_unfiltered` and `scan_for_secrets` are already implemented so the failure-case test can catch a filter miss. Do not use `write_unfiltered` in application code.

Done when `pytest test_store.py -v` shows all 18 tests passed. No network needed.

The full instructions are in the **U28 Exercise** sheet (the matching quiz). The answer guide and the solution zip are separate resources, so try the quiz first.

## MemoryStore
| Call | Outcome |
|---|---|
| `list_memories()` when `promo.json` has `expires_at` in the past | The promo is not in the list. The file is still on disk. |
| `delete("scratch.json")` | Returns `True`. The file is gone. |
| `write("leaked.json", text containing sk-ant-dummy-not-real)` | `SecretRejected`. No file is written. |
| An unfiltered write of that dummy token | `scan_for_secrets` finds it. That is the required failure case. |
