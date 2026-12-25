---
type: Phase
phase: "07 — Retrospective"
status: COMPLETE
description: Five reviews, three repairs; approved, with no HIGH finding open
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
| 1 | [retrospective-1](./retrospective-1.md) | 3 HIGH, 4 MEDIUM, 4 LOW | repair 1 |
| 2 | [retrospective-2](./retrospective-2.md) | 2 HIGH, 2 MEDIUM, 2 LOW | repair 2 |
| 3 | [retrospective-3](./retrospective-3.md) | 2 HIGH, 1 MEDIUM, 1 INFO | the budget was used; the Architect lifted it ([log](../log.md)); repair 3 |
| 4 | [retrospective-4](./retrospective-4.md) | **approved**: 1 MEDIUM, 3 LOW, 1 INFO | small repairs in commit 1362357 ([DD-18](../decisions.md#dd-18)) |
| 5 | [retrospective-5](./retrospective-5.md) | **approved**: 2 MEDIUM, 3 LOW, on commit 1362357 only | small repairs in commit a471629 |

No review followed commit a471629. Its six new rows in T-16 were red before it and are green after it. The full suite passes on Windows and with LF, except the one known test. On the checked codebase no step changed.

<a id="open-items"></a>
## Open Items

| # | Item | Severity |
|---|---|---|
| F-4.1 | [F-4.1 \| A call on a local variable that holds a component is not in the diagram](./retrospective-4.md#f-4-1) | documented in the skill |
| F-4.3 | [F-4.3 \| A call in a raw text, or in a part of a text that has quotes, is not in the diagram](./retrospective-4.md#f-4-3) | LOW, documented in the skill |
| F-4.5 | [F-4.5 \| The steps of an extension method of a component are not shown](./retrospective-4.md#f-4-5) | INFO, documented in the skill |
| F-5.4 | [F-5.4 \| A cast or an attribute with the name of an own method gives a step](./retrospective-5.md#f-5-4) | LOW |
| F-5.5 | [F-5.5 \| A method after a cast has no step](./retrospective-5.md#f-5-5) | LOW |
