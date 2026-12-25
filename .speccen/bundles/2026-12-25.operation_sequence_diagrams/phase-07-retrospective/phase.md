---
type: Phase
phase: "07 — Retrospective"
status: BLOCKED
description: Three reviews, two repairs; two HIGH findings are open and the repair budget is used
---

<a id="phase-top"></a>
# Operation sequence diagrams — Retrospective (working notes)

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Status | Evidence |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="outcome"></a>
## Outcome

| Iteration | Report | Result | What followed |
|---|---|---|---|
| 1 | [retrospective-1](./retrospective-1.md) | 3 HIGH, 4 MEDIUM, 4 LOW | repair 1 of 2 |
| 2 | [retrospective-2](./retrospective-2.md) | 2 HIGH, 2 MEDIUM, 2 LOW | repair 2 of 2, all six repaired |
| 3 | [retrospective-3](./retrospective-3.md) | 2 HIGH, 1 MEDIUM, 1 INFO | none: `repairs.retrospective` is 2, so the run ends unfinished |

The main session ran both HIGH cases of iteration 3 again: both are confirmed. It also looked for them in the codebase of the mock-up,
outside this repository. No class there calls a component through an inherited field, and repair 2 removed no step from its flows.

<a id="open-items"></a>
## Open Items

| # | Item | Severity |
|---|---|---|
| F-3.1 | [F-3.1 \| A call on a component field that a class inherits is not in the diagram](./retrospective-3.md#f-3-1) | HIGH |
| F-3.2 | [F-3.2 \| A call after a LINQ word, after `new`, or after `?` without a space removes each call of that method](./retrospective-3.md#f-3-2) | HIGH |
| F-3.3 | [F-3.3 \| For an abstract class as a dependency, the diagram opens the base version](./retrospective-3.md#f-3-3) | MEDIUM |
| F-3.4 | [F-3.4 \| An event whose handler gets the interface from a generic base class has no step](./retrospective-3.md#f-3-4) | INFO |
