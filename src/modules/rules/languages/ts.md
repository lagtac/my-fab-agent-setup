# TypeScript

The following apply when writing or editing TypeScript or JavaScript.

## Modules

- Use ESM (`import`/`export`); don't add CommonJS (`require`/`module.exports`) to new code.
- Prefer named exports over default exports.

## Typing

- Run with `strict` mode; any setting that relaxes it needs a reason and a comment.
- Annotate function signatures and exported APIs; let inference fill the obvious cases.
- Narrow `unknown` at the boundary with type guards or a schema validator; don't cast.
- Avoid `any`; a place that genuinely needs it gets a one-line comment saying why.
- Prefer literal types and `as const` over `enum`.

## Style

- Prefer `const`; use `let` only for reassignment.
- Use `async`/`await`, not raw promise chains or callbacks.
- Use `?.` and `??` where they fit; check `null`/`undefined` explicitly rather than asserting with `!`.
- Build strings with template literals.

## Runtime safety

- Validate data from the network, files, and user input at the boundary; don't trust its declared type.
