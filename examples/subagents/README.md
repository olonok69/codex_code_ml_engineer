# Subagents in Codex (§06)

Codex has subagents built in: the roles `default`, `worker` and `explorer`, plus custom agents defined as
TOML files in `.codex/agents/` (trusted project) or `~/.codex/agents/`. Codex spawns them only when you,
an `AGENTS.md` or a skill asks for it [TESTED: the rendered prompt says so].

| File | Role |
|---|---|
| [`agents/explorer-readonly.toml`](./agents/explorer-readonly.toml) | Maps where something lives before a plan; low reasoning effort; never edits |
| [`agents/security-reviewer.toml`](./agents/security-reviewer.toml) | Reviews the diff after GREEN; reports file:line + smallest fix |

Required keys: `name`, `description`, `developer_instructions`. Optional: `model`,
`model_reasoning_effort`, `features.*` to remove capabilities, `skills.config`. A custom agent **cannot
change** the sandbox, the approval policy, the provider or the MCP servers: it inherits them from the parent,
and a `sandbox_mode` line in the role file is ignored [source: `core/src/agent/role_tests.rs`,
`apply_role_preserves_parent_sandbox_permissions`]. "Read-only" in a role is an instruction; when it must be
enforced by the OS, use a separate run: `codex exec --ephemeral --sandbox read-only "..."`.

```text
> Use the explorer_readonly subagent to map how ex_app computes metrics, then summarise.
> Spawn two workers: one runs the unit tests, one runs the lint; report both results.
/subagents        # switch between the threads of this session
```

```toml
# ~/.codex/config.toml — keep fan-out small and explicit
[agents]
max_concurrent_threads_per_session = 4
default_subagent_reasoning_effort = "low"
```

Verify that Codex sees the custom roles without a model call:
`codex debug prompt-input "hi" | grep -o explorer_readonly` [TESTED on 0.175.0, trusted project].

Cost: every subagent has its own context and its own tokens. Use them for wide reads (the noise dies in
the child) and for independent work in parallel; not for a two-file change. There are no Agent Teams.
