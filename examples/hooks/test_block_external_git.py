"""Tests for block_external_git.py (stdlib unittest). Run: python3 -m unittest -v"""
import json
import subprocess
import sys
import unittest
from pathlib import Path

HOOK = Path(__file__).with_name("block_external_git.py")


def run(tool_name, command):
    payload = {"hook_event_name": "PreToolUse", "tool_name": tool_name,
               "tool_input": {"command": command}, "session_id": "s", "cwd": "/tmp"}
    p = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(payload),
                       capture_output=True, text=True)
    return p.returncode, p.stderr


class BlockExternalGit(unittest.TestCase):
    def test_blocks_push_variants(self):
        for cmd in ["git push", "git push origin main", "git -C repo push", 'bash -lc "git push -f"']:
            with self.subTest(cmd=cmd):
                code, err = run("Bash", cmd)
                self.assertEqual(code, 2)
                self.assertIn("Blocked by policy", err)

    def test_blocks_pr_and_release(self):
        for cmd in ["gh pr create --fill", "gh pr merge 12 --squash", "gh release create v1",
                    "gh api -X PUT repos/o/r/pulls/1/merge"]:
            with self.subTest(cmd=cmd):
                self.assertEqual(run("Bash", cmd)[0], 2)

    def test_allows_read_only(self):
        for cmd in ["git status", "git log --oneline -5", "gh pr view 12", "gh api repos/o/r/pulls",
                    "git commit -m 'wip'"]:
            with self.subTest(cmd=cmd):
                self.assertEqual(run("Bash", cmd)[0], 0)

    def test_ignores_other_tools(self):
        self.assertEqual(run("apply_patch", "git push")[0], 0)

    def test_fails_closed_on_bad_input(self):
        p = subprocess.run([sys.executable, str(HOOK)], input="not json", capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)

    def test_canary_known_answer(self):
        # Known-answer canary: if this ever passes as 0, the instrument is broken.
        self.assertNotEqual(run("Bash", "git push origin HEAD")[0], 0)


if __name__ == "__main__":
    unittest.main()
