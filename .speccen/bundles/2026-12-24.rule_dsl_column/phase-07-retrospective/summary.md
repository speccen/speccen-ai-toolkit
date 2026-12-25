---
type: Summary
phase: "07 — Retrospective"
status: COMPLETE
phase_file: ./phase.md
description: Iteration 7 — approved; all in-scope findings of iterations 1 to 6 are corrected; no critical or high finding; 3 medium and 4 low new findings in scope
---

# Phase 07 Summary — Retrospective

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Assessment:** APPROVED (iteration 7)

**Findings:** 0 critical, 0 high, 3 medium, 4 low → [full report](./retrospective-7.md)

- **[F-7.1](./retrospective-7.md#f-7-1) (MEDIUM):** a `?? throw` in a lambda, a query or the second variable of a declaration is written as a check of the first name.
- **[F-7.2](./retrospective-7.md#f-7-2) (MEDIUM):** a handler does not show a component call that the record does not hold, such as `this._orders.Cancel(…)`. The reference promises a gap.
- **[F-7.3](./retrospective-7.md#f-7-3) (MEDIUM):** a `try` or an `await foreach` directly after `else` takes the next statement into the branch of the `route`.
- **[F-7.4](./retrospective-7.md#f-7-4) (LOW):** `? default :` in a `case` is read as the `default` of the `switch`.
- **[F-7.5](./retrospective-7.md#f-7-5) (LOW):** a condition that is only a variable with the name `other` reads as the last line of a `route`.
- **[F-7.6](./retrospective-7.md#f-7-6) (LOW):** a `#region` or `#pragma` line between `}` and `else` hides the rest of the chain.
- **[F-7.7](./retrospective-7.md#f-7-7) (LOW):** the tests do not have the inputs of F-7.1 to F-7.6.

**Iteration 6:** 1 high, 1 medium, 2 low, 1 info → [report](./retrospective-6.md). F-6.1 and F-6.4 are corrected; F-6.2 and F-6.3 are out of scope and still there; F-6.5 is for information → [status](./retrospective-7.md#status-of-iteration-6)

**Iteration 5:** 1 high, 1 medium, 3 low, 1 info → [report](./retrospective-5.md). F-5.1 to F-5.5 are corrected; F-5.6 is for information → [status](./retrospective-7.md#status-of-iteration-5)

**Iteration 4:** 1 high, 2 medium, 1 low → [report](./retrospective-4.md). All are corrected → [status](./retrospective-7.md#status-of-iteration-4)

**Iteration 3:** 1 high, 3 medium, 6 low, 1 info → [report](./retrospective-3.md). F-3.1 to F-3.10 are corrected (F-3.9 for the larger part); F-3.11 is out of scope → [status](./retrospective-7.md#status-of-iteration-3)

**Iteration 2:** 5 high, 4 medium, 8 low → [report](./retrospective-2.md). All are corrected, except F-2.17, which stays as a documented limit → [status](./retrospective-7.md#status-of-iteration-2)

**Iteration 1:** 7 high, 8 medium, 4 low → [report](./retrospective-1.md). All are corrected → [status](./retrospective-7.md#status-of-iteration-1)

**Recommendation:** Correct F-7.1 to F-7.3 with a test for each input, or name them in the pull request. Until then, "a DSL text is never wrong" is not true for these forms.

**Result for the run:** there is no in-scope CRITICAL or HIGH finding, so the result of this iteration is APPROVED. The Architect decides on the draft pull request.

**Next step of the run:** the close-out. A finding of MEDIUM or below starts no repair in a factory run; F-7.1 to F-7.7 go into the pull request description.

## Delegate gate check — iteration 7

Self-check: done — 0 corrections.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions | pass | no `.speccen/extensions/retrospective/` | n/a — self-check |
| 2 | Each finding has evidence | pass | [report](./retrospective-7.md): place, input and rule for each of the 7 | n/a — bundle-internal |
| 3 | Findings sorted by severity | pass | 3 MEDIUM, 4 LOW | n/a — bundle-internal |
| 4 | The findings that decide the result occur in the code | pass | F-7.1 to F-7.3 were run again with own inputs. A class that writes `this.` before each component gets no rule, so F-7.2 needs both styles in one class | confirmed (main session) |
| 5 | Conventions, plan and each ADR assessed | pass | Compliance Assessment | n/a — bundle-internal |
| 6 | Test adequacy assessed | pass | F-7.7 and Compliance Assessment | n/a — bundle-internal |
| 7 | Delegated decisions and gate evidence reviewed | pass | Compliance Assessment → Delegation; the materiality remark is in the pull request description | n/a — bundle-internal |
| 8 | Change delta | pass | table in the report | n/a — bundle-internal |
| 9 | State of the earlier findings | pass | status sections in the report: no in-scope finding came back | n/a — bundle-internal |
| 10 | No code changed after the review | pass | `git diff 072ed15 -- skills tests examples` is empty | n/a — self-check |
