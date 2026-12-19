# Exercise: Read a reply and price it

**Goes with:** Your First Messages API Call. **Time:** 10 min. **Standard library only, no API key.**

Write four small functions you'll use on every Claude call in this course:

1. `reply_text(content)`: join the text of every `"text"` block. Skip `"thinking"` blocks (Claude 5.x models think adaptively, so a reply can start with one).
2. `call_cost(usage, prices)`: dollars for one call. Prices are USD per **million** tokens.
3. `monthly_cost(calls_per_day, avg_input, avg_output, prices, days=30)`: what a feature costs per month.
4. `was_cut_off(stop_reason)`: True when the reply hit `max_tokens`.

```bash
cd exercise
python evaluate.py starter    # 8 tests, fail until you fill in the TODOs
python evaluate.py solution   # 8/8 OK
```
Prices for the tests are the Haiku 5.5 list prices on 22 Nov 2026: $0.10 input / $0.50 output per million tokens.
