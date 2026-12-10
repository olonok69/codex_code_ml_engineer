# Skills and plugins in Codex (§05)

Codex reads the same `SKILL.md` format as Claude Code (the Agent Skills layout). Only `name` and
`description` are parsed; other keys such as our `version:` line are ignored [source; TESTED: all skills in
this folder load on 0.175.0].

| Where | Scope |
|---|---|
| `.agents/skills/` in the cwd, its parents, up to the repo root | the repository (this folder) |
| `~/.agents/skills/` | you, in every repo |
| `/etc/codex/skills/` | the machine or container |
| bundled (`skill-creator`, `skill-installer`, …) | system |

Invoke: `$name` in the prompt (`$kg get_letter_end`) or pick from `/skills`; Codex also selects a skill by
itself when the request matches its description. To make a skill explicit-only, add
`agents/openai.yaml` with `policy: { allow_implicit_invocation: false }` next to its `SKILL.md`.

Progressive disclosure: Codex shows the model only name, description and path (budget 2 % of the window or
8,000 characters) and reads the body when it selects the skill.

## The skills in this folder (`.agents/skills/`)

| Skill | Course section | What it does |
|---|---|---|
| `audit`, `audit-python` | 05 demo | Dependency audit of `ex_npm/` or `ex_app/`, tests after the fix |
| `deploy-staging` | 05 demo | Test → build → **ask** → deploy `ex_staging/`; the rules add `prompt` for the deploy |
| `kg`, `kg-refresh` | Part 3 | Query / rebuild the ticket graph; `kg-refresh` uses Codex subagents for extraction (UNTESTED with graphify) |
| `day` | 11 | Start/end routine for the shared record (guard v2, kit check, knowledge items) |
| `sanitise-diff`, `methodology-plan` | 08 | Mechanical gate on added lines; the planning template |
| `atlassian`, `evidence`, `preview` | 09 | Read-only tracker/wiki, run evidence, the real preview page |
| `knowledge-capture` | 11 | One-off capture of local knowledge into items (`--tool codex` lists Codex memories) |

## Plugins

A plugin bundles skills, MCP servers and (since 0.175.0) hooks behind one install: `codex plugin`,
`/plugins`, marketplaces in `config.toml`. Plugin hooks go through the same review-and-trust flow as any
other hook. For this course the plain folders are enough; package them once the team agrees on them.
