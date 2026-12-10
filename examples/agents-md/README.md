# AGENTS.md in Codex (§02)

| File | Role |
|---|---|
| [`AGENTS.md`](./AGENTS.md) | Root orientation: gates, commands, pointers |
| [`services/payments/AGENTS.md`](./services/payments/AGENTS.md) | Directory-scoped rules: loaded only when Codex runs inside that folder |
| [`AGENTS.override.md.example`](./AGENTS.override.md.example) | Short-lived override for one directory |

How Codex builds the instructions [docs; order TESTED on 0.175.0]:

1. Global: `~/.codex/AGENTS.override.md` if present, else `~/.codex/AGENTS.md`.
2. Project: from the Git root **down to the cwd**, one file per directory (`AGENTS.override.md` >
   `AGENTS.md` > names in `project_doc_fallback_filenames`).
3. Concatenated root first: the closer file comes later and wins. Combined cap `project_doc_max_bytes`
   (32 KiB by default); beyond it, files are dropped.

So the scoped-rules pattern of Claude Code (`.claude/rules/` with `paths`) becomes a nested `AGENTS.md`.
Run Codex from the directory you work in (`codex -C services/payments`) and the payments rules apply.

Check what loaded without spending a token:

```bash
codex debug prompt-input "hi" | grep -A20 "AGENTS.md instructions"
```

`/init` drafts an `AGENTS.md` from the repo. Treat it as a first draft: cut it to pointers.

If the repo also has a `CLAUDE.md`, Codex ignores it unless you add it to the fallbacks:
`project_doc_fallback_filenames = ["CLAUDE.md"]` (only used where no `AGENTS.md` exists in that directory).
