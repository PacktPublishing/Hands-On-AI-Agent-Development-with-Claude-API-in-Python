# U27 matching quiz

Five questions. Each request has exactly one correct outcome.

Write the outcome id in the blank: `survives_process_restart`,
`isolated_other_user`, `rejected_user_folder_as_data_root`,
`accepted_application_data_root`, or `identified_as_user_folder`.

The rules: **persistence means a new process can load the same root.**
**Blair cannot list Alex's files.** If you pass a per-user folder as
`data_root`, the load is refused.

A MemoryRecord has four fields: `text`, `source`, `created_at`, and
`expires_at`. `expires_at` may be empty. Filtering on expiry is U28.

| # | Request | Outcome |
|---|---|---|
| 1 | `MemoryStore.load("alex", data)` where `data` is the application data root | |
| 2 | You already wrote `citations.json` for alex. You quit Python, start a new process, and call `MemoryStore.load("alex", data).list_memories()`. | |
| 3 | In that new process, `MemoryStore.load("blair", data).list_memories()`. | |
| 4 | `looks_like_user_memories_root(data/users/alex/memories)` | |
| 5 | `MemoryStore.load("blair", data/users/alex/memories)` | |

Answers are in the answer guide. Try the quiz first.
