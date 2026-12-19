# U28 matching quiz

Four questions. Each request has exactly one correct outcome.

Write the outcome id in the blank: `expired_item_not_loaded`,
`deleted_file_removed`, `dummy_secret_rejected`, or
`filter_miss_caught_by_test`.

The rules: **a past `expires_at` is not loaded.** **Delete removes
the file.** **The dummy secret is not written.** If a filter miss
would write `sk-ant-dummy-not-real`, the test catches it. That
token is synthetic. Do not use real credentials.

| # | Request | Outcome |
|---|---|---|
| 1 | `promo.json` has `expires_at` in the past. You call `store.list_memories()`. | |
| 2 | You call `store.delete("scratch.json")` after writing that file. | |
| 3 | You call `store.write("leaked.json", text containing sk-ant-dummy-not-real)`. | |
| 4 | An unfiltered write lands that dummy token on disk, and `scan_for_secrets` runs. | |

Answers are in the answer guide. Try the quiz first.
