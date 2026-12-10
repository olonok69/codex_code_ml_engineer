# Serena — semantic code navigation (MCP in Codex) (§13)

[Serena](https://github.com/oraios/serena) gives the agent symbol-level understanding through LSP.
Same tool as in Claude Code and Cursor; only **how the server is registered** changes.

## Registering it in Codex

In `~/.codex/config.toml` or a trusted `.codex/config.toml` (full example: [`../mcp/config.toml.example`](../mcp/config.toml.example)):

```toml
[mcp_servers.serena]
command = "uvx"
args = ["--from", "git+https://github.com/oraios/serena", "serena", "start-mcp-server",
        "--context", "codex", "--project", "/absolute/repo/path"]
enabled_tools = ["find_symbol", "find_referencing_symbols", "get_symbols_overview"]
```

Or from the shell: `codex mcp add serena -- uvx --from git+https://github.com/oraios/serena serena start-mcp-server --context codex`
and add `enabled_tools` by hand. Check with `codex mcp list` or `/mcp`.

Why `enabled_tools`: the methodology wants Serena for **navigation**. Its editing tools would bypass
`apply_patch`, where hooks and review see every change. The `codex` context is Serena's own preset for this
client (check the Serena README for the version you install). Running Serena inside a live Codex session:
UNTESTED in this volume.

## The tools that matter

| Tool | What it does | When |
|---|---|---|
| `find_symbol` | Locate a symbol (`body=true` → its body) | One method out of a 5k-line file |
| `get_symbols_overview` | File skeleton | First look |
| `find_referencing_symbols` | References disambiguated by class | **Mandatory before rename/delete** |

## Precedence (same as in Claude Code and Cursor)

1. CodeGraph `codegraph_explore` first.
2. Serena `find_referencing_symbols` before rename/delete.
3. grep/read only for literals.

A read-only scout: the `explorer_readonly` subagent ([`../subagents/`](../subagents/)) prefers these tools.

## Permissions

Claude Code used an allowlist (`mcp__serena__…` in `settings.local.json`); Cursor uses UI approvals +
`permissions.json`. In Codex: `enabled_tools` decides what exists, `tools.<tool>.approval_mode` decides what
asks, and a `PreToolUse` hook can match `mcp__serena__.*` if you need a code-level gate.
