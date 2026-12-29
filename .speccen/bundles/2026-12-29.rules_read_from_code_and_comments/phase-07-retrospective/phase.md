---
type: Phase
phase: "07 — Retrospective"
status: COMPLETE
description: Iteration 1 of the review — no CRITICAL or HIGH finding, 2 MEDIUM, 4 LOW, 1 INFO
---

<a id="phase-top"></a>
# Rules read from code and comments — Retrospective

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

## Working notes

- Reviewed: the diff from `26e7d55` to `7624e68`, against the brief, the specification, the Test Plan, `decisions.md`, the 3 pending ADRs and
  the active decisions that the change touches.
- The script ran on about 20 small invented repositories, outside this repository. `test_rules_reading.py` ran one time: 30 tests, OK.
- The report is [retrospective-1.md](./retrospective-1.md).

<a id="open-items"></a>
## Open Items

| # | Item | Where it goes |
|---|---|---|
| P07-1 | [P07-1 \| F-1.1: a proof can stay "found" after the proved line changed or went away] | the review round, with the pending ADR `how_a_proof_finds_its_line` |

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Status | Evidence |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="outcome"></a>
## Outcome

No CRITICAL or HIGH finding. The recommendation is to stop.
