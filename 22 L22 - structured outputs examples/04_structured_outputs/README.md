# Structured outputs and strict tool use: recording kit

Target runtime: **about 6 minutes (target 5:30 to 6:30)**. Udemy title: **Structured Outputs and Strict Tool Use**.

Placement in the Claude API course: New lecture for the Tool Calling section, best after "Designing Tool Schemas Claude Can Use".

## Links

- Slides (Google Slides): https://docs.google.com/presentation/d/155whJ0kOxX4QQFs9mKEC7JQa6QWhEUZluKXBR5C07to/edit?usp=drivesdk
- Script (Google Doc): https://docs.google.com/document/d/1-ScS6GaudnOwup2yp56sFuAoT778MhzC861ZVraadM4/edit?usp=drivesdk
- iMac folder: `/Users/justin/Projects/claude-course/04_structured_outputs/`

## Files

- `04_structured_outputs_slides.pptx` / `.pdf`: the deck (speaker notes carry the talk track)
- `04_structured_outputs_recording_script.docx`: script (also a Google Doc)
- Demo code (this folder; on the box it lives in `code/`), `requirements.txt` pins `anthropic==2.12.0`; `tests/` run offline with a mocked API
- `quiz.md`: three Udemy quiz questions

## Demo

On camera: about 3 minutes of code and demo, on top of 3 minutes of slides.

1. json_schema_demo.py: TICKET_SCHEMA (additionalProperties: False, enums) and the stop_reason check; run it (60 s).
2. pydantic_parse_demo.py: the Ticket model, output_format=Ticket, parsed_output; run it (60 s).
3. strict_tool_demo.py: strict: True, the comment about tool_choice, create_ticket(**call.input); run it (60 s).

**Setup (off camera)**

```bash
cd /Users/justin/Projects/claude-course/04_structured_outputs
source ../.venv/bin/activate
pip install -r requirements.txt
# export ANTHROPIC_API_KEY off camera
```

**Raw JSON schema**

```bash
python json_schema_demo.py
```

**Pydantic + messages.parse**

```bash
python pydantic_parse_demo.py
```

**Strict tool**

```bash
python strict_tool_demo.py
```

**Offline tests (no key)**

```bash
pip install pytest && pytest -q
```

## Before you record

Have open:
- Slides deck
- Terminal in /Users/justin/Projects/claude-course/04_structured_outputs with the venv active
- Editor on pydantic_parse_demo.py and strict_tool_demo.py

Blur or keep off screen:
- Your API key anywhere it appears (terminal, editor, .env, Claude Console). Export it off camera before you start.
- The terminal prompt if it shows your full name, email, or machine name (set PS1 short, or blur).
- Claude Console pages: org name, billing, usage graphs, other keys. Prefer not to open the Console on camera.
- Browser bookmarks bar, other tabs, notifications (turn on Do Not Disturb).

Also:
- Sample emails are fictional (example.com/example.org addresses); nothing to blur in the output.

Time: 5 minutes setup, about 6 minutes recording, plus one dry run.

## Exercise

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


## Cross-course placement

| Course | Placement |
|---|---|
| 5117770 ChatGPT content | Optional copy in Section 6 (developer section), after "Build a Research Assistant with Tool Use". |
| 7447543 Gemini API | Section 4, right after "Function calling with Gemini (Claude field-name mapper)" (the slot planned for the "Structured outputs with JSON Schema" Short). |
| 5459964 OpenAI & Gemini | Section 8 (AI Agents), after "Claude field names -> OpenAI Responses tools (mapper)"; or Section 2 after "Controlling output formats with Exemplars". |
| 7448509 Agentic DevSecOps | Section 6, after "Tests before code: the agent loop with a failing test". |
| 7448521 Gemini creative | N/A. |

## Docs checked (21 November 2026)

- https://platform.claude.com/docs/en/build-with-claude/structured-outputs
- https://platform.claude.com/docs/en/agents-and-tools/tool-use/strict-tool-use
- https://platform.claude.com/docs/en/build-with-claude/thinking (forced tool use limits)

## Notes and differences from the plan

- Python helper: client.messages.parse() takes the Pydantic model as output_format=... (not output_config). The SDK converts it to output_config.format. TypeScript instead passes output_config: {format: zodOutputFormat(...)}.
- Forced tool use (tool_choice type "tool" or "any") returns 400 on Opus 5.5, Sonnet 5.5, Fable 5.2/5.1 and Mythos. The strict-tool demo leaves tool_choice on auto, as the docs recommend.
- Schema limits: 20 strict tools, 24 optional parameters and 16 union-type parameters per request; enum capitalization is not guaranteed.

Do not upload to Udemy until Justin approves the edited preview. Never submit the course for review.
