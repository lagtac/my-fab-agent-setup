"""Process-level tests for scripts/rules_audit.py.

The seam is the process boundary: run the program against fixture rule trees
and assert on exit code, stdout/stderr, and the duplicate report.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "rules_audit.py"


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def run_audit(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        check=False,
    )


class RulesAuditTest(unittest.TestCase):
    def make_root(self) -> Path:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        return Path(temporary.name)

    def test_last_id_uses_numeric_order(self) -> None:
        root = self.make_root()
        write(
            root / "rules" / "a.md",
            "- **R9 Nine.** Body.\n"
            "- **R99 Ninety-nine.** Body.\n"
            "- **R143 One forty-three.** Body.\n",
        )

        result = run_audit("--root", str(root))

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout,
            "last id: R143\ndistinct rules: 3\nduplicate ids: none\n",
        )

    def test_counts_definitions_in_skills_and_reports_duplicates_across_files(self) -> None:
        root = self.make_root()
        write(root / "rules" / "a.md", "- **R2 Two.** Body.\n- **R7 Seven.** Body.\n")
        write(
            root / "skills" / "my-skill" / "SKILL.md",
            "---\nname: my-skill\n---\n\n- **R7 Seven again.** Body.\n- **R10 Ten.** Body.\n",
        )

        result = run_audit("--root", str(root))

        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("last id: R10", result.stdout)
        self.assertIn("distinct rules: 3", result.stdout)
        self.assertIn("duplicate ids: 1", result.stdout)
        self.assertIn("  R7:", result.stdout)
        self.assertIn("    rules/a.md:2", result.stdout)
        self.assertIn("    skills/my-skill/SKILL.md:5", result.stdout)

    def test_ignores_mentions_and_non_matching_lines(self) -> None:
        root = self.make_root()
        write(
            root / "rules" / "a.md",
            "# Rules\n\n1. **R11 Numbered.** Body.\n\n"
            "**R54 Unmarked.** Body.\n\n"
            "**Branch check.** Fix the change (R40).\n"
            "See R99 for details.\n"
            "- **R142 No period**\n"
            "The rule **R143 Inline.** Body.\n",
        )

        result = run_audit("--root", str(root))

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout,
            "last id: R54\ndistinct rules: 2\nduplicate ids: none\n",
        )

    def test_multiline_definition_counts_once(self) -> None:
        root = self.make_root()
        write(
            root / "rules" / "a.md",
            "- **R3 Multiline.** First line.\n  Second line mentions R3.\n",
        )

        result = run_audit("--root", str(root))

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("distinct rules: 1", result.stdout)

    def test_empty_tree_fails_with_usage_error(self) -> None:
        root = self.make_root()
        write(root / "rules" / "a.md", "# No rules here\n")

        result = run_audit("--root", str(root))

        self.assertEqual(result.returncode, 2)
        self.assertIn("no rule definitions found", result.stderr)

    def test_missing_root_fails_with_usage_error(self) -> None:
        root = self.make_root() / "missing"

        result = run_audit("--root", str(root))

        self.assertEqual(result.returncode, 2)
        self.assertIn("root is not a directory", result.stderr)


if __name__ == "__main__":
    unittest.main()
