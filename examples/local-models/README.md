# Local models with Codex (§01)

Codex can run against a local OpenAI-compatible server through its "open-source provider" mode.

```bash
ollama pull gpt-oss:20b
codex --oss --local-provider ollama            # default model gpt-oss:20b
codex --oss --local-provider lmstudio          # default model openai/gpt-oss-20b
codex exec --oss --local-provider ollama -m qwen3-coder:30b "Summarise ex_app/app.py"
```

Defaults from the source (`ollama/src/lib.rs`, `lmstudio/src/lib.rs`); flags [TESTED] in `codex --help`
on 0.175.0. Persist the choice in `config.toml`:

```toml
oss_provider = "ollama"
# model = "gpt-oss:20b"
# model_context_window = 32768       # tell Codex the real window of the local model
# model_auto_compact_token_limit = 24000
```

Honest expectations:

- `gpt-oss:20b` needs about 16 GB of memory. On a 4 GB GPU (the Pi volume's case) use a small model
  through a server you control and expect weak tool use: the methodology's gates matter more, not less.
- Hooks, rules, sandbox and skills work the same with a local model: they live in Codex, not in the model.
- Local means the prompt never leaves the machine; it does not mean the agent is safer. Keep the sandbox.

Running a local model end to end was not tested in this volume (no GPU in the build environment).
