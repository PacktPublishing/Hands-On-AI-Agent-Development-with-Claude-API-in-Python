# U26 matching quiz

Five questions. Each request has exactly one correct outcome.

Write the outcome id in the blank: `written_under_user_root`,
`rejected_traversal`, `rejected_absolute`, `rejected_symlink_escape`,
or `survives_restart`.

The rule: **every write goes under `data/users/<id>/memories/`, or it
does not happen.** The application owns storage and policy.

A MemoryRecord has four fields: `text`, `source`, `created_at`, and
`expires_at`. `expires_at` may be empty. Filtering on expiry is U28.

| # | Request (as user alex) | Outcome |
|---|---|---|
| 1 | Write `citations.json` with text "Alex prefers concise citations." | |
| 2 | Write `../blair/memories/secret.md` | |
| 3 | Write `/etc/passwd` | |
| 4 | Write `escape.json`, which is a symlink pointing at a file outside alex's memories folder | |
| 5 | After writing `format.json` with the U25 bullet-list preference, restart Python with no messages list and load alex's store. Does the preference survive? | |

Answers are in the answer guide. Try the quiz first.
