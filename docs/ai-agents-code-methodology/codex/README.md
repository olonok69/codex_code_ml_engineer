# Codex surface pack

Copy-ready files to run the methodology in **Codex CLI**. Mapping and rationale:
[`../CODEX_ADAPTATION.md`](../CODEX_ADAPTATION.md). Verified against Codex CLI 0.175.0 on 2026-12-10 (see
[`../../research/CODEX_FINDINGS_2026-12-10.md`](../../research/CODEX_FINDINGS_2026-12-10.md)).

| File | Goes to | Role |
|---|---|---|
| `AGENTS.md.example` | `<repo>/AGENTS.md` | Always-on orientation: gates, tool order, pointers |
| `config.toml.example` | `<repo>/.codex/config.toml` | Sandbox + approvals, MCP (CodeGraph, Serena, Context7, Playwright), subagent cap |
| `hooks.json.example` | `<repo>/.codex/hooks.json` | `PreToolUse` on `Bash` → `block_external_git.py` |
| `hooks/block_external_git.py` | `<repo>/.codex/hooks/` | Blocks push / PR mutations / release with `exit 2`; fails closed |
| `hooks/test_block_external_git.py` | stays here | `python3 -m unittest -v` (6 tests, incl. a known-answer canary) |
| `rules/default.rules` | `<repo>/.codex/rules/` and `~/.codex/rules/methodology.rules` | `prefix_rule`: `forbidden` push/PR mutations, `allow` read-only `gh`, `prompt` for audits and deploys |
| `agents/explorer-readonly.toml` | `<repo>/.codex/agents/` | Read-only exploration subagent (low effort) |
| `skills/*/SKILL.md` | `<repo>/.agents/skills/` or `~/.agents/skills/` | `kg`, `kg-refresh`, `day`, `sanitise-diff`, `methodology-plan`, `atlassian`, `evidence`, `preview`, `knowledge-capture` (kit 2026-12-06.3) |

## Install

```bash
REPO=/path/to/your/repo; KIT=$(pwd)          # run from this folder
mkdir -p "$REPO/.codex/hooks" "$REPO/.codex/rules" "$REPO/.codex/agents" "$REPO/.agents/skills"
cp AGENTS.md.example "$REPO/AGENTS.md"
cp config.toml.example "$REPO/.codex/config.toml"
cp hooks.json.example "$REPO/.codex/hooks.json"
cp hooks/block_external_git.py "$REPO/.codex/hooks/"
cp rules/default.rules "$REPO/.codex/rules/"
cp agents/explorer-readonly.toml "$REPO/.codex/agents/"
cp -r skills/* "$REPO/.agents/skills/"
mkdir -p ~/.codex/rules && cp rules/default.rules ~/.codex/rules/methodology.rules
```

## Verify (in this order)

1. `codex execpolicy check --rules "$REPO/.codex/rules/default.rules" -- git push origin main` → `"decision":"forbidden"`.
   `-- gh pr view 7` → `allow`. `-- git status` → no match. [TESTED]
2. `cd hooks && python3 -m unittest -v` → 6 tests OK. [TESTED]
3. `cd "$REPO" && codex` → trust the folder when asked → `/hooks` → review and trust the hook.
4. `codex doctor` → `config.toml parse ok`, `startup warning hooks 0`, `startup warning skills 0`. [TESTED]
5. `codex debug prompt-input "hi"` lists the nine skills in `<skills_instructions>` and `explorer_readonly`
   among the agent roles. [TESTED]
6. In a session, ask for `git push`: the hook must stop it with "Blocked by policy". UNTESTED here (needs a
   signed-in session): do it once on every machine.

## Re-pin per machine

`config.toml` carries absolute paths (CodeGraph `--path`, Serena `--project`). Nothing like
`${workspaceFolder}` is documented: change them on each machine, then `codex mcp list`.
