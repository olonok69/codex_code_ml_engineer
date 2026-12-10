# Automation with Codex (§07)

`codex exec` is the headless mode: progress on stderr, the final message on stdout [docs].

| Flag | Use |
|---|---|
| `--sandbox read-only` | default for `codex exec`; reviews and analysis |
| `--sandbox workspace-write` | a job that edits (replaces the removed `--full-auto`) |
| `--json` | JSONL events: `thread.started`, `turn.started/completed/failed`, `item.*`, `error` |
| `--output-schema file.json` | the final answer must match the schema |
| `-o file` | write the final message to a file |
| `--ephemeral` | do not keep the session rollout on disk |
| `--trust` | save trust for the project so `.codex/` config loads |
| `resume --last` / `resume <id>` | continue a session (keeps its cwd and sandbox) |
| `--cloud` | run the task on Codex Cloud (0.175.0) |

Files:

- [`exec-json.sh`](./exec-json.sh): read-only review with a schema and the event log kept.
- [`review-schema.json`](./review-schema.json): the schema it uses.
- [`codex-review.yml`](./codex-review.yml): GitHub Actions with `openai/codex-action`, read-only token, the
  review as an artifact. The input names follow the action's README; check them against the version you pin.

Gotchas:

1. Without `--trust` (or a trusted entry in `config.toml`) the project `.codex/` is skipped silently:
   no hooks, no rules, no project MCP.
2. `CODEX_API_KEY` inline on the one command that needs it; never as a job-level variable in a workflow
   that runs repository code [docs].
3. A writing job and a PR-opening job are two jobs: the one with the model has no push credentials, the
   one that can push has no model.
4. `codex review` (and `codex exec review`) is the built-in reviewer for a non-interactive second read.
