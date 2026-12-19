---
id: 2026-12-19.factory_mode
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-19T13:56:23Z
updated: 2026-12-19T13:56:23Z
date: 2026-12-19T13:56:23Z
touches: [governing-workflow, configuration, gate-test, interview, retrospective, reference, readme]
produced: []
specification: ./specification.html
tests: ./test-register.md
---

# Factory mode

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | A fifth mode, `factory`: the whole flow, Phases 01 to 08, with no wait for the Architect, started only by `speccen:start --mode factory --brief <issue-url \| file>`; every stop resolves as decide, end unfinished or out of scope; a run works on its own branch and takes only the allowlisted external actions (Invariant 16); the Retrospective runs before close-out and in-scope HIGH or CRITICAL findings start a budgeted retrospective repair; every run ends finished or unfinished with a pushed bundle and a draft pull request whose description is the review |
| **Outcome** | 17 planned tests green at level light; all suites and the guardrail check pass (lock 278 → 300); 2 local deviations decided under delegation |
| **Decided** | pending — 23 binding placeholder ADRs and 29 delegated decisions await the Architect's review round; the graduation proposal is pending |
| **Touches** | governing-workflow, configuration, gate-test, interview, retrospective, reference, readme |
| **Origin bundle** | bundles/2026-12-19.factory_mode (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Specification** | [specification.html](./specification.html) — intent |
| **Tests** | [test-register.md](./test-register.md) — 17 proof-1 text tests |
| **Builds on** | [2026-12-19.run_modes](../2026-12-19.run_modes/node.md) — part 1 of the run-modes redesign |
| **Builds on** | [2026-12-19.chesterton_fence_and_dependency_policy](../2026-12-19.chesterton_fence_and_dependency_policy/node.md) — part 2 of the run-modes redesign |
