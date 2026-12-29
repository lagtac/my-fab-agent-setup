"""Command-line interface and orchestration for fab."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .errors import FabError
from .fabfile import ArtifactKind, FabDoc, compose, load_fabfile, merge, resolve_path
from .install import (
    InstallMode,
    Scope,
    build_plan,
    load_state,
    reconcile,
    save_state,
    stale_removals,
)
from .manifest import load_manifest, resolve_global_root


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="fab",
        description="Compose and install agent artifacts into harness layouts.",
    )
    parser.add_argument(
        "--config",
        metavar="FILE",
        help="bypass discovery; use this fab file as the base config layer",
    )
    parser.add_argument(
        "--output",
        metavar="DIR",
        help="destination root (default: project scope '.', global scope harness root)",
    )
    parser.add_argument(
        "--scope",
        choices=["project", "global"],
        default="project",
        help="install scope (default: project)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="overwrite or remove modified or unowned targets",
    )
    parser.add_argument(
        "--link",
        action="store_true",
        help="symlink non-rule artifacts instead of copying them",
    )
    parser.add_argument(
        "--harness",
        action="append",
        dest="harnesses",
        metavar="HARNESS",
        help="target harness (repeatable; replaces default_harnesses)",
    )
    parser.add_argument("--rules", action="store_true", help="select the rules kind")
    parser.add_argument("--agents", action="store_true", help="select the agents kind")
    parser.add_argument("--commands", action="store_true", help="select the commands kind")
    parser.add_argument("--skills", action="store_true", help="select the skills kind")
    parser.add_argument("--assets", action="store_true", help="select the assets kind")
    parser.add_argument(
        "--all",
        dest="all_kinds",
        action="store_true",
        help="select every artifact kind (default when no kind flag is given)",
    )
    parser.add_argument("command", choices=["install"], help="install command")
    parser.add_argument(
        "profile",
        nargs="?",
        metavar="PROFILE",
        help="profile layered on top of the resolved config (overrides keys it defines)",
    )
    args = parser.parse_args(argv)
    specific = (args.rules, args.agents, args.commands, args.skills, args.assets)
    if args.all_kinds and any(specific):
        parser.error("--all cannot be combined with a specific kind flag")
    return args


def selected_kinds(args: argparse.Namespace) -> set[ArtifactKind]:
    flags = (
        (args.rules, ArtifactKind.RULES),
        (args.agents, ArtifactKind.AGENTS),
        (args.commands, ArtifactKind.COMMANDS),
        (args.skills, ArtifactKind.SKILLS),
        (args.assets, ArtifactKind.ASSETS),
    )
    selected = {kind for enabled, kind in flags if enabled}
    return selected if selected else set(ArtifactKind)


def discover_global() -> Path | None:
    base = Path.home() / ".config" / "fab"
    toml = base / "fab.conf.toml"
    json_file = base / "fab.conf.json"
    has_toml = toml.exists()
    has_json = json_file.exists()
    if has_toml and has_json:
        raise FabError(f"ambiguous config: both {toml} and {json_file} exist")
    if has_toml:
        return toml
    if has_json:
        return json_file
    return None


def discover_project() -> Path | None:
    path = Path.cwd() / "fab.toml"
    return path if path.exists() else None


def _load_layers(args: argparse.Namespace) -> FabDoc:
    layers: list[FabDoc] = []
    if args.config:
        layers.append(load_fabfile(Path(args.config)))
    else:
        global_config = discover_global()
        if global_config is not None:
            layers.append(load_fabfile(global_config))
        project_config = discover_project()
        if project_config is not None:
            layers.append(load_fabfile(project_config))
    if args.profile:
        layers.append(load_fabfile(Path(args.profile)))

    if not layers:
        raise FabError("no fab file found: pass a PROFILE or --config, or add a config")

    effective = layers[0]
    for layer in layers[1:]:
        effective = merge(effective, layer)
    return effective


def execute(args: argparse.Namespace) -> int:
    effective = _load_layers(args)

    if effective.modules_prefix is None:
        raise FabError("modules_prefix is required in the root config or profile")
    modules_prefix = resolve_path(effective.modules_prefix, effective.base_dir)

    harnesses = args.harnesses if args.harnesses else effective.default_harnesses
    if not harnesses:
        raise FabError("no harness selected: pass --harness or set [config] default_harnesses")
    scope = Scope(args.scope)
    if scope == Scope.GLOBAL and args.output and len(harnesses) > 1:
        raise FabError("global scope --output requires exactly one harness")

    manifests = {}
    for harness in harnesses:
        manifests[harness] = load_manifest(modules_prefix / "_harnesses" / harness / "fab.json")

    composed = compose(effective)

    if args.output:
        output_root = resolve_path(args.output, Path.cwd())
        output_roots = {harness: output_root for harness in harnesses}
    elif scope == Scope.PROJECT:
        output_root = Path.cwd()
        output_roots = {harness: output_root for harness in harnesses}
    else:
        output_roots = {harness: resolve_global_root(manifests[harness]) for harness in harnesses}

    mode = InstallMode.LINK if args.link else InstallMode.COPY
    kinds = selected_kinds(args)
    items = build_plan(
        composed,
        effective.assets,
        modules_prefix,
        manifests,
        harnesses,
        scope,
        output_roots,
        mode,
        kinds,
    )

    state = load_state()
    desired = {item.output for item in items}
    removals = stale_removals(state, desired, scope, output_roots, kinds)
    reconcile(items, removals, state, args.force)
    save_state(state)
    return 0


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        return execute(args)
    except FabError as error:
        print(f"error: {error.message}", file=sys.stderr)
        return error.exit_code
