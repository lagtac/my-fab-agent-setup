"""Process-level tests for the rule-bench CLI.

The seam is the command line: invoke `python3 -m rulebench` against a temporary
rule tree and assert on exit code, stdout/stderr, and the emitted variant files.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


CODING = (
    "# Coding\n"
    "\n"
    "- **R1 Ground before naming.** Read the file before you name a flag.\n"
    "- **R2 Smallest diff.** Change only what the request asks.\n"
    "- **R3 Capture at the event.** A correction is one line in the journal, in\n"
    "  the format `date scope rule | what happened`.\n"
)


def run_bench(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "PYTHONPATH": str(SRC)}
    return subprocess.run(
        [sys.executable, "-m", "rulebench", *args],
        capture_output=True,
        text=True,
        check=False,
        cwd=str(cwd),
        env=env,
    )


class BenchTest(unittest.TestCase):
    def make_tree(self) -> tuple[Path, Path]:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        work = Path(tmp.name)
        root = work / "rules"
        write(root / "coding.md", CODING)
        return work, root

    def invoke(self, work: Path, root: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return run_bench(work, "--root", str(root), "--output", str(work / "out"), *args)


class ToggleTest(BenchTest):
    def test_toggle_emits_with_and_without_variants(self) -> None:
        work, root = self.make_tree()
        result = self.invoke(work, root, "toggle", "R2")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((work / "out" / "with").read_text(encoding="utf-8"), CODING)
        without = (work / "out" / "without").read_text(encoding="utf-8")
        self.assertNotIn("**R2 Smallest diff.**", without)
        self.assertIn("**R1 Ground before naming.**", without)
        self.assertIn("**R3 Capture at the event.**", without)

    def test_toggle_removes_a_multiline_directive_as_one_block(self) -> None:
        work, root = self.make_tree()
        result = self.invoke(work, root, "toggle", "R3")
        self.assertEqual(result.returncode, 0, result.stderr)
        without = (work / "out" / "without").read_text(encoding="utf-8")
        self.assertNotIn("**R3 Capture at the event.**", without)
        self.assertNotIn("date scope rule", without)
        self.assertIn("**R2 Smallest diff.**", without)

    def test_toggle_is_deterministic(self) -> None:
        work, root = self.make_tree()
        self.assertEqual(self.invoke(work, root, "toggle", "R2").returncode, 0)
        first_with = (work / "out" / "with").read_bytes()
        first_without = (work / "out" / "without").read_bytes()
        self.assertEqual(self.invoke(work, root, "toggle", "R2").returncode, 0)
        self.assertEqual((work / "out" / "with").read_bytes(), first_with)
        self.assertEqual((work / "out" / "without").read_bytes(), first_without)


class RewordTest(BenchTest):
    def test_reword_emits_original_and_reworded_variants(self) -> None:
        work, root = self.make_tree()
        result = self.invoke(work, root, "reword", "R1", "--text", "Do the reading first.")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            (work / "out" / "original").read_text(encoding="utf-8"), CODING
        )
        reworded = (work / "out" / "reworded").read_text(encoding="utf-8")
        self.assertIn("- **R1 Ground before naming.** Do the reading first.", reworded)
        self.assertNotIn("Read the file before you name a flag.", reworded)
        self.assertIn("**R2 Smallest diff.**", reworded)


class VerdictTest(BenchTest):
    def test_keep_when_candidate_passes_and_baseline_fails(self) -> None:
        work, root = self.make_tree()
        result = self.invoke(
            work, root, "verdict", "R1", "--candidate-exit", "0", "--baseline-exit", "1"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "keep\n")

    def test_drop_when_exits_agree_and_report_token_cost(self) -> None:
        work, root = self.make_tree()
        result = self.invoke(
            work, root, "verdict", "R1", "--candidate-exit", "0", "--baseline-exit", "0"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("drop", result.stdout)
        self.assertIn("no measurable effect", result.stdout)
        self.assertIn("token cost", result.stdout)

    def test_drop_when_candidate_fails_and_baseline_passes(self) -> None:
        work, root = self.make_tree()
        result = self.invoke(
            work, root, "verdict", "R1", "--candidate-exit", "1", "--baseline-exit", "0"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("drop", result.stdout)
        self.assertIn("candidate failed where baseline passed", result.stdout)

    def test_drop_when_both_fail_but_differ_reports_no_measurable_effect(self) -> None:
        work, root = self.make_tree()
        result = self.invoke(
            work, root, "verdict", "R1", "--candidate-exit", "1", "--baseline-exit", "2"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("drop", result.stdout)
        self.assertIn("no measurable effect", result.stdout)
        self.assertNotIn("candidate failed where baseline passed", result.stdout)

    def test_drop_reports_token_cost_as_bytes_over_four(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        work = Path(tmp.name)
        root = work / "rules"
        write(root / "tiny.md", "# Tiny\n\n- **R1 Do it.** A.\n")
        result = run_bench(
            work,
            "--root",
            str(root),
            "verdict",
            "R1",
            "--candidate-exit",
            "0",
            "--baseline-exit",
            "0",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        # The directive block is 18 bytes: `- **R1 Do it.** A.` → 18 // 4 == 4.
        self.assertEqual(result.stdout, "drop: no measurable effect (token cost 4)\n")


class IdValidationTest(BenchTest):
    def test_missing_id_exits_two_with_a_message_naming_the_id(self) -> None:
        work, root = self.make_tree()
        result = self.invoke(work, root, "toggle", "R99")
        self.assertEqual(result.returncode, 2)
        self.assertIn("R99", result.stderr)
        self.assertIn("no rule", result.stderr)

    def test_duplicate_id_exits_two_with_a_message_naming_the_id(self) -> None:
        work, root = self.make_tree()
        write(root / "other.md", "- **R1 Duplicate.** A second R1.\n")
        result = self.invoke(work, root, "toggle", "R1")
        self.assertEqual(result.returncode, 2)
        self.assertIn("R1", result.stderr)
        self.assertIn("duplicate", result.stderr)


if __name__ == "__main__":
    unittest.main()
