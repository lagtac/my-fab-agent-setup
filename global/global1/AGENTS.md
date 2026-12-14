# Editing the global rules

Change universal rules in `global/rules/` and context rules in `global/rules/contexts/`. A universal rule file loads in every project on the next config change. A context rule file loads only where a project opts in, per `docs/rule-contexts.md`. Keep `global/AGENTS.md` harness-neutral; loading instructions belong in the harness adapter.
