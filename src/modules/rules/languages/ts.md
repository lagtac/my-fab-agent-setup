# TypeScript

The following apply when writing or editing TypeScript or JavaScript.

## Modules

- **R122 Use ESM.** Use ESM (`import`/`export`); don't add CommonJS (`require`/`module.exports`) to new code.
- **R123 Prefer named exports.** Prefer named exports over default exports.

## Typing
- **R66 Use strict typing.** Use strict typing for returns, variables, collections, and complex data; prefer structured models over loose dictionaries.
- **R124 Run with strict mode.** Run with `strict` mode; any setting that relaxes it needs a reason and a comment.
- **R125 Annotate signatures and exported APIs.** Annotate function signatures and exported APIs; let inference fill the obvious cases.
- **R126 Narrow unknown at the boundary.** Narrow `unknown` at the boundary with type guards or a schema validator; don't cast.
- **R127 Avoid any.** Avoid `any`; a place that genuinely needs it gets a one-line comment saying why.
- **R128 Prefer literal types over enum.** Prefer literal types and `as const` over `enum`.

## Style

- **R129 Prefer const.** Prefer `const`; use `let` only for reassignment.
- **R130 Use async await.** Use `async`/`await`, not raw promise chains or callbacks.
- **R131 Use optional chaining and nullish.** Use `?.` and `??` where they fit; check `null`/`undefined` explicitly rather than asserting with `!`.
- **R132 Use template literals.** Build strings with template literals.

## Runtime safety

- **R133 Validate data at the boundary.** Validate data from the network, files, and user input at the boundary; don't trust its declared type.
