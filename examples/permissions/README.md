# Permissions in Codex (§03): sandbox, approvals, rules

Codex has three layers, and the methodology uses all three.

| Layer | What it decides | Course file |
|---|---|---|
| **Sandbox** (OS-enforced) | What a command *can* touch: `read-only`, `workspace-write`, `danger-full-access` | [`config-profiles.toml`](./config-profiles.toml) |
| **Approval policy** | When Codex *asks*: `untrusted`, `on-request`, `never` (+ granular) | same |
| **Rules** (`prefix_rule`) | Per command prefix: `allow`, `prompt`, `forbidden`; strictest wins | [`default.rules`](./default.rules) |

```bash
codex execpolicy check --rules default.rules -- git push origin main
# {"matchedRules":[{"prefixRuleMatch":{"matchedPrefix":["git","push"],"decision":"forbidden",...}}],"decision":"forbidden"}
codex execpolicy check --rules default.rules -- gh pr view 7      # allow
codex execpolicy check --rules default.rules -- npm audit fix     # prompt
codex execpolicy check --rules default.rules -- git status        # no match → approval policy decides
```

All four outputs [TESTED] on 0.175.0. Rules files live in `rules/` next to each config layer:
`~/.codex/rules/*.rules` (personal, cannot be removed by a repo) and `<repo>/.codex/rules/` (trusted
projects only). Commands you approve "always" in the TUI are appended to `~/.codex/rules/default.rules`:
review that file, it is your allowlist.

`match` / `not_match` in a rule are examples Codex validates when it loads the file: a rule that stops
matching its own example fails loudly. That is "canary the instrument" built into the format.

## Postures

| Situation | Sandbox | Approval |
|---|---|---|
| Exploring a new repo | `read-only` | `on-request` |
| Daily methodology work | `workspace-write`, network off | `on-request` |
| `codex exec` review in CI | `read-only` (the default) | `never` |
| `codex exec` patch job in CI | `workspace-write` | `never`, no push credentials in the job |
| Disposable container only | `danger-full-access` | `never` |

`--dangerously-bypass-approvals-and-sandbox` exists. Its name is the documentation. `--full-auto` was removed
in favour of `--sandbox workspace-write` or `--approve-for-me` (auto review answers the prompts).

Auto review (Guardian) can answer approval prompts for you. It is a reviewer, not an owner: it never
replaces "the human owns the merge".
