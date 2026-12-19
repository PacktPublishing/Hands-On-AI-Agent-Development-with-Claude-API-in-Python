# U25 matching quiz

Five rows. Each term has exactly one correct bucket. A sixth watch-out
item sits under the table (it is still one of the five buckets).

Write the bucket id in the blank: `conversation_history`,
`retrieved_snippets`, `persistent_app_memory`, `prompt_cache`, or
`context_window`. Then mark whether it survives a process restart
with no store (yes / no).

The test: **If the process dies, only what you persisted remains.**

| # | Scenario | Bucket | Survives restart? |
|---|---|---|---|
| 1 | You resend the `messages` array on every call. A preference lives only in that list, in this Python process. | | |
| 2 | Your retriever pulls chunks from `travel_policy.md` and you insert those snippets into this turn's prompt. | | |
| 3 | Your app already wrote `{"format": "bullet list"}` to a file (or a `/memories` file your handler owns). A new process loads it. | | |
| 4 | You set `cache_control` on a stable prefix so the API can reuse it for a few minutes at the cache-read rate. | | |
| 5 | The model can see at most N tokens of input plus output in one request. | | |

Watch-out (same five buckets): You compacted a long chat into a summary and put the summary back into `messages`. Is that persistent memory? Why or why not?

Answers are in the answer guide and in `expected_classifications.json`. Try the quiz first.
