"""Harness adapter manifests."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from .errors import FabError
from .fabfile import ArtifactKind

if TYPE_CHECKING:
    from .install import Scope

LAYOUT_KEY = {
    ArtifactKind.RULES: "instructions",
    ArtifactKind.AGENTS: "agents",
    ArtifactKind.COMMANDS: "commands",
    ArtifactKind.SKILLS: "skills",
    ArtifactKind.ASSETS: "assets",
}


@dataclass
class Manifest:
    harness: str
    assets_root: str
    global_roots: list[str]
    layouts: dict[str, dict[str, str]]


def load_manifest(path: Path) -> Manifest:
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise FabError(f"unknown harness or missing manifest: {path.name}") from None
    except OSError as error:
        raise FabError(f"cannot read manifest {path}: {error}") from error

    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise FabError(f"invalid manifest JSON in {path}: {error}") from error

    if not isinstance(data, dict):
        raise FabError(f"manifest {path} must be an object")

    harness = data.get("harness")
    if not isinstance(harness, str) or not harness:
        raise FabError(f"manifest {path}: missing harness name")

    assets_root = data.get("assets_root")
    if not isinstance(assets_root, str) or not assets_root:
        raise FabError(f"manifest {path}: missing assets_root")

    global_roots = data.get("global_roots")
    if not isinstance(global_roots, list) or any(
        not isinstance(root, str) for root in global_roots
    ):
        raise FabError(f"manifest {path}: global_roots must be a list of strings")

    layouts = data.get("layouts")
    if not isinstance(layouts, dict):
        raise FabError(f"manifest {path}: layouts must be an object")

    normalized: dict[str, dict[str, str]] = {}
    for scope, layout in layouts.items():
        if not isinstance(layout, dict):
            raise FabError(f"manifest {path}: layouts.{scope} must be an object")
        normalized[scope] = {}
        for kind, rel in layout.items():
            if kind not in LAYOUT_KEY.values():
                raise FabError(f"manifest {path}: unknown layout kind {kind!r}")
            if not isinstance(rel, str):
                raise FabError(f"manifest {path}: layouts.{scope}.{kind} must be a string")
            normalized[scope][kind] = rel

    return Manifest(
        harness=harness,
        assets_root=assets_root,
        global_roots=global_roots,
        layouts=normalized,
    )


def layout_path(manifest: Manifest, scope: Scope, kind: ArtifactKind) -> str | None:
    """Return the relative install path for a fab kind in a scope, or None."""
    scope_layout = manifest.layouts.get(scope)
    if scope_layout is None:
        raise FabError(f"harness {manifest.harness} has no {scope.value!r} layout")
    return scope_layout.get(LAYOUT_KEY[kind])


def resolve_global_root(manifest: Manifest) -> Path:
    for raw in manifest.global_roots:
        resolved = _expand_root(raw)
        if resolved is not None:
            return resolved
    raise FabError(f"harness {manifest.harness} has no resolvable global root")


def _expand_root(raw: str) -> Path | None:
    value = raw
    if value.startswith("$"):
        name, _, rest = value[1:].partition("/")
        env = os.environ.get(name)
        if env is None:
            if name == "XDG_CONFIG_HOME":
                env = str(Path.home() / ".config")
            else:
                return None
        value = env + ("/" + rest if rest else "")
    return Path(value).expanduser()
