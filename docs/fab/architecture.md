# fab CLI architecture

Diagrams of the `fab` composition/install CLI (`src/fab/`) and how it relates
to the module corpora, profiles, config, harness manifests, install state, and
output layout.

Three views, one per structural facet of the domain:

| View | Facet | Diagram type |
| --- | --- | --- |
| 1. Package internals | static structure | component/dependency graph |
| 2. External relations | static relationships | context diagram |
| 3. Compose → install | behavior | data-flow diagram |

## 1. Package internals

```mermaid
flowchart TB
    subgraph fab["src/fab/ package"]
        direction TB
        main_py["__main__.py"]
        init_py["__init__.py"]
        cli["cli.py"]
        fabfile["fabfile.py"]
        manifest["manifest.py"]
        install["install.py"]
        errors["errors.py"]
    end

    main_py --> cli

    cli --> fabfile
    cli --> manifest
    cli --> install
    cli --> errors

    install --> fabfile
    install --> manifest
    install --> errors

    fabfile --> errors
    manifest --> errors
```

`__init__.py` only defines `__version__` and imports nothing, so it has no
edges. `cli.py` is the entry point and orchestration hub; `install.py` is the
only module that depends on two others (`fabfile` for `resolve_path`,
`manifest` for `Manifest`/`layout_path`). `errors.py` is a leaf used by
everything else. `FabDoc` also carries the optional `[config]
default_harnesses` list, which `cli.py` uses for harness resolution when
`--harness` is absent; an explicit `--harness` replaces it.

## 2. External relations (context)

```mermaid
flowchart LR
    fab["fab CLI<br/>src/fab/"]

    config["config<br/>fab.conf.toml · fab.toml · --config · PROFILE"]
    profiles["profiles<br/>src/profiles/{global,contexts,examples}/"]
    modules["modules<br/>src/modules/<br/>rules · agents · commands · skills"]
    manifests["harness manifests<br/>src/modules/_harnesses/{harness}/fab.json"]
    state["install state<br/>~/.local/state/fab/state.json"]
    output["output layout<br/>AGENTS.md · .opencode/… · CLAUDE.md · .claude/…"]

    fab -->|"discover + merge"| config
    fab -->|"compose (resolve profiles)"| profiles
    fab -->|"read via modules_prefix"| modules
    fab -->|"load_manifest"| manifests
    fab -->|"read / write"| state
    fab -->|"install (copy / --link)"| output

    config -->|"profiles"| profiles
    config -->|"modules_prefix"| modules
    profiles -->|"reference module paths"| modules
    manifests -->|"layout map"| output
```

Solid edges are what `fab` reads or writes. The dashed-labeled secondary edges
(`config → profiles`, `config → modules`, `profiles → modules`,
`manifests → output`) are static references: the config selects profiles and
points at `modules_prefix`, profile entries name module paths, and each harness
manifest maps a kind to its install layout.

## 3. Compose → install pipeline

```mermaid
flowchart TB
    cfg["config layers<br/>fab.conf.toml · fab.toml · --config · PROFILE"]
    merge["merge"]
    doc["FabDoc (effective)"]
    compose["compose<br/>resolve profile refs, dedupe"]
    composed["ordered per-kind lists<br/>rules · agents · commands · skills"]
    manifests["harness manifests<br/>_harnesses/{harness}/fab.json"]
    kinds["kind selection<br/>--rules · --agents · --commands<br/>--skills · --assets · --all"]
    plan["build_plan"]
    items["list[PlanItem]"]
    state["state.json<br/>records carry kind"]
    load["load_state"]
    stale["stale_removals"]
    reconcile["reconcile<br/>validate + install"]
    output["output layout<br/>AGENTS.md · .opencode/… · CLAUDE.md · .claude/…"]
    save["save_state"]

    cfg --> merge --> doc --> compose --> composed --> plan
    manifests --> plan
    kinds --> plan
    kinds --> stale
    plan --> items --> reconcile
    state --> load --> stale --> reconcile
    reconcile --> output
    reconcile --> save
```

The left-to-right spine is pure transformation: config layers — discovered
global and project files, an explicit `--config` base, and an optional
positional `PROFILE` overlay — are merged into an effective `FabDoc` (carrying
`modules_prefix`, `default_harnesses`, and the per-kind module lists),
`compose` resolves profile references recursively into ordered per-kind lists,
and `build_plan` folds those lists and the harness manifests into concrete
`PlanItem`s. Harness selection comes from `--harness` when present, otherwise
from the effective `default_harnesses`; a run fails with an input error only
when neither selects a harness. The bottom path is the reconciliation loop:
`load_state` + `stale_removals` compute what to delete, `reconcile` validates
every conflict before mutating anything, then links/copies into the output
layout and writes the new state.

Kind selection (`--rules`, `--agents`, `--commands`, `--skills`, `--assets`,
or `--all`) feeds both `build_plan` and `stale_removals`, so only selected
kinds are validated, planned, installed, and cleaned up. Unselected kinds'
outputs and state records are untouched. State records carry each target's
artifact kind; legacy records without a kind are excluded from stale removal
under a partial selection but remain eligible under a full selection and gain a
kind when their target is reinstalled. `--all` combined with a specific kind
flag is a usage error, and no kind flag behaves like `--all`.
