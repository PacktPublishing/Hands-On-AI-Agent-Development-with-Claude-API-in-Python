# Cheat sheet: API Capabilities (checked 22 Nov 2026)

| Capability | What it's for | Pick it when | In this course |
|---|---|---|---|
| Text in / out | summarize, extract, classify, write | almost always | Sections 1–3 |
| Vision + PDFs | read images, scans, charts, tables | data is in screenshots/reports | — |
| Tool use (client tools) | Claude asks, your code runs functions | Claude needs your data or actions | agents section |
| Server tools (web search) | Anthropic runs the tool | you need current information | Live Web Search |
| Structured outputs | reply matches your JSON schema | code reads the answer | Structured Outputs lecture |
| Streaming | words arrive as generated | anything user-facing | Streaming lecture |
| Thinking + effort | depth vs speed/cost (low → max) | hard problems up, bulk work down | throughout |
| Prompt caching | reuse a long prefix cheaply | same system prompt/doc repeatedly | Prompt Caching lecture |
| Message Batches | async, **50% off** | no instant answer needed | — |
| Citations | answers cite exact passages | RAG you need to trust | RAG section |

**Cost rule:** output costs **5x** input (Haiku 5.5: $0.10 in / $0.50 out per million tokens). Input-heavy jobs (summaries, RAG) are cheap per answer; output-heavy jobs (role play, long writing) are where the bill is. Thinking tokens are billed as output.

**Quiz (3 Qs)**
1. A role-play app's bill is mostly…? **Output tokens.**
2. Which feature halves the price of non-urgent requests? **Message Batches API.**
3. Which capability makes the reply match a JSON schema? **Structured outputs.**
