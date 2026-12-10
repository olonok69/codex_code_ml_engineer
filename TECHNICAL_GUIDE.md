# Codex CLI — Technical implementation guide (course in three parts)

> Versión en español: [`GUIA_TECNICA.md`](./GUIA_TECNICA.md)

> Copy-paste reference for building each piece. It complements [`SPEAKER_GUIDE.md`](./SPEAKER_GUIDE.md) (the
> narrative thread) with the **how**. All runnable artifacts are in [`examples/`](./examples/); [`docs/`](./docs/)
> is reference material from a real installation. Sibling volumes, same structure and section numbering:
> [Claude Code](https://github.com/olonok69/claude_code_ml_engineer/blob/master/GUIA_TECNICA_EN.md) ·
> [Cursor](https://github.com/olonok69/cursor_code_ml_engineer/blob/main/GUIA_TECNICA_EN.md) ·
> [Pi](https://github.com/olonok69/pi_code_ml_engineer/blob/main/TECHNICAL_GUIDE.md) ·
> [GitHub Copilot](https://github.com/olonok69/copilot_code_ml_engineer/blob/main/TECHNICAL_GUIDE.md).
>
> **Verification note:** every Codex claim was checked on **10 December 2026** against **Codex CLI 0.175.0**
> (`npm i -g @openai/codex`), the official documentation and the `openai/codex` source. Research notes:
> [`docs/research/CODEX_FINDINGS_2026-12-10.md`](./docs/research/CODEX_FINDINGS_2026-12-10.md). Markers:
> **[TESTED]** = run locally without a model call (`codex debug prompt-input`, `codex execpolicy check`,
> `codex doctor`) · **[docs]** · **[source]** · **UNTESTED** = needs a signed-in session · **NOT DOCUMENTED**.
> Codex moves fast (five releases between 20 November and 10 December 2026): re-check before reuse.

## Table of contents

**Part 1 — Codex CLI**

1. [Installation, auth, modes and models](#1-installation-and-cli)
2. [Memory: AGENTS.md and memories](#2-memory)
3. [Permissions: sandbox, approvals, rules](#3-permissions)
4. [Sessions](#4-sessions)
5. [Context window, compaction, plan mode](#5-context-window)
6. [Prompt caching](#6-prompt-caching)
7. [MCP](#7-mcp)
8. [Skills and plugins](#8-skills-and-plugins)
9. [Subagents](#9-subagents)
10. [Hooks](#10-hooks)
11. [Automation: codex exec, CI](#11-automation)

**Part 2 — The methodology**

12. [The workflow and the real example](#12-methodology)
13. [The tools: CodeGraph, Serena, GSD](#13-the-methods-tools)
14. [Transferring the methodology (from Claude Code to Codex)](#14-transferring-the-methodology)
15. [Machine sync (tarball + S3)](#15-machine-sync)

**Part 3 — The ticket knowledge graph (graphify)**

16. [Ticket knowledge graph](#16-ticket-knowledge-graph)

**Appendix**

- [A. Equivalence table](#a-equivalence-table)
- [B. Gotchas checklist](#b-gotchas-checklist)
- [C. Sources](#c-sources)

---

# PART 1 — Codex CLI

What Codex CLI is, in one paragraph: OpenAI's open-source terminal coding agent (`github.com/openai/codex`,
Apache-2.0), written in Rust and distributed through npm. Where Pi left permissions, subagents and plan mode
to the user, Codex ships all three, and adds an **operating-system sandbox** underneath. That changes the
shape of the port: the methodology's policy (the human owns everything external) is enforced by three
independent layers (sandbox, rules, hook) instead of by discipline alone.

## 1. Installation and CLI

```bash
npm i -g @openai/codex          # installs the codex binary (Rust; npm is the wrapper)   [TESTED 0.175.0]
codex --version                 # codex-cli 0.175.0
codex update                    # later
codex doctor                    # config, auth, MCP, sandbox: target is 0 warnings      [TESTED]
```

### Authentication

`codex login` signs in with a ChatGPT account or an API key; `codex logout` removes the stored credentials.
For a single non-interactive run, `CODEX_API_KEY=... codex exec "..."` [docs]. Credentials live in
`$CODEX_HOME/auth.json` (default `~/.codex/`): machine-local, never synced, never committed.

Coming from Claude Code, `/import` brings setup, the project and recent chats across [source].

### Local models

```bash
ollama pull gpt-oss:20b
codex --oss --local-provider ollama                      # default model gpt-oss:20b
codex --oss --local-provider lmstudio                    # default model openai/gpt-oss-20b
codex exec --oss "summarise README.md"
```

Defaults come from the source (`ollama/src/lib.rs`, `lmstudio/src/lib.rs`) [TESTED help]. Sandbox, rules and
hooks behave the same with a local model, because none of them depend on the model. Keep the prompt small:
disable unused MCP servers and keep AGENTS.md short. For a 4 GB GPU, the Pi volume's small-model route is the
better reference. Details: [`examples/local-models/`](./examples/local-models/).

### Modes

| Mode | Command | Notes |
|---|---|---|
| Interactive TUI | `codex` | slash commands, approvals, `/status`, `/model` |
| Non-interactive | `codex exec "..."` (alias `e`) | read-only unless you pass a sandbox; final message on stdout |
| Review | `codex review` | reviews a diff without editing |
| Resume / fork | `codex resume [--last]`, `codex fork [--last]` | |
| App server | `codex app-server` (experimental) | IDE and desktop integrations |
| GitHub Actions | `openai/codex-action@v1` | §11 |

### Configuration

`~/.codex/config.toml` (user) and `<repo>/.codex/config.toml` (project, **trusted projects only**).
`-p/--profile <name>` layers `$CODEX_HOME/<name>.config.toml` over the base config [TESTED]. `-c key=value`
is deprecated in 0.175.0 and limited to legacy keys: put settings in `config.toml`. `codex features list`
shows feature flags and their stage.

This repo's own project config: [`.codex/config.toml`](./.codex/config.toml).

## 2. Memory

### AGENTS.md — how Codex finds it

```
$CODEX_HOME/AGENTS.override.md  or  $CODEX_HOME/AGENTS.md   # global, first non-empty file only
<git root>/AGENTS.md                                       # project root
<git root>/services/payments/AGENTS.md                     # ... every directory down to the cwd
# per directory, first hit only: AGENTS.override.md > AGENTS.md > project_doc_fallback_filenames
```

- Files are concatenated **root first**; closer files come later and therefore win [TESTED with
  `codex debug prompt-input`: root and `sub/AGENTS.md` rendered in that order].
- Combined cap `project_doc_max_bytes`, default 32 KiB [docs].
- No `@imports` syntax (NOT DOCUMENTED). No scoped rules with globs: a service folder gets its own AGENTS.md.
- `CLAUDE.md` is read only if you list it in `project_doc_fallback_filenames`.
- `AGENTS.override.md` is for a temporary local change; keep it out of git.

### Two-tier pattern (see [`examples/agents-md/`](./examples/agents-md/))

Level 1: a small `~/.codex/AGENTS.md` and a repo-root `AGENTS.md` with **pointers only** (tool order, the
"human owns the external" rule, where the ledgers live). Level 2: `data/changes/**`, read on demand. The same
pattern as the other volumes; only the file names change.

### Memories

Codex memories are **summaries generated from past chats**, stored under `$CODEX_HOME/memories/` (or
`memories_v2/` on fresh homes). They are **off by default** (`[features] memories = true` to enable;
`codex features list` shows `memories stable false` [TESTED]); `/memories` controls them per chat. The
documentation itself says to keep required team guidance in AGENTS.md.

The methodology's answer is unchanged: `STATUS.md`, `FOLLOWUPS.md`, `SHARP_EDGES.md` and knowledge items under
`data/changes/` are the record. `$day end` sweeps anything useful from memories into a knowledge item
(`knowledge_capture.py` lists `codex-memory` as an inventory source).

## 3. Permissions

Three layers, each answering a different question:

| Layer | Question it answers | Where |
|---|---|---|
| Sandbox | What can the process touch? (OS-enforced) | `sandbox_mode`, permission profiles |
| Approvals | When must it ask a human? | `approval_policy` |
| Rules | Which commands are forbidden, prompted or allowed? | `.rules` files (Starlark) |

### Sandbox and approvals

| `sandbox_mode` | Meaning |
|---|---|
| `read-only` | default for `codex exec` |
| `workspace-write` | edits inside the workspace; network off unless enabled |
| `danger-full-access` | no sandbox: only inside a disposable container |

| `approval_policy` | Meaning |
|---|---|
| `on-request` | the model asks when it needs to leave the sandbox |
| `untrusted` | asks for anything not known to be safe (config only) |
| `never` | never asks; fails instead (CI) |

Permission profiles (`[permissions.<name>]` + `default_permissions`) have built-ins `:read-only`,
`:workspace` and `:danger-full-access`; in `:workspace`, `.git`, `.agents`, `.codex` and `.aws` stay read-only
[docs]. Network rules per profile need `[features] network_proxy = true` (experimental). Auto review
(`approvals_reviewer`, `/auto-review`) can answer approval requests instead of the human; for this
methodology, keep the human as the reviewer of anything external.

```toml
# .codex/config.toml (this repo)                      [TESTED: codex doctor, 0 warnings]
approval_policy = "on-request"
sandbox_mode = "workspace-write"

[sandbox_workspace_write]
network_access = false
```

### Rules — the human owns the external

```python
# .codex/rules/default.rules
prefix_rule(pattern=["git", "push"], decision="forbidden",
            justification="The human pushes. Prepare the branch and stop.")
prefix_rule(pattern=["gh", "pr", ["create", "merge", "close", "edit", "review", "comment"]],
            decision="forbidden", justification="The human owns PRs.")
prefix_rule(pattern=["gh", "pr", ["view", "list", "diff", "checks"]], decision="allow")
prefix_rule(pattern=["npm", "audit"], decision="prompt")
prefix_rule(pattern=["npm", "run", "deploy:staging"], decision="prompt")
```

```bash
codex execpolicy check --rules .codex/rules/default.rules -- git push origin main   # forbidden  [TESTED]
codex execpolicy check --rules .codex/rules/default.rules -- gh pr view 7           # allow
codex execpolicy check --rules .codex/rules/default.rules -- npm audit fix          # prompt
codex execpolicy check --rules .codex/rules/default.rules -- git status             # no match
```

Strictest decision wins across every rules file (`forbidden` > `prompt` > `allow`). Rules load from `rules/`
next to each config layer (`~/.codex/rules/`, trusted `<repo>/.codex/rules/`). **Limit:** a prefix rule does
not see `git -C repo push` or `bash -c "git push"`; the hook (§10) covers those. Full set:
[`examples/permissions/`](./examples/permissions/).

### Trust

Project config, rules, hooks and custom agents load **only for trusted projects**. In this repo the custom
agent appeared among the roles only after the project was marked `trust_level = "trusted"` [TESTED].
`codex exec --trust` saves trust non-interactively: use it deliberately.

## 4. Sessions

| Need | Command |
|---|---|
| Continue | `codex resume` (picker), `codex resume --last`, `/resume`, `codex exec resume --last` |
| Branch | `codex fork [--last]`, `/fork` |
| Side question | `/side` |
| Housekeeping | `/new`, `/rename`, `/export` (markdown), `codex archive`, `codex delete` |
| Switch threads | `codex agents` (command center), `/subagents` |

A resumed thread helps you continue; it is not the record. The plan, the evidence and the handoff still go to
`data/changes/`.

## 5. Context window

| Block | Size |
|---|---|
| System + sandbox/approval text | fixed |
| AGENTS.md chain | you decide, capped at 32 KiB |
| Skills list | name + description + path, about 2 % of the window or 8,000 characters |
| MCP tools | every enabled server's tool list (filter with `enabled_tools`) |
| Conversation and results | grows |

Controls: `/status` (token usage), `/compact`, `/recap`, automatic compaction at
`model_auto_compact_token_limit` [source]. Levers that keep it lean: short AGENTS.md with pointers, MCP servers
`enabled = false` until needed, `enabled_tools` per server, subagents for wide reads (only the summary
returns), `/side` for detours. Details: [`examples/context/`](./examples/context/).

### Plan mode and goals

`/plan` switches to Plan mode: explore and propose without editing; `plan_mode_reasoning_effort` sets its depth.
`/goal` sets a goal for a long-running task [source]. In the methodology, Plan mode protects the session from
premature edits; the **gate** is still the plan file in `data/changes/<id>/` that the human agrees in words
(`$methodology-plan` writes it). Leaving Plan mode is not approval.

## 6. Prompt caching

Prompt caching is automatic on the OpenAI side: a stable prefix (system text, AGENTS.md chain, tool list) makes
later turns cheaper [docs]. Practical consequences: do not edit AGENTS.md mid-session, do not toggle MCP servers
mid-session, and prefer `/side` or a subagent to stuffing the main thread. There are no cache knobs in
`config.toml` comparable to Pi's (NOT DOCUMENTED).

## 7. MCP

```toml
# ~/.codex/config.toml or trusted .codex/config.toml
[mcp_servers.codegraph]
command = "codegraph"
args = ["serve", "--path", "/absolute/repo/path", "--mcp"]
enabled_tools = ["codegraph_explore"]

[mcp_servers.context7]
url = "https://mcp.context7.com/mcp"

[mcp_servers.playwright]
command = "npx"
args = ["@playwright/mcp@latest"]
enabled = false            # switch on for the outbound gate only
```

Keys [docs]: `command/args/env/cwd` (stdio) or `url` + `bearer_token_env_var` (streamable HTTP); `enabled`,
`required`, `enabled_tools`, `disabled_tools`, `startup_timeout_sec` (10), `tool_timeout_sec` (60), per-tool
`approval_mode`. CLI: `codex mcp add <name> -- <cmd>`, `codex mcp list`, `codex mcp login <name>`. Subagents
inherit the servers. `codex doctor` on this repo reports 2 servers, 1 disabled [TESTED]. Example:
[`examples/mcp/`](./examples/mcp/).

## 8. Skills and plugins

### Skills — the Agent Skills standard

| Root | Scope |
|---|---|
| `.agents/skills/` from the cwd up to the repo root | project |
| `~/.agents/skills/` | user |
| `/etc/codex/skills/` | system |
| bundled | Codex's own |

`SKILL.md` needs `name` and `description`; other keys (our `version:` line) are ignored [source; TESTED: the
nine kit skills are listed]. Only name, description and path enter the prompt (progressive disclosure). Invoke
with `$name [args]` or pick with `/skills`; the model also invokes a skill implicitly when the description
matches. To forbid implicit invocation, add `agents/openai.yaml` with
`policy.allow_implicit_invocation: false` [docs].

Live in this repo: [`.agents/skills/`](./.agents/skills/) (`audit`, `audit-python`, `deploy-staging`, `kg`).
The methodology kit: [`docs/ai-agents-code-methodology/codex/skills/`](./docs/ai-agents-code-methodology/codex/skills/).

### Plugins

`codex plugin` manages plugins and marketplaces; a plugin (`.codex-plugin/plugin.json`) can bundle skills, MCP
servers and, since 0.175.0, hooks [docs]. The course does not depend on any plugin.

## 9. Subagents

Built-in roles `default`, `worker`, `explorer`; custom agents are TOML files in `.codex/agents/` or
`~/.codex/agents/` with `name`, `description` and `developer_instructions` [docs].

```toml
# .codex/agents/explorer-readonly.toml
name = "explorer_readonly"
description = "Read-only codebase explorer. Use to map where something lives before a plan is written; never edits."
developer_instructions = """
Explore and report. Do not edit files and do not run commands that change state.
Prefer codegraph_explore and Serena's find_symbol over grep when they are available.
Return: the files involved, the call path, and open questions. Cite every path.
"""
model_reasoning_effort = "low"
```

- Subagents inherit sandbox, approval policy, provider and MCP servers. A `sandbox_mode` line in the role file
  is **ignored** [source: `core/src/agent/role_tests.rs`, `apply_role_preserves_parent_sandbox_permissions`], so
  "read-only" in a role is an instruction, not a guarantee.
- Codex spawns subagents **only when the user, AGENTS.md or a skill asks** [TESTED: rendered prompt text].
- `[agents] max_concurrent_threads_per_session` caps the fan-out (this repo: 4).
- No Agent Teams. For long or partitioned work, run parallel `codex exec` processes and integrate by hand.

When read-only must be enforced by the OS, use a disposable run: `codex exec --ephemeral --sandbox read-only "map the callers of parse_header" -o scout.md`.
Examples: [`examples/subagents/`](./examples/subagents/).

## 10. Hooks

`hooks.json` in `/etc/codex/`, `$CODEX_HOME/` or the trusted `.codex/` (or inline `[hooks]` in `config.toml`).
Events: `PreToolUse`, `PermissionRequest`, `PostToolUse`, `PreCompact`, `PostCompact`, `UserPromptSubmit`,
`SubagentStart`, `SubagentStop`, `Stop`, `SessionStart`, `SessionEnd`, and more [docs; source]. `matcher` is a
regex on the tool name. A hook blocks with **exit code 2** and the reason on stderr, or a
`permissionDecision: "deny"` JSON answer. Non-managed hooks must be reviewed and trusted (`/hooks`); trust is
per content hash.

```json
{
  "hooks": {
    "PreToolUse": [{
      "matcher": "Bash",
      "hooks": [{
        "type": "command",
        "command": "python3 \"$(git rev-parse --show-toplevel)/.codex/hooks/block_external_git.py\"",
        "timeout": 10,
        "onFailure": "block"
      }]
    }]
  }
}
```

The hook ([`.codex/hooks/block_external_git.py`](./.codex/hooks/block_external_git.py)) reads the event JSON
from stdin, takes `tool_input.command` and blocks `git push` (also `git -C x push`), `gh pr
create|merge|close|edit|review|comment|ready`, `gh release`, `gh repo create|delete|edit|rename`, writing
`gh api` calls and `git merge origin/...`. It fails closed on malformed input. Unit tests, including a
known-answer canary: `python3 -m pytest docs/ai-agents-code-methodology/codex/hooks/` [TESTED]. Inside a live
session the hook is UNTESTED here (no sign-in available); rehearse it with [`DEMO_RUNBOOK.md`](./DEMO_RUNBOOK.md).
Examples: [`examples/hooks/`](./examples/hooks/).

Why both rules and a hook: the rule is evaluated by Codex itself on the parsed command; the hook sees the raw
string and catches the forms a prefix cannot. Either alone has a hole.

## 11. Automation

```bash
codex exec "summarise the open FOLLOWUPS"                       # read-only, final message on stdout
codex exec --sandbox workspace-write "fix the failing unit test"
codex exec --json "..." > events.jsonl                          # thread.started, turn.*, item.*, error
codex exec --ephemeral --output-schema review-schema.json -o review.json "review the diff against main"
codex exec resume --last "continue"
```

Gotchas: `codex exec` is read-only by default; `--full-auto` was removed (use `--sandbox workspace-write`);
progress goes to stderr and the final message to stdout; an untrusted checkout ignores `.codex/` (rules, hooks,
agents) unless you pass `--trust`.

### GitHub Actions

`openai/codex-action@v1` runs Codex in a workflow. Inputs used here: `openai-api-key`, `prompt-file`,
`output-file`, `sandbox`, `model`. Keep the key as a step input, not job-level env. The pattern in
[`examples/automation/codex-review.yml`](./examples/automation/codex-review.yml): the agent writes a review file;
a separate, human-owned step decides what to post. The agent never comments, merges or pushes on its own.

---

# PART 2 — The methodology

## 12. Methodology

All the deep material (11-stage workflow, real end-to-end example, tool-precedence) is in
[`examples/methodology/`](./examples/methodology/). Summary:

### The real workflow (see [`methodology/WORKFLOW.md`](./examples/methodology/WORKFLOW.md))
Agent = disciplined collaborator; autonomy is earned per-decision. 11 stages chained by **deterministic
gates**: orient (`$kg` + history+status) → inbound triage against the **output contract** →
regression vs pre-existing → investigate with a **deterministic oracle** (before the paid LLM call) →
**plan file** + agreement (`/plan` helps explore; the gate is the human's "yes" to the file) → TDD RED→GREEN → verify
(unit+scoped+regression+contract via the *wrapper* AND inside the deployed image) → document →
**sanitise** (`$sanitise-diff` on added lines) → handoff (the agent does **not** push/PR/deploy unless
explicitly asked — `.rules` + the `block_external_git.py` hook + AGENTS.md; the human does it) → review +
persist (`$kg-refresh` if applicable — see §16).
Diagram: [`methodology/flow.png`](./examples/methodology/flow.png) (source `flow.mmd`, render
`render_flow.py`). Concrete case from start to finish:
[`methodology/REAL_EXAMPLE.md`](./examples/methodology/REAL_EXAMPLE.md).

> **The outbound gate is FIVE checks** (not just "the tests pass"):
> **(0) validate the measuring instrument before trusting it** — any `_diag_*`/`_sweep_*` that informs a ship
> decision is first run against a **known-answer case**, and that result recorded next to the finding; never
> wrap the measurement in your own `try/except → return False`;
> (1) reproduce at the **real output stage** — the *wrapper* that rebuilds the contract, not an internal
> `extract()` function; (2) the local JSON matches the contract, and **is verified on the member LIST,
> never on a total**; (3) verify it **inside the deployed image** (download/build the runtime image, mount
> the `src`, re-run); (4) **look at the output** rendered, by eye, before the PR — for geometry/highlight
> changes, before/after artifacts are **mandatory**.
> Green tests are not proof of what gets deployed. Identical in role to the Claude Code and Cursor gate —
> only which agent runs it changes.
>
> **Five ways a green gate proves nothing** — all five have bitten us:
> **Broken instrument.** Bypassing the constructor to probe a predicate cheaply leaves unset every attribute
> you didn't think to set; if the method reads one and has its own `try/except`, the error is swallowed and
> comes back as a plausible `False`. The probe then reports a confident, uniform "no" for **every** case.
> Canary against a known answer, always.
> **A total that matches.** A count that lands on the expectation is **not** a passing test: one item wrongly
> added and one wrongly dropped cancel exactly. Assert on **titles/ids**, not on `len(...)`; and where the fix
> has a known direction, measure a **delta** against a baseline (gained/lost), not two totals. The closer a
> number falls to the expected one, the **more** suspicious it should be, not less.
> **A gate that couldn't fail.** If the reference corpus holds no positive example of the shape you just
> touched, the clean run proves **no-regression and nothing else**. Say so explicitly, and name what carries
> the correctness evidence instead. (Real case: a detector that fires on **0 of 190** corpus documents —
> `fires=0` reads identically whether the code is correct or completely broken.)
> **A canary that never applied the real perturbation.** The instrument can be flawless and still prove
> nothing, because what it does to the data **is not what production does**. Real case: the synthetic test
> renamed the *containers* and churned 4% of the items, recovered **100%** of the mapping, and was reported
> as "verified"; the real rebuild changed something the test never touched — the **identifiers of the items
> themselves**, 88% of them — and recovery fell below **1%**. Before trusting a green canary, state in one
> sentence *what production does to this data* and check the canary does the same. If you can't, the gate is
> **unproven**: "the test I could build passed" is not "the risk is retired".
> **A structural gate read as a semantic one.** Checking that everything is present, unique and correctly
> wired says **nothing** about whether any of it is *right*. Real case: a migration reported a clean bill of
> health — every group matched, none lost, zero orphans — while **56%** of the carried-over names did not
> describe what they were attached to, because the matching had fallen back to a shallow proxy. A wrong name
> is **worse** than a missing one: the missing one asks a question, the wrong one answers it incorrectly and
> sends the next person to the wrong place. When a value's correctness is a matter of **meaning**, no
> automated check retires it — schedule the human read and say so in the gate's description.
>
> **The output contract is a living document.** When a change alters what is emitted, consult the governing
> rule **before** designing the fix and do exactly one of three things: **comply**, **revise** it as part of
> the same change, or **record** why it's out of scope. All three are valid; **silence is not**. Cite the
> rule by **stable identifier** (never by file path), and don't turn it into a CI gate: the decision is
> **three-valued**, and a binary check would block precisely the correct "revise the rule" outcome.
>
> **Where does the "expected" number come from?** "The other environment returns X" is evidence **about that
> environment**, never a specification — and if that environment runs the same code path you're fixing,
> matching it reproduces the bug. Derive the target from the document's structure and the contract, and say so
> plainly when the ticket's expectation is wrong (real case: the ticket said 12; the correct answer was 13).

> **The author does not move its own goalposts** (revision 2026-12-06.3). A session that writes the code
> *and* its test can also make the test pass by changing the test — drop an assert, loosen an expected value,
> mark it skip. So once a test is confirmed RED its assertions are **frozen**: record the RED commit, run
> [`scripts/test_integrity_gate.py`](./docs/ai-agents-code-methodology/scripts/test_integrity_gate.py)
> `--base <red-sha>` from Codex's shell tool before claiming GREEN, and let **only the human** approve a
> weakening, with its reason, in `.test-integrity-allow`. The gate fails closed and was itself canaried on a
> gutted test file. For pure helpers over input *shapes*, add a property test whose generators deliberately
> include the boundaries (empty, one character, token at start/end, maximum length) — a full-range generator
> rarely finds the edge — then plant the bug and watch it go red before trusting the green.
>
> **Canary the negative, not just the positive.** A clean result ("nothing found", "no regressions") is the
> reading that must be proven capable of changing. The most expensive failures here are **instruments that
> report success while doing nothing** — a guard whose check never runs, a counter whose pattern never
> matches, a lock whose read failure becomes "unlocked". Code review cannot see them and tests assert the
> same wrong thing; only a known-answer case that *should* fail can. If you cannot build that case, you do
> not have a gate — you have a comment.
>
> **Persist = knowledge items.** Stage 11 writes each durable lesson / constraint / decision / convention
> once, as `data/changes/knowledge/<owner>/<date>-<slug>.md` with its **domain** (`[product]`,
> `[methodology]`, or both); agent memory — in Codex, memories if enabled — keeps only in-flight state.
> `$day end` asks for it every day.

### Tool-precedence (see [`methodology/tools.md`](./examples/methodology/tools.md))
`AGENTS.md` doesn't just say *what* to do, but **with which tool and in what order**
(cheap→expensive, deterministic→probabilistic):
```
Orient       -> $kg (ticket knowledge graph) · STATUS.md/ledgers · git · gh   (no inference)
Navigate     -> CodeGraph codegraph_explore (MCP, enabled_tools): source+paths+blast radius (treat as ALREADY read)
Refactor-chk -> Serena find_referencing_symbols (MCP)  MANDATORY before renaming/deleting
Diagnose     -> deterministic oracle (parser/validator/_diag_*.py)  (no inference, reproducible)
Environment  -> cloud CLI (logs, function config, queues/DLQ)   (read-only profile)
Contract     -> Playwright (MCP, enabled for the gate) / browser against the output endpoint
Deployed     -> Docker: repro inside the runtime image (real stage = wrapper); green tests != what ships
Only at the end -> the agent turn, to VERIFY the fix (not to diagnose)
```

### Method permissions (different mechanism, same policy)
Claude Code: hand-curated allowlist in `settings.local.json`. Cursor: rules + approvals + hooks +
`permissions.json`. Pi: no prompts, an extension. **Codex: three layers** — (1) the **sandbox**
(`workspace-write`, network off) limits what the process can touch; (2) **approvals** (`on-request`) put a human in
front of anything that leaves the sandbox; (3) **`.rules`** forbid `git push` and `gh pr create|merge|…`, and the
**`block_external_git.py` hook** catches the forms a prefix rule misses. AGENTS.md still carries the tool order
and the "no push without asking" rule. Do not try to port the `allow` JSON — re-implement the *policy*.

---

## 13. The method's tools

**Setup / smoke of the tools in a demo repo:**
[`AGENT_SETUP_TOOLS.md`](./docs/ai-agents-code-methodology/AGENT_SETUP_TOOLS.md).

### CodeGraph ([`examples/codegraph/`](./examples/codegraph/)) — local code intelligence (via MCP)
Tree-sitter index → SQLite in `.codegraph/` (no API keys). Returns symbols + call paths + blast radius +
**test-coverage flags**.
```bash
codegraph init        # creates .codegraph/ and builds the index   codegraph sync   # incremental after editing
codegraph explore "<symbol|question>"       # source + paths + blast radius, in 1 round-trip
codegraph impact|callers|node <symbol>      # blast radius / callers / 1 symbol + trail
codex mcp add codegraph -- codegraph serve --path "$PWD" --mcp
```
Or declare it in `.codex/config.toml` as `[mcp_servers.codegraph]` with `enabled_tools = ["codegraph_explore"]`,
so only the tool the method uses enters the prompt. It is the **first** navigation tool (before grep/read); treat
the source it prints as **already read**. Pin `--path` (no default project otherwise; no `${workspaceFolder}`
variable in Codex, NOT DOCUMENTED). On WSL2 `/mnt` the watcher can miss changes → `codegraph sync` after editing.
Subagents inherit the server. Details: [`examples/codegraph/`](./examples/codegraph/).

### Serena ([`examples/serena/`](./examples/serena/)) — semantic navigation via LSP (MCP)
```toml
[mcp_servers.serena]
command = "uvx"
args = ["--from", "git+https://github.com/oraios/serena", "serena", "start-mcp-server",
        "--context", "codex", "--project", "/absolute/repo/path"]
```
Not run under Codex in this volume. Serena ships a `codex` context preset. Key tools: `find_symbol`,
`get_symbols_overview`, `search_for_pattern`, and above all **`find_referencing_symbols`** — the **precise**
check before renaming/deleting: it disambiguates same-named methods by class, where CodeGraph's flat `impact`
mixes them up. It complements CodeGraph, it does not replace it.

### GSD ([`examples/gsd/`](./examples/gsd/)) — the method turned into tooling
Phase-based cycle with versioned state in `.planning/` and specialised agents (`gsd-planner`, `gsd-plan-checker`,
`gsd-executor`, `gsd-code-reviewer`, `gsd-verifier`, …). The npm description of the official package lists
"Claude Code, OpenCode, Gemini and Codex" among its targets. **Not installed or tested in this volume.**

**Practical Codex equivalent (no package needed):**
```
plan file in data/changes/<id>/  -> discuss gate -> plan (human approves before touching code)
/plan                            -> Plan mode for the planning phase (no edits)
$methodology-plan                -> fills the plan template
custom agent (TOML)              -> read-only plan-check and diff review (examples/subagents/)
data/changes/                    -> the same state as in Claude Code (not GSD's .planning/)
```
> **Honesty — do we use it here?** **No.** The real project uses the 11-stage workflow + `data/changes/`,
> tuned for per-ticket fixes on a service in production. GSD makes more sense in a **multi-component greenfield**.
> If you install it for Codex, keep the methodology's gates on top: GSD organises the work, it does not own the merge.

---

## 14. Transferring the methodology

Real material: [`docs/ai-agents-code-methodology/`](./docs/ai-agents-code-methodology/) —

- **Codex:** [`CODEX_ADAPTATION.md`](./docs/ai-agents-code-methodology/CODEX_ADAPTATION.md) + surface
  [`codex/`](./docs/ai-agents-code-methodology/codex/) (`AGENTS.md.example`, `config.toml.example`,
  `hooks.json.example`, `hooks/block_external_git.py` + tests, `rules/default.rules`,
  `agents/explorer-readonly.toml`, skills `day`, `atlassian`, `evidence`, `preview`, `kg`, `kg-refresh`,
  `methodology-plan`, `sanitise-diff`, `knowledge-capture`).
- Shared: [`TRANSFER_AND_BOOTSTRAP.md`](./docs/ai-agents-code-methodology/TRANSFER_AND_BOOTSTRAP.md),
  [`templates/`](./docs/ai-agents-code-methodology/templates/).
- The same pack still ships the Cursor, Pi and Copilot adaptations
  ([`CURSOR_ADAPTATION.md`](./docs/ai-agents-code-methodology/CURSOR_ADAPTATION.md),
  [`PI_ADAPTATION.md`](./docs/ai-agents-code-methodology/PI_ADAPTATION.md),
  [`COPILOT_ADAPTATION.md`](./docs/ai-agents-code-methodology/COPILOT_ADAPTATION.md)).

**What travels unchanged:** plan→agreement→implement · verify against the consumer's contract · solve the
general class · durable trail · the human owns everything external.

**What changes — the surface (from Claude Code to Codex):**
```
CLAUDE.md (+ nested, @imports)       -> AGENTS.md root -> cwd, one per dir, 32 KiB cap (no @imports)
~/.claude/CLAUDE.md                  -> ~/.codex/AGENTS.md
.claude/rules/ (scoped)              -> AGENTS.md in the service folder (no globs)
Skills ~/.claude/skills/  (/kg)      -> ~/.agents/skills/ or .agents/skills/ ($kg) — SAME SKILL.md
.claude/commands/*.md                -> skills invoked as $name
Allowlist settings.local.json        -> sandbox_mode + approval_policy + .rules (prefix_rule)
Hooks (exit 0/2, stdin JSON)         -> hooks.json, PreToolUse, exit 2 blocks (trusted per hash)
Plan mode                            -> /plan + plan file + human agreement
Subagents (Task) + Agent Teams       -> built-in roles + .codex/agents/*.toml — NO Agent Teams
claude -p (headless)                 -> codex exec (read-only by default; --sandbox to edit)
Auto-memory (MEMORY.md)              -> memories (off by default) + ledgers
MCP .mcp.json                        -> [mcp_servers.<name>] in config.toml
GitHub Action                        -> openai/codex-action@v1
GSD                                  -> optional; files + /plan + skills + read-only agent
```

**Bootstrap in the target repo (bash):** see the block in
[`codex/README.md`](./docs/ai-agents-code-methodology/codex/README.md) — skills into `~/.agents/skills/`, the hook
and rules into `.codex/`, `config.toml` with the absolute repo path substituted, `AGENTS.md` if absent. Then trust
the project and run `codex doctor` and `codex execpolicy check`.

**Fallback without a ticket knowledge graph** (80% of the value, minimal setup): newest-first `STATUS.md` +
per-ticket folders · lexical search by symptom/symbol/contract field · commit history (file overlap) · a
short "danger zones" section.

**First-day checklist:** fill in `STATUS.md` · 3-5 invariants in `SHARP_EDGES.md` · define the output
contract in `AGENTS.md` · scoped test commands · prove the git gate fires once (`codex execpolicy check` + the hook test) · one complete issue with
RED→GREEN + contract verification.

---

## 15. Machine sync

Two mechanisms, and they do **not** compete: **(A)** tarball+USB for a *full machine bring-up*, and
**(B)** shared object storage (S3) for the *day-to-day engineering record*.

### A. Full bring-up: tarball + USB (asymmetric)

Real (sanitised) procedure — see [`methodology/machine-sync.md`](./examples/methodology/machine-sync.md);
runbooks from the real installation in [`docs/synchro/`](./docs/synchro/). The original runbook was born in
Claude Code — the adaptation table:
```
Claude Code                          Codex
Pointer in CLAUDE.md                 Pointer in AGENTS.md (cwd or an ancestor)
Bundle ~/.claude (skills + memory)   Bundle ~/.codex/ (config.toml, rules/, hooks.json, hooks/, agents/, AGENTS.md) + ~/.agents/skills/
                                     EXCEPT auth.json (secrets / machine-local, like .aws)
                                     sessions/ and memories/ only if you want them on the laptop
codegraph MCP in ~/.claude.json      Re-pin --path in .codex/config.toml (or ~/.codex/config.toml) on the laptop
/kg-refresh Claude skill             $kg-refresh + same kg_refresh.sh scripts (extraction step: see §16)
```
**Asymmetric:**

```bash
# OUTBOUND (main -> laptop): FULL COPY. -h dereferences symlinks (critical for a symlinked .aws);
# venvs/node_modules/caches are excluded.
WS=$(ls -d /mnt/*/WORKSPACE 2>/dev/null | head -1)        # DERIVE the root, don't assume it
tar -czhf ~/ws-migration-$(date +%Y%m%d).tar.gz \
  --exclude='*/node_modules' --exclude='*/.codegraph' --exclude='*/.venv' --exclude='*/__pycache__' --exclude='*.pyc' \
  --exclude='.codex/auth.json' \
  -C "$(dirname "$WS")" "$(basename "$WS")" \
  -C /home/$USER .codex .agents .aws .ssh
# USB: WSL does not auto-mount a USB plugged in after boot -> sudo mount -t drvfs F: /mnt/f ; copy, sync,
# and verify byte for byte (stat -c %s of source and destination match) before ejecting.
# On the target: target-setup.sh -> reinstall the CodeGraph CLI, fix the MCP --path to the laptop's
# real root, rebuild the index; then codex login (credentials did not travel) and trust the repos again.

# INBOUND (laptop -> main): DELTA ONLY. The code is already on the git host.
git fetch origin                                      # the only network op (read-only)
cp data/changes/STATUS.md data/changes/STATUS.md.mainbak   # backup FIRST
tar -xzf "$TARBALL" -C "$REPO"                         # only the gitignored docs under data/
diff data/changes/STATUS.md.mainbak data/changes/STATUS.md # additions only? keep. own edits? STOP
```

**Two gaps, two idempotent subcommands** (the workspace carries a `kg` graph — §16): on a new laptop,
`kg_refresh.sh bootstrap` installs the tooling that doesn't travel and pins the interpreter; and since
Codex memories are per machine (and off by default), decide explicitly what travels: `snapshot-memory` parks
memory notes under `data/` (so they travel) and `restore-memory` merges them back with a backup on the main
machine, before `kg-refresh`. Single entry point for the laptop's agent: `LAPTOP_START_HERE.md`. The graph is
a **derived** artifact: it is rebuilt wherever the corpus is. **But the curated names overlay does travel
both ways** — it lives inside the generated tree and nothing regenerates it (see §15B and Part 3).

Guardrails (the landing is driven **by an agent**, with an `INSTRUCTIONS.md` written *for* it): only
non-destructive actions (rename, don't delete; never two move ops at once on a Windows mount); no git
writes to remote (the global git gate enforces push/PR); STOP and ask when in doubt; the cloud CLI binary
does **not** travel in the bundle (reinstall + re-login) — same for the CodeGraph CLI and the `.codegraph/`
index. The human owns external actions; the agent prepares and reports with evidence.

### B. The shared record: `data/` over S3

The tarball solves **transport**, not **sharing**. Add a third machine and a second person and three costs
appear: the record is gitignored → it **can't be linked** from a ticket or PR; moving degenerates into
archiving everything; and every teammate ends up with **their own private index** of the same history. Full
runbook: [`docs/synchro/s3-sync/README.md`](./docs/synchro/s3-sync/README.md); scripts:
[`examples/methodology/s3-sync/`](./examples/methodology/s3-sync/).

```bash
# Dry-run is the DEFAULT: nothing transfers until --go
./data-pull.sh            # preview  ->  ./data-pull.sh --go
./data-push.sh            # preview  ->  ./data-push.sh --go
./mount-data.sh           # live shared view, READ-ONLY (~/s3-<name>-data)
./validate.sh             # a machine isn't set up until this prints MACHINE READY
```

| Rule | Why |
|---|---|
| Scope grows **in reviewed phases** | Started narrow (`changes/**/*.md` + the graph) and widened in reviewed phases, owner signing off each step. **Every widening is a security event**: scan first, **canary the scanner** (a "clean" scan counts for nothing until it has caught a planted secret), then **reconcile** — a clean transfer report only says *"what I was asked to send, I sent"*. |
| **Write via sync, read via read-only mount** | Object storage has no locking and no atomic rename: a writable mount corrupts, and you find out weeks later. |
| Dry-run by default; `--delete` is a separate opt-in | An exact mirror from a stale local view **erases** what a teammate just pushed. |
| **Deliberate deletion is a tool, with a tombstone** | `aws s3 sync` cannot tell "deleted on purpose" from "missing": a file deleted by hand **came back twice**. `delete.sh` (publisher only) deletes **one** file and appends a tombstone to `_deletions.jsonl`; every pull moves it aside (never `rm`) and every push excludes it. A push that **cannot read** the list refuses (`exit 5`). |
| Docs = source of truth; the graph is **derived** | Per-ticket files almost never collide. The generated graph is the **only** real contention point → **one** machine publishes it. |
| **"Derived" is a property of the file, not of the folder** | Inside the generated tree lives a **hand-authored** file (the curated community names) that nothing regenerates: on a rebuild, **<1%** survived. Classify per file — *source* / *derived* / *authored inside derived* — and treat the third as source. |
| **Pairs must move together** | Sync compares **object by object** → new graph + old names = names glued to the wrong community, **with no error**. Stamp the overlay with a **fingerprint of the graph** and make the health check fail loudly. |
| **Coordinate without locks** | Each contributor writes **their own file** in a queue (`kg_refresh.sh request` → `refresh_queue/<utc>-<machine>.request`). Distinct keys never collide. |
| **Recovery EXPIRES — and users own their own work** | Versioning usually comes with a lifecycle rule **expiring noncurrent versions after 30 days**. Say it in onboarding: *pull before you edit, push what you changed, and if something of yours disappears, say so within the month.* |
| **Shared ledgers are append-only** | `STATUS.md`, `FOLLOWUPS.md`… Last-writer-wins with no merge: **rewriting one silently drops somebody else's line**. A pull-time warning has essentially no false positives. |
| **The shared store wins on divergence** | *"I have it locally"* stops being an argument once someone else's version is the published one. |
| **Guard BOTH directions** | Measured: two machines edited the status ledger the same afternoon; the second push replaced the first — **11 lines gone, no conflict, no error**. Guard the push: if the stored copy moved since you last synced, **refuse (exit 4 / `REFUSED`)**. Escape hatch `--allow-clobber`, documented with the reason not to use it. |
| **A per-machine file needs exactly ONE writer, enforced in the tool** | Our tool uploaded every machine's copy of everyone's file, rolling a colleague's record back. **The first symptom was a wrong conclusion about a person.** |
| **A guard that cries wolf on day one teaches people to override it** | The guard now asks: *would this upload actually change the stored object?* **A guard's false-positive rate is a safety property.** |
| **Guard v2: every file, both directions** (2026-11-27) | The hub guard covered a handful of files; a machine that had not pulled pushed stale copies of a teammate's ticket docs back over his edits **three times in one week**. Now, per key: changed only in the store → take theirs (push: `stale … skipped`); only here → keep ours (pull: `keep …`); both → **pull exit 6 / push exit 4**, merge, then `--mark-merged`. A same-size edit is invisible to `aws s3 sync`, so the guard fetches it itself. |
| **Make an overwrite reversible before you make it** | Any bulk operation that can replace local work snapshots what it is about to replace, prints the list and states the undo command. The loss from a routine sync that "succeeded" is silent and found days later, if at all. |
| **A name is not an identity across system boundaries** | Before syncing two systems, ask whether each treats names identically — case, Unicode normalisation, path separators, length limits. A macOS file name carried U+202F before "PM"; a typed key never matched it. Build deletions from a listing (`delete.sh --find`), never from a typed path. |

**The agent-specific part — the machine has a role.** Each machine declares `MACHINE_NAME` /
`MACHINE_ROLE` in its `config.env`; `identity.sh --write` generates a **machine-local** `IDENTITY.md`, and
`AGENTS.md` **points at it**, so every Codex session reads its own role first. `IDENTITY.md` is the one file that
must **not** be the same everywhere: gitignored, never synced, never packaged. (In Codex the pointer can live in
the repo `AGENTS.md` or in `~/.codex/AGENTS.md` — the global file is per machine already.)

**And the habit needs a mechanism, not a paragraph.** "Pull at the start, push at the end" sat in the
operations doc **for months and was not happening** on the very machine that published. The fix packages
the two moments into one callable, **role-aware** routine — `day start` / `day end` — invoked in Codex as
**`$day start`**. Worked example:
[`examples/skills-plugins/.agents/skills/day/SKILL.md`](./examples/skills-plugins/.agents/skills/day/SKILL.md);
scripts (genericised but real): [`examples/methodology/s3-sync/`](./examples/methodology/s3-sync/). Start from
`config.env.example`: that one file is where the design lives. Every dangerous step is gated behind a
question it answers first, and where the answer is ambiguous it **stops and asks**.

> **Before the first shared push:** scrub embedded credentials from the records — investigation notes capture
> signed URLs and tokens **on purpose**, as evidence. Run `$sanitise-diff` over the **whole** record.
> Same for Codex's own artifacts: never sync `auth.json`, and treat an exported session as an outbound action.

> **A safety guard can silently disable the instrument that proves the habit.** A pre-pull snapshot
> installed its own `trap ... EXIT`; Bash keeps **one** EXIT trap, so it replaced the one that wrote the sync
> activity log. Dry runs kept logging and **every real pull went unrecorded for two days**. Ask what else
> claims the same single-slot resource; and remember **the real path and the rehearsal path are different
> code paths**.

> **Measure an optimisation before you quote it.** Predicted "two minutes to seconds"; measured
> **212s → 123s, about 40%**. Measure once, write the number down, date it.

---

# PART 3 — The ticket knowledge graph (graphify)

## 16. Ticket knowledge graph

**Technology: `graphify` — not CodeGraph.** CodeGraph is only the analogy: if CodeGraph indexes the *code*,
this graph indexes the **project's memory** — per-ticket writeups, "sharp edges", runbooks, memory notes.
All the real material is in [`docs/knowledge-graph/`](./docs/knowledge-graph/):
[`design.md`](./docs/knowledge-graph/design.md), scripts, tests, manifest and the real output (pseudonymised
for this course: ticket keys `TKT-1xx`, clients `ClientX`). Narrative summary:
[`docs/KNOWLEDGE_GRAPH.md`](./docs/KNOWLEDGE_GRAPH.md).

### The pieces

| Piece | What it is |
|---|---|
| `kg` (skill) | Query: `explain` / `path` / `find` — deterministic, **no LLM** — **works in Codex unchanged** (`$kg`) |
| `kg-refresh` (skill) | Rebuilds the graph: `prepare` → semantic extraction → `finalize` — the extraction step uses subagents (see below) |
| [`kg_query.sh`](./docs/knowledge-graph/kg_query.sh) | Wrapper around `graphify explain`/`path` over `output/graph.json` + `find` |
| [`kg_refresh.sh`](./docs/knowledge-graph/kg_refresh.sh) | Deterministic bookends: `prepare` / `finalize` / `bootstrap` / `snapshot-memory` / `restore-memory` / `request` / `queue` |
| [`build_manifest.py`](./docs/knowledge-graph/build_manifest.py) / [`stage_corpus.py`](./docs/knowledge-graph/stage_corpus.py) | Enumerate and stage the corpus with provenance-preserving names |
| `test_kg_corpus.py` · `test_kg_query.py` · `test_kg_refresh.py` | The bookends are **tested** — the pipeline is infrastructure |
| [`manifest.txt`](./docs/knowledge-graph/manifest.txt) | The explicit, diffable corpus (~116 files, ~196k words) |

**Is `kg` a slash command or a skill? A skill** — it carries **assets** (the shell wrappers), it has a
**`description`** so the agent auto-selects it at the orient stage, and `kg-refresh` **orchestrates a step of
the agent itself**. In Codex the definitions live at user level (`~/.agents/skills/kg/`, `…/kg-refresh/`) —
the **same `SKILL.md`** as in Claude Code, Cursor and Pi; Codex ignores keys it does not know (our `version:`
line) **[TESTED: listed with name and description]**, and you invoke it as `$kg` instead of `/kg`.

### Building and querying

```bash
# build / refresh (the only agent step is semantic extraction, with parallel subagents)
kg_refresh.sh prepare        # manifest -> stage _corpus/ -> copy to a scratch OUTSIDE the repo
                             # node/edge extraction + clustering -> HTML/JSON/report   <- agent step
kg_refresh.sh finalize       # copy artifacts to output/ + leak-check (nothing outside data/)

# query (zero LLM: kg_query.sh reads output/graph.json directly)
kg explain <ticket|topic>    # a node's neighbours    <- the most common use
kg path <A> <B>              # shortest path A<->B
kg find <substr>             # discover a node's exact name
```

> **`kg-refresh` in Codex.** `/graphify`'s extraction dispatches **general-purpose subagents**. Codex has
> subagents built in, so the Codex version of the skill asks for one `worker` per extraction chunk and keeps
> the deterministic bookends unchanged. That path is **UNTESTED** with graphify (no live session here); the
> first real run should be checked against the last good graph. Fallback: run only the extraction step from
> Claude Code. The contributor path (`kg_refresh.sh request`) needs no subagents and works as-is.

**Gotcha that holds the pipeline together:** `graphify` honours `.gitignore` and all of `data/` is ignored →
running the detector in place finds 0 files; the corpus is staged in a scratch outside the repo and the
artifacts are copied back. That's why `kg-refresh` is a skill and not a script.

### The real output (see [`output/`](./docs/knowledge-graph/output/))

- [`graph.html`](./docs/knowledge-graph/output/graph.html) — interactive vis-network visualisation. The deck
  screenshot is regenerated with [`presentation/capture_kg_graph.py`](./presentation/capture_kg_graph.py) →
  `presentation/kg_graph.png`.
- `graph.json` — NetworkX node-link; **typed** edges (`relation`) with `confidence`
  (`EXTRACTED`/`INFERRED` + score). This is what `kg_query.sh` reads.
- [`GRAPH_REPORT.md`](./docs/knowledge-graph/output/GRAPH_REPORT.md) — **507 nodes · 672 edges · 35
  communities**; **92% `EXTRACTED`** · 7% `INFERRED`; god-nodes and "surprising connections". The communities
  map to real danger zones ("Letter-End & Run-in Titles", "Title Detection Failures", "PDF Extractor Cascade"…).

### Hook-in and lifecycle

Hooked into the **history-first** rule of `AGENTS.md` (stage 1, Orient): run `$kg <ticket|topic>`
*before* grepping `data/changes/`; one call surfaces the related tickets + the danger zone to read. Honesty:
the real gain is **recall in dense zones**; `EXTRACTED` = reliable, `INFERRED` = a lead to verify. It is a
**derived** artifact: rebuilt wherever the corpus is (§15).

> **Correction: "derived" is a property of the file, not of the folder.** Inside the generated tree lives a
> **hand-authored** file — the curated community names — that nothing regenerates. Measured on a real rebuild,
> **under 1% survived**, and even after fixing the cause only ~38% carried across. Classify **per file**:
> *source*, *derived*, and **"authored but living inside the derived tree"** — the third always travels. Stamp
> the overlay with a **fingerprint of the graph** it was built against; a per-file sync cannot express
> atomicity, so the check has to live in the data.

> **Cost — honest.** "No LLM at query time" is **not** "free": the expensive reasoning is paid **once** when
> building the graph; each `kg` query is then a deterministic algorithm over `graph.json` → **zero
> inference**, plus the cost of reading a short output. Paid once, collected on every use — from any agent.

---

# Appendix

## A. Equivalence table

| Concept | Claude Code | Pi (1.5.0) | Codex CLI (0.175.0) |
|---|---|---|---|
| Install | `npm i -g @anthropic-ai/claude-code` / installer | installer or `npm i -g @earendil-works/pi-coding-agent` | `npm i -g @openai/codex` |
| Binary | `claude` | `pi` | `codex` |
| Auth | `/login`, `ANTHROPIC_API_KEY` | `/login`, provider env vars | `codex login` (ChatGPT or API key), `CODEX_API_KEY` for one exec run |
| Local models | gateway / `ANTHROPIC_BASE_URL` | llama.cpp provider, `models.json` | `--oss --local-provider ollama\|lmstudio` |
| Headless | `claude -p` | `pi -p </dev/null` | `codex exec` (read-only by default) |
| Global instructions | `~/.claude/CLAUDE.md` | `~/.pi/agent/AGENTS.md` | `~/.codex/AGENTS.md` (or `AGENTS.override.md`) |
| Project instructions | `CLAUDE.md` (+ nested, `@imports`) | cwd + ancestors, one per dir | git root → cwd, one per dir, concatenated, 32 KiB cap |
| Scoped rules | `.claude/rules/` | none | none; AGENTS.md per folder |
| Auto-memory | `MEMORY.md` | none | memories (off by default) |
| Sandbox | optional | none built in | `read-only` / `workspace-write` / `danger-full-access` (OS-enforced) |
| Approvals | prompts + allowlist | none | `on-request` / `untrusted` / `never`; auto review |
| Command policy | `settings.json` allow/deny | extension | `.rules` `prefix_rule` (forbidden > prompt > allow) |
| Sessions | `claude -c` / `-r`, `/rewind` | `pi -c`, `/tree`, `/fork` | `codex resume`, `codex fork`, `/side`, `/export` |
| Compaction | auto + `/compact` | auto + `/compact` | auto + `/compact`, `/recap` |
| Plan mode | built in | none | `/plan` |
| MCP config | `.mcp.json`, `claude mcp add` | `.pi/mcp.json`, `pi mcp add` | `[mcp_servers.<name>]` in `config.toml`, `codex mcp add` |
| Skills | `.claude/skills`, `/name` | `.pi/skills`, `/skill:name` | `.agents/skills`, `~/.agents/skills`, `$name` |
| Plugins | `/plugin install` | `pi install` | `codex plugin`, marketplaces |
| Subagents | `.claude/agents/` | none built in | roles `default`/`worker`/`explorer` + `.codex/agents/*.toml` |
| Agent Teams | built in | no | no |
| Hooks | `settings.json` hooks (exit 2) | TypeScript extensions | `hooks.json` (PreToolUse… exit 2), trusted per hash |
| CI | GitHub Action | own workflow | `openai/codex-action@v1` |
| GSD | supported | not supported | listed as a target; not tested here |

## B. Gotchas checklist

1. Project `.codex/` (config, rules, hooks, agents) loads **only in trusted projects**; in CI pass `--trust` deliberately.
2. `codex exec` is **read-only by default**; `--full-auto` was removed (use `--sandbox workspace-write`).
3. `-c key=value` is deprecated in 0.175.0 and limited to legacy keys; `-p` now loads `$CODEX_HOME/<name>.config.toml`.
4. A TOML key written after a table header belongs to that table: `project_doc_max_bytes` under `[sandbox_workspace_write]` is ignored (`codex doctor` warns).
5. Prefix rules do not see `git -C repo push` or `bash -c "git push"`: pair them with the hook.
6. Hooks must be reviewed and trusted (`/hooks`); editing the hook changes its hash and asks again.
7. A `sandbox_mode` in a custom agent file is ignored: the subagent keeps the parent's permissions.
8. Codex spawns subagents only when asked; say so in AGENTS.md or the skill when you want them.
9. Memories are off by default and per machine; they are hints, not the record.
10. Skills: `$name`, not `/name`; unknown frontmatter keys are ignored; description quality decides implicit invocation.
11. `.git`, `.agents` and `.codex` stay read-only in the `:workspace` profile: the agent cannot edit its own rules or skills from inside the sandbox.
12. Progress goes to stderr, the final message to stdout: capture stdout or use `-o`.
13. Codex releases often: re-run `codex doctor` and the `execpolicy check` lines after every upgrade.

## C. Sources

Verified **2026-12-10, Codex CLI 0.175.0** — re-check before reuse.

- Codex documentation: <https://developers.openai.com/codex> (pages cited by name: install, agents-md, memories,
  config, permissions, rules, hooks, skills, plugins, subagents, mcp, non-interactive mode, GitHub Action, changelog)
- Source: <https://github.com/openai/codex> (commit `42c3109`, tag `rust-v0.176.0`)
- GitHub Action: <https://github.com/openai/codex-action>
- npm: <https://www.npmjs.com/package/@openai/codex>
- Agent Skills spec: <https://agentskills.io>
- Research notes for this course: [`docs/research/CODEX_FINDINGS_2026-12-10.md`](./docs/research/CODEX_FINDINGS_2026-12-10.md)
