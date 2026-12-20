#!/usr/bin/env python3
"""GIT_SEQUENCE_EDITOR for my-git-squasher: rewrite a rebase todo from a plan.

Reads the plan from the file named by SQUASH_PLAN (JSON) and the todo path
from argv[1]. For each group, marks its later commits `fixup` and, after the
last one, inserts `exec git commit --amend -m <message>`.

Plan shape — one entry per squash group, `fixups` the group's later commits
oldest first (the group's first commit stays `pick`):

    [
      {"fixups": ["9ade9d4"], "message": "fix: improve tar archive paths"},
      {"fixups": ["d37d678"], "message": "fix: improve YOLO export queries"}
    ]

A todo hash matches a plan hash by prefix, in either direction. This script
reads and rewrites the todo file and writes nothing else.
"""

import json
import os
import shlex
import sys


def group_of(plan, todo_hash):
    """The plan entry whose fixup hash is a prefix of todo_hash, or None."""
    todo_hash = todo_hash.lower()
    for group in plan:
        for fixup in group["fixups"]:
            fixup = fixup.lower()
            if todo_hash.startswith(fixup) or fixup.startswith(todo_hash):
                return group
    return None


def is_last_fixup(group, todo_hash):
    last = group["fixups"][-1].lower()
    return todo_hash.lower().startswith(last) or last.startswith(todo_hash.lower())


def main():
    if len(sys.argv) != 2:
        sys.exit("squash-todo.py: usage: squash-todo.py <todo-file>")
    todo_path = sys.argv[1]
    plan_path = os.environ.get("SQUASH_PLAN")
    if not plan_path:
        sys.exit("squash-todo.py: SQUASH_PLAN is not set")

    with open(plan_path, encoding="utf-8") as handle:
        plan = json.load(handle)

    with open(todo_path, encoding="utf-8") as handle:
        lines = handle.readlines()

    out = []
    for line in lines:
        if line.startswith("pick "):
            group = group_of(plan, line.split()[1])
            if group is not None:
                line = line.replace("pick ", "fixup ", 1)
                out.append(line)
                if is_last_fixup(group, line.split()[1]):
                    message = group["message"]
                    out.append(f"exec git commit --amend -m {shlex.quote(message)}\n")
                continue
        out.append(line)

    with open(todo_path, "w", encoding="utf-8") as handle:
        handle.writelines(out)


if __name__ == "__main__":
    main()
