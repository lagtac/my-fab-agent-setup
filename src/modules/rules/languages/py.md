# Python

The following apply when writing or editing Python.

## Language level

- Target the Python version the project declares; use its syntax and stdlib rather than backporting or holding back.
- Use `pathlib` for paths, not `os.path` or string manipulation.
- Build strings with f-strings, not `%` or `.format()`.
- Use `X | None` and `list[X]`/`dict[K, V]` builtin generics when the declared version supports them, instead of `Optional[X]`/`List[X]` from `typing`.

## Typing

- Annotate function signatures and public APIs; let obvious local inference stand.
- Model structured data with `dataclasses`, `typing.NamedTuple`, or a schema library — not raw dicts and parallel lists.
- Use `enum` for a fixed set of values instead of magic strings.

## Structure

- Guard executable entry points with `if __name__ == "__main__":`.
- Manage resources with context managers (`with`) rather than manual open/close.
