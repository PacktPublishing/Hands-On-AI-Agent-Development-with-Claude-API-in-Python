# U27 Lab: Restart and user isolation

Code-along files and test harness for **U27: Memory that survives restart, and stays per user** (Insert 2, immediately after U26). Suggested Udemy title: **Memory that survives restart, and stays per user**.

U26 wrote a MemoryRecord under `data/users/<id>/memories/`. This lecture asks two follow-up questions. After you quit Python, can a new process load the same application data root and still see Alex's preference? And if you load as Blair, can Blair list Alex's files? Persistence means a new process can load the same root. Isolation means Blair cannot list Alex's files. The required failure case is accidentally passing Alex's folder as `data_root` when `user_id` is blair — that load is refused, and Alex's files are not listed.

## Files
| File | What it is |
|---|---|
| `u27_memory.py` | The U26 store (already complete), `MemoryStore`, the restart demo, and the **exercise starter**: three TODOs (`looks_like_user_memories_root`, `MemoryStore.load`, and `MemoryStore.list_memories`). |
| `NOTES.md` | The five-question matching quiz. |
| `test_store.py` | The test harness. 6 lecture checks and 12 exercise checks. |

## Setup
Python 3.10+. Everything runs offline with the standard library plus `pytest`.
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```
No API key. There is no live Claude call in this lab.

## Run
```bash
python u27_memory.py demo
pytest test_store.py -v
```
Out of the box the 6 lecture checks pass and **all 12 exercise checks fail**. Those failures are the exercise. The starter leaves `looks_like_user_memories_root`, `MemoryStore.load`, and `MemoryStore.list_memories` unimplemented, so the demo will raise `NotImplementedError` until you finish them. Record the lecture demo from the **solution** folder, not this starter.

## Exercise
1. **`looks_like_user_memories_root(path)`**: return `True` if the path (after `resolve()`, following symlinks) is a per-user folder — it ends with `users/<id>` or `users/<id>/memories`, where `<id>` is a valid user id. The application data root (`data/`) must return `False`.
2. **`MemoryStore.load(user_id, data_root)`**: if `looks_like_user_memories_root(data_root)` is true, raise `DataRootRejected` and do not list any files. Otherwise return a `MemoryStore` bound to that user, whose folder is always `data_root/users/<user_id>/memories/`.
3. **`MemoryStore.list_memories()`**: return a list of `MemoryRecord` values for this user only (you can call `load_memories`). A missing folder is `[]`. Do not filter on `expires_at` — that is U28.

`MemoryStore.write` is already implemented. `write_memory`, `load_memories`, and the path helpers from U26 are already implemented.

Done when `pytest test_store.py -v` shows all 18 tests passed. No network needed.

The full instructions are in the **U27 Exercise** sheet (the matching quiz). The answer guide and the solution zip are separate resources, so try the quiz first.

## MemoryStore
| Call | Outcome |
|---|---|
| `MemoryStore.load("alex", data)` then `list_memories()` after a new process | Alex's preference is present. Persistence means a new process can load the same root. |
| `MemoryStore.load("blair", data)` then `list_memories()` | `[]`. Blair cannot list Alex's files. |
| `MemoryStore.load("blair", data/users/alex/memories)` | `DataRootRejected`. Alex's files are not listed. |
