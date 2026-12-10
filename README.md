# Codex CLI — A course in three parts (deck + guides)

> **Versión en español:** [`README_ES.md`](./README_ES.md) · [`GUIA_PRESENTACION.md`](./GUIA_PRESENTACION.md) ·
> [`GUIA_TECNICA.md`](./GUIA_TECNICA.md) · [`DEMO_RUNBOOK_ES.md`](./DEMO_RUNBOOK_ES.md). The deck is English only.

> **The Codex CLI volume of a course series.** Same course, same method, different tool:
>
> | Volume | Tool | Folder |
> |---|---|---|
> | 1 | Claude Code | [`../claude_code_ml_engineer`](https://github.com/olonok69/claude_code_ml_engineer/blob/master/README_EN.md) |
> | 2 | Cursor | [`../cursor_code_ml_engineer`](https://github.com/olonok69/cursor_code_ml_engineer/blob/main/README_EN.md) |
> | 3 | Pi | [`../pi_code_ml_engineer`](https://github.com/olonok69/pi_code_ml_engineer/blob/main/README.md) |
> | 4 | GitHub Copilot | [`../copilot_code_ml_engineer`](https://github.com/olonok69/copilot_code_ml_engineer/blob/main/README.md) |
> | 5 | **Codex CLI** | this repo |
> | 6 | OpenClaw | [`../openclaw_code_ml_engineer`](https://github.com/olonok69/openclaw_code_ml_engineer/blob/main/README.md) |
>
> Links to sibling volumes assume the folders sit side by side.

Material for a **course/workshop** on **Codex CLI**, OpenAI's open-source terminal coding agent (`codex`, npm package
`@openai/codex`, source `github.com/openai/codex`). A single presentation (`.pptx`) with **three distinct parts**,
two written guides, a demo runbook and real, runnable examples. Aimed at **developers**. Every Codex claim was checked
against **Codex CLI 0.175.0 on 10 December 2026** and is traceable to
[`docs/research/CODEX_FINDINGS_2026-12-10.md`](./docs/research/CODEX_FINDINGS_2026-12-10.md).

Why Codex is an interesting fifth volume: Pi shipped almost nothing and made us build the policy by hand. Codex ships
the guard rails as product features (an operating-system sandbox, approval policies, a rules language for commands,
hooks, subagents, plan mode). Porting the methodology to Codex shows which of those features can **carry** the
discipline, and where the holes between them are.

- **Part 1 — Codex CLI:** install, auth and modes (TUI, `codex exec`, `codex review`, resume/fork, app server, GitHub
  Action) · local models (`--oss` with Ollama or LM Studio) · `AGENTS.md` (git root → cwd, concatenated, 32 KiB) and
  memories (off by default) · **sandbox, approvals and rules** (`prefix_rule`, verified with `codex execpolicy check`)
  · sessions · context, compaction and plan mode (`/plan`, `/goal`) · MCP (`[mcp_servers.<name>]`) · skills (`$name`)
  and plugins · subagents (built-in roles + TOML agents) · **hooks** (`hooks.json`, exit 2) · automation (`codex exec`,
  `openai/codex-action`).
- **Part 2 — The methodology (tool-agnostic):** the real 11-stage workflow with gates · tool prevalence (CodeGraph,
  Serena, oracles) · the five-check outbound gate · the transfer — **from Claude Code to Codex**
  ([`CODEX_ADAPTATION.md`](./docs/ai-agents-code-methodology/CODEX_ADAPTATION.md) + a ready-to-copy
  [`codex/`](./docs/ai-agents-code-methodology/codex/) surface) · machine sync **and the shared engineering record
  over S3**.
- **Part 3 — The ticket knowledge graph:** the same case built with **graphify** — corpus with manifest, `kg-refresh`
  pipeline, zero-LLM `kg` query, the real graph (507 nodes · 35 communities, pseudonymised). The `kg` skill works in
  Codex unchanged; `kg-refresh` asks for Codex `worker` subagents in its extraction step (UNTESTED with graphify).

## Contents

| File | What it is |
|---|---|
| [`SPEAKER_GUIDE.md`](./SPEAKER_GUIDE.md) · ES [`GUIA_PRESENTACION.md`](./GUIA_PRESENTACION.md) | Speaker guide: narrative per slide, closing lines and links to the code. |
| [`TECHNICAL_GUIDE.md`](./TECHNICAL_GUIDE.md) · ES [`GUIA_TECNICA.md`](./GUIA_TECNICA.md) | Copy-paste implementation reference, sections 1–16 + the **Claude Code → Pi → Codex** equivalence table. |
| [`DEMO_RUNBOOK.md`](./DEMO_RUNBOOK.md) · ES [`DEMO_RUNBOOK_ES.md`](./DEMO_RUNBOOK_ES.md) | Live-demo cheatsheet: preflight, command per slide, timings, common failures. |
| [`presentation/Codex_Presentation.pptx`](./presentation/) | The deck (16:9, 37 slides), same visual system as the sibling decks. |
| [`presentation/build_pptx_codex.py`](./presentation/build_pptx_codex.py) | Generator for the deck (regenerable). |
| [`AGENTS.md`](./AGENTS.md) + [`.codex/`](./.codex/) + [`.agents/skills/`](./.agents/skills/) | This repo's own Codex surface: config, rules, the git hook, a read-only agent, live skills. |
| [`examples/`](./examples/) | Real artifacts adapted for Codex, grouped by course section. |
| [`docs/`](./docs/) | **Reference**: the methodology pack (with the Codex adaptation), the knowledge graph, sync runbooks, and the research notes. |

The English files use plain names and the four main documents have Spanish copies, as in the Pi and Copilot volumes.
The deck and the `examples/` / `docs/` material are English only.

## Examples (by course section)

**Part 1:**
- [`examples/local-models/`](./examples/local-models/) — `--oss` with Ollama or LM Studio (§01).
- [`examples/agents-md/`](./examples/agents-md/) — two-tier `AGENTS.md`, a service-level file, `AGENTS.override.md` (§02).
- [`examples/permissions/`](./examples/permissions/) — sandbox and approval profiles, `default.rules` (§02).
- [`examples/context/`](./examples/context/) — compaction, `/status`, lean levers, a pointers-only AGENTS.md (§03).
- [`examples/mcp/`](./examples/mcp/) — `config.toml` MCP tables with `enabled_tools` and `enabled = false` (§04).
- [`examples/skills-plugins/`](./examples/skills-plugins/) — skills under `.agents/skills/`, incl. the real project's
  `day`, `kg`, `atlassian`, `evidence` and `preview`; their tools are in
  [`examples/methodology/tools/`](./examples/methodology/tools/) (§05).
  **Live in this repo:** [`.agents/skills/`](./.agents/skills/) (`audit`, `audit-python`, `deploy-staging`, `kg`).
  **Demo targets:** [`ex_npm/`](./ex_npm/) (`$audit`) · [`ex_app/`](./ex_app/) (`$audit-python`) ·
  [`ex_staging/`](./ex_staging/) (`$deploy-staging`).
- [`examples/subagents/`](./examples/subagents/) — custom TOML agents: read-only explorer and security reviewer (§06).
- [`examples/hooks/`](./examples/hooks/) — `hooks.json` + the tested `block_external_git.py` and its tests (§07).
  **Live:** [`.codex/hooks/`](./.codex/hooks/).
- [`examples/automation/`](./examples/automation/) — `codex exec --json`, `--output-schema`, and an
  `openai/codex-action` workflow (§07).

**Part 2:**
- [`examples/methodology/`](./examples/methodology/) — the 11-stage flow, one end-to-end example, tool prevalence, the
  five-check outbound gate, the ops runbook (machine sync → shared record), the flow diagram; plus the real `tools/`
  (atlassian, evidence, knowledge_capture) and `s3-sync/` scripts (overwrite guard v2) (§08, §11).
- [`examples/gsd/`](./examples/gsd/) · [`examples/codegraph/`](./examples/codegraph/) ·
  [`examples/serena/`](./examples/serena/) — the method's tools in Codex (§09).
- [`docs/ai-agents-code-methodology/`](./docs/ai-agents-code-methodology/) — the portable starter kit:
  [`CODEX_ADAPTATION.md`](./docs/ai-agents-code-methodology/CODEX_ADAPTATION.md) +
  [`codex/`](./docs/ai-agents-code-methodology/codex/) (`AGENTS.md.example`, `config.toml.example`,
  `hooks.json.example`, `hooks/`, `rules/`, `agents/`, nine skills), the test-integrity gate in `scripts/`. The Cursor,
  Pi and Copilot adaptations ship in the same pack (§10).
- **Methodology revision: 2026-12-06.3** — [`METHODOLOGY_REVISION.md`](./docs/ai-agents-code-methodology/METHODOLOGY_REVISION.md).
- [`docs/synchro/`](./docs/synchro/) — sync runbooks: `machine-sync/`, `laptop-to-main/`, and `s3-sync/` (§11).

**Part 3:**
- [`docs/knowledge-graph/`](./docs/knowledge-graph/) — design, scripts (`kg_query.sh`, `kg_refresh.sh`,
  `build_manifest.py`, `stage_corpus.py`), tests, manifest and the real output (`output/graph.html` +
  `GRAPH_REPORT.md`) (§12).
- [`docs/KNOWLEDGE_GRAPH.md`](./docs/KNOWLEDGE_GRAPH.md) — narrative summary.
- [`presentation/kg_graph.png`](./presentation/) — the graph capture used in the deck.

## Regenerating the deck and diagrams

```bash
uv run --with python-pptx --with pillow python presentation/build_pptx_codex.py   # -> presentation/Codex_Presentation.pptx
uv run --with pillow python examples/methodology/render_flow.py                   # -> examples/methodology/flow.png
uv run --with playwright python presentation/capture_kg_graph.py                  # -> presentation/kg_graph.png
```

## Verifying the Codex surface without a model call

```bash
codex doctor                                                                      # config, MCP, sandbox
codex execpolicy check --rules .codex/rules/default.rules -- git push origin main # forbidden
codex debug prompt-input "hi" | less                                              # AGENTS.md, skills, roles
python3 -m pytest -q docs/ai-agents-code-methodology/codex/hooks/                 # hook tests
```

## Technology documentation

| Technology | Role in the course | Documentation |
|---|---|---|
| **Codex CLI** | The tool (Part 1) | <https://developers.openai.com/codex> · [source](https://github.com/openai/codex) · [npm](https://www.npmjs.com/package/@openai/codex) |
| **openai/codex-action** | CI (§07) | <https://github.com/openai/codex-action> |
| **Ollama / LM Studio** | Local models (§01) | [Ollama](https://ollama.com) · [LM Studio](https://lmstudio.ai) |
| **Agent Skills** | Skill format Codex implements (§05) | <https://agentskills.io> |
| **MCP** | The connection standard (§04) | <https://modelcontextprotocol.io> |
| **CodeGraph** | The code graph (§09) | <https://colbymchenry.github.io/codegraph/> · [repo](https://github.com/colbymchenry/codegraph) |
| **Serena** | Semantic LSP navigation (§09) | <https://github.com/oraios/serena> |
| **GSD** | The productised method (§09) | <https://github.com/tomascortereal/claude-code-setup> |
| **graphify** | The ticket knowledge graph (Part 3) | <https://graphify.net> · [repo](https://github.com/Graphify-Labs/graphify) |
| **Playwright MCP** | Contract verification (§09) | <https://github.com/microsoft/playwright-mcp> |
| **Context7** | Up-to-date library docs (§09) | <https://context7.com> |

## Sources

Codex docs <https://developers.openai.com/codex>, source <https://github.com/openai/codex> (commit `42c3109`, tag
`rust-v0.176.0`), npm <https://www.npmjs.com/package/@openai/codex> — **verified 2026-12-10, Codex CLI 0.175.0. Codex
moves fast (five releases between 20 November and 10 December 2026); re-check before reuse.** Markers used throughout:
**[TESTED]** (run locally without a model call), **[docs]**, **[source]**, **UNTESTED** (needs a signed-in session),
**NOT DOCUMENTED**. Full notes: [`docs/research/CODEX_FINDINGS_2026-12-10.md`](./docs/research/CODEX_FINDINGS_2026-12-10.md).

> Examples derived from a real professional project are **sanitised**: ticket keys are pseudonymised (`TKT-1xx`),
> client names replaced (`ClientX`), no account IDs, bucket names, emails or secrets.
