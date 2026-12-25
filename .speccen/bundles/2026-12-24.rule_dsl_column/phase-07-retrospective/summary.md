---
type: Summary
phase: "07 — Retrospective"
status: COMPLETE
phase_file: ./phase.md
description: Iteration 8 — approved; F-7.1 to F-7.7 are corrected and no in-scope finding came back; no critical or high finding; 3 medium and 4 low new findings in scope
---

# Phase 07 Summary — Retrospective

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Assessment:** APPROVED (iteration 8)

**Findings:** 0 critical, 0 high, 3 medium, 4 low → [full report](./retrospective-8.md)

- **[F-8.1](./retrospective-8.md#f-8-1) (MEDIUM):** an own method that the code gives by its name, such as `xs.Select(RefundAsync)`, or a delegate from a list hides a component call. A branch can then say `skip`.
- **[F-8.2](./retrospective-8.md#f-8-2) (MEDIUM):** repair 7 takes away right texts in ordinary code: a `DbContext` in the `try`, and a transaction or a static logger in the handler. No text is wrong.
- **[F-8.3](./retrospective-8.md#f-8-3) (MEDIUM):** the result of a call is connected to a lambda parameter with the same name.
- **[F-8.4](./retrospective-8.md#f-8-4) (LOW):** a list of components that the method makes with `var` counts as a list of a library.
- **[F-8.5](./retrospective-8.md#f-8-5) (LOW):** a long chain of type arguments before `?? throw` makes the scan slow.
- **[F-8.6](./retrospective-8.md#f-8-6) (LOW):** the stored reference and specification, the close-out and the pull request description describe the state before repair 7.
- **[F-8.7](./retrospective-8.md#f-8-7) (LOW):** the tests do not have the inputs of F-8.1 to F-8.5.

**Iteration 7:** 3 medium, 4 low → [report](./retrospective-7.md). All are corrected → [status](./retrospective-8.md#status-of-iteration-7)

**Iteration 6:** 1 high, 1 medium, 2 low, 1 info → [report](./retrospective-6.md). F-6.1 and F-6.4 are corrected; F-6.2 and F-6.3 are out of scope and still there; F-6.5 is for information → [status](./retrospective-8.md#status-of-iteration-6)

**Iteration 5:** 1 high, 1 medium, 3 low, 1 info → [report](./retrospective-5.md). F-5.1 to F-5.5 are corrected; F-5.6 is for information → [status](./retrospective-8.md#status-of-iteration-5)

**Iteration 4:** 1 high, 2 medium, 1 low → [report](./retrospective-4.md). All are corrected → [status](./retrospective-8.md#status-of-iteration-4)

**Iteration 3:** 1 high, 3 medium, 6 low, 1 info → [report](./retrospective-3.md). F-3.1 to F-3.10 are corrected (F-3.9 for the larger part); F-3.11 is out of scope → [status](./retrospective-8.md#status-of-iteration-3)

**Iteration 2:** 5 high, 4 medium, 8 low → [report](./retrospective-2.md). All are corrected, except F-2.17, which stays as a documented limit → [status](./retrospective-8.md#status-of-iteration-2)

**Iteration 1:** 7 high, 8 medium, 4 low → [report](./retrospective-1.md). All are corrected → [status](./retrospective-8.md#status-of-iteration-1)

**After the report:** F-8.1 to F-8.5 and F-8.7 are corrected in repair 8, and F-8.6 in the new close-out → [check of repair 8](#check-of-repair-8)

**Recommendation of the report:** Correct F-8.1 to F-8.3 with a test for each input, or name them in the pull request. Make the documents of F-8.6 again before the merge. Until F-8.1, F-8.3 and F-8.4 are corrected, "a DSL text is never wrong" is not true for these forms.

## Self-check — iteration 8

Self-check: done — 0 corrections.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Report complete, each finding with evidence | pass | [iteration 8](./retrospective-8.md) | n/a — bundle-internal |
| 2 | The main inputs of F-8.1 to F-8.5 ran again in the main session | pass | each one as the report says | n/a — self-check |
| 3 | Status of all earlier findings | pass | one status table for each iteration | n/a — bundle-internal |
| 4 | Delegation audit and fences | pass | in the report; no fence crossed | n/a — bundle-internal |
| 5 | No code changed by the review | pass | `git status` shows only the two files of this phase | n/a — self-check |
| 6 | State and index | pass | updated with this commit | n/a — bundle-internal |

<a id="check-of-repair-8"></a>
## Check of repair 8

The Architect chose a check of only this repair, not a ninth review of the whole change. A subagent that did not write the code did it, in two rounds. The main session ran the inputs again.

| Round | Code | What it found | What followed |
|---|---|---|---|
| 1 | 63426b6 | The speed, the pattern of F-8.5 and the older tests are right. The text left out a call on a property that is a component, such as `_unit.Shipping`; before the repair this gave a gap. More forms of F-8.1, F-8.3 and F-8.4 gave a wrong text. A list with `Count`, and a cast after `>`, gave a gap that is not necessary. | corrected, each form with a test first |
| 2 | c14181e | A type that is not in the codebase counted as harmless: a generic member or a mediator of a base class. An event, `nameof`, and a property with the name of a method gave a gap that is not necessary. | corrected, each form with a test first |

After the second correction there was no third round by the subagent. The main session compared all inputs of both rounds with the code before repair 8. No rule lost a right text.

**Known, and in the reference:** a text does not show a call of an own method of a `DbContext`, or a call on a field with a type that is not in the codebase, such as `_bus.Send(…)`.
