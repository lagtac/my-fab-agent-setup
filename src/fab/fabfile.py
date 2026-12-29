"""Fab file schema, loading, layering, and profile composition."""

from __future__ import annotations

import json
import tomllib
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from .errors import FabError


class ArtifactKind(StrEnum):
    RULES = "rules"
    AGENTS = "agents"
    COMMANDS = "commands"
    SKILLS = "skills"
    ASSETS = "assets"


KINDS = (
    ArtifactKind.RULES,
    ArtifactKind.AGENTS,
    ArtifactKind.COMMANDS,
    ArtifactKind.SKILLS,
)
LIST_KEYS = KINDS + ("profiles",)


@dataclass
class FabDoc:
    """One fab file, parsed and validated but not yet composed."""

    source: Path | None
    base_dir: Path
    modules_prefix: str | None
    default_harnesses: list[str] | None
    rules: list[str] | None
    agents: list[str] | None
    commands: list[str] | None
    skills: list[str] | None
    profiles: list[str] | None
    assets: dict[str, list[str]] | None


def resolve_path(value: str, base_dir: Path) -> Path:
    """Resolve a path relative to a base directory, expanding ``~``."""
    expanded = Path(value).expanduser()
    if expanded.is_absolute():
        return expanded
    return base_dir / expanded


def load_fabfile(path: Path) -> FabDoc:
    """Load and validate a fab file from disk (TOML by default, JSON by suffix)."""
    path = Path(path).expanduser()
    if not path.is_absolute():
        path = Path.cwd() / path
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise FabError(f"missing fab file: {path}") from None
    except (OSError, UnicodeDecodeError) as error:
        raise FabError(f"cannot read fab file {path}: {error}") from error

    if path.suffix == ".json":
        try:
            data = json.loads(text)
        except json.JSONDecodeError as error:
            raise FabError(f"invalid JSON in {path}: {error}") from error
    else:
        try:
            data = tomllib.loads(text)
        except tomllib.TOMLDecodeError as error:
            raise FabError(f"invalid TOML in {path}: {error}") from error

    return _parse(data, path)


def _parse(data: object, path: Path) -> FabDoc:
    if not isinstance(data, dict):
        raise FabError(f"{path}: fab file must be a table/object")

    allowed = {"config", "assets", *LIST_KEYS}
    for key in data:
        if key not in allowed:
            if key == "profile":
                raise FabError(
                    f"{path}: cosmetic [profile.*] wrappers are not supported; use a flat fab file"
                )
            raise FabError(f"{path}: unknown key {key!r}")

    config = data.get("config", {})
    if not isinstance(config, dict):
        raise FabError(f"{path}: [config] must be a table")
    prefix = config.get("modules_prefix")
    if prefix is not None and not isinstance(prefix, str):
        raise FabError(f"{path}: [config] modules_prefix must be a string")
    default_harnesses = config.get("default_harnesses")
    if default_harnesses is not None and (
        not isinstance(default_harnesses, list)
        or any(not isinstance(entry, str) for entry in default_harnesses)
    ):
        raise FabError(f"{path}: [config] default_harnesses must be a list of strings")
    for key in config:
        if key not in {"modules_prefix", "default_harnesses"}:
            raise FabError(f"{path}: unknown [config] key {key!r}")

    assets = data.get("assets")
    if assets is None:
        pass
    elif not isinstance(assets, dict):
        raise FabError(f"{path}: [assets] must be a table")
    else:
        for name, entries in assets.items():
            if not isinstance(entries, list) or any(
                not isinstance(entry, str) for entry in entries
            ):
                raise FabError(f"{path}: [assets] {name} must be a list of strings")

    lists: dict[str, list[str] | None] = {}
    for key in LIST_KEYS:
        value = data.get(key)
        if value is None:
            lists[key] = None
        elif not isinstance(value, list) or any(not isinstance(entry, str) for entry in value):
            raise FabError(f"{path}: {key} must be a list of strings")
        else:
            lists[key] = value

    return FabDoc(
        source=path,
        base_dir=path.parent,
        modules_prefix=prefix,
        default_harnesses=default_harnesses,
        rules=lists["rules"],
        agents=lists["agents"],
        commands=lists["commands"],
        skills=lists["skills"],
        profiles=lists["profiles"],
        assets=assets,
    )


def merge(base: FabDoc, overlay: FabDoc) -> FabDoc:
    """Merge two fab files, overlay on top of base (override-by-key)."""
    if overlay.modules_prefix is not None:
        prefix = overlay.modules_prefix
        prefix_dir = overlay.base_dir
    else:
        prefix = base.modules_prefix
        prefix_dir = base.base_dir

    def pick(base_value: list[str] | None, overlay_value: list[str] | None) -> list[str] | None:
        return overlay_value if overlay_value is not None else base_value

    merged_assets = dict(base.assets or {})
    if overlay.assets is not None:
        merged_assets.update(overlay.assets)

    return FabDoc(
        source=overlay.source if overlay.source is not None else base.source,
        base_dir=prefix_dir,
        modules_prefix=prefix,
        default_harnesses=pick(base.default_harnesses, overlay.default_harnesses),
        rules=pick(base.rules, overlay.rules),
        agents=pick(base.agents, overlay.agents),
        commands=pick(base.commands, overlay.commands),
        skills=pick(base.skills, overlay.skills),
        profiles=pick(base.profiles, overlay.profiles),
        assets=merged_assets,
    )


def compose(doc: FabDoc) -> dict[ArtifactKind, list[str]]:
    """Resolve profile references recursively into ordered per-kind lists."""
    memo: dict[str, dict[ArtifactKind, list[str]]] = {}

    def go(current: FabDoc, stack: list[str]) -> dict[ArtifactKind, list[str]]:
        result: dict[ArtifactKind, list[str]] = {kind: [] for kind in KINDS}
        for ref in current.profiles or []:
            ref_path = resolve_path(ref, current.base_dir)
            key = str(ref_path)
            if key in memo:
                sub = memo[key]
            else:
                if key in stack:
                    chain = " -> ".join(stack + [key])
                    raise FabError(f"cycle in profile references: {chain}")
                subdoc = load_fabfile(ref_path)
                stack.append(key)
                sub = go(subdoc, stack)
                stack.pop()
                memo[key] = sub
            for kind in KINDS:
                result[kind].extend(sub[kind])

        for kind in KINDS:
            result[kind].extend(getattr(current, kind) or [])
        return result

    root_key = str(doc.source) if doc.source is not None else "<root>"
    result = go(doc, [root_key])
    for kind in KINDS:
        result[kind] = _dedupe(result[kind])
    return result


def _dedupe(values: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for value in values:
        if value not in seen:
            seen.add(value)
            out.append(value)
    return out
