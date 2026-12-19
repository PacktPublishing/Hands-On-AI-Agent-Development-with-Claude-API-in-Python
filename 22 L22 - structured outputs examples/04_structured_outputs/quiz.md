# Quiz: Structured outputs and strict tool use

**Q1. Which request field makes Claude's whole reply match a JSON schema?**

- (correct) output_config.format with type "json_schema"
- tools[].strict = true
- response_format = "json"
- A system prompt that says "reply in JSON"

Explanation: JSON outputs use output_config.format. strict: true is for tool inputs; prompts alone don't guarantee valid JSON.

**Q2. Your raw JSON schema has "minimum": 1 on an integer field. What happens?**

- (correct) The API rejects it with a 400, because numeric constraints aren't supported. The SDK helpers move such constraints into the description and check them locally.
- Claude always returns a value of 1 or more.
- The constraint is silently ignored by the API.
- The request is billed at a higher rate.

Explanation: minimum, maximum, minLength and maxLength are on the not-supported list. Unsupported features return a 400 with details.

**Q3. With structured outputs on, when can the response still fail to match your schema?**

- (correct) When stop_reason is "refusal" or "max_tokens".
- Only when the schema has more than 5 fields.
- Never, the output is always valid.
- When you use claude-haiku-5-5.

Explanation: A safety refusal takes precedence over the schema, and max_tokens can cut the JSON off. Check stop_reason before you trust the result.
