#!/usr/bin/env bash
# codex exec in a script: read-only review with a JSON Schema for the final answer,
# the JSONL event stream kept for audit, and the exit code honoured.
set -euo pipefail
out=$(mktemp -d)
codex exec \
  --sandbox read-only \
  --output-schema examples/automation/review-schema.json \
  -o "$out/review.json" \
  --json \
  "Review the staged diff (git diff --cached) for correctness and missing tests. Do not edit." \
  > "$out/events.jsonl"
jq -r '.verdict' "$out/review.json"
jq -r 'select(.type=="turn.completed") | .usage // empty' "$out/events.jsonl" | tail -1
# Continue the same session later:  codex exec resume --last "Now list the tests you would add."
