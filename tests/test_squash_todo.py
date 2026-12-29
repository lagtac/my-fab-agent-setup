"""Process-level tests for my-git-squasher/scripts/squash-todo.py.

The seam is the process boundary: run the todo editor against a fixture todo
file and plan, and assert on the rewritten todo. Nothing imports the script.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "src"
    / "modules"
    / "skills"
    / "my-git-squasher"
    / "scripts"
    / "squash-todo.py"
)


def run_editor(todo: str, plan: list[dict]) -> str:
    with tempfile.TemporaryDirectory() as tmp:
        todo_path = Path(tmp) / "todo"
        plan_path = Path(tmp) / "plan.json"
        todo_path.write_text(todo, encoding="utf-8")
        plan_path.write_text(json.dumps(plan), encoding="utf-8")
        env = dict(os.environ, SQUASH_PLAN=str(plan_path))
        result = subprocess.run(
            [sys.executable, str(SCRIPT), str(todo_path)],
            capture_output=True,
            text=True,
            env=env,
        )
        if result.returncode != 0:
            raise AssertionError(result.stderr)
        return todo_path.read_text(encoding="utf-8")


class SquashTodoTests(unittest.TestCase):
    def test_marks_fixups_and_amends_after_each_group(self) -> None:
        todo = (
            "pick abc1234 feat: keep me\n"
            "pick 9ade9d4 fix: tar paths\n"
            "pick deadbeef refactor: boundary\n"
            "pick d37d678 fix: YOLO queries\n"
        )
        plan = [
            {"fixups": ["9ade9d4"], "message": "fix: tar paths and secrets"},
            {"fixups": ["d37d678"], "message": "fix: YOLO export queries"},
        ]
        expected = (
            "pick abc1234 feat: keep me\n"
            "fixup 9ade9d4 fix: tar paths\n"
            "exec git commit --amend -m 'fix: tar paths and secrets'\n"
            "pick deadbeef refactor: boundary\n"
            "fixup d37d678 fix: YOLO queries\n"
            "exec git commit --amend -m 'fix: YOLO export queries'\n"
        )
        self.assertEqual(run_editor(todo, plan), expected)

    def test_matches_by_prefix_when_todo_abbreviates_longer(self) -> None:
        todo = "pick abc1234 feat: keep\npick 9ade9d4abc fix: tar\n"
        plan = [{"fixups": ["9ade9d4"], "message": "fix: tar"}]
        expected = (
            "pick abc1234 feat: keep\n"
            "fixup 9ade9d4abc fix: tar\n"
            "exec git commit --amend -m 'fix: tar'\n"
        )
        self.assertEqual(run_editor(todo, plan), expected)

    def test_leaves_unmatched_picks_untouched(self) -> None:
        todo = "pick abc1234 feat: keep\npick deadbeef refactor: keep\n"
        plan = [{"fixups": ["9999999"], "message": "fix: none"}]
        self.assertEqual(run_editor(todo, plan), todo)


if __name__ == "__main__":
    unittest.main()
