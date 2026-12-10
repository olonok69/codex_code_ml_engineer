# codex_code_ml_engineer — course / workshop repo

Lean always-on memory for Codex. Detail lives in the guides and `examples/`.

## What this repo is

Material for the **Codex CLI** volume of the course (3 parts): guides, PPTX and runnable examples under
`examples/`. Not an application codebase: it demos the Codex surface (AGENTS.md, skills, hooks, rules,
subagents, MCP, `codex exec`).

## Demo surface

Project config under `.codex/` loads **only after you trust this folder** (Codex asks on the first run;
`codex exec --trust` saves it non-interactively). This `AGENTS.md` and the skills under `.agents/skills/`
load regardless.

| Piece | Path | How to try |
|---|---|---|
| Skills | `.agents/skills/audit`, `audit-python`, `deploy-staging`, `kg` | `$audit ex_npm` · `$audit-python ex_app` · `$deploy-staging ex_staging` |
| Hook | `.codex/hooks.json` + `.codex/hooks/block_external_git.py` | ask Codex to `git push`; review and trust the hook first with `/hooks` |
| Rules | `.codex/rules/default.rules` | `codex execpolicy check --rules .codex/rules/default.rules -- git push` |
| Subagent | `.codex/agents/explorer-readonly.toml` | "use the explorer_readonly subagent to map ex_app" |
| MCP | `.codex/config.toml` (context7, playwright) | `codex mcp list` · `/mcp` |

Canonical teaching copies live under `examples/*` and `docs/ai-agents-code-methodology/codex/`; keep
them in sync if you edit `.codex/` or `.agents/`.

## Rules for any agent working here

- The human owns every external action: no push, PR, merge, release or deploy unless explicitly asked.
- Codex claims must trace to `docs/research/CODEX_FINDINGS_2026-12-10.md`; if it says NOT DOCUMENTED or
  UNTESTED, say so.
- Sanitised content only: no client names, ticket IDs, account IDs, emails or secrets.

## Pointers

- Talk track: `SPEAKER_GUIDE.md` · copy-paste reference: `TECHNICAL_GUIDE.md` · demos: `DEMO_RUNBOOK.md`
- Methodology pack: `docs/ai-agents-code-methodology/` (`CODEX_ADAPTATION.md`, `codex/`)
