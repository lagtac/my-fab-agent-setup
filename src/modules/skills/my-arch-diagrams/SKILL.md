---
name: my-arch-diagrams
description: >
  Draw architecture diagrams for a codebase, package, or subsystem. Trigger on
  "draw diagram", "architecture diagram", "component diagram", "context diagram", "data-flow",
  or "class diagram". Match each structural facet of the domain to the right
  diagram type and render them as Mermaid in one Markdown doc.
---

# Architecture diagrams

Architecture is not one diagram. It is a set of **facets** — distinct
structural sides of the domain — each answered by one diagram type. Read the
code, name the facets the domain actually has, and draw exactly those.

## The facet map

Each facet answers one question and maps to one Mermaid diagram:

| Facet | Question it answers | Diagram type |
| --- | --- | --- |
| **Structure** | Which parts exist, and which depends on which? | component/dependency graph — `flowchart TB` |
| **Relations** | What does the system touch outside itself? | context diagram — `flowchart LR` |
| **Flow** | How does data or control move through it? | data-flow — `flowchart TB` (batch), `sequenceDiagram` (request/response) |
| **Model** | What entities exist, and how do they relate? | class/entity diagram — `classDiagram` or `erDiagram` |

**Model** earns a diagram only when the domain has real, persistent entities.
A handful of plain dataclasses does not; skip it and say so.

## Process

### 1. Read the code, then name the facets

Gather the facts from the source yourself. Spawn a sub-agent with fresh context
when the codebase is large. Finish able to name, from the code alone: the parts
and their dependencies (Structure), the external artifacts read or written
(Relations), the main data or control path with its data structures (Flow), and
any real entities (Model).

### 2. Choose the facets to draw

Draw the facets the domain exhibits. Name what you are leaving out and why.
When the scope is not obvious, confirm with the user first: what to include,
what to exclude (tests, unrelated packages), and the diagram count.

### 3. Draw one diagram per facet

Write Mermaid into a single Markdown doc (e.g. `docs/<topic>-architecture.md`),
one diagram per chosen facet, each under its own heading with a one-line
caption. Stay at module level: name files and the defining entry points
(`compose`, `build_plan`).

### 4. Check

Each diagram renders, answers its facet's question, and carries nothing the
scope excluded. Re-read the Mermaid notes below before calling it done.

## Mermaid you can rely on

- Quote every node label; a bare label breaks on `.`, `/`, `-`, or spaces.
- Use `<br/>` for a line break inside a label.
- Brackets inside a label sit inside quotes: `items["list[PlanItem]"]`. Keep
  `{}`, `<>`, `…`, and `·` inside quotes too.
- Edge labels go after the arrow: `fab -->|"read via modules_prefix"| modules`.
- Group a package under `subgraph pkg["src/fab/"]`.
- Annotate each flow stage with the data structure it produces
  (`FabDoc`, `list[PlanItem]`).
- `flowchart TB` for structure, relations, and batch flow; `sequenceDiagram`
  for a request/response cycle; `classDiagram` for entities.
