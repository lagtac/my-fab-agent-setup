# Simplicity

Apply when planning, building, reviewing or debugging a feature.

**R106 Solve the problem that exists.** Solve the problem that exists, not the problem that might exist. A small
feature gets a small change. Correct and boring beats clever — never pad a
small change to look thorough.

**R107 Prefer correctness first.** When choices conflict, prefer: correctness and explicit requirements >
simplicity (fewest concepts, files, steps, dependencies) > necessity >
consistency with the codebase > readability > extensibility (only on request).

**R108 Name what you will not build.** Before editing: read the relevant code and conventions, pick the simplest
design, and name what you will not build. Keep the plan short.

**R109 Smallest coherent change.** While editing: make the smallest coherent change. Extend existing code or the
standard library before adding a module, abstraction or dependency. Keep logic
near its use; prefer a little repetition over a bad abstraction. Leave
unrelated code alone and report adjacent problems instead of fixing them.

**R110 No speculative machinery.** Do not add interfaces, layers, containers, settings, generic frameworks,
caches, queues or background jobs unless the user asks, the codebase already
uses them, or the current requirement needs them. Future use is not a reason.

**R111 Hard requirements justify structure.** A hard requirement (security, data integrity, concurrency, performance,
accessibility, existing architecture, an explicit request) can justify more
structure. Pick the simplest design that meets it and say why in a sentence.

**R112 Done when checks pass.** Done when the acceptance criteria hold, checks pass, the diff is small and
focused, and no unused or speculative code remains.
