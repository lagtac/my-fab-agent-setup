# Linking generated configuration into the harnesses

The source tree under `src/` is composed into generated files under `build/`:

- `build/AGENTS.md` and `build/CLAUDE.md` hold the same composed default global profile, one for each harness.
- `build/contexts/<name>.md` holds each composed context profile.

Generated outputs are committed to git so project references resolve from a checkout. Do not edit them by hand. Regenerate them from the repository root with:

```sh
python3 scripts/build_config.py
```

Build in check mode compares fresh renders with the files on disk, writes nothing, and exits `1` on drift with the drifted paths on stderr. Exit `2` means a usage or input error.

```sh
python3 scripts/build_config.py --check
```

## Linking the instruction files

`scripts/link_config.py` symlinks the built instruction files into the harness roots named on the command line:

```sh
python3 scripts/link_config.py opencode claude
```

Name only the harnesses in use. The mapping is fixed:

| Harness | Source | Target |
|---|---|---|
| `opencode` | `build/AGENTS.md` | `~/.config/opencode/AGENTS.md` |
| `claude` | `build/CLAUDE.md` | `~/.claude/CLAUDE.md` |

The script creates missing parent directories, replaces an existing symlink (including a dangling one), and is a no-op when a target already points at the built file. It refuses to overwrite a real file or directory: a blocked target exits `1` without changing any target. Unknown or missing harness names and missing build files exit `2` with a message and usage. Use `--build-dir` to point at a build tree other than `build/`.

The link script does not read the manifests in `src/_harnesses/*/links.json`, manage skills, commands, agents, or harness config files, detect installed harnesses, or clean up stale links. Those stay outside this workflow.

## Fresh machine

1. Clone this repo under `~/projects/my-agent-skills`, the path the generated files and documentation reference.
2. From the repository root, run `python3 scripts/build_config.py`.
3. Run `python3 scripts/link_config.py opencode claude`, naming only the harnesses you use.
4. Verify the generated files with `python3 scripts/build_config.py --check` and run `nix flake check` when Nix is available.

A later edit to a rule module needs only `python3 scripts/build_config.py`; the existing links follow the rebuilt files in place.
