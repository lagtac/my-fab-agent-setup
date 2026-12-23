# Single-rule evaluation

Status: ready-for-agent

## Problem Statement

The developer's agent configuration is a modular ruleset: prose rules grouped into rule modules and composed by fab into harness instructions. Over time it drifts from "what earns its place" to "what got written down" — rules accumulate, some stop paying for the tokens they cost, and there is no measured way to tell which. The journal loop already captures rule failures and proposes new rules, but promotion is decided by gut feel: a proposed rule becomes permanent, or a rule is dropped, without evidence that it actually changes behaviour.

The obvious fix — a heavyweight self-improvement system that sweeps and A/B-tests the whole ruleset — is a second-order machine. It tunes the tuner, has no natural stopping point, and pulls the developer away from shipping real projects.

## Solution

A demand-driven, single-rule-at-a-time evaluation loop. A rule is tested only when a real project trips it, and only against the task that tripped it. The unit of evaluation is one rule, not a whole rule module: deciding whether a whole file belongs in a profile is easy for a human and needs no tooling. The loop produces a measured verdict — keep or drop — from real check exit codes, rework, and token cost, and the agent acts on that verdict above a threshold the developer sets. Everything else (file membership, overlap between rules) stays manual.

## User Stories

1. As a developer, I want rules tested one at a time, so that a rule's effect is not drowned out by the rest of the file.
2. As a developer, I want a rule tested only when a real project trips it, so that I never tune the ruleset speculatively.
3. As a developer, I want the triggering task to be the benchmark, so that every test is relevant by construction.
4. As a developer, I want a rule evaluated by a machine check, so that the verdict is real command output, not opinion.
5. As a developer, I want "no measurable effect but the rule costs tokens" to count as a drop, so that dead rules get removed rather than kept out of inertia.
6. As a developer, I want the agent to promote or drop a rule automatically when the evidence clears a threshold, so that I don't hand-approve every small change.
7. As a developer, I want to set that threshold myself, so that I keep the gate on how autonomous the loop is.
8. As a developer, I want every rule addressable by a stable id, so that I can name the rule being tested in the journal and in the bench command.
9. As a developer, I want the bench to fail loudly on a missing or duplicated rule id, so that the annotations stay honest.
10. As a developer, I want the bench to produce the two variants mechanically — with the rule, and without it (or reworded) — so that the toggle is deterministic and not hand-written each time.
11. As a developer, I want the bench to compute keep-or-drop from the exit codes I feed it, so that scoring cannot be fudged.
12. As a developer, I want the loop to reuse the journal as its trigger source, so that rule failures and rule tests are one loop, not two.
13. As a developer, I want a reword mode that tests two phrasings of one rule, so that when the question is wording rather than existence, I can test that too.
14. As a developer, I want an evaluation to surface "this rule belongs in a different module", so that I can reorganize which file a rule lives in.
15. As a developer, I want whole-file membership and overlap handled by hand, so that I don't pay for machinery that is easy for me.
16. As a developer, I want the threshold and trial count to come from the first three real tasks, so that they are set by data rather than guesswork.
17. As a developer, I want this feature kept out of the harness prompt and out of the agent's self-rewrite path, so that a rule in a prompt stays a request, enforced by platform gates rather than by prose.
18. As a developer, I want the spec to clarify that "automated self-improvement" means "without a human-set threshold or a human-started run", so that this loop is in scope and the developer-starts-each-stage invariant is intact.

## Implementation Decisions

- **The evaluation unit is a single rule**, not a rule module. A rule module is the container a rule lives in; deciding a module's membership in a profile is a human decision, done by hand.
- **One loop, two promotion kinds.** The journal proposes a rule; the bench tests it; one gate promotes or drops it. The earlier split between "text promotion" and "module promotion" was an artifact of the wrong unit, not a real fork.
- **Rules are addressed by stable ids.** The existing `R1`–`R10` convention in the engineering rules extends to the other rule modules, so any rule can be named in the journal and toggled by the bench.
- **The loop is demand-driven.** It fires only when a real task fails in a way a rule was supposed to prevent. That task is the benchmark; there is no synthetic benchmark corpus to maintain.
- **The signal is a broad machine check.** A rule that shows no measurable effect on the check and costs tokens is dropped. "No effect" is a real result, not a failed test.
- **The gate is agent-executed, developer-set.** The agent applies keep-or-drop when the evidence clears a threshold the developer sets. The threshold and trial count are set from the first three measured tasks, not invented now.
- **The tool is thin.** A single rule-bench script toggles or rewords a rule by id into two variant instruction files and computes a keep-or-drop verdict from evidence the agent supplies. It does not drive the harness, and it never runs the agent itself.
- **Scoring uses real exit codes.** The agent reports actual command output; an invented score is a violation of the existing evidence rules.
- **Three terms enter the glossary.** `Rule` is tightened to mean one directive; `Rule module` names the file that groups rules and is the composition unit; `Promotion` names the act of making a candidate rule permanent or dropping it. The composed set keeps its existing terms (`Profile`, `Composition`); no "ruleset" term is added.
- **The out-of-scope line is clarified, not repealed.** "Automated self-improvement loops" is reworded to "automated self-improvement without a human-set threshold or a human-started run", so this loop is in scope while the developer-starts-each-stage invariant and the platform-enforces-gates ADR stay intact.

## Testing Decisions

- **A good test asserts external behaviour, not internals.** The seam is the command line: invoke the bench against temporary rule files and assert on exit code, the produced variant files, and the verdict.
- **The single new module is the bench script.** It is tested at the CLI seam, matching the repo's process-level style: run the command against temp trees and assert on exit code, stderr, and the resulting filesystem.
- **Prior art is the fab CLI's tests.** Those already invoke a command against temporary module trees and assert on exit code and output, which is the pattern this bench inherits.
- **The rule-id annotations are validated by the bench itself.** A missing or duplicated id is a non-zero exit with a clear message; there is no separate audit tool.
- **The loop itself is validated end-to-end, not by a new test.** The trigger → test → gate flow is prose; the first-workflow measurement's three real tasks are its proof.

## Out of Scope

- Whole-file (rule-module) A/B testing — a human decision, no tooling.
- An overlap taxonomy or overlap audit — overlap between rules is managed manually.
- Supply-driven sweeps — periodic re-evaluation without an observed failure.
- A harness-automation layer — a headless runner that drives the agent through trials, which would re-create the drift this feature avoids.
- LLM-as-judge or human-as-judge scoring — machine check only.
- Consolidation or merging of overlapping rules — the deliberate opposite of this feature.
- Self-improvement without a human-set threshold or a human-started run.

## Further Notes

- This feature extends the global-ruleset child spec and feeds the first-workflow measurement and second-project proof tickets: the threshold and trial count are set there, and the loop is proven on real tasks there.
- The terminology changes belong in the glossary under domain-modeling, not in this spec.
- The threshold and trial count are intentionally unspecified here; they are set from three measured real tasks.
