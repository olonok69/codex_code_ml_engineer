# DEMO_RUNBOOK — Codex CLI presentation (37 slides)

> Versión en español: [`DEMO_RUNBOOK_ES.md`](./DEMO_RUNBOOK_ES.md)

Runbook for the **presenter**. Commands are bash (macOS, Linux, WSL2). Codex facts checked against **Codex CLI
0.175.0 on 10 Dec 2026** — see [`docs/research/CODEX_FINDINGS_2026-12-10.md`](./docs/research/CODEX_FINDINGS_2026-12-10.md).
Speaker guide: [`SPEAKER_GUIDE.md`](./SPEAKER_GUIDE.md) · Deck: [`presentation/Codex_Presentation.pptx`](./presentation/) ·
Reference: [`TECHNICAL_GUIDE.md`](./TECHNICAL_GUIDE.md).

> Demos that call a model need `codex login` (ChatGPT account or API key). Lines marked **[TESTED]** were run during
> the research without a model call; everything else follows the documented behaviour and must be rehearsed on the
> presenter's machine first. In particular, the hook firing inside a live session, subagent spawning and MCP calls
> are **UNTESTED** here.

## Live surface in *this* repo

Codex loads the project `.codex/` **only after you trust the folder** (first run asks; `codex exec --trust` saves it):

- `.codex/config.toml` — `on-request` + `workspace-write`, network off; MCP `context7`, `playwright` (disabled); agents cap 4
- `.codex/rules/default.rules` — push and PR writes forbidden, PR reads allowed, `npm audit` and the staging deploy prompt
- `.codex/hooks.json` + `.codex/hooks/block_external_git.py` — the git gate (review and trust it with `/hooks`)
- `.codex/agents/explorer-readonly.toml` — read-only explorer role
- `.agents/skills/` — `audit`, `audit-python`, `deploy-staging`, `kg` (skills load regardless of trust)
- `AGENTS.md` — always loaded

| What | How |
|---|---|
| Skill **npm** | `$audit ex_npm` (Express mini-app + `npm test`) |
| Skill **Python** | `$audit-python ex_app` (Streamlit forecasting app + `pip-audit`) |
| Skill **staging** | `$deploy-staging ex_staging` (tests → build → **asks OK** → local deploy → smoke) |
| Rules | `codex execpolicy check --rules .codex/rules/default.rules -- git push origin main` → `forbidden` **[TESTED]** |
| Hook | ask "run `git push`" → blocked with `Blocked by policy: external git/PR action …` (UNTESTED live) |
| Subagent | "use the explorer_readonly subagent to map how ex_app computes metrics" |
| MCP | `codex mcp list` · `/mcp` |
| Prompt | `codex debug prompt-input "hi"` shows AGENTS.md, the skills list and the roles **[TESTED]** |

On `$deploy-staging`, two things stop the agent before `npm run deploy:staging`: the skill text and the `prompt`
rule. "Staging" is a local server (writes `.staging-url`); there is no cloud.

**Preflight for the skill targets:**

```bash
cd ex_npm && npm install && npm test && npm audit; cd ..
cd ex_app && python3 -m pip install pip-audit && python3 -m pip_audit -r requirements.txt; cd ..
cd ex_staging && npm test && npm run build; cd ..
```

---

## Before you start (5 min)

| # | Open at | For |
|---|---|---|
| T1 | this repo | Part 1 demos + `kg` |
| T2 | a product repo with `.codegraph/` | Part 2 MCP / methodology |
| T3 | (optional) a scratch repo **with no remote** | live hook test |

| Check | OK if… |
|---|---|
| `codex --version` | `codex-cli 0.175.0` or newer (then re-read the changelog) **[TESTED]** |
| `codex doctor` (in T1, trusted) | config parses, 0 warnings, 2 MCP servers (1 disabled) **[TESTED]** |
| `codex execpolicy check --rules .codex/rules/default.rules -- gh pr view 7` | `allow` **[TESTED]** |
| `python3 -m pytest -q docs/ai-agents-code-methodology/codex/hooks/` | all pass **[TESTED]** |
| `codex exec --ephemeral "Reply: OK-CODEX"` | prints `OK-CODEX` (needs login) |
| `bash docs/knowledge-graph/kg_query.sh find letter` | node list (no LLM, no network) |
| T2: `codex mcp list` | `codegraph` listed |

**Not live demos (slide / explanation only):** `examples/gsd/` (not installed) · `examples/automation/codex-review.yml`
(open it, don't run it) · a full `kg-refresh` (slow; extraction via subagents is UNTESTED).

---

## Part 1 — Codex CLI (slides 1–20)

| Slide | Topic | Demo |
|---|---|---|
| 1–3 | Title, agenda, divider | Deck only |
| 4 | Install and auth | `codex --version` · `codex doctor` |
| 5 | Modes and config | `codex features list \| head` · show `.codex/config.toml` |
| 6 | Local models | Slide only, or `codex --oss --local-provider ollama` if rehearsed |
| 7 | AGENTS.md | `codex debug prompt-input "hi" \| less` → find the AGENTS.md block; open `examples/agents-md/` |
| 8 | Memories | `codex features list \| grep memories` → `stable false` |
| 9 | Sandbox and approvals | `/status` in the TUI · `codex doctor` sandbox line |
| 10 | Rules | the six `codex execpolicy check` lines from the slide |
| 11 | Sessions | `/side`, `/fork`, `codex resume --last` |
| 12 | Context | `/status` token line · `/compact` |
| 13 | Plan mode | `/plan` on "add input validation to ex_npm", then show the plan file template |
| 14 | MCP | `codex mcp list` · show `enabled = false` on playwright |
| 15 | Skills | `$audit ex_npm` · `/skills` |
| 16–18 | Subagents | explorer_readonly prompt · `codex exec --ephemeral --sandbox read-only "…" -o scout.md` |
| 19 | Hooks | run the hook unit tests; in T3, trust the hook and ask for `git push` |
| 20 | Automation | `codex exec --json "…" \| head` · open `examples/automation/codex-review.yml` |

```bash
# Hook test in a scratch repo with NO remote (T3)
mkdir -p /tmp/hooktest && cd /tmp/hooktest && git init -q
cp -r <course-repo>/.codex . && codex        # trust the folder, then /hooks to trust the hook
# prompt: run git push origin main  -> expected: blocked, reason on stderr
```

---

## Part 2 — Methodology (slides 21–31)

**Workspace:** T2 — a product repo with CodeGraph indexed and `.codex/config.toml` from
[`docs/ai-agents-code-methodology/codex/config.toml.example`](./docs/ai-agents-code-methodology/codex/config.toml.example).

| Slide | Topic | Demo |
|---|---|---|
| 21 | Part 2 divider | Deck only |
| 22–24 | Principle, flow, outbound gate | `examples/methodology/flow.png` · `WORKFLOW.md` · 2 min of `REAL_EXAMPLE.md` |
| 25 | Tool prevalence | `examples/methodology/tools.md` · the tool order in `codex/AGENTS.md.example` |
| 26 | CodeGraph | `codex mcp list` · ask "who calls `<symbol>`?" and watch `codegraph_explore` |
| 27 | Serena | `find_referencing_symbols` before a rename (not run under Codex here — rehearse) |
| 28 | GSD | Slide only |
| 29 | Oracles / Playwright / Context7 | enable playwright, navigate + snapshot, if rehearsed |
| 30 | Transfer Claude Code → Codex | `docs/ai-agents-code-methodology/CODEX_ADAPTATION.md` · the `codex/` folder |
| 31 | Machine sync + S3 | `examples/methodology/machine-sync.md` · `docs/synchro/s3-sync/README.md` (one screen) |

**If MCP is not connected:** is the folder trusted? · `codex doctor` MCP section · absolute `--path` for CodeGraph ·
`startup_timeout_sec` (default 10) for slow servers.

---

## Part 3 — Ticket graph (slides 32–37)

**Workspace:** T1 (the course graph lives here, pseudonymised).

| Slide | Topic | Demo |
|---|---|---|
| 32 | Divider | Deck only |
| 33 | KG idea | [`docs/KNOWLEDGE_GRAPH.md`](./docs/KNOWLEDGE_GRAPH.md) (1 min) |
| 34 | Pipeline + skills in Codex | open `docs/ai-agents-code-methodology/codex/skills/kg-refresh/SKILL.md` — **do not** run refresh live |
| 35 | Real output | `docs/knowledge-graph/output/graph.html` |
| 36 | Hook-in | `$kg find letter` or `bash docs/knowledge-graph/kg_query.sh find letter` |
| 37 | Close | Recap: tool (Codex) + method (11 stages) + memory (graph) |

---

## Suggested timed order (~90–120 min)

| Block | Slides | Time | Must-run demos |
|---|---|---|---|
| Part 1 | 1–20 | 45–55 min | `codex doctor`, `execpolicy check`, `prompt-input`, `$audit`, hook tests |
| Part 2 | 21–31 | 30–40 min | flow.png + `codex mcp list` + transfer pack |
| Part 3 | 32–37 | 15–20 min | `kg_query` + graph.html |
| Q&A | — | 10 min | — |

**If short on time:** sessions in one sentence, local models slide only, GSD 30 s.

---

## Common-failure cheat sheet

| Symptom | Quick fix |
|---|---|
| Rules, hooks, custom agent or project MCP missing | the folder is not trusted → trust it (or `codex exec --trust`) |
| Hook never fires | not reviewed: `/hooks` and trust it; its hash changes after every edit |
| `codex exec` refuses to edit | read-only by default → `--sandbox workspace-write` |
| `--full-auto` unknown | removed; use `--sandbox workspace-write` |
| `-c key=value` ignored | deprecated in 0.175.0 → put it in `config.toml` |
| `codex doctor` warns a key "is ignored" | the key sits under the wrong TOML table; move it above the table header |
| `$skill` not found | `.agents/skills/<name>/SKILL.md` missing `name` or `description` |
| Subagent not spawned | Codex spawns only on request: ask explicitly, or say so in AGENTS.md / the skill |
| Script captures progress noise | progress is on stderr; read stdout or use `-o` |

---

## Example → course-section map

| Folder | Section | Live? |
|---|---|---|
| `examples/local-models/` | §01 | If rehearsed |
| `examples/agents-md/` | §02 | Yes (open + `prompt-input`) |
| `examples/permissions/` | §02 | Yes (`execpolicy check`) |
| `examples/context/` | §03 | Yes (open + `/status`) |
| `examples/mcp/` | §04 | Yes (`codex mcp list`) |
| `examples/skills-plugins/` | §05 | Yes (`$audit`) |
| `examples/subagents/` | §06 | If logged in |
| `examples/hooks/` | §07 | Yes (unit tests); live if rehearsed |
| `examples/automation/` | §07 | Open only |
| `examples/methodology/`, `codegraph/`, `serena/`, `gsd/` | Part 2 | Open; CodeGraph live in T2 |
| `docs/knowledge-graph/` | Part 3 | Yes (`kg_query.sh`) |
