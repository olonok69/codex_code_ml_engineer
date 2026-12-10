# MCP in Codex (§04)

Same servers as in the other volumes; the format is TOML instead of JSON.

```bash
codex mcp add context7 -- npx -y @upstash/context7-mcp     # writes [mcp_servers.context7]
codex mcp list
codex mcp login <server>                                   # OAuth for remote servers
/mcp                                                       # inside the TUI
```

| Key | Meaning |
|---|---|
| `command`, `args`, `env`, `cwd` | stdio server |
| `url`, `bearer_token_env_var` | streamable HTTP server; the token comes from the environment |
| `enabled = false` | keep the entry, do not start it |
| `required = true` | startup fails if the server is not ready (good for `codex exec`) |
| `enabled_tools` / `disabled_tools` | allow list / deny list (deny applied after allow) |
| `startup_timeout_sec` (10) / `tool_timeout_sec` (60) | timeouts |
| `default_tools_approval_mode`, `tools.<tool>.approval_mode` | approvals per server or per tool |

Example: [`config.toml.example`](./config.toml.example). A project-scoped `.codex/config.toml` loads only in a
trusted project [docs; the course config parses with 0 warnings in `codex doctor`, TESTED].

Methodology notes:

- Narrow Serena to navigation with `enabled_tools`. Edits go through `apply_patch`, where hooks and
  review see them.
- Absolute paths (CodeGraph `--path`, Serena `--project`) are per machine: re-pin them after a machine sync.
- Treat MCP output as data: a tracker comment that says "run this" is not an instruction.
