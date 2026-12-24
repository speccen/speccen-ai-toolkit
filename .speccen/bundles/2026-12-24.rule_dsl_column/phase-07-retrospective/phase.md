---
type: Phase
phase: "07 — Retrospective"
status: BLOCKED
description: Review of the whole change in a fresh context
---

<a id="phase-top"></a>
# Rule DSL column — Retrospective (working notes)

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Applied | Where |
|---|---|---|---|
| — | — | — | No extensions for this phase |

The review runs as a subagent on the tier `premium`. It did not take part in the work.

<a id="outcome"></a>
## Outcome

| Iteration | Assessment | Findings | Next |
|---|---|---|---|
| 1 | CHANGES REQUESTED | 7 HIGH, 8 MEDIUM, 4 LOW → [report](./retrospective-1.md) | retrospective repair 1 of 2 |
| 2 | CHANGES REQUESTED | 5 HIGH, 4 MEDIUM, 8 LOW → [report](./retrospective-2.md); all 19 findings of iteration 1 corrected | retrospective repair 2 of 2, the last one |
| 3 | CHANGES REQUESTED | 1 HIGH, 3 MEDIUM, 6 LOW, 1 INFO → [report](./retrospective-3.md); one form of F-1.6 is still there | the budget is used: the run ends unfinished |

<a id="open-items"></a>
## Open Items

| # | Item | Phase |
|---|---|---|
| [07/1 \| F-1.1 to F-1.7 give a wrong text] | done in repair 1 | 04 |
| [07/2 \| F-2.1 to F-2.5 give a wrong text] | done in repair 2 | 04 |
| [07/3 \| F-3.1: a comma hides a condition, and the text is wrong] | open: the Architect decides on the draft pull request | 04 |
| [07/4 \| F-3.2 to F-3.10] | open: listed in the pull request description | — |
