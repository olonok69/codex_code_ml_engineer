# AGENT SETUP — day-to-day tools (Codex / Part 2)

> Smoke checklist for the five tools the methodology leans on, wired into **Codex CLI**.
> Guides: [`../../SPEAKER_GUIDE.md`](../../SPEAKER_GUIDE.md) · [`../../TECHNICAL_GUIDE.md`](../../TECHNICAL_GUIDE.md)
> · [`CODEX_ADAPTATION.md`](./CODEX_ADAPTATION.md).

## The 5 tools

| # | Tool | Kind | Smoke test |
|---|---|---|---|
| 1 | **CodeGraph** | MCP + CLI | `codegraph explore "<known symbol>"` · `codex mcp list` shows `codegraph` |
| 2 | **Serena** | MCP (`uvx`) | `find_referencing_symbols` on a known method |
| 3 | **Playwright** | MCP (`npx`) | Open `https://example.com`, report the title |
| 4 | **Context7** | MCP (`npx`) | Library docs query (e.g. pytest fixtures) |
| 5 | **kg** | Skill + `kg_query.sh` | `$kg letter-end` or `bash data/knowledge-graph/kg_query.sh letter-end` |

All five are UNTESTED inside a live Codex session in this volume; the configuration parses (`codex doctor`, TESTED).

## Why they often look "not installed" in Codex

1. The folder is **not trusted** → `.codex/config.toml` (MCP, hooks, rules, agents) is skipped. Trust it on
   the first run, or `codex exec --trust`.
2. A hook is configured but never fires → it was never trusted, or it changed since: `/hooks`.
3. CodeGraph `--path` still points at another machine's path (no `${workspaceFolder}` variable is documented).
4. Serena/Playwright need a first cold start (`uvx` / `npx` download): raise `startup_timeout_sec`.
5. `codex exec` started without the server: mark it `required = true` so the run fails instead of degrading.
6. The sandbox blocks the network the server needs: MCP servers run outside the command sandbox, but a CLI
   you call from the shell does not.

## Agent instructions (short)

When asked to configure tools in a repo:

1. Install host CLIs if missing (`codegraph`, `uvx`, `node`/`npx`).
2. Write `.codex/config.toml` from [`codex/config.toml.example`](./codex/config.toml.example) with this repo's
   absolute path.
3. Install the skills under `.agents/skills/`, the rules under `.codex/rules/` and `~/.codex/rules/`, and the
   hook ([`codex/README.md`](./codex/README.md)).
4. Ask the human to trust the folder and the hook (`/hooks`).
5. Run all five smoke tests and `codex execpolicy check -- git push`; report a pass/fail table with evidence.

Do **not** push/PR unless asked.

## Pack paths

- Config example: [`codex/config.toml.example`](./codex/config.toml.example)
- Install block: [`codex/README.md`](./codex/README.md)
- Examples: [`../../examples/mcp/`](../../examples/mcp/), [`../../examples/codegraph/`](../../examples/codegraph/), [`../../examples/serena/`](../../examples/serena/)
