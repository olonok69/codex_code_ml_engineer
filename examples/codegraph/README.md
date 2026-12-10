# CodeGraph — local code intelligence, via MCP in Codex (§09)

A *local-first* tool that indexes your code with **tree-sitter** into a **SQLite graph** and exposes it
as an MCP server (and a CLI). Repo: <https://github.com/colbymchenry/codegraph> · Docs:
<https://colbymchenry.github.io/codegraph/>.

## What it indexes (deterministic, from the AST — not summarised by an LLM)

- **Symbols:** functions, classes, methods, types, routes, components.
- **Edges:** calls, imports, inheritance, references, framework relations.
- **Files:** structure + full-text search.

Everything lives in `.codegraph/` (local SQLite). **No external services, no API keys.** Add
`.codegraph/` to `.gitignore`.

## CLI (same as in the other volumes)

```bash
codegraph init        # create .codegraph/ and build the index
codegraph sync        # incremental re-index (do this after editing on WSL /mnt — the watcher can miss changes)
codegraph explore "<symbol or question>"
codegraph serve --path <repo> --mcp
codegraph status
```

## Connect it to Codex

```bash
codex mcp add codegraph -- codegraph serve --path "$PWD" --mcp
codex mcp list
```

Or in `~/.codex/config.toml` / the project `.codex/config.toml`:

```toml
[mcp_servers.codegraph]
command = "codegraph"
args = ["serve", "--path", "/absolute/repo/path", "--mcp"]
required = true      # codex exec fails fast if the index is not there
```

- No `${workspaceFolder}` variable is documented in Codex: use the absolute path, and re-pin it per machine.
- A project `.codex/config.toml` loads only in a trusted folder.
- No MCP at all? The CLI works from the shell: `codegraph explore "<symbol>"` prints the same output.
- Connecting CodeGraph inside a live Codex session: UNTESTED in this volume (the config parses, TESTED).

Treat the source `codegraph_explore` prints as **already read** — do not re-open that file.

## CodeGraph vs. Serena vs. grep

| Question | Tool |
|---|---|
| Survey: source + callers + blast radius + tested? | **CodeGraph** `codegraph_explore` |
| Precise check before rename/delete | **Serena** `find_referencing_symbols` |
| Overview / body of one symbol | Serena, or the source `explore` already returned |
| Literal / string | grep |

Methodology stage 4: CodeGraph first, Serena before touching. See
[`../methodology/REAL_EXAMPLE.md`](../methodology/REAL_EXAMPLE.md).

## Blast radius

The ripple of touching a symbol: transitive callers + coverage flags. CodeGraph's blast radius is *flat*
(it mixes same-named symbols); the fine-grained pre-rename verdict comes from Serena.
