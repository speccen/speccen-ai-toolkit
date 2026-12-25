---
type: Phase
phase: "07 — Retrospective"
status: COMPLETE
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
| 3 | CHANGES REQUESTED | 1 HIGH, 3 MEDIUM, 6 LOW, 1 INFO → [report](./retrospective-3.md); one form of F-1.6 is still there | the budget is used: the run ended unfinished. The Architect then let the work go on → retrospective repair 3 |
| 4 | CHANGES REQUESTED | 1 HIGH, 2 MEDIUM, 1 LOW → [report](./retrospective-4.md); one part of F-1.10 is still there | retrospective repair 4: the Architect asked to continue until the work is finished |
| 5 | CHANGES REQUESTED | 1 HIGH, 1 MEDIUM, 3 LOW, 1 INFO → [report](./retrospective-5.md); no in-scope finding came back | retrospective repair 5, on the same go |
| 6 | CHANGES REQUESTED | 1 HIGH, 1 MEDIUM and 1 LOW out of scope, 1 LOW, 1 INFO → [report](./retrospective-6.md); no in-scope finding came back | retrospective repair 6, on the same go |
| 7 | APPROVED | 3 MEDIUM, 4 LOW → [report](./retrospective-7.md); no in-scope finding came back | retrospective repair 7: the Architect's choice in the review round |
| 8 | APPROVED | 3 MEDIUM, 4 LOW → [report](./retrospective-8.md); no in-scope finding came back | retrospective repair 8: the Architect's choice, with a check of only this repair |

<a id="open-items"></a>
## Open Items

| # | Item | Phase |
|---|---|---|
| [07/1 \| F-1.1 to F-1.7 give a wrong text] | done in repair 1 | 04 |
| [07/2 \| F-2.1 to F-2.5 give a wrong text] | done in repair 2 | 04 |
| [07/3 \| F-3.1: a comma hides a condition, and the text is wrong] | done in repair 3 | 04 |
| [07/4 \| F-3.2 to F-3.10] | done in repair 3 | 04 |
| [07/5 \| F-4.1: a filtered list in a variable, and the text of a save hook is wrong] | done in repair 4 | 04 |
| [07/6 \| F-4.2 to F-4.4] | done in repair 4 | 04 |
| [07/7 \| F-5.1: a value from an index with a point stops the scan] | done in repair 5 | 04 |
| [07/8 \| F-5.2 to F-5.5] | done in repair 5 | 04 |
| [07/9 \| F-5.6: three very unusual inputs give a text that is not exact] | noticed, no change | pull request description |
| [07/10 \| F-6.1 and F-6.4: a method with `=>` and a lambda with statements stops the scan] | done in repair 6 | 04 |
| [07/11 \| F-6.2 and F-6.3: older defects of the components scanner] | out of scope | pull request description |
| [07/12 \| F-6.5: the event of a save hook in two unusual cases] | noticed, no change | pull request description |
| [07/13 \| F-7.1 to F-7.3: three less usual forms of code still give a wrong text] | done in repair 7 | 04 |
| [07/14 \| F-7.4 to F-7.7: three rare forms give a wrong text, and no test has these inputs] | done in repair 7 | 04 |
| [07/15 \| F-8.1, F-8.3 and F-8.4: three less usual or rare forms of code still give a wrong text] | done in repair 8 | 04 |
| [07/16 \| F-8.2: repair 7 takes away right texts of ordinary code] | done in repair 8 | 04 |
| [07/17 \| F-8.5 and F-8.7: a slow pattern, and no test has these inputs] | done in repair 8 | 04 |
| [07/18 \| F-8.6: the closing documents describe the state before repair 7] | done with the close-out after repair 8 | 06, 08 |
