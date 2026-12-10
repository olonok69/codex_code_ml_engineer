# The real working methodology — with Codex as the agent (§08, §11)

How the **same** 11-stage course methodology (born in Claude Code, carried to Cursor, Pi and Copilot) runs with **Codex**
as the agent. Not an ideal template: the production flow, with the adapted surface (`AGENTS.md`,
skills, rules, hooks, subagents, MCP). The method is unchanged; only the surface moves.

| File | What it is |
|---|---|
| [`WORKFLOW.md`](./WORKFLOW.md) | The 11 stages + two-level memory, with Codex tools. |
| [`REAL_EXAMPLE.md`](./REAL_EXAMPLE.md) | A concrete case (empty field) through the 11 stages. |
| [`tools.md`](./tools.md) | Prevalence: CodeGraph, Serena, Playwright, skill `kg`, oracles. |
| [`machine-sync.md`](./machine-sync.md) | Ops runbook (tarball bring-up + evolution to S3); Codex adaptation note at the top. |
| [`s3-sync/`](./s3-sync/) | The shared-record scripts (genericised but real). Start from `config.env.example`. |
| [`tools/`](./tools/) | **Two real read-only tools**, genericised, with offline tests: a Jira/Confluence client that only sends GET (plus the one write path, to Confluence, with a human OK per page) and the evidence-capture core (which S3 version a run actually used). |
| [`../../docs/synchro/s3-sync/README.md`](../../docs/synchro/s3-sync/README.md) | Shared engineering record on S3 (sync vs mount, roles, identity, guard both directions). |
| [`../../docs/KNOWLEDGE_GRAPH.md`](../../docs/KNOWLEDGE_GRAPH.md) | Ticket graph (graphify) — same scripts; skill `kg` works unchanged in Codex. |
| [`../../docs/ai-agents-code-methodology/CODEX_ADAPTATION.md`](../../docs/ai-agents-code-methodology/CODEX_ADAPTATION.md) | Full adaptation pack (+ ready-to-copy `codex/` surface). |
| [`flow.png`](./flow.png) | Flow diagram (render: `uv run --with pillow python examples/methodology/render_flow.py`). |

![Workflow — 11 stages](./flow.png)

## Central idea

> **The agent is a disciplined collaborator, not an autopilot. Autonomy is earned decision-by-decision.**

Deterministic gates (contract, oracle, tests, sanitise, human on externals) — same as in Claude Code
and Cursor. In Codex part of them is enforced below the model: the OS sandbox keeps `.git`, `.agents` and
`.codex` read-only, and execution rules refuse `git push` before it runs. The rest is discipline.

## Codex surface (what lives where)

| Role | Claude Code | Cursor | Codex |
|---|---|---|---|
| Always-on orientation | `CLAUDE.md` | `AGENTS.md` + `.cursor/rules/` | `AGENTS.md` (Git root → cwd; one per directory) |
| Always-on gates | `CLAUDE.md` / rules | `.mdc` `alwaysApply` | `AGENTS.md` gates + `.codex/rules/*.rules` |
| Skills `kg`, sanitise… | `~/.claude/skills/` (`/kg`) | `.cursor/skills/` | `.agents/skills/`, `~/.agents/skills/` (`$kg`) |
| MCP | `.mcp.json` / `claude mcp add` | `.cursor/mcp.json` | `[mcp_servers.*]` in `.codex/config.toml` / `codex mcp add` |
| Hard gates | hooks + allowlist | `.cursor/hooks.json` | rules `forbidden` ([TESTED]) + `PreToolUse` hook `block_external_git.py` + sandbox |
| Plan gate | Plan mode | Plan mode | `/plan` + plan file + human OK |
| External handoff | human | human (rules/hooks block push) | human (rules + hook block push) |

## How it fits with the tools

- **GSD** ([`../gsd/`](../gsd/)) — **Claude Code only**; in Codex use `/plan` + plan files + skills.
- **Skill `kg`** — same graphify scripts; ports unchanged. **`kg-refresh`** needs subagents for the
  semantic-extraction step — Codex has them (the skill asks for `worker` subagents; UNTESTED with graphify).
- **CodeGraph / Serena / Playwright / Context7** — MCP in `.codex/config.toml` ([`../mcp/`](../mcp/)).
- **Docker** — outbound in the deployed image (same).

## Portability

Starter kit: [`../../docs/ai-agents-code-methodology/`](../../docs/ai-agents-code-methodology/)
(`CODEX_ADAPTATION.md` + the `codex/` surface).
