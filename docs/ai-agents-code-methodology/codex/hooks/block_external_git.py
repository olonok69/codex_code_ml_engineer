#!/usr/bin/env python3
"""Codex PreToolUse hook: the human owns every external action.

Reads the hook input (one JSON object on stdin). If the tool is the shell and the
command pushes, opens/merges a PR, cuts a release or edits a repo on the host, it
blocks the call: exit code 2 with the reason on stderr. Anything else: exit 0.

This complements the execpolicy rules (`.codex/rules/default.rules`): a prefix rule
matches `git push`, but not `git -C repo push` or `bash -c "git push"`; this regex
check does. Fail closed: unreadable input blocks.
"""
from __future__ import annotations

import json
import re
import sys

EXTERNAL = [
    re.compile(r"\bgit\b[^\n;&|]*\bpush\b", re.I),
    re.compile(r"\bgh\s+pr\s+(create|merge|close|edit|review|comment|ready)\b", re.I),
    re.compile(r"\bgh\s+(release|repo\s+(create|delete|edit|rename))\b", re.I),
    re.compile(r"\bgh\s+api\b[^\n]*\s(-X|--method)[\s=]*(POST|PUT|PATCH|DELETE)\b", re.I),
    re.compile(r"\bgit\s+merge\b[^\n]*\b(origin|upstream)/", re.I),
]
SHELL_TOOLS = {"bash", "shell", "exec_command", "local_shell"}


def command_of(payload: dict) -> str:
    tool_input = payload.get("tool_input")
    if isinstance(tool_input, dict):
        cmd = tool_input.get("command", "")
        return " ".join(cmd) if isinstance(cmd, list) else str(cmd)
    return str(tool_input or "")


def decide(payload: dict) -> str | None:
    """Return a block reason, or None to allow."""
    if str(payload.get("tool_name", "")).lower() not in SHELL_TOOLS:
        return None
    command = command_of(payload)
    for pattern in EXTERNAL:
        if pattern.search(command):
            return (f"Blocked by policy: external git/PR action ({pattern.pattern}). "
                    "Prepare the branch and hand it to the human.")
    return None


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception as exc:  # fail closed
        print(f"block_external_git: unreadable hook input ({exc}); blocking.", file=sys.stderr)
        return 2
    reason = decide(payload)
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
