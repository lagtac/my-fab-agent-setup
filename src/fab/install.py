"""Installation planning, execution, and state reconciliation."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from .errors import FabError
from .fabfile import ArtifactKind, resolve_path
from .manifest import Manifest, layout_path

REGION_START = "<!-- fab:rules:start -->"
REGION_END = "<!-- fab:rules:end -->"


class Scope(StrEnum):
    PROJECT = "project"
    GLOBAL = "global"


class InstallMode(StrEnum):
    COPY = "copy"
    LINK = "link"


class PlanAction(StrEnum):
    INSTALL = "install"
    STRIP = "strip"


@dataclass
class PlanItem:
    harness: str
    scope: Scope
    kind: ArtifactKind
    mode: InstallMode
    action: PlanAction
    output: Path
    source: Path | None
    content: bytes | None


def render_rules(sources: list[Path]) -> str:
    bodies: list[str] = []
    for source in sources:
        try:
            text = source.read_text(encoding="utf-8")
        except FileNotFoundError:
            raise FabError(f"missing module: {source}") from None
        except (OSError, UnicodeDecodeError) as error:
            raise FabError(f"cannot read module {source}: {error}") from error
        if REGION_START in text or REGION_END in text:
            raise FabError(f"rules module contains reserved region marker: {source}")
        bodies.append(text.strip("\r\n"))
    return "\n\n" + "\n\n".join(bodies) + "\n"


def wrap_region(body: str) -> str:
    """Wrap a rules region body in the start/end markers."""
    return REGION_START + "\n" + body + REGION_END + "\n"


def _has_region(text: str) -> bool:
    """Return True when ``text`` contains a region marker (region or malformed)."""
    return REGION_START in text or REGION_END in text


def extract_region(text: str, path: str | Path) -> tuple[str, str, str]:
    """Return ``(before, body, after)`` for the rules region in ``text``.

    ``before`` is the text before the start marker, ``body`` the text between
    the two marker lines, and ``after`` the text after the end marker. A text
    with no markers at all is not an error (``(text, "", "")``); a lone or
    out-of-order marker is malformed and names ``path``.
    """
    lines = text.splitlines(keepends=True)
    starts = [i for i, line in enumerate(lines) if line.strip() == REGION_START]
    ends = [i for i, line in enumerate(lines) if line.strip() == REGION_END]
    if not starts and not ends:
        return (text, "", "")
    if len(starts) != 1 or len(ends) != 1:
        raise FabError(f"malformed rules region in {path}", exit_code=2)
    start = starts[0]
    end = ends[0]
    if end < start:
        raise FabError(f"malformed rules region in {path}", exit_code=2)
    before = "".join(lines[:start])
    body = "".join(lines[start + 1 : end])
    after = "".join(lines[end + 1 :])
    return (before, body, after)


def _require_source(source: Path, label: str) -> None:
    if not (source.is_file() or source.is_dir()):
        raise FabError(f"missing {label}: {source}")


def build_plan(
    composed: dict[str, list[str]],
    assets: dict[str, list[str]] | None,
    modules_prefix: Path,
    manifests: dict[str, Manifest],
    harnesses: list[str],
    scope: Scope,
    output_root: Path,
    mode: InstallMode,
) -> list[PlanItem]:
    items: list[PlanItem] = []
    seen: dict[str, PlanItem] = {}

    def add(item: PlanItem) -> None:
        key = str(item.output)
        existing = seen.get(key)
        if existing is not None:
            if (
                existing.source == item.source
                and existing.content == item.content
                and existing.action == item.action
            ):
                return
            raise FabError(f"collision: {key} targets two different sources")
        seen[key] = item
        items.append(item)

    for harness in harnesses:
        manifest = manifests[harness]

        rules = composed[ArtifactKind.RULES]
        if rules:
            rel = layout_path(manifest, scope, ArtifactKind.RULES)
            if rel is None:
                raise FabError(f"harness {harness} does not support rules")
            sources = [resolve_path(entry, modules_prefix) for entry in rules]
            for source in sources:
                _require_source(source, "module")
            content = render_rules(sources).encode("utf-8")
            add(
                PlanItem(
                    harness,
                    scope,
                    ArtifactKind.RULES,
                    InstallMode.COPY,
                    PlanAction.INSTALL,
                    output_root / rel,
                    None,
                    content,
                )
            )
        else:
            # Empty rules still reconcile the instruction file so the region is
            # stripped. The strip action is distinct from a file-granular stale
            # removal.
            rel = layout_path(manifest, scope, ArtifactKind.RULES)
            if rel is not None:
                add(
                    PlanItem(
                        harness,
                        scope,
                        ArtifactKind.RULES,
                        InstallMode.COPY,
                        PlanAction.STRIP,
                        output_root / rel,
                        None,
                        None,
                    )
                )

        for kind in (ArtifactKind.AGENTS, ArtifactKind.COMMANDS, ArtifactKind.SKILLS):
            entries = composed[kind]
            if not entries:
                continue
            rel = layout_path(manifest, scope, kind)
            if rel is None:
                raise FabError(f"harness {harness} does not support {kind}")
            dest_dir = output_root / rel
            for entry in entries:
                source = resolve_path(entry, modules_prefix)
                _require_source(source, "module")
                add(
                    PlanItem(
                        harness,
                        scope,
                        kind,
                        mode,
                        PlanAction.INSTALL,
                        dest_dir / source.name,
                        source,
                        None,
                    )
                )

        selected = (assets or {}).get(harness)
        if selected:
            rel = layout_path(manifest, scope, ArtifactKind.ASSETS)
            if rel is None:
                raise FabError(f"harness {harness} does not support assets")
            dest_dir = output_root / rel
            assets_base = modules_prefix / manifest.assets_root
            for entry in selected:
                source = resolve_path(entry, assets_base)
                _require_source(source, "asset")
                add(
                    PlanItem(
                        harness,
                        scope,
                        ArtifactKind.ASSETS,
                        mode,
                        PlanAction.INSTALL,
                        dest_dir / Path(entry),
                        source,
                        None,
                    )
                )

    return items


# --- install state ---------------------------------------------------------


def state_path() -> Path:
    xdg = os.environ.get("XDG_STATE_HOME")
    base = Path(xdg).expanduser() if xdg else Path.home() / ".local" / "state"
    return base / "fab" / "state.json"


def load_state() -> dict:
    path = state_path()
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return {"records": {}}
    except OSError:
        return {"records": {}}
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise FabError(f"corrupt install state: {path}") from error
    if not isinstance(data, dict) or not isinstance(data.get("records"), dict):
        raise FabError(f"corrupt install state: {path}")
    return data


def save_state(state: dict) -> None:
    path = state_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def digest_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def digest_path(path: Path) -> str:
    if path.is_file():
        return digest_bytes(path.read_bytes())
    if path.is_dir():
        digest = hashlib.sha256()
        for child in sorted(p for p in path.rglob("*") if p.is_file()):
            digest.update(child.relative_to(path).as_posix().encode())
            digest.update(b"\0")
            digest.update(digest_bytes(child.read_bytes()).encode())
            digest.update(b"\0")
        return digest.hexdigest()
    return ""


def target_fingerprint(item: PlanItem) -> str:
    if item.content is not None:
        return "digest:" + digest_bytes(item.content)
    if item.source is None:
        raise FabError(f"cannot fingerprint {item.output}: missing source", exit_code=1)
    if item.mode == InstallMode.LINK:
        return "link:" + str(item.source)
    return "digest:" + digest_path(item.source)


def current_fingerprint(output: Path, mode: str) -> str | None:
    if mode == InstallMode.LINK:
        if output.is_symlink():
            return "link:" + os.readlink(output)
        return None
    if output.exists():
        return "digest:" + digest_path(output)
    return None


def region_fingerprint(output: Path) -> str | None:
    """Fingerprint only the rules region body of ``output``, if present."""
    if not output.is_file():
        return None
    text = output.read_text(encoding="utf-8")
    if not _has_region(text):
        return None
    _before, body, _after = extract_region(text, path=output)
    return "digest:" + digest_bytes(body.encode("utf-8"))


def remove_target(path: Path) -> None:
    if path.is_symlink() or path.is_file():
        path.unlink(missing_ok=True)
    elif path.is_dir():
        shutil.rmtree(path)


def install_item(item: PlanItem) -> None:
    try:
        item.output.parent.mkdir(parents=True, exist_ok=True)
        if item.kind == ArtifactKind.RULES:
            _install_region(item)
            return
        source = item.source
        if source is None:
            raise FabError(f"cannot install {item.output}: missing source", exit_code=1)
        content = item.content
        if os.path.lexists(item.output):
            remove_target(item.output)
        if item.mode == InstallMode.LINK:
            item.output.symlink_to(source)
        elif content is not None:
            item.output.write_bytes(content)
        elif source.is_dir():
            shutil.copytree(source, item.output)
        else:
            shutil.copy2(source, item.output)
    except OSError as error:
        raise FabError(f"cannot install {item.output}: {error}", exit_code=1) from error


def _install_region(item: PlanItem) -> None:
    """Write a rules region, replacing an existing region or appending to prose."""
    if item.content is None:
        raise FabError(f"cannot install rules region {item.output}: missing content", exit_code=1)
    body = item.content.decode("utf-8")
    path = item.output
    if not path.exists():
        path.write_text(wrap_region(body), encoding="utf-8")
        return
    text = path.read_text(encoding="utf-8")
    if not _has_region(text):
        # No markers: adopt the file by appending the region at the end.
        if text and not text.endswith("\n"):
            text += "\n"
        path.write_text(text + wrap_region(body), encoding="utf-8")
        return
    before, _old, after = extract_region(text, path=path)
    path.write_text(before + wrap_region(body) + after, encoding="utf-8")


def _is_under(target: Path, root: Path) -> bool:
    try:
        return os.path.commonpath([str(target), str(root)]) == str(root)
    except ValueError:
        return False


def stale_removals(
    state: dict,
    desired_keys: set[str],
    scope: Scope,
    output_roots: dict[str, Path],
) -> list[str]:
    removals: list[str] = []
    for key, record in state["records"].items():
        if record.get("scope") != scope:
            continue
        root = output_roots.get(record.get("harness", ""))
        if root is None:
            continue
        if not _is_under(Path(record["target"]), root):
            continue
        if key not in desired_keys:
            removals.append(key)
    return removals


def reconcile(
    items: list[PlanItem],
    removals: list[str],
    state: dict,
    force: bool,
) -> None:
    # Phase 1: validate every conflict before mutating anything.
    for item in items:
        if item.action == PlanAction.STRIP:
            _check_empty_rules(item, state, force)
            continue
        _check_overwritable(item, state, force)
    for key in removals:
        _check_removable(key, state, force)

    # Phase 2: mutate.
    for item in items:
        if item.action == PlanAction.STRIP:
            _strip_empty_rules(item, state)
            continue
        install_item(item)
        record = {
            "target": str(item.output),
            "scope": item.scope.value,
            "harness": item.harness,
            "mode": item.mode.value,
            "source": str(item.source) if item.source is not None else None,
            "fingerprint": target_fingerprint(item),
        }
        if item.kind == ArtifactKind.RULES:
            record["region"] = True
        state["records"][str(item.output)] = record
    for key in removals:
        record = state["records"].pop(key)
        remove_target(Path(record["target"]))


def _check_overwritable(item: PlanItem, state: dict, force: bool) -> None:
    key = str(item.output)
    record = state["records"].get(key)

    if item.kind == ArtifactKind.RULES:
        # Validate the region structure up front (an input error), before any
        # mutation and even under --force: a malformed region is never
        # silently rewritten. ``current`` is None for a missing or unmarked
        # file, and is the digest of the region body otherwise.
        current = region_fingerprint(item.output)
        if force:
            return
        if current is None:
            # Missing or unmarked file: a fresh install or an adopt-by-append.
            # The append is non-destructive, so it never needs a refusal.
            return
        if record is not None and current != record["fingerprint"]:
            raise FabError(f"refusing to overwrite modified target: {item.output}", exit_code=1)
        return

    if force:
        return
    if record is not None:
        current = current_fingerprint(item.output, record["mode"])
        if current == record["fingerprint"]:
            return
        raise FabError(f"refusing to overwrite modified target: {item.output}", exit_code=1)
    if os.path.lexists(item.output):
        raise FabError(f"refusing to overwrite unowned target: {item.output}", exit_code=1)


def _check_removable(key: str, state: dict, force: bool) -> None:
    if force:
        return
    record = state["records"].get(key)
    if record is None:
        return
    target = Path(record["target"])
    if current_fingerprint(target, record["mode"]) == record["fingerprint"]:
        return
    raise FabError(f"refusing to remove modified target: {target}", exit_code=1)


def _check_empty_rules(item: PlanItem, state: dict, force: bool) -> None:
    """Validate an empty-rules target before mutating anything.

    A region-owned target strips its region unconditionally, so only its
    well-formedness is checked. A legacy whole-file target keeps the stale
    whole-file removal, which refuses a modified file without ``--force``.
    """
    record = state["records"].get(str(item.output))
    if record is None:
        return
    if record.get("region"):
        path = Path(record["target"])
        if path.is_file():
            extract_region(path.read_text(encoding="utf-8"), path=path)
        return
    _check_removable(str(item.output), state, force)


def _strip_empty_rules(item: PlanItem, state: dict) -> None:
    """Remove the rules region, keeping prose; delete the file when none remains.

    A legacy (non-region) whole-file target is removed in full. Either way the
    state record is dropped, so a later run with rules restored appends fresh.
    """
    key = str(item.output)
    record = state["records"].get(key)
    if record is None:
        return
    if not record.get("region"):
        state["records"].pop(key)
        remove_target(Path(record["target"]))
        return
    path = Path(record["target"])
    if not path.is_file():
        state["records"].pop(key)
        return
    text = path.read_text(encoding="utf-8")
    before, _body, after = extract_region(text, path=path)
    remaining = before + after
    state["records"].pop(key)
    if remaining.strip() == "":
        remove_target(path)
    else:
        path.write_text(remaining, encoding="utf-8")
