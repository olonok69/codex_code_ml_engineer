# Context window, compaction and caching in Codex (§05)

| Lever | What it does |
|---|---|
| `/status` | current model, approvals, sandbox and token usage |
| `/compact` | summarise the conversation now; `model_auto_compact_token_limit` does it automatically |
| `/recap` | summarise the conversation without compacting it |
| `/new`, `/fork`, `/side` | start clean, branch the session, or ask a side question without polluting the main thread |
| Subagents | the noise of a wide read dies in the child; only the result comes back |
| Skills | only name + description cost tokens until a skill is selected (budget 2 % of the window) |
| Nested `AGENTS.md` | directory rules load only where they apply; the combined cap is 32 KiB |
| `tool_output_token_limit` | caps how much of a tool's output enters the context |

Prompt caching on the OpenAI side is automatic: a stable prefix (system prompt, AGENTS.md, tool list) is
reused across turns. You cannot set markers; you can keep the prefix stable. Every edit to AGENTS.md or the
MCP list mid-session changes the prefix and pays full price again.

The pointer pattern for AGENTS.md: [`AGENTS.pointers-example.md`](./AGENTS.pointers-example.md).
