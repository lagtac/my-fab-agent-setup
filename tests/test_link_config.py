"""Process-level tests for scripts/link_config.py and the build-then-link flow.

The seam is each script's command line. Tests use temporary build trees and
temporary homes, never the real machine.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD_SCRIPT = ROOT / "scripts" / "build_config.py"
LINK_SCRIPT = ROOT / "scripts" / "link_config.py"


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def make_build(build_dir: Path) -> None:
    write(build_dir / "AGENTS.md", "agents\n")
    write(build_dir / "CLAUDE.md", "claude\n")


def run_link(
    build_dir: Path, home: Path, *args: str
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(LINK_SCRIPT), "--build-dir", str(build_dir), *args],
        capture_output=True,
        text=True,
        check=False,
        env={**os.environ, "HOME": str(home)},
    )


class LinkBehaviorTest(unittest.TestCase):
    def test_links_both_harnesses_and_creates_parent_directories(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            build = work / "build"
            home = work / "home"
            make_build(build)

            result = run_link(build, home, "opencode", "claude")

            self.assertEqual(result.returncode, 0, result.stderr)
            opencode = home / ".config" / "opencode" / "AGENTS.md"
            claude = home / ".claude" / "CLAUDE.md"
            self.assertTrue(opencode.is_symlink())
            self.assertTrue(claude.is_symlink())
            self.assertEqual(opencode.resolve(), (build / "AGENTS.md").resolve())
            self.assertEqual(claude.resolve(), (build / "CLAUDE.md").resolve())
            self.assertEqual(opencode.read_text(encoding="utf-8"), "agents\n")
            self.assertEqual(claude.read_text(encoding="utf-8"), "claude\n")

    def test_links_only_named_harnesses(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            build = work / "build"
            home = work / "home"
            make_build(build)
            unrelated = home / ".claude" / "CLAUDE.md"
            write(unrelated, "keep me\n")

            result = run_link(build, home, "opencode")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((home / ".config" / "opencode" / "AGENTS.md").is_symlink())
            self.assertFalse(unrelated.is_symlink())
            self.assertEqual(unrelated.read_text(encoding="utf-8"), "keep me\n")

    def test_replaces_wrong_and_dangling_symlinks(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            build = work / "build"
            home = work / "home"
            make_build(build)
            target = home / ".config" / "opencode" / "AGENTS.md"
            target.parent.mkdir(parents=True)
            target.symlink_to(work / "old.md")
            claude = home / ".claude" / "CLAUDE.md"
            claude.parent.mkdir(parents=True)
            claude.symlink_to(work / "does-not-exist.md")

            result = run_link(build, home, "opencode", "claude")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(target.resolve(), (build / "AGENTS.md").resolve())
            self.assertEqual(claude.resolve(), (build / "CLAUDE.md").resolve())

    def test_rerun_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            build = work / "build"
            home = work / "home"
            make_build(build)
            first = run_link(build, home, "opencode", "claude")
            target = home / ".config" / "opencode" / "AGENTS.md"
            inode_before = target.lstat().st_ino

            second = run_link(build, home, "opencode", "claude")

            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertEqual(second.returncode, 0, second.stderr)
            self.assertTrue(target.is_symlink())
            self.assertEqual(target.lstat().st_ino, inode_before)
            self.assertEqual(target.read_text(encoding="utf-8"), "agents\n")

    def test_unknown_or_missing_harness_exits_two_with_usage(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            build = work / "build"
            home = work / "home"
            make_build(build)

            unknown = run_link(build, home, "opencode", "vim")
            missing = run_link(build, home)

            self.assertEqual(unknown.returncode, 2, unknown.stderr)
            self.assertIn("usage:", unknown.stderr)
            self.assertIn("unknown harness", unknown.stderr)
            self.assertFalse((home / ".config" / "opencode" / "AGENTS.md").exists())
            self.assertEqual(missing.returncode, 2, missing.stderr)
            self.assertIn("usage:", missing.stderr)

    def test_missing_build_file_exits_two_with_usage_and_changes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            build = work / "build"
            home = work / "home"
            write(build / "AGENTS.md", "agents\n")

            result = run_link(build, home, "opencode", "claude")

            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertIn("usage:", result.stderr)
            self.assertIn("missing build file", result.stderr)
            self.assertFalse((home / ".config" / "opencode" / "AGENTS.md").exists())
            self.assertFalse((home / ".claude" / "CLAUDE.md").exists())

    def test_real_file_or_directory_target_exits_one_and_changes_nothing(self) -> None:
        for kind in ("file", "directory"):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as temporary:
                work = Path(temporary)
                build = work / "build"
                home = work / "home"
                make_build(build)
                claude_target = home / ".claude" / "CLAUDE.md"
                if kind == "file":
                    write(claude_target, "precious\n")
                else:
                    claude_target.mkdir(parents=True)

                result = run_link(build, home, "opencode", "claude")

                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn("not a symlink", result.stderr)
                self.assertFalse(
                    (home / ".config" / "opencode" / "AGENTS.md").exists()
                )
                if kind == "file":
                    self.assertEqual(
                        claude_target.read_text(encoding="utf-8"), "precious\n"
                    )
                else:
                    self.assertTrue(claude_target.is_dir())

    def test_missing_named_build_dir_argument_uses_usage_error(self) -> None:
        result = subprocess.run(
            [sys.executable, str(LINK_SCRIPT), "--not-an-option", "opencode"],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 2)
        self.assertIn("usage:", result.stderr)


class CombinedFlowTest(unittest.TestCase):
    def test_build_then_link_and_rebuild_updates_through_existing_links(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            source = work / "source"
            build = work / "out-build"
            home = work / "home"
            write(source / "profiles" / "global" / "default.md", "a.md\n")
            write(source / "a.md", "# Rule one\n")
            write(source / "profiles" / "contexts" / "research.md", "r.md\n")
            write(source / "r.md", "# Research\n")

            build_result = subprocess.run(
                [
                    sys.executable,
                    str(BUILD_SCRIPT),
                    "--root",
                    str(source),
                    "--out",
                    str(build),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            link_result = run_link(build, home, "opencode", "claude")

            self.assertEqual(build_result.returncode, 0, build_result.stderr)
            self.assertEqual(link_result.returncode, 0, link_result.stderr)
            targets = [
                (home / ".config" / "opencode" / "AGENTS.md", build / "AGENTS.md"),
                (home / ".claude" / "CLAUDE.md", build / "CLAUDE.md"),
            ]
            expected = (build / "AGENTS.md").read_bytes()
            for target, source_file in targets:
                self.assertTrue(target.is_symlink())
                self.assertEqual(target.resolve(), source_file.resolve())
                self.assertEqual(target.read_bytes(), expected)
            self.assertIn(b"# Rule one", expected)
            self.assertTrue((build / "contexts" / "research.md").is_file())
            self.assertFalse((home / ".config" / "opencode" / "research.md").exists())

            write(source / "a.md", "# Rule two\n")
            rebuild = subprocess.run(
                [
                    sys.executable,
                    str(BUILD_SCRIPT),
                    "--root",
                    str(source),
                    "--out",
                    str(build),
                ],
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(rebuild.returncode, 0, rebuild.stderr)
            for target, _ in targets:
                text = target.read_text(encoding="utf-8")
                self.assertIn("# Rule two", text)
                self.assertNotIn("# Rule one", text)
                self.assertEqual(target.read_bytes(), (build / "AGENTS.md").read_bytes())
            context = (build / "contexts" / "research.md").read_text(encoding="utf-8")
            self.assertIn("# Research", context)
            self.assertNotIn("# Rule two", context)


if __name__ == "__main__":
    unittest.main()
