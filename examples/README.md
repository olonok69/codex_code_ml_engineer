# Examples for the Codex volume

Same structure as the `examples/` folders of the sibling volumes, rewritten for **Codex CLI 0.175.0**
(verified 2026-12-10). The methodology and the tool roles (CodeGraph, Serena, Playwright, graphify) stay;
the product surface changes. Every Codex claim traces to
[`../docs/research/CODEX_FINDINGS_2026-12-10.md`](../docs/research/CODEX_FINDINGS_2026-12-10.md).

Full adaptation guide: [`../docs/ai-agents-code-methodology/CODEX_ADAPTATION.md`](../docs/ai-agents-code-methodology/CODEX_ADAPTATION.md).

## Index (mapped to the course sections)

| Folder | § | Claude Code topic | Codex equivalent |
|---|---|---|---|
| [`local-models/`](./local-models/) | 01 | Model choice | `--oss --local-provider ollama|lmstudio` |
| [`agents-md/`](./agents-md/) | 02 | Two-tier `CLAUDE.md`, scoped rules | `AGENTS.md` root → cwd, nested files, `AGENTS.override.md` |
| [`permissions/`](./permissions/) | 03 | Allowlist + approvals | OS sandbox + approval policy + `prefix_rule` rules (`codex execpolicy check`) |
| [`context/`](./context/) | 05 | Context window, caching | `/status`, `/compact`, `/fork`, `/side`; automatic caching, stable prefix |
| [`mcp/`](./mcp/) | 06 | `.mcp.json` | `[mcp_servers.*]` in `config.toml`, `codex mcp add` |
| [`skills-plugins/`](./skills-plugins/) | 07 | Skills, commands, plugins | `.agents/skills/` (`$name`), plugins; the nine methodology skills + demos |
| [`subagents/`](./subagents/) | 08 | Subagents, Agent Teams | Built-in roles + TOML agents in `.codex/agents/`; no Agent Teams |
| [`hooks/`](./hooks/) | 09 | Hooks (`exit 2`) | `hooks.json`, same contract; trust per content hash |
| [`automation/`](./automation/) | 10 | `claude -p`, Actions | `codex exec --json --output-schema`, `openai/codex-action` |
| [`methodology/`](./methodology/) | 11–15 | 11-stage flow | Same flow + Codex surface; `tools/`, `s3-sync/` |
| [`codegraph/`](./codegraph/) · [`serena/`](./serena/) | 13 | MCP tools of the method | Same servers through Codex MCP |
| [`gsd/`](./gsd/) | 13 | GSD plugin | Claude Code only; plan mode + plan files in Codex |

## Live in this repo

Root `../.codex/` (config, hook, rules, subagent) and `../.agents/skills/` (`audit`, `audit-python`,
`deploy-staging`, `kg`). Demo targets: `../ex_npm/`, `../ex_app/`, `../ex_staging/`. Trust the folder first.

## What differs from Claude Code — read before copying

| Claude Code | Codex |
|---|---|
| `CLAUDE.md` + `@import` + auto-memory | `AGENTS.md` (root → cwd); no `@import`; memories off by default |
| `.claude/rules/` with paths | nested `AGENTS.md` |
| `settings.json` allow/deny | `.rules` files (`allow` / `prompt` / `forbidden`) + approval policy |
| Optional sandbox | Always-on OS sandbox; `codex exec` read-only by default |
| `/name` for a skill | `$name` (or `/skills`) |
| Hooks run once configured | Hooks run once **trusted** (`/hooks`), per content hash |
| Agent Teams | none |
| GSD | not supported |

What travels unchanged: `SKILL.md` files, the hook contract (`exit 2`), MCP servers, the 11-stage discipline,
`data/changes/` ledgers, `_diag_*.py` oracles, Playwright for the contract, Docker for the outbound gate.
