# Python

The following apply when writing or editing Python.

## Language level

- **R113 Target the declared Python version.** Target the Python version the project declares; use its syntax and stdlib rather than backporting or holding back.
- **R114 Use pathlib for paths.** Use `pathlib` for paths, not `os.path` or string manipulation.
- **R115 Use f-strings.** Build strings with f-strings, not `%` or `.format()`.
- **R116 Use builtin generics.** Use `X | None` and `list[X]`/`dict[K, V]` builtin generics when the declared version supports them, instead of `Optional[X]`/`List[X]` from `typing`.

## Typing

- **R117 Annotate function signatures.** Annotate function signatures and public APIs; let obvious local inference stand.
- **R118 Model data with dataclasses.** Model structured data with `dataclasses`, `typing.NamedTuple`, or a schema library — not raw dicts and parallel lists.
- **R119 Use enum for fixed values.** Use `enum` for a fixed set of values instead of magic strings.

## Structure

- **R120 Guard entry points.** Guard executable entry points with `if __name__ == "__main__":`.
- **R121 Use context managers.** Manage resources with context managers (`with`) rather than manual open/close.
