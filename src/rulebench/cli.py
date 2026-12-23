"""Command-line interface for the single-rule evaluation bench."""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

from .errors import BenchError

# A rule directive's first line: optional list marker, then a bold `**R<n> <name>.**`
# marker. The directive spans until the next marker, a `#` heading, or end of file.
DIRECTIVE_RE = re.compile(r"^\s*(?:[-*]\s+|\d+\.\s+)?\*\*R(\d+)\s+(.+?)\.\*\*")


@dataclass(frozen=True)
class Directive:
    """One rule directive: its location, id, and body text."""

    path: Path
    rule_id: str
    name: str
    start: int
    end: int
    block: str


def parse_directives(path: Path, text: str) -> list[Directive]:
    """Extract every rule directive from a rule-module file's text."""
    lines = text.splitlines()
    directives: list[Directive] = []
    index = 0
    while index < len(lines):
        match = DIRECTIVE_RE.match(lines[index])
        if match is None:
            index += 1
            continue
        start = index
        end = start + 1
        while end < len(lines):
            line = lines[end]
            if DIRECTIVE_RE.match(line) or line.startswith("#"):
                break
            end += 1
        directives.append(
            Directive(
                path=path,
                rule_id="R" + match.group(1),
                name=match.group(2),
                start=start,
                end=end,
                block="\n".join(lines[start:end]),
            )
        )
        index = end
    return directives


def resolve(root: Path, id_: str) -> Directive:
    """Resolve a bare rule id to exactly one directive, erroring on zero or many."""
    root = Path(root)
    if not root.is_dir():
        raise BenchError(f"--root is not a directory: {root}")
    matches: list[Directive] = []
    for path in sorted(root.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        for directive in parse_directives(path, text):
            if directive.rule_id == id_:
                matches.append(directive)
    if not matches:
        raise BenchError(f"no rule with id '{id_}' found under {root}")
    if len(matches) > 1:
        where = ", ".join(str(match.path) for match in matches)
        raise BenchError(f"duplicate rule id '{id_}' found in: {where}")
    return matches[0]


def remove_directive(text: str, directive: Directive) -> str:
    """Return the file text with the directive's block removed."""
    lines = text.splitlines(keepends=True)
    return "".join(lines[: directive.start] + lines[directive.end :])


def reword_directive(text: str, directive: Directive, replacement: str) -> str:
    """Return the file text with the directive's body replaced by `replacement`."""
    lines = text.splitlines(keepends=True)
    first = lines[directive.start]
    content = first.rstrip("\r\n")
    ending = first[len(content) :]
    match = DIRECTIVE_RE.match(content)
    if match is None:
        raise BenchError(f"directive at {directive.path}:{directive.start + 1} has no rule marker")
    prefix = content[: match.end()]
    new_first = prefix + " " + replacement + ending
    return "".join(lines[: directive.start] + [new_first] + lines[directive.end :])


def write_variants(output: Path, variants: dict[str, str]) -> None:
    """Write each named variant to its own file under `output`."""
    output.mkdir(parents=True, exist_ok=True)
    for name, content in variants.items():
        (output / name).write_text(content, encoding="utf-8")


_BYTES_PER_TOKEN = 4  # approximate token size, matching the skills audit's bytes/4.


def verdict(candidate: int, baseline: int, directive: Directive) -> str:
    """Compute the keep/drop verdict from the two check exit codes.

    The verdict uses only the two check exit codes plus the rule's
    auto-derived token cost; rework, threshold, and trial count are measured
    by the loop elsewhere and are not scored by this bench.
    """
    if candidate == 0 and baseline != 0:
        return "keep"
    if candidate != 0 and baseline == 0:
        return "drop: candidate failed where baseline passed"
    cost = len(directive.block.encode("utf-8")) // _BYTES_PER_TOKEN
    return f"drop: no measurable effect (token cost {cost})"


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="rule-bench",
        description="Evaluate one rule at a time: emit variants and a keep/drop verdict.",
    )
    parser.add_argument("--root", metavar="DIR", required=True, help="rule tree root to scan")
    parser.add_argument(
        "--output",
        metavar="DIR",
        help="directory for the emitted variant files (default: current directory)",
    )
    subparsers = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    toggle = subparsers.add_parser("toggle", help="emit with/without variants")
    toggle.add_argument("id", metavar="ID", help="rule id, e.g. R1")

    reword = subparsers.add_parser("reword", help="emit original/reworded variants")
    reword.add_argument("id", metavar="ID", help="rule id, e.g. R1")
    reword.add_argument("--text", metavar="TEXT", required=True, help="replacement directive body")

    verdict_parser = subparsers.add_parser("verdict", help="print keep or drop")
    verdict_parser.add_argument("id", metavar="ID", help="rule id, e.g. R1")
    verdict_parser.add_argument(
        "--candidate-exit",
        metavar="INT",
        type=int,
        required=True,
        help="candidate variant's check exit code",
    )
    verdict_parser.add_argument(
        "--baseline-exit",
        metavar="INT",
        type=int,
        required=True,
        help="baseline variant's check exit code",
    )

    return parser.parse_args(argv)


def output_dir(args: argparse.Namespace) -> Path:
    return Path(args.output) if args.output is not None else Path.cwd()


def execute(args: argparse.Namespace) -> int:
    if args.command == "toggle":
        directive = resolve(Path(args.root), args.id)
        text = directive.path.read_text(encoding="utf-8")
        write_variants(
            output_dir(args),
            {"with": text, "without": remove_directive(text, directive)},
        )
        return 0

    if args.command == "reword":
        directive = resolve(Path(args.root), args.id)
        text = directive.path.read_text(encoding="utf-8")
        write_variants(
            output_dir(args),
            {"original": text, "reworded": reword_directive(text, directive, args.text)},
        )
        return 0

    directive = resolve(Path(args.root), args.id)
    print(verdict(args.candidate_exit, args.baseline_exit, directive))
    return 0


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        return execute(args)
    except BenchError as error:
        print(f"error: {error.message}", file=sys.stderr)
        return error.exit_code
