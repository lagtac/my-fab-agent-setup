#!/usr/bin/env python3
"""Link built instruction files into harness configuration roots.

Usage: link_config.py [--build-dir DIR] HARNESS [HARNESS ...]

The only harnesses are opencode and claude. Existing symlinks are replaced;
real files and directories are never overwritten.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_BUILD_DIR = REPO_ROOT / "build"
HARNESSES = {
    "opencode": (Path("AGENTS.md"), Path(".config/opencode/AGENTS.md")),
    "claude": (Path("CLAUDE.md"), Path(".claude/CLAUDE.md")),
}


def parse_args(argv: list[str]) -> tuple[argparse.Namespace, argparse.ArgumentParser]:
    parser = argparse.ArgumentParser(
        description="Symlink built instruction files into harness config roots."
    )
    parser.add_argument("--build-dir", type=Path, default=DEFAULT_BUILD_DIR)
    parser.add_argument("harnesses", nargs="+")
    return parser.parse_args(argv), parser


def plan_links(
    harnesses: list[str], build_dir: Path, home: Path
) -> list[tuple[Path, Path]]:
    plans: list[tuple[Path, Path]] = []
    for harness in harnesses:
        source_relative, target_relative = HARNESSES[harness]
        source = build_dir / source_relative
        target = home / target_relative
        plans.append((source.resolve(), target))
    return plans


def main(argv: list[str] | None = None) -> int:
    args, parser = parse_args(sys.argv[1:] if argv is None else argv)

    for harness in args.harnesses:
        if harness not in HARNESSES:
            parser.error(
                f"unknown harness: {harness} "
                f"(choose from {', '.join(sorted(HARNESSES))})"
            )

    home = Path.home()
    plans = plan_links(args.harnesses, args.build_dir, home)

    for (source, _), harness in zip(plans, args.harnesses):
        if not source.is_file():
            parser.error(f"missing build file for {harness}: {source}")

    blocked = [
        target
        for _, target in plans
        if not target.is_symlink() and os.path.lexists(target)
    ]
    if blocked:
        for target in blocked:
            print(
                f"error: target exists and is not a symlink: {target}",
                file=sys.stderr,
            )
        return 1

    for source, target in plans:
        if target.is_symlink():
            try:
                if target.resolve(strict=True) == source:
                    continue
            except (OSError, RuntimeError):
                pass
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.is_symlink():
                target.unlink()
            target.symlink_to(source)
        except OSError as error:
            print(f"error: cannot link {target}: {error}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
