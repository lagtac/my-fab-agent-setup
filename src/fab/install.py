"""Installation planning, execution, and state reconciliation."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
from dataclasses import dataclass, field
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


@dataclass(frozen=True)
class RunSelection:
    scope: Scope
    output_roots: dict[str, Path]
    selected_kinds: set[ArtifactKind]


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


def _require_source(source: Path, label: str, *, allow_dir: bool = True) -> None:
    if source.is_file() or (allow_dir and source.is_dir()):
        return
    raise FabError(f"missing {label}: {source}")


def build_plan(
    composed: dict[ArtifactKind, list[str]],
    assets: dict[str, list[str]] | None,
    modules_prefix: Path,
    manifests: dict[str, Manifest],
    harnesses: list[str],
    selection: RunSelection,
    mode: InstallMode,
) -> list[PlanItem]:
    scope = selection.scope
    output_roots = selection.output_roots
    selected_kinds = selection.selected_kinds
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
        output_root = output_roots[harness]

        if ArtifactKind.RULES in selected_kinds:
            rules = composed[ArtifactKind.RULES]
            if rules:
                rel = layout_path(manifest, scope, ArtifactKind.RULES)
                if rel is None:
                    raise FabError(f"harness {harness} does not support rules")
                sources = [resolve_path(entry, modules_prefix) for entry in rules]
                for source in sources:
                    _require_source(source, "module", allow_dir=False)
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
            if kind not in selected_kinds:
                continue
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

        selected = (assets or {}).get(harness) if ArtifactKind.ASSETS in selected_kinds else None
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


STATE_RECORD_FIELDS = frozenset(
    {"target", "scope", "harness", "kind", "mode", "source", "fingerprint", "region"}
)
STATE_RECORD_REQUIRED = STATE_RECORD_FIELDS - {"kind", "region"}


def _corrupt_state(state_path: Path) -> FabError:
    return FabError(f"corrupt install state: {state_path}")


@dataclass
class StateRecord:
    target: Path
    scope: Scope
    harness: str
    mode: InstallMode
    source: Path | None
    fingerprint: str
    region: bool = False
    kind: ArtifactKind | None = None

    def to_mapping(self) -> dict[str, object]:
        mapping: dict[str, object] = {
            "target": str(self.target),
            "scope": self.scope.value,
            "harness": self.harness,
            "mode": self.mode.value,
            "source": str(self.source) if self.source is not None else None,
            "fingerprint": self.fingerprint,
        }
        if self.kind is not None:
            mapping["kind"] = self.kind.value
        if self.region:
            mapping["region"] = True
        return mapping

    @classmethod
    def from_mapping(cls, data: object, state_path: Path) -> StateRecord:
        if not isinstance(data, dict):
            raise _corrupt_state(state_path)
        keys = set(data)
        if not keys >= STATE_RECORD_REQUIRED or not keys <= STATE_RECORD_FIELDS:
            raise _corrupt_state(state_path)
        target = data["target"]
        harness = data["harness"]
        fingerprint = data["fingerprint"]
        source = data["source"]
        scope_raw = data["scope"]
        mode_raw = data["mode"]
        region = data.get("region", False)
        kind: ArtifactKind | None = None
        if "kind" in data:
            kind_raw = data["kind"]
            if not isinstance(kind_raw, str):
                raise _corrupt_state(state_path)
            try:
                kind = ArtifactKind(kind_raw)
            except ValueError:
                raise _corrupt_state(state_path) from None
        if (
            not isinstance(target, str)
            or not isinstance(harness, str)
            or not isinstance(fingerprint, str)
            or (source is not None and not isinstance(source, str))
            or not isinstance(region, bool)
            or not isinstance(scope_raw, str)
            or not isinstance(mode_raw, str)
        ):
            raise _corrupt_state(state_path)
        try:
            scope = Scope(scope_raw)
            mode = InstallMode(mode_raw)
        except ValueError:
            raise _corrupt_state(state_path) from None
        return cls(
            target=Path(target),
            scope=scope,
            harness=harness,
            mode=mode,
            source=Path(source) if source is not None else None,
            fingerprint=fingerprint,
            region=region,
            kind=kind,
        )


@dataclass
class InstallState:
    records: dict[Path, StateRecord] = field(default_factory=dict)

    def to_mapping(self) -> dict[str, object]:
        return {
            "records": {str(target): record.to_mapping() for target, record in self.records.items()}
        }

    @classmethod
    def from_mapping(cls, data: object, state_path: Path) -> InstallState:
        if not isinstance(data, dict) or set(data) != {"records"}:
            raise _corrupt_state(state_path)
        raw_records = data["records"]
        if not isinstance(raw_records, dict):
            raise _corrupt_state(state_path)
        records: dict[Path, StateRecord] = {}
        for key, raw_record in raw_records.items():
            if not isinstance(key, str):
                raise _corrupt_state(state_path)
            records[Path(key)] = StateRecord.from_mapping(raw_record, state_path)
        return cls(records=records)


def load_state() -> InstallState:
    path = state_path()
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return InstallState()
    except UnicodeDecodeError as error:
        raise FabError(f"corrupt install state: {path}") from error
    except OSError as error:
        raise FabError(f"cannot read install state {path}: {error}") from error
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise FabError(f"corrupt install state: {path}") from error
    return InstallState.from_mapping(data, path)


def save_state(state: InstallState) -> None:
    path = state_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(state.to_mapping(), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    os.replace(tmp, path)


def _read_target_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise FabError(f"cannot read target {path}: {error}") from error


def _read_bytes(path: Path) -> bytes:
    try:
        return path.read_bytes()
    except (OSError, UnicodeDecodeError) as error:
        raise FabError(f"cannot read {path}: {error}") from error


def digest_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def digest_path(path: Path) -> str:
    if path.is_file():
        return digest_bytes(_read_bytes(path))
    if path.is_dir():
        digest = hashlib.sha256()
        for child in sorted(p for p in path.rglob("*") if p.is_file()):
            digest.update(child.relative_to(path).as_posix().encode())
            digest.update(b"\0")
            digest.update(digest_bytes(_read_bytes(child)).encode())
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


def current_fingerprint(output: Path, mode: InstallMode) -> str | None:
    if mode == InstallMode.LINK:
        if output.is_symlink():
            try:
                return "link:" + os.readlink(output)
            except OSError as error:
                raise FabError(f"cannot read target {output}: {error}") from error
        return None
    if output.exists():
        return "digest:" + digest_path(output)
    return None


def region_fingerprint(output: Path) -> str | None:
    """Fingerprint only the rules region body of ``output``, if present."""
    if not output.is_file():
        return None
    text = _read_target_text(output)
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
    except (OSError, UnicodeDecodeError) as error:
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
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise FabError(f"cannot install rules region {path}: {error}", exit_code=1) from error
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
    state: InstallState,
    desired_keys: set[Path],
    selection: RunSelection,
) -> list[Path]:
    scope = selection.scope
    output_roots = selection.output_roots
    selected_kinds = selection.selected_kinds
    full_selection = selected_kinds == set(ArtifactKind)
    removals: list[Path] = []
    for target, record in state.records.items():
        if record.scope != scope:
            continue
        if record.kind is None:
            if not full_selection:
                continue
        elif record.kind not in selected_kinds:
            continue
        root = output_roots.get(record.harness)
        if root is None:
            continue
        if not _is_under(record.target, root):
            continue
        if target not in desired_keys:
            removals.append(target)
    return removals


def reconcile(
    items: list[PlanItem],
    removals: list[Path],
    state: InstallState,
    force: bool,
) -> None:
    # Phase 1: validate every conflict before mutating anything.
    for item in items:
        if item.action == PlanAction.STRIP:
            _check_empty_rules(item, state, force)
            continue
        _check_overwritable(item, state, force)
    for target in removals:
        _check_removable(target, state, force)

    # Phase 2: mutate.
    for item in items:
        if item.action == PlanAction.STRIP:
            _strip_empty_rules(item, state)
            continue
        install_item(item)
        state.records[item.output] = StateRecord(
            target=item.output,
            scope=item.scope,
            harness=item.harness,
            mode=item.mode,
            source=item.source,
            fingerprint=target_fingerprint(item),
            region=item.kind == ArtifactKind.RULES,
            kind=item.kind,
        )
    for target in removals:
        record = state.records.pop(target)
        remove_target(record.target)


def _check_overwritable(item: PlanItem, state: InstallState, force: bool) -> None:
    record = state.records.get(item.output)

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
        if record is not None and current != record.fingerprint:
            raise FabError(f"refusing to overwrite modified target: {item.output}", exit_code=1)
        return

    if force:
        return
    if record is not None:
        current = current_fingerprint(item.output, record.mode)
        if current == record.fingerprint:
            return
        raise FabError(f"refusing to overwrite modified target: {item.output}", exit_code=1)
    if os.path.lexists(item.output):
        raise FabError(f"refusing to overwrite unowned target: {item.output}", exit_code=1)


def _check_removable(target: Path, state: InstallState, force: bool) -> None:
    if force:
        return
    record = state.records.get(target)
    if record is None:
        return
    if current_fingerprint(record.target, record.mode) == record.fingerprint:
        return
    raise FabError(f"refusing to remove modified target: {record.target}", exit_code=1)


def _check_empty_rules(item: PlanItem, state: InstallState, force: bool) -> None:
    """Validate an empty-rules target before mutating anything.

    A region-owned target strips its region unconditionally, so only its
    well-formedness is checked. A legacy whole-file target keeps the stale
    whole-file removal, which refuses a modified file without ``--force``.
    """
    record = state.records.get(item.output)
    if record is None:
        return
    if record.region:
        path = record.target
        if path.is_file():
            extract_region(_read_target_text(path), path=path)
        return
    _check_removable(item.output, state, force)


def _strip_empty_rules(item: PlanItem, state: InstallState) -> None:
    """Remove the rules region, keeping prose; delete the file when none remains.

    A legacy (non-region) whole-file target is removed in full. Either way the
    state record is dropped, so a later run with rules restored appends fresh.
    """
    record = state.records.get(item.output)
    if record is None:
        return
    if not record.region:
        try:
            remove_target(record.target)
        except OSError as error:
            raise FabError(
                f"cannot remove rules target {record.target}: {error}", exit_code=1
            ) from error
        state.records.pop(item.output)
        return
    path = record.target
    if not path.is_file():
        state.records.pop(item.output)
        return
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise FabError(f"cannot strip rules region {path}: {error}", exit_code=1) from error
    before, _body, after = extract_region(text, path=path)
    remaining = before + after
    try:
        if remaining.strip() == "":
            remove_target(path)
        else:
            path.write_text(remaining, encoding="utf-8")
    except OSError as error:
        raise FabError(f"cannot strip rules region {path}: {error}", exit_code=1) from error
    state.records.pop(item.output)
