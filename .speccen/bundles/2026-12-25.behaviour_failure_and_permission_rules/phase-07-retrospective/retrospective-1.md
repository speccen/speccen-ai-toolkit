---
type: Retrospective
phase: "07 — Retrospective"
status: COMPLETE
assessment: CHANGES REQUESTED
description: Iteration 1 — 3 high, 4 medium, 2 low; overloads and second implementations are the weak point
---

# Behaviour failure and permission rules — Retrospective, iteration 1

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Date:** 2026-12-25
**Reviewer:** the Architect, with AI co-review
**Commit:** eaa10c0 against eb8aab5

| Field | Value |
|---|---|
| Overall assessment | CHANGES REQUESTED |
| Critical / High / Medium / Low | 0 / 3 / 4 / 2 |

**Key findings:** The forms of the brief work in ordinary single-method code. Overloads are the weak point: they give a false "ignored", or hide a lost save. An open operation also disappears when a second class implements the contract with authorization.

I ran about 60 invented methods and controllers through both commands. I ran the nine new tests and all pass. I did not run the full suites and did not open `view.html` in a browser.

Paths: `BM` = `skills/arch/arch-ontology-components-behaviour/scripts/behaviour_model.py`, `SB` = `scan_behaviour.py` in the same folder, `DT` = `skills/arch/rule_dsl_text.py`.

## Findings by severity

### HIGH

<a id="f-1-1"></a>
#### F-1.1: The called overload is not told apart, so a call without a fault is "ignored"
- **File / scope:** `BM:156-162`, used at `BM:464` · in
- **Input:** `Task<Outcome<Order>> Save(Order order); Task Save(Order order, bool quick);` and the call `await this.orderAccess.Save(order, true);`
- **Output:** `failure:OrderManager.One->OrderAccess.Save@fault`, `ignore`, and "does not look at the result of `OrderAccess.Save`, which can hold a fault".
- **Reverse:** With the plain overload declared first, the real `await this.orderAccess.Save(order);` gives no rule and no line.
- **Harm:** Correct code is accused, or a lost save is hidden. Plausible, not seen in real code: it needs overloads with different result types. HIGH because the second scenario of R-1 is not met.
- **Recommendation:** Compare the return types of all contract overloads that accept the argument count. If they do not agree, make no rule and write "cannot tell".
- **Reference:** R-1; brief, Limits.

<a id="f-1-2"></a>
#### F-1.2: Only the last overload of a caller is read
- **File / scope:** `BM:211` · out (the same line exists in eb8aab5); the new kinds inherit it
- **Input:** `Place(Order order) { await this.orderAccess.Save(order); }`, then `Place(long id) { await this.orderAccess.Touch(id); }`
- **Output:** No failure rule and no line. The ignored save is not mentioned.
- **Harm:** The main defect of the brief is missed silently. This is certain for each overloaded method that is not the last one, which is ordinary code.
- **Recommendation:** At least write one line for each overload that was not read. The full fix keeps the facts of all overloads and affects all kinds, so it needs its own decision.
- **Reference:** R-1.

<a id="f-1-3"></a>
#### F-1.3: A second implementation hides an open operation
- **File / scope:** `BM:558` · in
- **Cause:** The members of a contract are keyed by the contract line, so the last component overwrites the earlier one.
- **Input:** `IOrderManager` has `[Authorize]` on three of four members, not on `Cancel`. `OrderManager.Cancel` has `[Authorize]` on the class method. `ArchiveManager.Cancel` has nothing.
- **Output:** No line for `ArchiveManager.Cancel`. With `[Authorize]` on the whole `OrderManager` class and nothing on `ArchiveManager`, there is also no line.
- **Related:** When both classes miss it, only `OrderManager.Cancel` is named.
- **Harm:** An operation without authorization is not shown. Plausible, not seen; the severity is not lowered for security.
- **Recommendation:** Key the members by component and contract member, and count for each component.
- **Reference:** R-5.

### MEDIUM

<a id="f-1-4"></a>
#### F-1.4: `[Authorize]` on a controller is silently skipped
- **File / scope:** `BM:544` · in
- **Cause:** The loop reads `operations`. The components layer leaves that list empty for a controller and puts its actions in `contract`.
- **Input:** `OrdersController` with `[Authorize(Roles = "Clerk")]` on `Post`, `[Authorize]` on `Put`, and nothing on `Delete`.
- **Output:** No permission rule and no line for `Delete`. The failure rules of the same controller do appear.
- **Harm:** Controllers are the usual place for this attribute, so this is certain in normal use. "Operation" in this ontology excludes controllers, so R-4 is not clearly broken. But "What it cannot see" does not say it, and a reader can think that the API has no authorization.
- **Recommendation:** Now: state the limit in `SKILL.md`, and add one line when a skipped component has such attributes. Support for controllers is a scope decision.
- **Reference:** R-4; brief, item 3.

<a id="f-1-5"></a>
#### F-1.5: "Ignores it and continues" for a retry loop or a failure after the `catch`
- **File / scope:** `SB:627-638`, `BM:474-486` · in
- **Input:** `try { await this.orderAccess.Touch(1); return ok; } catch (Exception e) { this.logger.LogError(e, "x"); } return new Fault("save-failed");`
- **Output:** `on exception Exception: ignore`, with the sentence "ignores it and continues". The same occurs for a `for` loop that tries three times and then throws, and for `ok = true` in the `try` with `if (!ok) return new Fault(…)` after it.
- **Harm:** The block has the listed form, but the reader concludes that the failure is lost, while the caller gets a fault. Plausible in ordinary code, not seen in a real codebase.
- **Recommendation:** Make no `ignore` rule when the `try` block has a `return` or an assignment, or when the `try` is in a loop. The existing line about the `catch` stays.
- **Reference:** brief, Limits ("a wrong 'ignored' is worse than a missing one").

<a id="f-1-6"></a>
#### F-1.6: The sentence of an overloaded operation is false
- **File / scope:** `DT:1382`, `DT:1386` · in
- **Input:** An interface with `[Authorize]`, `[AllowAnonymous] Task Find(long id);` and `Task Find(string code);`
- **Output:** "Each caller can use `OrderManager.Find`, also without a sign-in." and "`OrderManager.Find` runs only when `user.IsAuthenticated` is true." The DSL column correctly has a gap.
- **Harm:** Two contradictory sentences, each false for one overload. Plausible, not seen.
- **Recommendation:** When the attributes of the overloads differ, say "One `Find` …", or name its parameters.
- **Reference:** R-4.

<a id="f-1-7"></a>
#### F-1.7: One parameter type spelled in two ways gives a false "no authorization"
- **File / scope:** `BM:551` · in
- **Input:** Contract `[Authorize] Task Find(string? code);`, class `Find(string code)`. Also `System.Threading.CancellationToken` against `CancellationToken`, and `Shop.Order` against `Order`.
- **Output:** "`OrderManager.Find` at M.cs:7 has no authorization attribute; 2 of 4 operations of `OrderManager` have one." The rule also gets the gap "more than one `OrderManager.Find`".
- **Harm:** A protected operation is reported as open, with a wrong count. Plausible, not seen.
- **Recommendation:** Compare the short type names without `?`. When a name has one form on each side with the same parameter count, treat them as one.
- **Reference:** R-5.

### LOW

<a id="f-1-8"></a>
#### F-1.8: `? default :` is read as a `default:` label
- **File / scope:** `SB:671` · in
- **Input:** `return order.Id == 0 ? default : await this.orderAccess.Save(order);`
- **Output:** `ignore`, and "does not look at the result". The result is returned.
- **Harm:** A wrong "ignored"; rare with a result type.
- **Recommendation:** Accept `default:` only after `;`, `{`, `}` or `:`.
- **Reference:** R-6.

<a id="f-1-9"></a>
#### F-1.9: Two rare `catch` forms are described wrongly
- **File / scope:** `SB:53`, `SB:641` · in
- **Input A:** `catch (IOException) { backlog.Add(order); }`. The log pattern accepts each name that ends with "log", also `dialog`. **Output:** `ignore`.
- **Input B:** An inner `catch` with `throw;` inside an outer `try` whose `catch` only logs. **Output:** "returns it to its caller", but the caller gets nothing.
- **Harm:** Wrong statement; rare. These are two small causes, grouped here for brevity.
- **Recommendation:** Accept `log`, `logger`, `_log`, `_logger` and names that end with `Log` or `Logger` in capital form. Give a gap when an outer `try` surrounds the rethrow.
- **Reference:** R-3.

## Checklist results

- **Functional:** R-2, R-3, R-6, R-7 and R-8 are met in their listed scenarios. R-1 fails for overloads and R-5 for two implementations. R-9 is met: the 17 earlier sample rules keep id and text, and the fixture equals the content of eb8aab5.
- **Worked correctly:**
  - Forms: record and class results, `Outcome` with `Outcome<T>`, lambdas, local functions, `switch`, loops, a reused variable.
  - Structure: partial and base classes, primary constructors, filters and earlier catches.
- **Conventions:** Standard library only; no new dependency. No client name seen in the files I read.
- **Code quality:** No placeholder and no scope creep seen.
- **Security:** No secret seen in the files I read.
- **Deviations:** The one recorded deviation matches the test diff. I found no unrecorded deviation.
- **Tests:** All nine planned tests exist with class `proof-1` and a recorded red run. T-1 and T-5 let F-1.1 and F-1.3 through; those bugs carry the severity.
- **Change delta:** After eaa10c0, no change in `skills`, `tests` or `examples`.

## Delegation audit

- **DD-1:** held up for the sample.
- **DD-2:** the code does what it says. F-1.1 is in the choice of the call, not in the list of members.
- **DD-3:** the code follows it, except F-1.8 and F-1.9. Its form for `ignore` on an exception causes F-1.5, so the Architect must see that before accepting the ADR.
- **DD-4:** the code follows it; F-1.6 concerns the sentence only.
- **DD-5 and DD-6:** held up. For DD-6 I read the colour values only.
- **Materiality:** DD-2 to DD-4 are correctly marked material and unconfirmed, with PENDING ADRs. No unmarked material decision found.
- **Fences:** FR-1 to FR-4 are not crossed.
- **Gate check:** Phase 05, row 2 ("each scenario has a passing planned test") is true for the tests as written, but does not show F-1.1 or F-1.3.

## Recommendation

- **Must fix:** F-1.1 and F-1.3, in one repair round. Expected gain: no false "ignored" from overloads, and no hidden open operation.
- **Main session decides:** F-1.2 (out of scope by origin, but it hides the main defect of the brief) and F-1.4 (document the limit, or support controllers).
- **Consider in the same round:** F-1.5 to F-1.8, which look like small local changes. Otherwise record them as known limits.
