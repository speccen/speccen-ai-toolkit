---
id: 2026-12-19.chesterton_fence_and_dependency_policy
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-19T12:31:18Z
updated: 2026-12-19T12:31:18Z
date: 2026-12-19T12:31:18Z
touches: [governing-workflow, gate-test, interview, retrospective, readme]
produced: []
specification: ./specification.html
tests: ./test-register.md
---

# Chesterton fence and dependency policy

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | ADR precedence (an ADR beats the brief; a newer decided ADR beats an older one only through a recorded bypass or override; a pending ADR never beats a decided one); a fence record `FR-<n>` in `decisions.md`, in every mode, for every decision that touches a decided ADR, with outcomes per mode (comply, bypass = scoped override, override = supersession; the delegate never bypasses or overrides; a fence question stops a delegated run); self-check item 8 **Fences**; a committed, fail-safe `.speccen/dependency-policy.yaml` generated at Session Start and read by the delegate before it adds a dependency |
| **Outcome** | 17 planned tests green at level light; all suites and the guardrail check pass (lock 256 → 278); 2 local deviations decided under delegation |
| **Decided** | pending — 20 binding ADRs and 24 delegated decisions wait for the Architect's review round |
| **Touches** | governing-workflow, gate-test, interview, retrospective, readme |
| **Origin bundle** | bundles/2026-12-19.chesterton_fence_and_dependency_policy (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Specification** | [specification.html](./specification.html) — intent |
| **Builds on** | [2026-12-19.run_modes](../2026-12-19.run_modes/node.md) — part 1 of the run-modes redesign |
| **Tests** | [test-register.md](./test-register.md) — every test, its class and its runs |
