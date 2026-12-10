# Codex CLI findings — 10 December 2026

Every Codex claim in this volume traces to this file. Markers:

- **[TESTED]** run locally on **Codex CLI 0.175.0** (npm `@openai/codex@latest` on 2026-12-10), without a
  model call: `codex debug prompt-input` renders the model-visible prompt, `codex execpolicy check`
  evaluates rules, `codex doctor` parses the configuration.
- **[docs]** official documentation (developers.openai.com/codex, which redirects to learn.chatgpt.com/docs),
  read on 2026-12-10.
- **[source]** the `openai/codex` repository at commit `42c3109` (2026-12-10); latest tag `rust-v0.176.0`.
- **UNTESTED** described by the docs but not run here (needs a signed-in session, a model call or a
  second machine).
- **NOT DOCUMENTED** neither the docs nor the source say.

Codex moves fast (five releases between 20 November and 10 December 2026). Re-check before reuse.

## 1. Install, auth, modes

| Fact | Evidence |
|---|---|
| `npm i -g @openai/codex` installs the `codex` binary (Rust; npm is the wrapper) | [TESTED] 0.175.0 |
| Sign in with a ChatGPT account or an API key; `CODEX_API_KEY` inline for one `codex exec` run | [docs] non-interactive mode |
| Interactive TUI `codex`, non-interactive `codex exec` (alias `e`), `codex review`, `codex resume`, `codex fork`, `codex mcp`, `codex plugin`, `codex doctor`, `codex sandbox`, `codex execpolicy`, `codex features` | [TESTED] `codex --help` |
| `-p/--profile` now layers `$CODEX_HOME/<name>.config.toml` over the base config | [TESTED] `codex exec --help` |
| `-c key=value` is deprecated and limited to legacy keys (0.175.0) | [TESTED] help text; [docs] changelog 0.175.0 |
| Local models: `--oss` with `--local-provider ollama|lmstudio`; defaults `gpt-oss:20b` (Ollama) and `openai/gpt-oss-20b` (LM Studio) | [TESTED] help; [source] `ollama/src/lib.rs`, `lmstudio/src/lib.rs` |
| `/import` imports setup, the project and recent chats from Claude Code | [source] `tui/src/slash_command.rs` |

## 2. Memory and instructions (AGENTS.md)

| Fact | Evidence |
|---|---|
| Global: `$CODEX_HOME/AGENTS.override.md` if present, else `AGENTS.md`; first non-empty file only | [docs] agents-md |
| Project: from the project root (Git root) down to the cwd, at most one file per directory: `AGENTS.override.md` > `AGENTS.md` > `project_doc_fallback_filenames` | [docs] |
| Files are concatenated root first; closer files come later and win | [TESTED] root + `sub/AGENTS.md` rendered in that order under one "AGENTS.md instructions" block |
| Combined size cap `project_doc_max_bytes`, default 32 KiB | [docs] |
| No `@imports` syntax | NOT DOCUMENTED |
| Memories: generated summaries of past chats under `$CODEX_HOME/memories/` (or `memories_v2/` on fresh homes); off by default (`[features] memories = true`); `/memories` per chat; "keep required team guidance in AGENTS.md" | [docs] memories; [TESTED] `codex features list` shows `memories stable false` |

## 3. Permissions: sandbox, approvals, rules

| Fact | Evidence |
|---|---|
| Sandbox modes `read-only`, `workspace-write`, `danger-full-access` | [TESTED] `--sandbox` values |
| Approval policies on the CLI: `on-request`, `never`; config also has `untrusted` and a granular form | [TESTED] `-a` help; [source] `protocol.rs` `AskForApproval` |
| `codex exec` runs read-only by default; `--full-auto` removed (use `--sandbox workspace-write` or `--approve-for-me`) | [docs] non-interactive mode |
| Permission profiles `[permissions.<name>]` + `default_permissions`, built-ins `:read-only`, `:workspace`, `:danger-full-access`; in `:workspace`, `.git`, `.agents`, `.codex`, `.aws` stay read-only | [docs] permissions |
| Network rules per profile need `[features] network_proxy = true` | [docs]; [TESTED] feature `network_proxy experimental false` |
| Rules: `.rules` files in `rules/` next to each config layer (`~/.codex/rules/`, trusted `<repo>/.codex/rules/`); `prefix_rule(pattern, decision, justification, match, not_match)`; strictest wins (`forbidden` > `prompt` > `allow`) | [docs] rules; [TESTED] `codex execpolicy check` returns `forbidden` for `git push origin main`, `allow` for `gh pr view 7`, `prompt` for `npm audit fix`, no match for `git status` |
| A prefix rule does not see `git -C repo push` or `bash -c "git push"` | [TESTED] by construction of prefix matching; the hook covers those |
| Auto review (Guardian) can review approval requests instead of the human (`approvals_reviewer`, `/auto-review`) | [docs] changelog; [TESTED] `guardian_approval stable true` |
| Project config loads only for trusted projects; `codex exec --trust` saves trust | [docs]; [TESTED] subagent file loads only after adding `trust_level = "trusted"` |

## 4. Sessions and context

| Fact | Evidence |
|---|---|
| `codex resume [--last]`, `codex fork [--last]`, `/resume`, `/fork`, `/new`, `/rename`, `/archive`, `/export` (markdown), `/side` | [TESTED] help; [source] slash commands |
| `/compact`, `/recap`, auto compaction (`model_auto_compact_token_limit`), `/status` shows token usage | [source] slash commands, config schema |
| `/plan` switches to Plan mode; `plan_mode_reasoning_effort` | [source] |
| `/goal` sets a goal for a long-running task (`goals stable true`) | [source]; [TESTED] features |
| Prompt caching is automatic on the OpenAI side; stable prefix = cheaper turns | [docs] (OpenAI API) |

## 5. MCP

| Fact | Evidence |
|---|---|
| `[mcp_servers.<name>]` with `command/args/env/cwd` (stdio) or `url` + `bearer_token_env_var` (HTTP); `enabled`, `required`, `enabled_tools`, `disabled_tools`, `startup_timeout_sec` (10), `tool_timeout_sec` (60), per-tool `approval_mode` | [docs] mcp |
| `codex mcp add <name> -- <cmd>`, `codex mcp list`, `codex mcp login <name>` | [docs]; [TESTED] `codex mcp --help` |
| Project servers in trusted `.codex/config.toml` | [docs]; [TESTED] `codex doctor` parses the course config with 0 warnings |

## 6. Skills and plugins

| Fact | Evidence |
|---|---|
| Skill roots: `.agents/skills` from cwd up to the repo root, `~/.agents/skills`, `/etc/codex/skills`, bundled system skills | [docs] skills |
| `SKILL.md` needs `name` + `description`; other keys (our `version:` line) are ignored | [source] `skills/src/parser.rs` (no `deny_unknown_fields`); [TESTED] nine kit skills listed with name + description |
| Progressive disclosure: name, description and path first; budget 2 % of the window or 8,000 characters; `skills.max_context_tokens` | [docs]; [TESTED] `<skills_instructions>` block lists only name, description, file |
| Invoke with `$name` or `/skills`; implicit when the description matches; `agents/openai.yaml` `policy.allow_implicit_invocation: false` | [docs] |
| Plugins: `codex plugin`, marketplaces, `.codex-plugin/plugin.json`; plugins can bundle skills, MCP servers and (0.175.0) hooks | [docs] changelog; [TESTED] `codex --help` |

## 7. Subagents

| Fact | Evidence |
|---|---|
| Built-in roles `default`, `worker`, `explorer`; custom agents as TOML in `.codex/agents/` or `~/.codex/agents/` (`name`, `description`, `developer_instructions` required) | [docs] subagents; [TESTED] `explorer_readonly` appears among the roles |
| Subagents inherit sandbox, approval policy, provider and MCP servers; a `sandbox_mode` in the role file is ignored (permissions stay the parent's) | [docs]; [source] `core/src/agent/role_tests.rs` `apply_role_preserves_parent_sandbox_permissions` |
| Spawned only when the user, AGENTS.md or a skill asks | [TESTED] rendered `<multi_agent_mode>` text |
| `[agents] max_concurrent_threads_per_session`; `/subagents` (`/multi-agents`) to switch threads | [docs]; [source] |

## 8. Hooks

| Fact | Evidence |
|---|---|
| `hooks.json` in `/etc/codex/`, `$CODEX_HOME/`, trusted `.codex/`; or inline `[hooks]` in `config.toml`; plugins and `requirements.toml` too | [docs] hooks |
| Events: `PreToolUse`, `PermissionRequest`, `PostToolUse`, `PreCompact`, `PostCompact`, `UserPromptSubmit`, `SubagentStart`, `SubagentStop`, `Stop`, `SessionStart`, `SessionEnd`, `Interrupt`, `PreModelRequest`, `PostModelRequest` | [docs]; [source] `hooks/schema/generated/` |
| `matcher` is a regex on the tool name (`Bash`, `^apply_patch$`, `mcp__server__.*`) | [docs] |
| Shell input: `tool_name: "Bash"`, `tool_input.command` a string | [source] `hooks/src/schema.rs` test fixture |
| Block: exit code `2` with the reason on stderr, or `permissionDecision: "deny"` JSON | [docs] |
| Non-managed hooks must be reviewed and trusted (`/hooks`); trust is per content hash; `onFailure = block` (0.173.0) | [docs] |
| The course hook `block_external_git.py` | [TESTED] as a script: 6 unit tests incl. a known-answer canary (`hooks/test_block_external_git.py`). Inside a live Codex session: UNTESTED here (needs sign-in) |

## 9. Automation

| Fact | Evidence |
|---|---|
| `codex exec --json` (JSONL events `thread.started`, `turn.*`, `item.*`, `error`), `--output-schema`, `-o`, `--ephemeral`, `resume --last`, `--cloud` (0.175.0) | [docs]; [TESTED] help |
| Progress on stderr, final message on stdout | [docs] |
| `openai/codex-action` for GitHub Actions; keep the key out of job-level env | [docs] |

## 10. Not verified here

A live session (hooks firing, approvals, subagent spawn, MCP calls, memories generation) needs a signed-in
account and network access to the OpenAI endpoints, which this environment does not allow. Those rows
say UNTESTED; rehearse them on the presenter's machine with `DEMO_RUNBOOK.md`.
