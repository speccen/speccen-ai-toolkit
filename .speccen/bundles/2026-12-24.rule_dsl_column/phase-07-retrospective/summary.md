---
type: Summary
phase: "07 — Retrospective"
status: COMPLETE
phase_file: ./phase.md
description: Iteration 5 — changes requested; all in-scope findings of iterations 1 to 4 are corrected; 1 high, 1 medium, 3 low and 1 info new findings
---

# Phase 07 Summary — Retrospective

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Assessment:** CHANGES REQUESTED (iteration 5)

**Findings:** 0 critical, 1 high, 1 medium, 3 low, 1 info → [full report](./retrospective-5.md)

- **[F-5.1](./retrospective-5.md#f-5-1) (HIGH):** `foreach (var order in orders[customer.Id])` with a write to `order` stops both scanners, and no file is written. The code before this change reads it. The defect is there since repair 2.
- **[F-5.2](./retrospective-5.md#f-5-2) (MEDIUM):** a save hook that first keeps a row and then deletes it after all still has `keepRow`.
- **[F-5.3](./retrospective-5.md#f-5-3) to [F-5.5](./retrospective-5.md#f-5-5) (LOW):** three rare ways to take a part of a list, a constant of a validator with the name of a property, and tests without these inputs. [F-5.6](./retrospective-5.md#f-5-6) is for information.

**Iteration 4:** 1 high, 2 medium, 1 low → [report](./retrospective-4.md). All are corrected → [status](./retrospective-5.md#status-of-iteration-4)

**Iteration 3:** 1 high, 3 medium, 6 low, 1 info → [report](./retrospective-3.md). F-3.1 to F-3.10 are corrected (F-3.9 for the larger part); F-3.11 is out of scope → [status](./retrospective-5.md#status-of-iteration-3)

**Iteration 2:** 5 high, 4 medium, 8 low → [report](./retrospective-2.md). All are corrected, except F-2.17, which stays as a documented limit → [status](./retrospective-5.md#status-of-iteration-2)

**Iteration 1:** 7 high, 8 medium, 4 low → [report](./retrospective-1.md). All are corrected → [status](./retrospective-5.md#status-of-iteration-1)

**Recommendation:** Correct F-5.1: the change is small and has one place. A correction of F-5.2 in the same change is useful, because it also concerns a save hook. No wrong text was found in ordinary code.

**Result for the run:** F-5.1 is an in-scope HIGH finding, so the work goes on with retrospective repair 5. It is above the budget of the configuration; the Architect asked to continue the work until it is finished.

## Delegate gate check — iteration 5

Self-check: done — 0 corrections.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions | pass | no `.speccen/extensions/retrospective/` | n/a — self-check |
| 2 | Each finding has evidence | pass | [report](./retrospective-5.md): place, input and rule for each of the 6 | n/a — bundle-internal |
| 3 | Findings sorted by severity | pass | 1 HIGH, 1 MEDIUM, 3 LOW, 1 INFO | n/a — bundle-internal |
| 4 | The findings that decide the result occur in the code | pass | F-5.1, F-5.2 and F-5.3 were run again with own inputs; each gives the result of the report | confirmed (main session) |
| 5 | Conventions, plan and each ADR assessed | pass | Compliance Assessment | n/a — bundle-internal |
| 6 | Test adequacy assessed | pass | F-5.5 and Compliance Assessment | n/a — bundle-internal |
| 7 | Delegated decisions and gate evidence reviewed | pass | Compliance Assessment → Delegation; the materiality remark is in the pull request description | n/a — bundle-internal |
| 8 | Change delta | pass | table in the report | n/a — bundle-internal |
| 9 | State of the earlier findings | pass | status sections in the report: no in-scope finding came back | n/a — bundle-internal |
| 10 | No code changed after the review | pass | `git diff 8c2a1df -- skills tests examples` is empty | n/a — self-check |
| noticed-1 | An own input for F-5.2 gave one more wrong form: a state that is `Deleted` or `Modified` by a condition in the value | in the plan of repair 5 | [plan](../phase-04-specification/phase.md#retrospective-repair-5) | — |
