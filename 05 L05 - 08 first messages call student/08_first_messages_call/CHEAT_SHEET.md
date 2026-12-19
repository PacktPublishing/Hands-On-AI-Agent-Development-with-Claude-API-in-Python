# Cheat sheet: Your First Messages API Call (anthropic 2.12.0, checked 22 Nov 2026)

**The call**
```python
import anthropic
client = anthropic.Anthropic()                     # key from ANTHROPIC_API_KEY, never in code
msg = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=1024,                               # ceiling on OUTPUT tokens (thinking included)
    messages=[{"role": "user", "content": "Explain what an API is in one sentence."}],
)
text = "".join(b.text for b in msg.content if b.type == "text")   # not msg.content[0].text
```
**Read the response**
| Field | Meaning |
|---|---|
| `msg.content` | list of blocks: `thinking`, `text`, `tool_use` ... |
| `msg.stop_reason` | `end_turn` finished · `max_tokens` cut off · `tool_use` wants a tool · `refusal` |
| `msg.usage.input_tokens` / `.output_tokens` | what you're billed for (thinking counts as output) |

**Tokens and price** (USD per million tokens, list price on 22 Nov 2026)
| Model | Input | Output |
|---|---|---|
| claude-haiku-5-5 (prompts ≤100k tokens) | $0.10 | $0.50 |
| claude-sonnet-5-5 | $2 | $10 |
| claude-opus-5-5 | $4 | $20 |
| claude-fable-5-2 | $8 | $40 |
- Output costs **5x** input on every model above. `cost = (in × in_price + out × out_price) / 1,000,000`.
- Count before you send: `client.messages.count_tokens(model=..., messages=[...]).input_tokens` (free, rate-limited).
- Haiku 5.5 thinks adaptively by default. For one-word answers: `thinking={"type": "disabled"}` + a small `max_tokens`.

**Quiz (3 Qs)**
1. Which costs more per token on Claude? **Output (5x input).**
2. Why not `msg.content[0].text`? **The first block can be a thinking block.**
3. `stop_reason == "max_tokens"` means? **The reply was cut off; raise max_tokens or ask for less.**
