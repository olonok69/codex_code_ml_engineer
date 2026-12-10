# GSD — "Get Stuff Done" (§13)

GSD is a phase-based project-management setup born in Claude Code: a discuss → plan → execute → verify
cycle with durable state in `.planning/` and specialised agents (`gsd-planner`, `gsd-plan-checker`,
`gsd-executor`, `gsd-verifier`, …). Repo referenced by the sibling volumes:
<https://github.com/tomascortereal/claude-code-setup>.

## Status in Codex

| GSD piece | In Codex? |
|---|---|
| Official package | The npm description of `get-shit-done-cc` lists "Claude Code, OpenCode, Gemini and Codex" (read for the Pi volume on 2026-10-17). **Not installed or tested in this volume.** |
| discuss → plan → execute → verify | **Yes, as a discipline**: `/plan`, plan files, skills, subagents |

**Course stance:** teach GSD as the *reference* for the productised method; in this course the
methodology runs without it, in every volume:

1. **Phase/plan files in `data/changes/<ticket>/`** — the methodology's own durable state (not `.planning/`).
2. **`/plan`** (Plan mode) for the planning phase, then the human agrees.
3. **Skills** as the commands: `$methodology-plan` writes the plan from the template.
4. **Subagents** for plan-check and review: a custom TOML agent (see [`../subagents/`](../subagents/)) reads
   the plan or the diff and reports, without editing.

If you install GSD for Codex, check which Codex mechanisms it uses (skills, agents, hooks) against
[`../../docs/research/CODEX_FINDINGS_2026-12-10.md`](../../docs/research/CODEX_FINDINGS_2026-12-10.md) and
keep the methodology's gates on top: GSD organises the work, it does not own the merge.
