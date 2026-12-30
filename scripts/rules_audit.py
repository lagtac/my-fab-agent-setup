#!/usr/bin/env python3
"""Report rule ids under a directory and detect duplicate rule definitions.

Rules can live in rule modules or skills, so every Markdown file under the
root is scanned. A rule definition is a line with an optional list marker and
a bold `**R<digits> <name>.**` directive marker.

Exit codes: 0 on a clean report, 1 when duplicate ids exist, 2 on usage or root
errors.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parent.parent / "src" / "modules"
DIRECTIVE_RE = re.compile(r"^\s*(?:[-*]\s+|\d+\.\s+)?\*\*R(\d+)\s+(.+?)\.\*\*")


@dataclass(frozen=True)
class RuleDefinition:
    rule_id: str
    path: Path
    line: int


def find_rules(root: Path) -> Iterator[RuleDefinition]:
    for path in sorted(root.rglob("*.md")):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if match := DIRECTIVE_RE.match(line):
                yield RuleDefinition(rule_id=f"R{match.group(1)}", path=path, line=number)


def report(root: Path, definitions: list[RuleDefinition]) -> str:
    by_id: dict[str, list[RuleDefinition]] = defaultdict(list)
    for definition in definitions:
        by_id[definition.rule_id].append(definition)

    last_id = max(by_id, key=lambda rid: int(rid[1:]))
    lines = [
        f"last id: {last_id}",
        f"distinct rules: {len(by_id)}",
    ]

    duplicates = {rid: defs for rid, defs in by_id.items() if len(defs) > 1}
    if not duplicates:
        lines.append("duplicate ids: none")
        return "\n".join(lines)

    lines.append(f"duplicate ids: {len(duplicates)}")
    for rid in sorted(duplicates, key=lambda value: int(value[1:])):
        lines.append(f"  {rid}:")
        for definition in sorted(duplicates[rid], key=lambda d: (d.path, d.line)):
            relative = definition.path.relative_to(root).as_posix()
            lines.append(f"    {relative}:{definition.line}")
    return "\n".join(lines)


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Report last rule id, distinct rule count, and duplicate ids.",
    )
    parser.add_argument(
        "--root",
        metavar="DIR",
        type=Path,
        default=DEFAULT_ROOT,
        help="directory to scan recursively for Markdown rule definitions",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    root = args.root
    if not root.is_dir():
        print(f"error: root is not a directory: {root}", file=sys.stderr)
        return 2

    definitions = list(find_rules(root))
    if not definitions:
        print(f"error: no rule definitions found under {root}", file=sys.stderr)
        return 2

    print(report(root, definitions))
    by_id = {definition.rule_id for definition in definitions}
    return 1 if len(by_id) != len(definitions) else 0


if __name__ == "__main__":
    raise SystemExit(main())
