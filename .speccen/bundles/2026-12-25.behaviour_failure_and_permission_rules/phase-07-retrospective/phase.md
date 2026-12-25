---
type: Phase
phase: "07 — Retrospective"
status: COMPLETE
description: Two reviews of the whole change, each in a fresh context
---

<a id="phase-top"></a>
# Behaviour failure and permission rules — Retrospective (working notes)

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Status | Evidence |
|---|---|---|---|
| — | — | — | No extensions for this phase |

Each review ran as a subagent on the tier `premium`. No reviewer took part in the work.

<a id="outcome"></a>
## Outcome

| Iteration | Assessment | Findings | Next |
|---|---|---|---|
| 1 | CHANGES REQUESTED | 3 HIGH (1 out of scope), 4 MEDIUM, 2 LOW → [report](./retrospective-1.md) | retrospective repair 1 of 2 |
| 2 | APPROVED | 0 in scope above LOW; 1 HIGH, 1 MEDIUM and 1 LOW out of scope → [report](./retrospective-2.md) | stop |

After iteration 2 only a text changed: the skill names F-2.1 and F-2.2 (ae76773).

<a id="open-items"></a>
## Open Items

| # | Item | Where it goes |
|---|---|---|
| F-1.2 | [F-1.2 \| Only the last overload of a caller is read] | pull request; the Architect decides |
| F-2.1 | [F-2.1 \| An attribute without arguments on the line of its method hides the method] | pull request; needs a bypass of FR-2 |
| F-1.4 to F-1.9, F-2.2, F-2.3 | [Known limits below HIGH] | pull request |
