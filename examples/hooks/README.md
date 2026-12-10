# Hooks in Codex (§07)

Codex hooks are commands that run on lifecycle events, with the same contract as Claude Code: one JSON
object on stdin, `exit 2` + a reason on stderr blocks a `PreToolUse`. Files: `hooks.json` in
`~/.codex/`, in a trusted project's `.codex/`, or inline `[hooks]` in `config.toml`.

| File | Role |
|---|---|
| [`hooks.json`](./hooks.json) | `PreToolUse` on `Bash` → `block_external_git.py` |
| [`block_external_git.py`](./block_external_git.py) | Blocks push / PR mutations / release / mutating `gh api`; fails closed on bad input |
| [`test_block_external_git.py`](./test_block_external_git.py) | `python3 -m unittest -v`: 6 tests incl. a known-answer canary [TESTED] |

Events: `SessionStart`, `UserPromptSubmit`, `PreToolUse`, `PermissionRequest`, `PostToolUse`, `PreCompact`,
`PostCompact`, `SubagentStart`, `SubagentStop`, `Stop`, `SessionEnd`, `Interrupt`, `PreModelRequest`,
`PostModelRequest`. The `matcher` is a regex on the tool name (`Bash`, `^apply_patch$`, `mcp__server__.*`).

## Trust is part of the gate

A non-managed hook does not run until you review and trust it with `/hooks`; trust is recorded against the
file's content hash, so **a changed hook stops running until you trust it again**. That is a security
feature and a trap: after a `git pull` that touched `.codex/hooks/`, open `/hooks`. For a team, ship the
hook as a managed hook (`requirements.toml`): managed hooks are trusted by policy and users cannot disable
them.

## Why a hook and rules

`.codex/rules/default.rules` already forbids `git push` (see [`../permissions/`](../permissions/)). A prefix
rule is exact and cheap, but it does not see `git -C repo push` or `bash -lc "git push"`; the hook's regex
does. Two layers, two failure modes, one policy: the human owns external actions.

## Limits (0.175.0)

- `PreToolUse` cannot answer `ask` yet: allow or deny only.
- Default timeout 600 s; set `timeout` low for a gate.
- `"onFailure": "block"` (0.173.0, set in the course `hooks.json`) makes a crashed gate block instead of letting the tool run.
- Firing inside a live session: UNTESTED in this volume (needs sign-in); rehearse it with the runbook.
