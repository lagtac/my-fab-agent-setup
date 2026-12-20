#!/usr/bin/env python3
"""List the Claude instruction files under a directory, for my-tune-claude-instructions.

Prints one absolute path per line, sorted and deduplicated. Skips vendored,
build and state directories. Replaces the two `find` commands in the skill's
step 1.

Usage:
    discover-instruction-files.py [PATH] [--keep-worktrees]

PATH defaults to the current directory. --keep-worktrees stops skipping
`.claude/worktrees/` (use it when the path you audit is itself inside a
worktree).
"""

import argparse
import os
import sys

SKIP = {".git", "node_modules", "vendor"}


def skip_dir(parts, keep_worktrees):
    """True when a directory path should be pruned."""
    for i, part in enumerate(parts):
        if part in SKIP:
            return True
        if part == ".claude":
            rest = parts[i + 1:]
            if rest and rest[0] in ("plugins", "projects"):
                return True
            if rest and rest[0] == "worktrees" and not keep_worktrees:
                return True
    return False


def is_directive_file(full_path):
    """True when the path matches the skill's directive-file patterns.

    Mirrors the original find globs, where `*` matches `/`: a `.md` below
    `agents`, `commands` or `rules` at any depth; a `.md` exactly one level
    below `skills`, or two levels below with `references` as the second. The
    full path is matched, so pointing at a `skills` folder still finds its
    skills.
    """
    parts = full_path.split(os.sep)
    name = parts[-1]
    if not name.endswith(".md"):
        return False
    for i in range(len(parts) - 1, -1, -1):
        if parts[i] == "skills":
            rest = parts[i + 1:]
            return len(rest) == 2 or (len(rest) == 3 and rest[1] == "references")
    return any(part in ("agents", "commands", "rules") for part in parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--keep-worktrees", action="store_true")
    args = parser.parse_args()

    root = os.path.abspath(args.path)
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        rel = os.path.relpath(dirpath, root)
        parts = [] if rel == "." else rel.split(os.sep)
        dirnames[:] = [
            d for d in dirnames if not skip_dir(parts + [d], args.keep_worktrees)
        ]
        for fname in filenames:
            full = os.path.join(dirpath, fname)
            if fname in ("CLAUDE.md", "AGENTS.md") and len(parts) + 1 <= 3:
                found.append(full)
            elif is_directive_file(full):
                found.append(full)

    for path in sorted(set(found)):
        print(path)


if __name__ == "__main__":
    main()
