# Codex CLI — Speaker guide (course in three parts)

> Versión en español: [`GUIA_PRESENTACION.md`](./GUIA_PRESENTACION.md)

> Deck: [`presentation/Codex_Presentation.pptx`](./presentation/) (37 slides; regenerate with
> [`presentation/build_pptx_codex.py`](./presentation/build_pptx_codex.py)).

> Narrative guide for the course/workshop. It is written for the **speaker**: each section maps to a block of
> slides in the deck and includes the story to tell, the key points and a closing line. Audience: **technical /
> developers**. This is the **Codex CLI volume** of the series, volume 5 after Claude Code, Cursor, Pi and GitHub
> Copilot, with OpenClaw as volume 6. Same structure and section numbering.
>
> The deck is **a single presentation** with **three distinct parts**:
> - **Part 1 — Codex CLI:** the tool — sandbox first, approvals second, rules third.
> - **Part 2 — The methodology:** how you actually work with an agent in production. It is **tool-agnostic** —
>   demonstrated with Codex, born in Claude Code (section 10 is the transfer).
> - **Part 3 — The ticket knowledge graph:** the same complete case built with **graphify** as in the other
>   volumes; the `kg` skill works unchanged in Codex.
>
> Implementation detail lives in [`TECHNICAL_GUIDE.md`](./TECHNICAL_GUIDE.md) and [`examples/`](./examples/).
> [`docs/`](./docs/) is reference material from a real installation (sanitised and pseudonymised). **Live demos by
> slide:** [`DEMO_RUNBOOK.md`](./DEMO_RUNBOOK.md).
>
> **Verification note:** every Codex claim comes from
> [`docs/research/CODEX_FINDINGS_2026-12-10.md`](./docs/research/CODEX_FINDINGS_2026-12-10.md), verified on
> **2026-12-10 against Codex CLI 0.175.0**. **[TESTED]** means run locally without a model call; **UNTESTED**
> means it needs a signed-in session (rehearse it with the runbook); **NOT DOCUMENTED** means no source says.
> Codex moves fast: re-check before you give the course.

---

## Index

**Part 1 — Codex CLI**

0. [What Codex CLI is (framing)](#0-what-codex-cli-is) — slides 1–2
1. [Install, auth, modes and models](#1-install-auth-modes-and-models) — slides 3–6
2. [Instructions and permissions](#2-instructions-and-permissions) — slides 7–10
3. [Sessions, context and plan mode](#3-sessions-context-and-plan-mode) — slides 11–13
4. [MCP](#4-mcp) — slide 14
5. [Skills and plugins](#5-skills-and-plugins) — slide 15
6. [Subagents](#6-subagents) — slides 16–18
7. [Hooks and automation](#7-hooks-and-automation) — slides 19–20

**Part 2 — The methodology (agnostic)**

8. [The methodology: principle, workflow, five-check gate](#8-the-methodology) — slides 21–24
9. [The method's tools: CodeGraph, Serena, GSD…](#9-the-methods-tools) — slides 25–29
10. [Transferring the methodology: from Claude Code to Codex](#10-transferring-the-methodology) — slide 30
11. [Machine synchronization (tarball + S3)](#11-machine-synchronization) — slide 31

**Part 3 — The ticket knowledge graph (graphify)**

12. [The ticket knowledge graph](#12-the-ticket-knowledge-graph) — slides 32–36
13. [Closing](#13-closing) — slide 37

---

# PART 1 — Codex CLI

## 0. What Codex CLI is

*Slides 1–2 (title, agenda).*

**Story:** Codex CLI is OpenAI's open-source terminal coding agent (`github.com/openai/codex`, Apache-2.0), written
in Rust and installed through npm. This course was researched on **0.175.0** (10 December 2026).

The framing for Part 1: Pi, the previous agent in the series, shipped almost nothing and asked you to build the
policy. Codex is the opposite case. It ships an **operating-system sandbox**, an **approval policy**, a **rules
language** for commands, **hooks**, **subagents** and a **plan mode**. The question is no longer "how do I build the
guard rails?" but "which rail enforces which part of the method, and where are the holes between them?".

**Agenda (slide 2):** Part 1 is seven sections (install → instructions and permissions → sessions, context and plan
→ MCP → skills → subagents → hooks and automation); Part 2 is four (flow, tools, transfer, ops); Part 3 is the
ticket graph and the close.

Closing line: *"Codex hands you the guard rails. Our job is to know which one holds which rule."*

---

## 1. Install, auth, modes and models

*Slides 3 (Part 1 divider), 4 (install and auth), 5 (modes and config), 6 (local models).* Reference:
[`TECHNICAL_GUIDE.md` §1](./TECHNICAL_GUIDE.md#1-installation-and-cli).

**Story (slide 4):** installing is one line; signing in is one command. Spend the time on `codex doctor`, because it
is the cheapest verification tool in the whole course.

```bash
npm i -g @openai/codex          # [TESTED] codex-cli 0.175.0
codex login                     # ChatGPT account or API key
codex doctor                    # config, auth, MCP, sandbox
cd your-project && codex        # then /model and /status
```

- `CODEX_API_KEY` works inline for a single `codex exec` run.
- Coming from Claude Code: `/import` brings setup, the project and recent chats.
- Version gotchas worth saying out loud: `-c key=value` is deprecated in 0.175.0, `-p` now loads a profile file
  (`$CODEX_HOME/<name>.config.toml`) and `--full-auto` is gone from `codex exec`. Old tutorials use all three.

**Story (slide 5):** one binary, several surfaces (TUI, `codex exec`, `codex review`, resume and fork, the app server
and the GitHub Action), and one configuration file. The key sentence: **the project config loads only in trusted
projects**. An untrusted checkout silently ignores `.codex/` — rules, hooks and custom agents included.

**Story (slide 6):** local models through `--oss` with Ollama or LM Studio; the defaults (`gpt-oss:20b`) come from the
source. The point for the method is that none of the gates depends on the model: sandbox, rules and hooks behave the
same. For a 4 GB GPU, send people to the Pi volume.

Closing line: *"Install is trivial. What matters is that the sandbox is on before the first prompt."*

---

## 2. Instructions and permissions

*Slides 7 (AGENTS.md), 8 (memories), 9 (sandbox and approvals), 10 (rules).* Reference:
[`TECHNICAL_GUIDE.md` §2–3](./TECHNICAL_GUIDE.md#2-memory).

### Slide 7 — AGENTS.md: root to cwd, closer wins

Codex reads a global `~/.codex/AGENTS.md`, then every `AGENTS.md` from the git root down to the working directory,
at most one per directory, and concatenates them root first, so the closest file wins. We rendered the real prompt
with `codex debug prompt-input` to prove the order [TESTED]. Cap: 32 KiB. No `@imports`, no globs. The two-level
pattern from the other volumes carries over unchanged: pointers in AGENTS.md, detail in `data/changes/`.

### Slide 8 — Memories

Codex can generate memories from past chats, but they are off by default and the documentation itself says required
team guidance belongs in AGENTS.md. Use them as hints; the record stays in `STATUS.md`, `FOLLOWUPS.md`,
`SHARP_EDGES.md` and knowledge items. `$day end` sweeps anything useful into a knowledge item.

### Slide 9 — Sandbox first, approvals second

Two different questions. The **sandbox** answers *what can the process touch* and is enforced by the operating
system: `read-only` (the default for `codex exec`), `workspace-write`, `danger-full-access`. **Approvals** answer
*when must it ask a human*: `on-request`, `untrusted`, `never`. Our config: `on-request` + `workspace-write` with the
network off, and `codex doctor` reports 0 warnings [TESTED]. Mention that `.git`, `.agents` and `.codex` stay
read-only in the workspace profile: the agent cannot rewrite its own rules from inside.

### Slide 10 — Rules: the human owns the external

The rules file is where the methodology's central rule becomes code: `git push` and `gh pr create|merge|…` are
`forbidden`, read-only `gh pr view|list|diff|checks` are `allow`, `npm audit` and the staging deploy are `prompt`.
Show the `codex execpolicy check` output live; it needs no sign-in [TESTED]. Then show the hole honestly: a prefix rule
does not see `git -C repo push` or `bash -c "git push"`. That is why there is also a hook (slide 19).

Closing line: *"The sandbox is a guarantee from the operating system; an approval is a question to a human; a rule is a
decision written down. We use all three."*

---

## 3. Sessions, context and plan mode

*Slides 11 (sessions), 12 (context), 13 (plan mode).* Reference:
[`TECHNICAL_GUIDE.md` §4–6](./TECHNICAL_GUIDE.md#4-sessions).

**Slide 11:** `codex resume`, `codex fork`, `/side` for a detour, `/export` to markdown. A resumed thread helps you
continue; it is not the record.

**Slide 12:** what fills the window (system text, the AGENTS.md chain, the skills list, MCP tools, the conversation);
`/status`, `/compact`, `/recap`. Prompt caching is automatic on the OpenAI side: keep the prefix stable (do not edit
AGENTS.md or toggle MCP servers mid-session).

**Slide 13:** Codex has a plan mode (`/plan`) and goals (`/goal`). That is welcome, and it does not replace the plan
gate: the plan the human agrees is a file in `data/changes/<id>/`, written with `$methodology-plan`. Leaving Plan mode
is not approval; the human says yes to the file, in words.

Closing line: *"Plan mode protects the session; the plan file protects the team."*

---

## 4. MCP

*Slide 14.* Reference: [`TECHNICAL_GUIDE.md` §7](./TECHNICAL_GUIDE.md#7-mcp).

Same servers as in the other volumes, different file: one `[mcp_servers.<name>]` table per server in `config.toml`.
stdio or streamable HTTP; `enabled_tools` to keep only the tool the method uses; `enabled = false` to keep Playwright
out of the prompt until the outbound gate needs it; per-tool `approval_mode`. Subagents inherit the servers.

Closing line: *"Every enabled tool is paid for in every turn. Enable what the method uses, when it uses it."*

---

## 5. Skills and plugins

*Slide 15.* Reference: [`TECHNICAL_GUIDE.md` §8](./TECHNICAL_GUIDE.md#8-skills-and-plugins).

The same `SKILL.md` as in Claude Code, Cursor and Pi, under `.agents/skills/` or `~/.agents/skills/`. Codex ignores the
keys it does not know, and we checked that the nine kit skills are listed [TESTED]. Invocation changes once more: `$day
start`. Only name, description and path enter the prompt; a skill that must never fire on its own gets
`allow_implicit_invocation: false`. Plugins can bundle skills, MCP servers and hooks; the course needs none.

Closing line: *"Fifth agent, same skill file. Only the first character of the command changes."*

---

## 6. Subagents

*Slides 16 (built in), 17 (a read-only scout), 18 (subagents or parallel runs).* Reference:
[`TECHNICAL_GUIDE.md` §9](./TECHNICAL_GUIDE.md#9-subagents).

**Slide 16:** roles `default`, `worker`, `explorer`, plus custom TOML agents in `.codex/agents/`. Codex spawns them
only when the user, AGENTS.md or a skill asks; we read that sentence in the rendered prompt [TESTED]. Custom agents
load only in trusted projects; ours appeared only after trust.

**Slide 17:** the honest detail. A subagent inherits the parent's sandbox, and a `sandbox_mode` line in the role file
is ignored (the source has a test for exactly that). So "read-only" in a role is an instruction. When read-only must
be enforced, use a disposable run: `codex exec --ephemeral --sandbox read-only ...`.

**Slide 18:** subagents for side quests whose noise should die outside the main thread; parallel `codex exec` runs for
long or partitioned work. No Agent Teams: partition first, integrate by hand.

Closing line: *"A role narrows the job; only the sandbox guarantees the limit."*

---

## 7. Hooks and automation

*Slides 19 (hooks), 20 (automation).* Reference: [`TECHNICAL_GUIDE.md` §10–11](./TECHNICAL_GUIDE.md#10-hooks).

**Slide 19:** `hooks.json` with a `PreToolUse` hook on `Bash` that runs `block_external_git.py`. It reads the command
from stdin and exits 2 with a reason for `git push` in any form, PR writes, releases and writing `gh api` calls.
Hooks are reviewed and trusted per content hash (`/hooks`). Be explicit about the evidence: the script has unit tests
with a known-answer canary [TESTED]; inside a live session it is UNTESTED here, so rehearse it before the talk.

**Slide 20:** `codex exec` is read-only by default; an untrusted checkout ignores `.codex/`; progress goes to stderr
and the final message to stdout; in GitHub Actions, `openai/codex-action` takes the key as a step input. The pattern:
the agent writes a review file; a human-owned step decides what to post.

Closing line: *"AGENTS.md asks; rules and the hook enforce. In CI, the agent writes and a human publishes."*

---

# PART 2 — The methodology (tool-agnostic)

## 8. The methodology

*Slides 21 (Part 2 divider), 22 (principle), 23 (11-stage flow), 24 (five-check gate).* Reference:
[`TECHNICAL_GUIDE.md` §12](./TECHNICAL_GUIDE.md#12-methodology). Material:
[`examples/methodology/`](./examples/methodology/) (sanitised).

**Story:** tools without a method = fast chaos. This is the most valuable part of the course: how you actually
work with a coding agent on a project in production. It is the one we use, under constant revision. Codex gives the
method teeth: sandbox, rules and a hook enforce what AGENTS.md asks for, so the method decides *what* and the tool
guarantees *that*.

### Slide 22 — The principle
> **The agent is a disciplined collaborator, not an autopilot. Autonomy is earned per-decision, not granted
> wholesale.** The agent owns research, plans, implementation, tests and documentation; the human owns go/no-go
> decisions, scope, and **every external action** (push, PR, deploy).

### Slide 23 — The 11-stage workflow

![Workflow — 11 stages](./examples/methodology/flow.png)

1. **Orient** — history-first AND status-first (`$kg` + `STATUS.md` + `git`/`gh`). In Codex, `AGENTS.md`
   points at the ledgers.
2. **Inbound triage** — is the symptom real in the **output contract**? If not → push back, no code.
3. **Regression vs. pre-existing** — reproduce against the previous state.
4. **Investigate** — **deterministic oracle** first; the model is reserved for verifying.
5. **Plan** — `/plan` to explore without edits, then the plan is a **file** under `data/changes/<ticket>/` that
   the human agrees (`$methodology-plan` fills the template).
6. **Implement** — TDD: RED (for the right reason) → GREEN, minimal change.
7. **Verify** — unit + scoped + regression + the **five-check outbound gate** (slide 24).
8. **Document** — why + what + handover + acceptance criteria, each thing **once**.
9. **Sanitize** — `$sanitise-diff` scans the **added lines**.
10. **Handoff** — the agent does **not** push/PR/deploy; `.rules` and the hook guarantee it. The human does.
11. **Review + persist** — triage review findings like a human's; `$kg-refresh` if the graph should see
    the new ticket (see Part 3); lessons into `PLAYBOOK.md`.

> **Where is the cost?** The tools provide facts with no inference; the agent reads, reasons and decides — and
> that costs. The method **concentrates** the cost: cheap in 1–3 and 9, expensive in 5–6–7. Table:
> [`examples/methodology/WORKFLOW.md`](./examples/methodology/WORKFLOW.md). Worked case:
> [`examples/methodology/REAL_EXAMPLE.md`](./examples/methodology/REAL_EXAMPLE.md) — QA bug "a field shows empty
> in the UI but it's in the PDF" → contract confirms → pre-existing → a deterministic `_diag_pdf.py` gives the
> cause with no model call → plan agreed → RED → structural fix → verified via the wrapper and inside the
> deployed image → sanitise → the human pushes.

**Revision 2026-12-06.3.** Stage 6 is now a gate: once the test is RED, the author may not weaken it. The gate script diffs the test against the RED commit; only the human approves a weakening, with a reason.

### Slide 24 — The outbound gate is five checks

**(0)** canary the measuring instrument on a known-answer case; **(1)** reproduce at the real output stage (the
*wrapper*, not an internal `extract()`); **(2)** assert on the **member list**, never on a total; **(3)** verify
inside the **deployed image**; **(4)** **look** at the rendered output.

Five ways a green gate proves nothing, all real: a **broken instrument** (a probe whose own `try/except` turns
errors into a plausible `False` for every case); a **total that matches** (+1 and −1 cancel); a **gate that
couldn't fail** (a detector firing on 0 of 190 corpus documents reads the same whether right or broken); a
**canary that never applied the real perturbation** (synthetic test 100% recovery, real rebuild <1%); a
**structural gate read as semantic** (everything present and wired while 56% of names were wrong).

Closing line: *"The model doesn't earn trust for free: it earns it decision by decision, with evidence — and the sandbox is not a substitute for evidence."*

**Revision 2026-12-06.3.** The failure that looks like success: a guard whose check never runs, a counter whose pattern never matches. Code review and tests both miss it; only a case that should fail catches it.

---

## 9. The method's tools

*Slides 25 (prevalence), 26 (CodeGraph), 27 (Serena), 28 (GSD), 29 (oracles, Playwright, Context7, kg).*
Reference: [`TECHNICAL_GUIDE.md` §13](./TECHNICAL_GUIDE.md#13-the-methods-tools). Detail:
[`examples/methodology/tools.md`](./examples/methodology/tools.md),
[`examples/codegraph/`](./examples/codegraph/), [`examples/serena/`](./examples/serena/),
[`examples/gsd/`](./examples/gsd/).

### Slide 25 — The precedence: cheap → expensive, deterministic → probabilistic

Codex has no scoped rules, so the rule lives in `AGENTS.md`: *"`codegraph_explore` first (treat the source it
returns as already read); Serena `find_referencing_symbols` before rename/delete; grep/read only for
literals."* And it only works if those tools are **enabled** — `enabled_tools` in the MCP table.

| Stage | Tool |
|---|---|
| Orient (1) | `$kg` · `STATUS.md` · `git` · `gh` |
| Navigate (4) | CodeGraph `codegraph_explore` (MCP) |
| Refactor-check (4–6) | Serena `find_referencing_symbols` (MCP) |
| Diagnose (4) | Deterministic oracle (`_diag_*.py`, parser, validator) |
| Environment (4) | Cloud CLI with a read-only profile |
| Contract (2, 7) | Playwright MCP (enabled for the gate) |
| Deployed (7) | Docker — repro inside the runtime image |
| Only at the end (7) | The agent's call — to verify, not to diagnose |

### Slide 26 — CodeGraph in Codex: one MCP table

Tree-sitter → SQLite index (`.codegraph/`), local, no API keys; one query returns source + call paths + blast
radius + test-coverage flags. Register it with `codex mcp add codegraph -- codegraph serve --path <repo> --mcp` or a
`[mcp_servers.codegraph]` table with `enabled_tools = ["codegraph_explore"]`, so only that tool enters the prompt. No
`${workspaceFolder}`-style variable is documented: use an absolute `--path`. Subagents inherit the server.

### Slide 27 — Serena

Semantic navigation via LSP: `find_symbol`, `get_symbols_overview`, `search_for_pattern`, and above all
`find_referencing_symbols` — disambiguates `Invoice.process` from `Refund.process`, which CodeGraph's flat impact
can't. Serena ships a `codex` context preset; the server table was **not run under Codex in this volume** — say so.

### Slide 28 — GSD: the reference, not a dependency

GSD (discuss → plan → execute → verify, `gsd-*` agents, `.planning/`) lists Codex among its targets; it was not
installed or tested here. The Codex-only equivalent: phase files in `data/changes/`, `/plan` for the planning phase,
`$methodology-plan` for the template, and a read-only custom agent for plan and diff review. **Honesty:** the real
project doesn't run GSD either — the 11-stage workflow + `data/changes/` fits per-ticket fixes on a production service.

### Slide 29 — Oracles, Playwright, Context7, kg

Home-grown oracles (`_diag_*.py`) are loose code the agent runs from its shell tool — the cheap, reproducible answer.
Playwright reproduces the symptom where the consumer sees it; Context7 gives live library docs. Playwright
stays `enabled = false` until the gate needs it. Setup and smoke runbook:
[`docs/ai-agents-code-methodology/AGENT_SETUP_TOOLS.md`](./docs/ai-agents-code-methodology/AGENT_SETUP_TOOLS.md).

| # | Tool | Minimum smoke in Codex |
|---|---|---|
| 1 | CodeGraph | `codex mcp list` shows `codegraph`; then ask for `codegraph_explore` on a known symbol |
| 2 | Serena | `find_referencing_symbols` on a known method |
| 3 | Playwright | open `https://example.com`, read the title |
| 4 | Context7 | current docs for a library |
| 5 | kg | `$kg explain <topic>` |

Closing line: *"The classic inversion — pulling the model in to diagnose — is exactly what this order avoids: the model verifies; the oracles diagnose."*

---

## 10. Transferring the methodology

*Slide 30.* Reference: [`TECHNICAL_GUIDE.md` §14](./TECHNICAL_GUIDE.md#14-transferring-the-methodology). Kit:
[`docs/ai-agents-code-methodology/CODEX_ADAPTATION.md`](./docs/ai-agents-code-methodology/CODEX_ADAPTATION.md) +
ready-to-copy surface [`docs/ai-agents-code-methodology/codex/`](./docs/ai-agents-code-methodology/codex/).

**Story:** the proof that Part 2 is agnostic — the fifth agent in the series, and the one with the most built in.
Porting to Pi showed what was discipline; porting to Codex shows which product features can carry it.

**What travels unchanged:** plan → agree → implement · verify on the consumer's contract · solve the general
class · durable trail · the human owns the external.

**What changes — the surface:**

| Claude Code | Codex CLI |
|---|---|
| `CLAUDE.md` (+ nested, `@imports`) | `AGENTS.md` from the git root to the cwd; one per directory; 32 KiB; no imports |
| `.claude/rules/` | none — an `AGENTS.md` in the service folder |
| Skills `~/.claude/skills/` | `~/.agents/skills/` / `.agents/skills/` — same `SKILL.md`, invoked `$name` |
| `settings.local.json` allowlist | sandbox + approvals + `.rules` |
| Hooks | `hooks.json` (`PreToolUse`, exit 2) |
| Plan mode | `/plan` + a plan file the human agrees |
| Subagents / Agent Teams | built-in roles + `.codex/agents/*.toml` — no Teams |
| `claude -p` | `codex exec` (read-only by default) |
| auto-memory | memories, off by default — the ledgers stay the record |
| GSD | optional; not tested here |

**The kit:** `CODEX_ADAPTATION.md` plus `codex/` — `AGENTS.md.example`, `config.toml.example`, `rules/default.rules`,
`hooks.json.example` with `hooks/block_external_git.py` and its tests, `agents/explorer-readonly.toml`, and skills
`day`, `atlassian`, `evidence`, `preview`, `kg`, `kg-refresh`, `methodology-plan`, `sanitise-diff`, `knowledge-capture`
with invocation fixed to `$name`. The pack also carries the Cursor, Pi and Copilot adaptations.

**`kg-refresh` in Codex:** the extraction step asks for `worker` subagents, so the whole rebuild can run in Codex.
That path is UNTESTED with graphify; the fallback is to run that one step in Claude Code.

Closing line: *"Claude Code → Cursor → Pi → Copilot → Codex, and the gates didn't move. Tools get replaced; the
discipline travels."*

---

## 11. Machine synchronization

*Slide 31.* Reference: [`TECHNICAL_GUIDE.md` §15](./TECHNICAL_GUIDE.md#15-machine-sync). Material:
[`examples/methodology/machine-sync.md`](./examples/methodology/machine-sync.md),
[`docs/synchro/`](./docs/synchro/), scripts in [`examples/methodology/s3-sync/`](./examples/methodology/s3-sync/).

**Story:** the same principles applied to **ops**.

**A — Bring-up: tarball + USB (asymmetric).** Outbound = full copy; inbound = `data/` delta only (the code is on
GitHub). For Codex, add **`~/.codex/`** (config, rules, hooks, agents, `AGENTS.md`) and **`~/.agents/skills/`** to the
bring-up — but treat **`auth.json` as a machine-local secret**, like `.aws`. Re-pin CodeGraph's `--path` in
`config.toml` on the target and trust the repos again. Sessions and memories live under `~/.codex/`. WSL doesn't
auto-mount a late USB; verify the copy byte by byte.

**B — The shared record over S3.** The tarball solves *transport*, not *sharing*:
- Narrow scope, widened in reviewed phases (every widening is a security event — canary the scanner first).
- **Write via sync, read via a read-only mount** — object storage has no locking.
- Dry-run by default; `--delete` a separate opt-in; deliberate deletion through `delete.sh` with a tombstone.
- **Guard both directions:** a pull clobbers you, a push clobbers your colleague (11 lines lost, no error).
- **One publisher** for the derived graph; "derived" is per file, not per folder; pairs move together.
- Recovery **expires** (noncurrent versions after 30 days).
- **The machine has a role:** `MACHINE_NAME` / `MACHINE_ROLE` → machine-local `IDENTITY.md`, and `AGENTS.md`
  points at it. The habit is a routine, not a paragraph: **`$day start`** and **`$day end`**.

Closing line: *"When the durable trail goes from one machine to a team, the agent has to know which machine it's on before it acts."*

**Revision 2026-12-06.3.** Guard v2 keeps your unpushed edit on a pull, skips a stale file on a push, and stops on a both-sides edit. Make an overwrite reversible before you make it, then make it unnecessary.

---

# PART 3 — The ticket knowledge graph (graphify)

## 12. The ticket knowledge graph

*Slides 32 (divider), 33 (12a), 34 (12b), 35 (12c), 36 (12d).* Reference:
[`TECHNICAL_GUIDE.md` §16](./TECHNICAL_GUIDE.md#16-ticket-knowledge-graph). Material:
[`docs/knowledge-graph/`](./docs/knowledge-graph/), summary [`docs/KNOWLEDGE_GRAPH.md`](./docs/KNOWLEDGE_GRAPH.md).

**Story:** the same complete case as in the other volumes. If CodeGraph indexes the *code*, this graph indexes
the **project's memory** — writeups, sharp edges, runbooks, memory notes — and answers *"what broke before near
here?"* in one call, **with no LLM**. Built with **graphify** (CodeGraph is only the analogy). The copy in this
repo is **pseudonymised**: ticket keys and client names were replaced consistently, so the structure is intact.

### 12a. The problem and the design (slide 33 — [`design.md`](./docs/knowledge-graph/design.md))
~540 writeup files; a "new" bug almost always has prior context that constrains the fix. A **diffable**
[`manifest.txt`](./docs/knowledge-graph/manifest.txt) (~116 files, ~196k words), hard exclusions (binaries,
repeated handovers, stale travel copies). Phase 1 was a spike with a keep/extend/replace decision — graphify was
enough.

### 12b. The pipeline and the skills in Codex (slide 34)
```
kg_refresh.sh prepare   # manifest -> stage _corpus/ -> scratch OUTSIDE the repo
(semantic extraction)   # the only agent step — dispatches parallel SUBAGENTS
kg_refresh.sh finalize  # artifacts to output/ + leak-check
```
- graphify honours `.gitignore` and all of `data/` is ignored → in place it finds 0 files; hence the scratch.
- **In Codex:** `$kg` works unchanged — deterministic scripts. `$kg-refresh` keeps the tested bookends and asks
  for `worker` subagents for the extraction step; that step is **UNTESTED** with graphify until a first real run.
  Fallback: the semantic step in Claude Code.

### 12c. The real output (slide 35 — [`GRAPH_REPORT.md`](./docs/knowledge-graph/output/GRAPH_REPORT.md))
**507 nodes · 672 edges · 35 communities**; 92% `EXTRACTED`, 7% `INFERRED` (mean confidence 0.7). Communities
map to real danger zones ("Letter-End & Run-in Titles", "Title Detection Failures", "PDF Extractor Cascade"…);
god-nodes are a free onboarding list; "surprising connections" surface twin lessons nobody linked by hand. The
screenshot is [`presentation/kg_graph.png`](./presentation/kg_graph.png), re-captured from the pseudonymised
`graph.html`.

### 12d. Usage and hook-in (slide 36)
```bash
kg_query.sh explain <ticket|topic>   # neighbours  <- most common
kg_query.sh path <A> <B>             # shortest path
kg_query.sh find <substr>            # exact node name
# in Codex: $kg explain <topic>
```
Hooks in at **stage 1 (Orient)** — the history-first rule in `AGENTS.md`: `$kg` before grepping
`data/changes/`. It points to *what to read*; it doesn't replace reading. Derived parts rebuild wherever the
corpus is; hand-authored files inside the tree (the curated community names) always travel.

> "No LLM in the query" is not "free" — the expensive inference is paid once in `kg-refresh`; each query is a
> deterministic algorithm whose only cost is the agent reading a short output. Closing line: *"Reason once, retrieve a thousand times."*

Closing line: *"One semantic step at build time, zero LLM at query time. The graph is the map; the agent, the guide — whichever agent you ask from."*

---

## 13. Closing

*Slide 37.*

**Part 1 — the tool:** Codex installs in one line and ships the guard rails: an OS sandbox, an approval policy, a
rules language, hooks, subagents and plan mode. `AGENTS.md` loads from the git root to the cwd; memories are hints,
off by default; MCP is one TOML table per server; skills are the same `SKILL.md` invoked as `$name`; custom agents
narrow a role but keep the parent's sandbox; automation is `codex exec` (read-only by default) and the GitHub Action.

**Part 2 — the method:** the 11-stage workflow with deterministic gates and a five-check outbound gate; the
cheap→expensive tool order; GSD optional; the discipline transfers with `CODEX_ADAPTATION.md` + `codex/`; the durable
trail goes from transport to sharing with per-machine identity.

**Part 3 — the graph:** 507 nodes, 672 edges, 35 communities — history-first with no LLM, queryable from Codex with
the same skill.

**The series:** Claude Code → Cursor → Pi → GitHub Copilot → Codex → **OpenClaw next** (`openclaw_code_ml_engineer`).
Same `SKILL.md`, same gates, different surface each time.

Closing line: *"From chatting with an assistant to a system — in any agent. Codex brings the rails; the method decides
where they go."*

**References:** <https://developers.openai.com/codex> · <https://github.com/openai/codex> ·
<https://github.com/openai/codex-action> · CodeGraph <https://github.com/colbymchenry/codegraph> · Serena
<https://github.com/oraios/serena> · graphify <https://graphify.net>. Verified 2026-12-10, Codex CLI 0.175.0 —
Codex moves fast, re-check before reuse.
