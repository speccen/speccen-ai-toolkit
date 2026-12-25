---
type: Phase
phase: "05 — Implementation"
status: COMPLETE
description: The rule DSL column built as planned, with one deviation that makes the texts more exact
---

<a id="phase-top"></a>
# Rule DSL column — Implementation

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Applied | Where |
|---|---|---|---|
| — | — | — | No extensions for this phase |

## Project Conventions Re-Confirmation (Phase 05)

#### `.github/SECURITY.md`
**Re-Read:** ✓
**CRITICAL/MANDATORY Rules Impacting This Implementation:** none. The file has one rule, "Please do not report security vulnerabilities through public GitHub issues, discussions, or pull requests."; this change reports none.
**Other Rules Impacting This Implementation:** none.

There is no `.claude/` folder. The binding decisions of the durable store that apply are listed in [Phase 02](../phase-02-code-analysis/phase.md#conventions).

**Plan confirmed by the delegate** — 2026-12-24.

<a id="implementation-summary"></a>
## Implementation Summary

| Plan phase | Result | Commit |
|---|---|---|
| 1 Model, seams and failing tests | five kinds, one family, two empty modules, 20 red tests | 2f9bb67 |
| 2 Checker | `rule_dsl.py`: the CEL part, the statements, a command line | b9a487c |
| 3 Writer | `rule_dsl_text.py`: C# and SQL conditions, attributes, validators, 17 forms, STE of the new kinds | 129624a |
| 4 Layers | each rule of both layers has `dsl` or `dsl_gap` | 6c0ac90 |
| 5 Views and pages | two columns in both views, fenced blocks on all pages | 89646ec |
| 6 Examples and documents | the reference `rule-dsl.md`, seven documents, the samples | 6568bc3, 90e6e91 |

The tests were written in the main session before the implementation existed (Step 3.3 permits this): at that time there was no code to copy from.

**Samples.** All four `make_sample.py` ran. The data-store and components samples did not change. In the domain and behaviour samples, only the two DSL keys, the pages, the views and the hash of the domain file changed: without the two keys, every rule is the same as before. 38 of the 40 rules have a DSL text. The other two pass the time of `_clock`, which has no certain form.

**Views.** Looked at in a browser: both views in light and in dark on a wide screen, and in light on a narrow screen. Dark on a narrow screen uses the same colours and was not looked at. One defect was found and corrected: a long DSL line pushed the table out of the page; it now wraps.

**Checks outside the repository**

| Check | Result |
|---|---|
| 150,000 random conditions: this checker against the official CEL parser | none accepted that the official parser refuses |
| 8,685 converted random conditions through the official parser | none refused |
| 11,721 converted random conditions: value of the CEL text against the value of the source | all the same |
| the 37 different conditions and values of the samples through the official parser | none refused |

<a id="retrospective-repair-1"></a>
### Retrospective repair 1

The review of iteration 1 found seven defects of the severity HIGH and eleven smaller ones that are in scope → [retrospective-1](../phase-07-retrospective/retrospective-1.md). Decisions DD-18 to DD-26.

| Repair phase | Result | Commit |
|---|---|---|
| 1 Failing tests | T-21 to T-25, each red for the right reason | 76a01dc |
| 2 Code | `csharp_path.py` reads the statements of a method; both scanners, both models, the writer, the checker and the leak check use it | 11c9f70, 760ea79 |
| 3 Documents, samples and checks | `rule-dsl.md` says which forms give a text and what a text does not say; the four samples did not change | 11c9f70, 760ea79 |

**Two more defects, found by own checks after the code repair.** Each was seen red in a new assertion first, and then corrected (760ea79).
- An exit inside a lambda has a `reject` rule with a gap, and a later call in the same lambda did not state that exit. Now it does (T-21).
- An `invariant` in code that throws nothing said that the method stops (T-24, [DD-26](../decisions.md#dd-26)).

The repair also let a named filter (`Where(IsOpen)`) through for a time; an assertion in T-21 saw it red before the correction. The new inputs of T-3 (a line break) and T-6 (a cast before a minus), and the method `After` in T-21, were added after the code and were not seen red first; each has a killed mutant.

| Check outside the repository | Result |
|---|---|
| the inputs of the review report, run again | each wrong text is now right or a gap |
| T-23 with 30 other seeds on the final code: 1,863 texts compared with a run of the method | none wrong |
| about 55 more hand-written methods, both layers | two defects, the two above |
| one method of 264 lines | 0.79 s; 0.71 s before this feature; 18.6 s before the repair |

<a id="retrospective-repair-2"></a>
### Retrospective repair 2

The review of iteration 2 found five defects of the severity HIGH → [retrospective-2](../phase-07-retrospective/retrospective-2.md). Decisions DD-27 to DD-33.

| Repair phase | Result | Commit |
|---|---|---|
| 1 Failing tests | T-26 to T-30 and more statements in T-23, each red for the right reason; T-31 and T-32 after the searches | 6f1a1df, 03d8d42, 387ab3e |
| 2 Code | the path module, both scanners, both models, the writer and the leak check | c1cae2e, 974d711, d233d2f, ea81632 |
| 3 Documents, samples and checks | `rule-dsl.md` has a table of the gaps of each kind; the four samples did not change | c1cae2e, 974d711, ea81632 |

**Defects that own checks found in this repair.**
- Before T-31 and T-32: the first call of a `derive` stood under conditions that only the second call has, and a call of an own method in a handler was not shown (T-26, T-30).
- A `switch` inside a `switch` gives the right text for a state-dependent rule, where DD-32 expected a gap.
- Two searches, one for each layer, by a subagent with a fresh context: 14 causes in the domain layer and 11 in the behaviour layer. Each one gives a right text or a gap now ([Deviation 2](#deviations)), except the ones that `rule-dsl.md` states as a limit: a pattern with `\w` or `\d` for other alphabets, a `break` that stops a loop for the next items, and `HasValue` or `Any()` on a type of another library.
- While these records were written: `HasValue` on a type of the codebase itself still gave a wrong text, and a first version of this section called that a limit. It gives a gap now, with more inputs in T-31 and T-32 that were red first at 387ab3e.
- Three mutants of T-31 and T-32 survived at first. The tests got an input for each of them, and one for a parameter that gets another value. These four inputs came after the code and were not seen red first; each has a killed mutant.
- The new checks made a method of 260 lines take 30 to 40 seconds. After a correction the time is the same as before the checks. **Correction after iteration 3:** the comparison used 3388af2, a commit in the middle of this repair. Against eb63a78, the code before the repair, the scan of a long method is about four times slower for some forms (0.9 s to 3.5 s) → [F-3.9](../phase-07-retrospective/retrospective-3.md#f-3-9).

| Check outside the repository | Result |
|---|---|
| the inputs of both review reports, run again | each wrong text is now right or a gap |
| the about 570 inputs of the two searches, run again; all remaining texts read, the doubtful ones compared with their code | none wrong, except the limits that `rule-dsl.md` states |
| T-23 with 24 other seeds on the final code: 1,839 texts compared with a run of the method | none wrong |
| two methods of 260 dense lines, one for each layer | 3.5 s and 15.0 s at ea81632; 3.7 s and 16.2 s before the new checks |

<a id="retrospective-repair-3"></a>
### Retrospective repair 3

The review of iteration 3 found one defect of the severity HIGH → [retrospective-3](../phase-07-retrospective/retrospective-3.md). The Architect let the work go on after the two repairs of the configuration. Decisions DD-34 to DD-40.

| Repair phase | Result | Commit |
|---|---|---|
| 1 Failing tests | T-33 to T-37, each red for the right reason | b780256, ca3d5b7, 0ffb5a3, 821200f |
| 2 Code | the path module, both scanners, the behaviour model, the writer, both leak checks, the attributes of the components layer, the rule id | df775a4, 0307b19, ef88ec2 |
| 3 Documents, samples and checks | `rule-dsl.md`: the known methods for a lambda, a text of two lines, what a `route` does not show, texts in SQL; the four samples did not change | df775a4, 0307b19 |

**What changed for each finding.** F-3.1: a comma ends a condition only between two arguments. F-3.2: a comment is made short before a pattern reads it. F-3.3: a text between quotes keeps its white space, and the leak check ignores white space. F-3.4: a branch with one more call that can use a component gives a gap. F-3.5 to F-3.7: a gap. F-3.8: only a method from a closed list runs its lambda with certainty. F-3.9: the scan looks for a property only in the statements that name it. F-3.10: T-33 to T-37. F-3.11 is out of scope.

**Notes.**
- Expectations of T-35, T-36 and T-37 were corrected in ca3d5b7, before they passed for the first time. The tests had expected one reason or one name where the code correctly gives another one. The domain layer has a gap for a verbatim text and for a tab, so the exact text of these two is asserted in the behaviour layer.
- Own checks after the first version of the code found three more wrong or unstable results: a query with a type before its variable, an own method with the name of a known one, and the id of a value with two spaces. The second and the third were red first.
- These inputs were not seen red: `Typed`, `Between` (T-33), `Chained` (T-36) and `Twice` (T-35). The first three have a killed mutant of their own; `Twice` has none.

| Check outside the repository | Result |
|---|---|
| the inputs of the third report, run again | each wrong text is now right or a gap |
| the about 570 inputs of the two searches, run again | four texts became a gap: two with one more call in a branch, one with `Throw()` and one with `DateTime.Now`; no other text changed |
| T-23 with 24 other seeds: 1,811 texts compared with a run of the method | none wrong |
| 260 lines `if (dto.X != null) { order.X = dto.X; }`, domain layer | 1.7 s; 3.8 s before this repair, 0.9 s at eb63a78 |
| two methods of 260 dense lines, one for each layer | 3.9 s and 16.0 s; 3.5 s and 15.0 s at ea81632 |

<a id="retrospective-repair-4"></a>
### Retrospective repair 4

The review of iteration 4 found one defect of the severity HIGH → [retrospective-4](../phase-07-retrospective/retrospective-4.md). The Architect asked to continue until the work is finished. Decisions DD-41 to DD-44.

| Repair phase | Result | Commit |
|---|---|---|
| 1 Failing tests | T-38 to T-41 and two new kinds of statement in T-23, each red for the right reason | 62e7086, 85f1ff4, 1066f98, 0ff272f, df2a252, 9008491 |
| 2 Code | the path module, both scanners | da3a23d, cfe4f22, 699a77a, c2bfb94, 56aa9d2, 8c2a1df |
| 3 Documents, samples and checks | `rule-dsl.md`: when a list has its own condition, a `throw` in a lambda, a save hook for some rows; the four samples did not change | da3a23d, cfe4f22, 8c2a1df |

**What changed for each finding.** F-4.1: the reader follows the variable of a loop to its values, and to each call that adds or removes items. In a save hook, `on X.save` alone stands only for a loop that takes each entry of the same context to the end. F-4.2: a name in a pattern has white space at one place for each point. F-4.3: a `throw` in a lambda is an exit. F-4.4: T-38 to T-41, and lambdas with a `throw` and filtered lists in the random methods of T-23.

**Notes.**
- The plan names `domain_model.py` and `rule_dsl_text.py`. They did not need a change: the scanner gives the reason for a save hook in a key that the writer already reads.
- Expectations of T-38, T-39 and T-41 were corrected before they passed for the first time. T-38 needed typed variables, because the domain layer must know the entity. T-39 used a property that does not exist. T-41 had a break between all words of a class; [DD-44](../decisions.md#dd-44) is about the parts of a method, so the breaks are now in the methods only.
- T-23 has 140 methods with an event, not 90, because more of the random methods have a gap now: with 90, only 5 texts were left to compare, and its limit asks for more than 5. Its limits did not change.
- Own checks with about 120 more inputs found five more wrong texts before the review: a choice in `SelectMany`, a list from an SQL text, a counter that a condition changes, a `ref` argument and a step with a choice. They are in T-38; the first two were not seen red, and `SelectMany` has a killed mutant of its own.
- The verifier of this gate found five more wrong texts for a save hook: a loop that stops after its first row, the entries of another context, a `throw` that the hook catches itself, and a second value for a context variable or for the parameter. They are in T-39 now, red first.
- The first version of the reader was up to seven times slower for a method with 150 loops. An index of the names corrected this.

| Check outside the repository | Result |
|---|---|
| the inputs of the four reports, run again | each wrong text is now right or a gap; of about 1,170 rules, 17 texts became a gap, each with a list that the method selected, and one gap became a right text |
| the about 570 inputs of the two searches, run again | two gaps became right texts, one text became a gap; no other text changed |
| T-23 with 12 other seeds: 771 texts compared with a run of the method | none wrong |
| two methods of 260 dense lines, one for each layer | 3.2 s and 14.5 s; 3.3 s and 13.9 s at a9b539a |
| a method with 150 loops, four forms | 0.6 s to 0.9 s; the same at a9b539a |

<a id="retrospective-repair-5"></a>
### Retrospective repair 5

The review of iteration 5 found one defect of the severity HIGH → [retrospective-5](../phase-07-retrospective/retrospective-5.md): an index with a point, such as `orders[customer.Id]`, stopped the scan. Decisions DD-45 to DD-48.

| Repair phase | Result | Commit |
|---|---|---|
| 1 Failing tests | T-42 to T-44 and three new inputs in T-38, each red for the right reason; T-45 and more inputs after the first check of the gate | d7d0f64, 8361306, 21e88e0, 59948d6, eea8f91, 96942c5 |
| 2 Code | the domain scanner, both models, the path module, the writer, rule 7 of `rule-dsl.md` | 69c519b, ffdc79c, 09ffa61 |
| 3 Samples and checks | the four samples did not change | 96942c5 |

**What changed for each finding.** F-5.1: a part of an expression is a name only when it is a complete name, and each name goes into a pattern as literal text. F-5.2: `keepRow` needs a state that is exactly `Modified`, and no other state or `Remove` after it. F-5.3: `AsSpan` and `AsMemory` with arguments, and `ArraySegment`, take a part of a list. F-5.4: a constant with the name of a property gives a gap. F-5.5: T-42 to T-45.

**Notes.**
- An own input for F-5.2 gave one more wrong form, a state with a condition in its value. It is in T-43, red first.
- The first check of this gate did not confirm two claims. A text had `keepRow` when the hook kept only a related row, and a property of a base class was not known. It also found a slow scan: 60 loops with a typed variable needed 9.8 s, against 0.4 s at a3074a8. The second check found that a row in another shape, such as `Purge(e.Entity)`, was not seen. All are corrected, tests first → Deviation 4.
- Three expected texts of T-43 were corrected before the code: the text for a `case` and for a condition with `&&` has a `when` line and that is right; a variable with the entity has the usual text.
- T-42 got one more input, a pointer, because a mutant survived without it. This input was not seen red at first; the mutant shows that the test needs the code. The same holds for `Others` in T-43.
- T-41 failed one time in a run of all suites, because the computer was busy: one scan took more than its ten seconds. Alone it takes 2 s, the same as at 8c2a1df, and the next complete run passed.
- T-45 has a limit of 30 seconds, not 15, so that a slow build machine does not make it fail. The old code needs more than that.

| Check outside the repository | Result |
|---|---|
| the inputs of the fifth review, before and after | 17 errors became a gap or a text; each wrong text of F-5.2 and F-5.3 is a gap; no other text changed |
| the inputs of the first four reviews, run again | of about 1,170 rules no text changed; each input that gave a wrong text before is still right or a gap |
| T-23 with 12 other seeds: 826 texts compared with a run of the method | none wrong |
| a method with 120 loops with a typed variable | 3 s; more than 15 s before |
| a method with 800 conditional copies | 10.9 s at 8c2a1df, 12.8 s now, 9.3 s at a3074a8, on a busy computer |

<a id="retrospective-repair-6"></a>
### Retrospective repair 6

The review of iteration 6 found one defect of the severity HIGH → [retrospective-6](../phase-07-retrospective/retrospective-6.md): a method with `=>` and a lambda with statements stopped the scan. Decisions DD-49 to DD-51.

| Repair phase | Result | Commit |
|---|---|---|
| 1 Failing test | T-46, red for the right reason, four times | 7e4d960, 5e02563, d68899c, 15c4281, d577a83, 745260c |
| 2 Code | the path module; one sentence in `rule-dsl.md` | 993aa80, 0a1efac, 13c48e1, a8b037e, 072ed15 |
| 3 Samples and checks | the four samples did not change | 072ed15 |

**What changed for each finding.** F-6.1: a lambda that the text of a method cuts off ends where the text ends, and the rule has a gap. F-6.4: T-46 puts 32 forms of statements in 39 forms of a member, in both layers, and three forms of a validator.

**Notes.**
- T-46 found one more defect, a wrong text: with a `where` clause before the `=>`, the block of the lambda was read as the body of the method → DD-50. The six reviews did not find it.
- Two corrections of T-46 came before its last form. It first asked for the word "lambda" in each gap, but a cut-off method can also have the gap "The scanner cannot read all the statements"; it now asks for a gap. It had almost no rules in the behaviour layer; two statements with a call under a condition were added, and the test now asks for a least number of rules in each layer.
- The first check of this gate did not confirm one claim. The first correction for DD-50 looked for each `=>` before the block, so a constructor with `: base(o => o.Now)` lost its text. It also found a wrong text for a `delegate` block in a base call. Both are corrected, test first. The second check found a `#region` with a `;` or a bracket in its name, and asked what `depends on` says about a lambda → DD-51.
- T-46 used two kinds of type at first. Both gave the same rules, so it now uses one, and it needs 20 seconds and not 32.
- T-41 failed one time in a run of all suites, because the computer was busy: one scan took more than its ten seconds. Alone it passed three times, and the next complete run passed. The limit did not change.

| Check outside the repository | Result |
|---|---|
| 900 combinations of a kind of statement and a form of a member, with 8 kinds of type and with and without a next method, in both layers: 28,800 scans | 5,378 errors before, none now |
| a scan of a large codebase in both layers, read only | no error; 7 to 8 % slower than at a3074a8 |
| the inputs of the sixth review | F-6.1: each error became a gap |
| T-23 with 12 other seeds: 772 texts compared with a run of the method | none wrong |

<a id="retrospective-repair-7"></a>
### Retrospective repair 7

The Architect chose in the review round to correct F-7.1 to F-7.7 before the merge → [retrospective-7](../phase-07-retrospective/retrospective-7.md). These forms of C# gave a text that was not exact.

| Repair phase | Result | Commit |
|---|---|---|
| 1 Failing tests | T-47 to T-50, each red for the right reason; T-48 two more times | 9a389f3, 6b34f06, 9a8cf63 |
| 2 Code | the path module, the two scanners, the behaviour model, the writer, `rule-dsl.md` | df35876, 406ba79, 0fe6c99, 470c8dc |
| 3 Samples and checks | the four samples did not change | e218a13 |

**What changed for each finding.**
- F-7.1: `x = value ?? throw` gives a `require` only when the value is one name, call or index with its members.
- F-7.2: each call in a `catch` or a `finally` that can use a component and that the record does not hold gives a gap. `this._orders` counts as the component `_orders`.
- F-7.3, F-7.4 and F-7.6: the reader of the statements gives the end of a branch and the labels of a `switch`. A line such as `#region` changes nothing. The STE text and the record of a route become right too.
- F-7.5: a condition that is only `other` or `unknown` gives a gap.
- F-7.7: T-47 to T-50 have these inputs.

**Notes.**
- The expectations of T-47 to T-50 had four corrections before the code was complete: the form of a `when` with a block, an input with spaces that the scanner already recorded, a branch with only a `switch`, and the reason of the gap for a `case`. T-49 then also asks for one route for each chain, and reads the chains of the scanner, because one mutant survived.
- An own search found one more form of F-7.2: a delegate, `_undo.Invoke(1)`, in a handler. It can run a method of the project, so it now gives a gap.
- A logger with `this.` gave a gap that was not necessary. It now has a text.

| Check outside the repository | Result |
|---|---|
| 2,340 random chains of branches, each with and without braces, and with and without `#` lines | the same record each time; with the code of 9a389f3 more than half were different |
| 38 unusual values before `?? throw`, and 20 unusual calls in a handler, by hand | each text is right |
| a scan of a large codebase in the behaviour layer, read only | no error; the same time as at 9a389f3 |
| T-23 with 12 other seeds: 816 texts compared with a run of the method | none wrong |

<a id="retrospective-repair-8"></a>
### Retrospective repair 8

The Architect chose "Correct all five" (question R/7) → [retrospective-8](../phase-07-retrospective/retrospective-8.md).

| Repair phase | Result | Commit |
|---|---|---|
| 1 Failing tests | T-51 to T-54, each red for the right reason | a7a03ca |
| 2 Code | the path module, the scanner of the behaviour layer, `rule-dsl.md` | 57b9a11 |
| 1 and 2 again, after the check of this repair | more inputs in T-51 to T-53, red first; then the scanner | 83763f4, a12621d, a2ccada, c14181e |
| 1 and 2 again, after the second check | more inputs in T-51 and T-52, red first; then the scanner | cbc45dd, 0d55847 |
| 3 Samples and checks | the four samples did not change | 0d55847 |

**What changed for each finding.**
- F-8.1: in a branch and in a handler, a name of own code without a bracket counts as a call, also when a variable, a field, a property or `using static` holds it. So does a call of the result of a call or of an index, such as `undo.Pop()()`.
- F-8.2: a context, a row, a transaction of the context and more usual classes of .NET are no component. In a `try`, only the uses of a component count. The rules have their text again.
- F-8.3: each parameter of a lambda, and each name of a pair, a query or a pattern, counts as a variable with its own value.
- F-8.4: the type arguments of `new` stay in the fact, so a list of components is seen.
- F-8.5: the pattern for type arguments has a closed form of three levels. Its time no longer grows with each argument.
- F-8.7: T-51 to T-54 have these inputs.

**Notes.**
- The first form of the code for F-8.1 used patterns, and T-41 then took more than ten seconds. A walk over the tokens replaced it before the commit.
- The check of only this repair found that the first form of the code was wrong for a property that is a component, such as `_unit.Shipping`: the text did not show its call. It also found more forms of F-8.1, F-8.3 and F-8.4. All are corrected.
- The second check looked at that correction. It found that a type that is not in the codebase counted as harmless, for example a generic member of a base class. Now a property is a plain value only when its type is in a list. It also found new gaps for ordinary code; they are gone → [check of repair 8](../phase-07-retrospective/summary.md#check-of-repair-8).

| Check outside the repository | Result |
|---|---|
| random branches with an exact expected record, nine seeds | none wrong |
| processor time of the scan for long methods, before and after | at most 1.5 times as much |
| T-23 with 12 other seeds: 847 texts compared with a run of the method | none wrong |
| the inputs of both checks, compared with the code before repair 8 | no rule lost a right text; no text leaves out a call that the reference does not name |

<a id="deviations"></a>
## Deviations

### Deviation 1 — 2026-12-24

|     | Info |
| --- | --- |
| **Planned** | Item 4.1: `chained` on a guard marks an `else if`; a transition in such a branch gets a gap. |
| **Actual** | The scanners collect the full path to a statement, and the text states the full condition. Four helper functions moved from `scan_behaviour.py` to `scan_domain.py`, because both layers use them now. T-12 got more cases, and for one case it now asserts the exact text instead of a gap. |
| **Reason** | The marker covers one form only. A write after an early `return`, in a braceless `else`, in a loop or in a catch block would get a text without its condition, and that text would be wrong. |
| **Impact** | None on the remaining plan. `chained` stays in the record, as planned. |
| **Purpose preserved?** | Yes — the layers give the facts that the writer needs. |
| **Reach** | `local` — it applies DD-13 to more forms and adds no rule for later code |
| **Decision** | APPROVED (delegated) — it changes how, not what: the scenario "no wrong text" asks for the full condition or a gap, and more texts now have the full condition → [DD-17](../decisions.md#dd-17); fences [FR-17](../decisions.md#fr-17) to [FR-19](../decisions.md#fr-19) |

graduation-candidate: a marker for one form of code hides the other forms; collect the path to a statement and refuse what has no form.

### Deviation 2 — 2026-12-24

|     | Info |
| --- | --- |
| **Planned** | T-26 to T-30, for the findings of iteration 2 and the own checks of [DD-32](../decisions.md#dd-32). |
| **Actual** | Two searches with about 570 more inputs found more wrong texts. T-31 and T-32 are new tests in the plan, and the two layers got stricter facts. |
| **Reason** | The texts were wrong in ordinary code: a request model with the same property as an entity, a list with the name of a component, a branch with a hidden call. |
| **Impact** | More rules have a gap: a rule whose entity is known only from the name of the property has no text now. No sample changed. |
| **Purpose preserved?** | Yes — a text is true, or a sentence says why there is none. |
| **Reach** | `local` — it applies the pending ADR `conversion_never_guesses` and adds no rule for later code |
| **Decision** | APPROVED (delegated) — it changes how, not what → [DD-33](../decisions.md#dd-33); fences [FR-26](../decisions.md#fr-26) and [FR-27](../decisions.md#fr-27) |

graduation-candidate: a fact that is good enough for a record can be too weak for an exact text; keep how certain it is next to the fact.

### Deviation 3 — 2026-12-24

|     | Info |
| --- | --- |
| **Planned** | The file list of repair 3, without `scan_csharp.py` and `rule_model.py`. |
| **Actual** | `scan_csharp.py` keeps the white space of a text in an attribute and in a default value. A rule id shortens the white space of a value. The scanner splits arguments with type arguments as the language does. |
| **Reason** | A pattern in an attribute lost a space in the components layer, before the writer. With the correct value, an id got two spaces. `Make<int, string>(x)` was read as two arguments, so the next argument went to the wrong parameter. |
| **Impact** | `components.json` shows such a text with its own white space. No id and no sample changed. |
| **Purpose preserved?** | Yes — a text is true, or a sentence says why there is none. |
| **Reach** | `local` — it applies the pending ADR `conversion_never_guesses` and adds no rule for later code |
| **Decision** | APPROVED (delegated) — it changes how, not what → [DD-40](../decisions.md#dd-40); fences [FR-32](../decisions.md#fr-32) and [FR-33](../decisions.md#fr-33) |

graduation-candidate: a list of the forms that are not certain is never complete; list the forms that are certain, and refuse all others.

### Deviation 4 — 2026-12-25

|     | Info |
| --- | --- |
| **Planned** | The file list of repair 5, without `behaviour_model.py`, and T-42 to T-44. |
| **Actual** | `behaviour_model.py` gives the writer also the properties of the base classes of a request. T-45 is a new test. |
| **Reason** | A constant with the name of a property of a base class gave a wrong text. A method with many loops made the scan more than twenty times slower than before the feature. |
| **Impact** | No record key, id or sample changed. |
| **Purpose preserved?** | Yes — a text is true, or a sentence says why there is none. |
| **Reach** | `local` — it applies DD-46 and DD-47 and adds no rule for later code |
| **Decision** | APPROVED (delegated) — it changes how, not what → [DD-48](../decisions.md#dd-48); fences [FR-36](../decisions.md#fr-36) and [FR-37](../decisions.md#fr-37) |

### Deviation 5 — 2026-12-25

|     | Info |
| --- | --- |
| **Planned** | The file list of repair 6, without `rule-dsl.md`. |
| **Actual** | "What a text does not say" has one more sentence, about `depends on`. |
| **Reason** | The reference did not say that the comparison can be in a lambda that the operation only stores. |
| **Impact** | No text, record key, id or sample changed. |
| **Purpose preserved?** | Yes — the reference says more exactly what a text means. |
| **Reach** | `local` — it describes what the text already said |
| **Decision** | APPROVED (delegated) — it changes how, not what → [DD-51](../decisions.md#dd-51); fences [FR-38](../decisions.md#fr-38) and [FR-39](../decisions.md#fr-39) |

<a id="adrs-raised"></a>
## ADRs raised in this phase

None. The five deviations are local.

<a id="test-runs"></a>
## Test runs

| ID | Check | Result | Commit | Evidence |
|---|---|---|---|---|
| T-1 | red-first | red | 2f9bb67 | with `rule_model.py` of 3e91f9c, before the five kinds: assertion, the families have no `calculation` |
| T-2 | red-first | red | 2f9bb67 | `NotImplementedError` |
| T-3 | red-first | red | 2f9bb67 | `NotImplementedError` |
| T-4 | red-first | red | 2f9bb67 | `NotImplementedError` |
| T-5 | red-first | red | 2f9bb67 | `NotImplementedError` |
| T-6 | red-first | red | 2f9bb67 | `NotImplementedError` |
| T-7 | red-first | red | 2f9bb67 | `NotImplementedError` |
| T-8 | red-first | red | 2f9bb67 | `NotImplementedError` |
| T-9 | red-first | red | 2f9bb67 | `NotImplementedError` |
| T-10 | red-first | red | 2f9bb67 | `AssertionError: 0 != 1 : invariant:Order#764907a4` |
| T-11 | red-first | red | 2f9bb67 | `AssertionError: 0 != 1 : derive:OrderManager.Place->OrderAccess.Create.total` |
| T-12 | red-first | red | 2f9bb67 | `AssertionError: 0 != 1 : derive:OrderManager.Place->OrderAccess.Create.total` |
| T-13 | red-first | red | 2f9bb67 | `NotImplementedError` |
| T-14 | red-first | red | 2f9bb67 | `NotImplementedError` |
| T-15 | red-first | red | 2f9bb67 | `AssertionError: 'Simplified Technical English' not found in [] : invariant:Order#764907a4` |
| T-16 | red-first | red | 2f9bb67 | `AssertionError: 'Simplified Technical English' not found in [] : derive:OrderManager.Place->OrderAccess.Create.total` |
| T-17 | red-first | red | 2f9bb67 | `AssertionError: False is not true : invariant:Order#764907a4` |
| T-18 | red-first | red | 2f9bb67 | `AssertionError: None != '—'` |
| T-19 | red-first | red | 2f9bb67 | `AssertionError: 0 != 1 : invariant:Event@event_period_check` |
| T-20 | red-first | red | 2f9bb67 | `AssertionError: '\| integration \| 'failure' \|' not found in '---\ntype: Reference\nkind: rule-model\ndescription: The ` |
| T-1 | green | pass | 90e6e91 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-2 | green | pass | 90e6e91 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-3 | green | pass | 90e6e91 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-4 | green | pass | 90e6e91 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-5 | green | pass | 90e6e91 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-6 | green | pass | 90e6e91 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-7 | green | pass | 90e6e91 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-8 | green | pass | 90e6e91 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-9 | green | pass | 90e6e91 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-10 | green | pass | 90e6e91 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-11 | green | pass | 90e6e91 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-12 | green | pass | 90e6e91 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-13 | green | pass | 90e6e91 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-14 | green | pass | 90e6e91 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-15 | green | pass | 90e6e91 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-16 | green | pass | 90e6e91 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-17 | green | pass | 90e6e91 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-18 | green | pass | 90e6e91 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-19 | green | pass | 90e6e91 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-20 | green | pass | 90e6e91 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-1 | mutant | killed | 90e6e91 | a kind is missing |
| T-2 | mutant | killed | 90e6e91 | "can" and "cannot" change places |
| T-3 | mutant | killed | 90e6e91 | a range is accepted |
| T-4 | mutant | killed | 90e6e91 | `when` without a block is accepted everywhere |
| T-5 | mutant | killed | 90e6e91 | `HasValue` means "is missing" |
| T-6 | mutant | killed | 90e6e91 | an unknown method call is copied |
| T-7 | mutant | killed | 90e6e91 | MaxLength refuses a missing value |
| T-8 | mutant | killed | 90e6e91 | `unknown: skip` is turned around |
| T-9 | mutant | killed | 90e6e91 | each cast is ignored |
| T-10 | mutant | killed | 90e6e91 | the conditions around a write are lost |
| T-11 | mutant | killed | 90e6e91 | the conditions around a call are lost |
| T-12 | mutant | killed | 90e6e91 | an earlier branch is not negated |
| T-12 | mutant | killed | 90e6e91 | the filter of a catch is lost |
| T-12 | mutant | killed | 90e6e91 | two places with different details give one text |
| T-13 | mutant | killed | 90e6e91 | parentheses are lost and the own check is off |
| T-14 | mutant | killed | 90e6e91 | atomic is turned around |
| T-15 | mutant | killed | 90e6e91 | grouped defaults show no DSL |
| T-15 | mutant | killed | 90e6e91 | a gap shows no reason |
| T-16 | mutant | killed | 90e6e91 | the rule row has no DSL cell |
| T-17 | mutant | killed | 90e6e91 | the operation page has no DSL section |
| T-17 | mutant | killed | 90e6e91 | the entity page has no DSL block |
| T-18 | mutant | killed | 90e6e91 | an older model shows an empty cell |
| T-19 | mutant | killed | 90e6e91 | one stored rule has no DSL text |
| T-20 | mutant | killed | 90e6e91 | an example in the reference is wrong |
| T-21 | red-first | red | 76a01dc | `AssertionError: 'on O[16 chars]ons\nrequire order.Paid != 0 else throw Invali[120 chars]oved' != 'on O[16 chars]ons\nwhe` |
| T-22 | red-first | red | 76a01dc | `AssertionError: 'more than the record holds' not found in ''` |
| T-23 | red-first | red | 76a01dc | `AssertionError: True != False : {'a': False, 'b': False, 'c': False, 'd': False, 'k': 2}` |
| T-24 | red-first | red | 76a01dc | `AssertionError: Gap not raised : CURRENT_DATE` |
| T-25 | red-first | red | 76a01dc | `AssertionError: 0 != 4 : test_domain_for_dsl C:\exports\orders-7f3: ` |
| T-1 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-2 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-3 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-4 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-5 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-6 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-7 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-8 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-9 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-10 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-11 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-12 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-13 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-14 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-21 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-22 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-23 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-24 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-25 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-15 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-16 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-17 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-18 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-19 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-20 | green | pass | 760ea79 | `test_rule_dsl.py`, this test alone, exit 0 |
| T-21 | green | pass | 50dce51 | one more assertion (`Named`), this test alone, exit 0 |
| T-1 | mutant | killed | 760ea79 | a kind is missing |
| T-2 | mutant | killed | 760ea79 | "can" and "cannot" change places |
| T-3 | mutant | killed | 760ea79 | a range is accepted |
| T-4 | mutant | killed | 760ea79 | 'when' without a block is accepted everywhere |
| T-5 | mutant | killed | 760ea79 | 'HasValue' means "is missing" |
| T-6 | mutant | killed | 760ea79 | an unknown method call is copied |
| T-7 | mutant | killed | 760ea79 | MaxLength refuses a missing value |
| T-8 | mutant | killed | 760ea79 | 'unknown: skip' is turned around |
| T-9 | mutant | killed | 760ea79 | each cast is ignored |
| T-10 | mutant | killed | 760ea79 | the conditions around a write are lost |
| T-11 | mutant | killed | 760ea79 | the conditions around a call are lost |
| T-12 | mutant | killed | 760ea79 | an earlier branch is not negated |
| T-12 | mutant | killed | 760ea79 | the filter of a catch is lost |
| T-12 | mutant | killed | 760ea79 | two places with different details give one text |
| T-13 | mutant | killed | 760ea79 | parentheses are lost and the own check is off |
| T-14 | mutant | killed | 760ea79 | atomic is turned around |
| T-15 | mutant | killed | 760ea79 | grouped defaults show no DSL |
| T-15 | mutant | killed | 760ea79 | a gap shows no reason |
| T-16 | mutant | killed | 760ea79 | the rule row has no DSL cell |
| T-17 | mutant | killed | 760ea79 | the operation page has no DSL section |
| T-17 | mutant | killed | 760ea79 | the entity page has no DSL block |
| T-18 | mutant | killed | 760ea79 | an older model shows an empty cell |
| T-19 | mutant | killed | 760ea79 | one stored rule has no DSL text |
| T-20 | mutant | killed | 760ea79 | an example in the reference is wrong |
| T-3 | mutant | killed | 760ea79 | a condition may have two lines |
| T-6 | mutant | killed | 760ea79 | a cast before a minus is a subtraction |
| T-21 | mutant | killed | 760ea79 | the exits before a statement are lost |
| T-21 | mutant | killed | 760ea79 | a condition inside an expression is lost |
| T-21 | mutant | killed | 760ea79 | an exit with its own rule is stated two times |
| T-21 | mutant | killed | 760ea79 | a case takes the statements of the section before it |
| T-22 | mutant | killed | 760ea79 | a second catch has no reason |
| T-22 | mutant | killed | 760ea79 | a check in a block is certain |
| T-22 | mutant | killed | 760ea79 | the end of a catch block is always certain |
| T-22 | mutant | killed | 760ea79 | a derived argument has no conditions |
| T-23 | mutant | killed | 760ea79 | an earlier branch is not negated |
| T-21 | mutant | killed | 760ea79 | a break in an inner loop leaves the outer one |
| T-23 | mutant | killed | 760ea79 | a loop condition is lost |
| T-24 | mutant | killed | 760ea79 | a SQL function without parentheses is a column |
| T-24 | mutant | killed | 760ea79 | only the first definition counts |
| T-24 | mutant | killed | 760ea79 | a condition without an exception skips the method |
| T-21 | mutant | killed | 760ea79 | an exit of a lambda is stated by its reject rule |
| T-25 | mutant | killed | 760ea79 | the escaped form is not checked in the domain layer |
| T-25 | mutant | killed | 760ea79 | the escaped form is not checked in the behaviour layer |
| T-26 | red-first | red | 6f1a1df | AssertionError: 'calculates `price`' not found in '' : Times |
| T-27 | red-first | red | 6f1a1df | AssertionError: 'earlier `case`' not found in '' : Guarded |
| T-28 | red-first | red | 6f1a1df | AssertionError: 'ever[20 chars]\n require Rank >= 1 && Rank <= 9 else stop' != 'ever[20 chars]\n require Rank == null \|\| (Rank >= 1 && Rank <= 9) el |
| T-29 | red-first | red | 6f1a1df | AssertionError: 'on O[14 chars]tle\nrequire !(order.Paid > order.Total + 1) e[31 chars]tion' != 'on O[14 chars]tle\nwhen !force\nrequire !(order.Paid  |
| T-30 | red-first | red | 6f1a1df | AssertionError: 'own condition' not found in '' |
| T-23 | red-first | red | 6f1a1df | the new kinds of statement in the random methods: AssertionError: True != False : {'a': True, 'b': False, 'c': False, 'd': False, 'k': 1} |
| T-31 | red-first | red | 03d8d42 | `AssertionError: 'which entity' not found in ''`: a request gets the text of the entity |
| T-31 | red-first | red | 387ab3e | `AssertionError: 'own `HasValue`' not found in ''`: more inputs, on the code of d233d2f |
| T-32 | red-first | red | 387ab3e | `AssertionError: 'own `Any`' not found in ''`: more inputs, on the code of d233d2f |
| T-32 | red-first | red | 03d8d42 | `AssertionError: 'another call' not found in ''`: a branch with a call says `skip` |
| T-1 | green | pass | ea81632 | this test alone, exit 0 |
| T-2 | green | pass | ea81632 | this test alone, exit 0 |
| T-3 | green | pass | ea81632 | this test alone, exit 0 |
| T-4 | green | pass | ea81632 | this test alone, exit 0 |
| T-5 | green | pass | ea81632 | this test alone, exit 0 |
| T-6 | green | pass | ea81632 | this test alone, exit 0 |
| T-7 | green | pass | ea81632 | this test alone, exit 0 |
| T-8 | green | pass | ea81632 | this test alone, exit 0 |
| T-9 | green | pass | ea81632 | this test alone, exit 0 |
| T-10 | green | pass | ea81632 | this test alone, exit 0 |
| T-11 | green | pass | ea81632 | this test alone, exit 0 |
| T-12 | green | pass | ea81632 | this test alone, exit 0 |
| T-13 | green | pass | ea81632 | this test alone, exit 0 |
| T-14 | green | pass | ea81632 | this test alone, exit 0 |
| T-15 | green | pass | ea81632 | this test alone, exit 0 |
| T-16 | green | pass | ea81632 | this test alone, exit 0 |
| T-17 | green | pass | ea81632 | this test alone, exit 0 |
| T-18 | green | pass | ea81632 | this test alone, exit 0 |
| T-19 | green | pass | ea81632 | this test alone, exit 0 |
| T-20 | green | pass | ea81632 | this test alone, exit 0 |
| T-21 | green | pass | ea81632 | this test alone, exit 0 |
| T-22 | green | pass | ea81632 | this test alone, exit 0 |
| T-23 | green | pass | ea81632 | this test alone, exit 0 |
| T-24 | green | pass | ea81632 | this test alone, exit 0 |
| T-25 | green | pass | ea81632 | this test alone, exit 0 |
| T-26 | green | pass | ea81632 | this test alone, exit 0 |
| T-27 | green | pass | ea81632 | this test alone, exit 0 |
| T-28 | green | pass | ea81632 | this test alone, exit 0 |
| T-29 | green | pass | ea81632 | this test alone, exit 0 |
| T-30 | green | pass | ea81632 | this test alone, exit 0 |
| T-31 | green | pass | ea81632 | this test alone, exit 0 |
| T-32 | green | pass | ea81632 | this test alone, exit 0 |
| T-1 | mutant | killed | ea81632 | a kind is missing |
| T-2 | mutant | killed | ea81632 | "can" and "cannot" change places |
| T-3 | mutant | killed | ea81632 | a range is accepted |
| T-4 | mutant | killed | ea81632 | `when` without a block is accepted everywhere |
| T-5 | mutant | killed | ea81632 | `HasValue` means "is missing" |
| T-6 | mutant | killed | ea81632 | an unknown method call is copied |
| T-7 | mutant | killed | ea81632 | MaxLength refuses a missing value |
| T-8 | mutant | killed | ea81632 | `unknown: skip` is turned around |
| T-9 | mutant | killed | ea81632 | each cast is ignored |
| T-10 | mutant | killed | ea81632 | the conditions around a write are lost |
| T-11 | mutant | killed | ea81632 | the conditions around a call are lost |
| T-12 | mutant | killed | ea81632 | an earlier branch is not negated |
| T-12 | mutant | killed | ea81632 | the filter of a catch is lost |
| T-12 | mutant | killed | ea81632 | two places with different details give one text |
| T-13 | mutant | killed | ea81632 | parentheses are lost and the own check is off |
| T-14 | mutant | killed | ea81632 | atomic is turned around |
| T-15 | mutant | killed | ea81632 | grouped defaults show no DSL |
| T-15 | mutant | killed | ea81632 | a gap shows no reason |
| T-16 | mutant | killed | ea81632 | the rule row has no DSL cell |
| T-17 | mutant | killed | ea81632 | the operation page has no DSL section |
| T-17 | mutant | killed | ea81632 | the entity page has no DSL block |
| T-18 | mutant | killed | ea81632 | an older model shows an empty cell |
| T-19 | mutant | killed | ea81632 | one stored rule has no DSL text |
| T-20 | mutant | killed | ea81632 | an example in the reference is wrong |
| T-3 | mutant | killed | ea81632 | a condition may have two lines |
| T-6 | mutant | killed | ea81632 | a cast before a minus is a subtraction |
| T-21 | mutant | killed | ea81632 | the exits before a statement are lost |
| T-21 | mutant | killed | ea81632 | a condition inside an expression is lost |
| T-21 | mutant | killed | ea81632 | an exit with its own rule is stated two times |
| T-21 | mutant | killed | ea81632 | a case takes the statements of the section before it |
| T-22 | mutant | killed | ea81632 | a second catch has no reason |
| T-22 | mutant | killed | ea81632 | a check in a block is certain |
| T-22 | mutant | killed | ea81632 | the end of a catch block is always certain |
| T-22 | mutant | killed | ea81632 | a derived argument has no conditions |
| T-23 | mutant | killed | ea81632 | an earlier branch is not negated |
| T-21 | mutant | killed | ea81632 | a break in an inner loop leaves the outer one |
| T-23 | mutant | killed | ea81632 | a loop condition is lost |
| T-24 | mutant | killed | ea81632 | a SQL function without parentheses is a column |
| T-24 | mutant | killed | ea81632 | only the first definition counts |
| T-24 | mutant | killed | ea81632 | a condition without an exception skips the method |
| T-21 | mutant | killed | ea81632 | an exit of a lambda is stated by its reject rule |
| T-25 | mutant | killed | ea81632 | the escaped form is not checked in the domain layer |
| T-25 | mutant | killed | ea81632 | the escaped form is not checked in the behaviour layer |
| T-26 | mutant | killed | ea81632 | a calculation around a call is lost |
| T-26 | mutant | killed | ea81632 | two variables with one name are one |
| T-26 | mutant | killed | ea81632 | a change after the second call is lost |
| T-26 | mutant | killed | ea81632 | the first call has the conditions of the second |
| T-27 | mutant | killed | ea81632 | an earlier `case … when` is lost |
| T-27 | mutant | killed | ea81632 | each earlier `case … when` gives a gap |
| T-27 | mutant | killed | ea81632 | a lambda in a variable has a text |
| T-27 | mutant | killed | ea81632 | the body of a `do` is lost |
| T-27 | mutant | killed | ea81632 | FindAll is not a filter |
| T-28 | mutant | killed | ea81632 | the `?` of a type is lost |
| T-28 | mutant | killed | ea81632 | a constant P is the property |
| T-29 | mutant | killed | ea81632 | the exits before a check are lost |
| T-29 | mutant | killed | ea81632 | each event belongs to each state change |
| T-29 | mutant | killed | ea81632 | a later change before the event is lost |
| T-29 | mutant | killed | ea81632 | a change in a branch is certain |
| T-30 | mutant | killed | ea81632 | the condition around a configuration is lost |
| T-30 | mutant | killed | ea81632 | a check that is off is written as active |
| T-30 | mutant | killed | ea81632 | a comparison that is not read is lost |
| T-30 | mutant | killed | ea81632 | a `try` or a `throw` in a `try` is lost |
| T-30 | mutant | killed | ea81632 | an own method in a handler is lost |
| T-30 | mutant | killed | ea81632 | a tab is not escaped in the leak check |
| T-30 | mutant | killed | ea81632 | a caught `throw` leaves the method |
| T-29 | mutant | killed | ea81632 | a caught `throw` ends the operation |
| T-31 | mutant | killed | ea81632 | an uncertain object is certain |
| T-31 | mutant | killed | ea81632 | two variables with one name are one object |
| T-31 | mutant | killed | ea81632 | a query that goes to another entity keeps the first |
| T-31 | mutant | killed | ea81632 | each object with a DbSet name is a context |
| T-31 | mutant | killed | ea81632 | a hidden change before the event is lost |
| T-31 | mutant | killed | ea81632 | a pattern on the state is lost |
| T-31 | mutant | killed | ea81632 | a write after the save is before it |
| T-31 | mutant | killed | ea81632 | a new object is the saved row |
| T-31 | mutant | killed | ea81632 | a soft delete always keeps the row |
| T-31 | mutant | killed | ea81632 | an owned type is the entity |
| T-31 | mutant | killed | ea81632 | a default is calculated for each row |
| T-31 | mutant | killed | ea81632 | a check from parts is whole |
| T-31 | mutant | killed | ea81632 | a refused value is a state |
| T-31 | mutant | killed | ea81632 | a token that is off is on |
| T-31 | mutant | killed | ea81632 | a callback after a failure always runs |
| T-31 | mutant | killed | ea81632 | the name of a type is a value |
| T-31 | mutant | killed | ea81632 | a parameter keeps its value |
| T-31 | mutant | killed | ea81632 | an own HasValue is the one of .NET |
| T-31 | mutant | killed | ea81632 | a property blocks a method with its name |
| T-31 | mutant | killed | ea81632 | an own Any is the one of .NET in the domain layer |
| T-32 | mutant | killed | ea81632 | an own Any is the one of .NET |
| T-32 | mutant | killed | ea81632 | a name that is not of .NET is a library |
| T-32 | mutant | killed | ea81632 | a branch with an unknown call is `skip` |
| T-32 | mutant | killed | ea81632 | a hidden use of a component is lost |
| T-32 | mutant | killed | ea81632 | a component with two classes is lost |
| T-32 | mutant | killed | ea81632 | a variable of the method is the component |
| T-32 | mutant | killed | ea81632 | the first operation with the name has the parameter |
| T-32 | mutant | killed | ea81632 | a component is a list |
| T-32 | mutant | killed | ea81632 | the calls are in the order of the names |
| T-32 | mutant | killed | ea81632 | the name of a type is a branch |
| T-32 | mutant | killed | ea81632 | the `try` waits for each task |
| T-32 | mutant | killed | ea81632 | `Range` with whole numbers does not round |
| T-32 | mutant | killed | ea81632 | each pattern takes the whole text |
| T-32 | mutant | killed | ea81632 | a negative length is a limit |
| T-32 | mutant | killed | ea81632 | a validator reads the time for each request |
| T-32 | mutant | killed | ea81632 | a handler with an unknown component is complete |
| T-32 | mutant | killed | ea81632 | no parameter has the name of the parameter |
| T-32 | mutant | killed | ea81632 | an awaited task is not awaited |
| T-33 | red-first | red | ca3d5b7 | AssertionError: 'dsl_gap' not found in {'calls': ['CustomerAccess.Get'], 'condition': 'a', 'dsl': 'on OrderManager.Types\nwhen a\ncall CustomerAccess. |
| T-34 | red-first | red | ca3d5b7 | AssertionError: False is not true : Keep(b ? Make<int, string>() : new Pair<int, string>(Keep<int, string>((await _customers.Get(order.Id)))), 1) |
| T-35 | red-first | red | ca3d5b7 | AssertionError: 'on OrderAccess.Wide\nwhen code == "A B"\nset Invoice.StatusCode = "A B"' != 'on OrderAccess.Wide\nwhen code == "A B"\nset Invoice.Sta |
| T-36 | red-first | red | ca3d5b7 | AssertionError: 'can leave before' not found in '' : Each: on OrderAccess.Each |
| T-37 | red-first | red | ca3d5b7 | AssertionError: the scan with a long comment takes more than ten seconds |
| T-33 | red-first | red | 0ffb5a3 | `AssertionError: 'dsl_gap' not found`: an own method `Execute` that maybe does not run the lambda, on the code of df775a4 |
| T-35 | red-first | red | 821200f | `AssertionError: '…->A  B@OrderAccess.Wide' != '…->A B@OrderAccess.Wide'`: the id has the white space, on the code of 0307b19 |
| T-1 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-2 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-3 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-4 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-5 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-6 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-7 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-8 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-9 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-10 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-11 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-12 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-13 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-14 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-15 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-16 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-17 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-18 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-19 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-20 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-21 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-22 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-23 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-24 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-25 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-26 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-27 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-28 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-29 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-30 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-31 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-32 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-33 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-34 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-35 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-36 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-37 | green | pass | ef88ec2 | this test alone, exit 0 |
| T-1 | mutant | killed | ef88ec2 | a kind is missing |
| T-2 | mutant | killed | ef88ec2 | "can" and "cannot" change places |
| T-3 | mutant | killed | ef88ec2 | a range is accepted |
| T-4 | mutant | killed | ef88ec2 | `when` without a block is accepted everywhere |
| T-5 | mutant | killed | ef88ec2 | `HasValue` means "is missing" |
| T-6 | mutant | killed | ef88ec2 | an unknown method call is copied |
| T-7 | mutant | killed | ef88ec2 | MaxLength refuses a missing value |
| T-8 | mutant | killed | ef88ec2 | `unknown: skip` is turned around |
| T-9 | mutant | killed | ef88ec2 | each cast is ignored |
| T-10 | mutant | killed | ef88ec2 | the conditions around a write are lost |
| T-11 | mutant | killed | ef88ec2 | the conditions around a call are lost |
| T-12 | mutant | killed | ef88ec2 | an earlier branch is not negated |
| T-12 | mutant | killed | ef88ec2 | the filter of a catch is lost |
| T-12 | mutant | killed | ef88ec2 | two places with different details give one text |
| T-13 | mutant | killed | ef88ec2 | parentheses are lost and the own check is off |
| T-14 | mutant | killed | ef88ec2 | atomic is turned around |
| T-15 | mutant | killed | ef88ec2 | grouped defaults show no DSL |
| T-15 | mutant | killed | ef88ec2 | a gap shows no reason |
| T-16 | mutant | killed | ef88ec2 | the rule row has no DSL cell |
| T-17 | mutant | killed | ef88ec2 | the operation page has no DSL section |
| T-17 | mutant | killed | ef88ec2 | the entity page has no DSL block |
| T-18 | mutant | killed | ef88ec2 | an older model shows an empty cell |
| T-19 | mutant | killed | ef88ec2 | one stored rule has no DSL text |
| T-20 | mutant | killed | ef88ec2 | an example in the reference is wrong |
| T-3 | mutant | killed | ef88ec2 | a condition may have two lines |
| T-6 | mutant | killed | ef88ec2 | a cast before a minus is a subtraction |
| T-21 | mutant | killed | ef88ec2 | the exits before a statement are lost |
| T-21 | mutant | killed | ef88ec2 | a condition inside an expression is lost |
| T-21 | mutant | killed | ef88ec2 | an exit with its own rule is stated two times |
| T-21 | mutant | killed | ef88ec2 | a case takes the statements of the section before it |
| T-22 | mutant | killed | ef88ec2 | a second catch has no reason |
| T-22 | mutant | killed | ef88ec2 | a check in a block is certain |
| T-22 | mutant | killed | ef88ec2 | the end of a catch block is always certain |
| T-22 | mutant | killed | ef88ec2 | a derived argument has no conditions |
| T-23 | mutant | killed | ef88ec2 | an earlier branch is not negated |
| T-21 | mutant | killed | ef88ec2 | a break in an inner loop leaves the outer one |
| T-23 | mutant | killed | ef88ec2 | a loop condition is lost |
| T-24 | mutant | killed | ef88ec2 | a SQL function without parentheses is a column |
| T-24 | mutant | killed | ef88ec2 | only the first definition counts |
| T-24 | mutant | killed | ef88ec2 | a condition without an exception skips the method |
| T-21 | mutant | killed | ef88ec2 | an exit of a lambda is stated by its reject rule |
| T-25 | mutant | killed | ef88ec2 | the escaped form is not checked in the domain layer |
| T-25 | mutant | killed | ef88ec2 | the escaped form is not checked in the behaviour layer |
| T-26 | mutant | killed | ef88ec2 | a calculation around a call is lost |
| T-26 | mutant | killed | ef88ec2 | two variables with one name are one |
| T-26 | mutant | killed | ef88ec2 | a change after the second call is lost |
| T-26 | mutant | killed | ef88ec2 | the first call has the conditions of the second |
| T-27 | mutant | killed | ef88ec2 | an earlier `case … when` is lost |
| T-27 | mutant | killed | ef88ec2 | each earlier `case … when` gives a gap |
| T-27 | mutant | killed | ef88ec2 | a lambda in a variable has a text |
| T-27 | mutant | killed | ef88ec2 | the body of a `do` is lost |
| T-27 | mutant | killed | ef88ec2 | FindAll is not a filter |
| T-28 | mutant | killed | ef88ec2 | the `?` of a type is lost |
| T-28 | mutant | killed | ef88ec2 | a constant P is the property |
| T-29 | mutant | killed | ef88ec2 | the exits before a check are lost |
| T-29 | mutant | killed | ef88ec2 | each event belongs to each state change |
| T-29 | mutant | killed | ef88ec2 | a later change before the event is lost |
| T-29 | mutant | killed | ef88ec2 | a change in a branch is certain |
| T-30 | mutant | killed | ef88ec2 | the condition around a configuration is lost |
| T-30 | mutant | killed | ef88ec2 | a check that is off is written as active |
| T-30 | mutant | killed | ef88ec2 | a comparison that is not read is lost |
| T-30 | mutant | killed | ef88ec2 | a `try` or a `throw` in a `try` is lost |
| T-30 | mutant | killed | ef88ec2 | an own method in a handler is lost |
| T-30 | mutant | killed | ef88ec2 | a tab is not escaped in the leak check |
| T-30 | mutant | killed | ef88ec2 | a caught `throw` leaves the method |
| T-29 | mutant | killed | ef88ec2 | a caught `throw` ends the operation |
| T-31 | mutant | killed | ef88ec2 | an uncertain object is certain |
| T-31 | mutant | killed | ef88ec2 | two variables with one name are one object |
| T-31 | mutant | killed | ef88ec2 | a query that goes to another entity keeps the first |
| T-31 | mutant | killed | ef88ec2 | each object with a DbSet name is a context |
| T-31 | mutant | killed | ef88ec2 | a hidden change before the event is lost |
| T-31 | mutant | killed | ef88ec2 | a pattern on the state is lost |
| T-31 | mutant | killed | ef88ec2 | a write after the save is before it |
| T-31 | mutant | killed | ef88ec2 | a new object is the saved row |
| T-31 | mutant | killed | ef88ec2 | a soft delete always keeps the row |
| T-31 | mutant | killed | ef88ec2 | an owned type is the entity |
| T-31 | mutant | killed | ef88ec2 | a default is calculated for each row |
| T-31 | mutant | killed | ef88ec2 | a check from parts is whole |
| T-31 | mutant | killed | ef88ec2 | a refused value is a state |
| T-31 | mutant | killed | ef88ec2 | a token that is off is on |
| T-31 | mutant | killed | ef88ec2 | a callback after a failure always runs |
| T-31 | mutant | killed | ef88ec2 | the name of a type is a value |
| T-31 | mutant | killed | ef88ec2 | a parameter keeps its value |
| T-31 | mutant | killed | ef88ec2 | an own HasValue is the one of .NET |
| T-31 | mutant | killed | ef88ec2 | a property blocks a method with its name |
| T-31 | mutant | killed | ef88ec2 | an own Any is the one of .NET in the domain layer |
| T-32 | mutant | killed | ef88ec2 | an own Any is the one of .NET |
| T-32 | mutant | killed | ef88ec2 | a name that is not of .NET is a library |
| T-32 | mutant | killed | ef88ec2 | a branch with an unknown call is `skip` |
| T-32 | mutant | killed | ef88ec2 | a hidden use of a component is lost |
| T-32 | mutant | killed | ef88ec2 | a component with two classes is lost |
| T-32 | mutant | killed | ef88ec2 | a variable of the method is the component |
| T-32 | mutant | killed | ef88ec2 | the first operation with the name has the parameter |
| T-32 | mutant | killed | ef88ec2 | a component is a list |
| T-32 | mutant | killed | ef88ec2 | the calls are in the order of the names |
| T-32 | mutant | killed | ef88ec2 | the name of a type is a branch |
| T-32 | mutant | killed | ef88ec2 | the `try` waits for each task |
| T-32 | mutant | killed | ef88ec2 | `Range` with whole numbers does not round |
| T-32 | mutant | killed | ef88ec2 | each pattern takes the whole text |
| T-32 | mutant | killed | ef88ec2 | a negative length is a limit |
| T-32 | mutant | killed | ef88ec2 | a validator reads the time for each request |
| T-32 | mutant | killed | ef88ec2 | a handler with an unknown component is complete |
| T-32 | mutant | killed | ef88ec2 | no parameter has the name of the parameter |
| T-32 | mutant | killed | ef88ec2 | an awaited task is not awaited |
| T-33 | mutant | killed | ef88ec2 | each comma ends a condition |
| T-33 | mutant | killed | ef88ec2 | a comma in type arguments ends a condition |
| T-33 | mutant | killed | ef88ec2 | a comma in a query ends a condition |
| T-33 | mutant | killed | ef88ec2 | a comma in type arguments ends an argument |
| T-33 | mutant | killed | ef88ec2 | each `<` opens type arguments |
| T-33 | mutant | killed | ef88ec2 | a query with a type is no query |
| T-33 | mutant | killed | ef88ec2 | an own method always runs its lambda |
| T-34 | mutant | killed | ef88ec2 | each comma ends a condition |
| T-33 | mutant | killed | ef88ec2 | no comma ends a condition |
| T-35 | mutant | killed | ef88ec2 | white space in a text becomes one space |
| T-35 | mutant | killed | ef88ec2 | two lines of a text are one line |
| T-35 | mutant | killed | ef88ec2 | the domain check needs the same white space |
| T-35 | mutant | killed | ef88ec2 | the behaviour check needs the same white space |
| T-35 | mutant | killed | ef88ec2 | a pattern in an attribute has one space |
| T-35 | mutant | killed | ef88ec2 | an id has the white space of a value |
| T-36 | mutant | killed | ef88ec2 | a throw in a head does not leave |
| T-36 | mutant | killed | ef88ec2 | `Throw()` does not leave |
| T-33 | mutant | killed | ef88ec2 | each lambda always runs |
| T-36 | mutant | killed | ef88ec2 | `Now` in a validator is the time of the request |
| T-36 | mutant | killed | ef88ec2 | an unknown call beside a known call is lost |
| T-36 | mutant | killed | ef88ec2 | an own method beside a known call is lost |
| T-36 | mutant | killed | ef88ec2 | a call on the result of a component is known |
| T-37 | mutant | killed | ef88ec2 | a long comment is read again and again |
| T-23 | red-first | red | 1066f98 | AssertionError: True != False : {'a': True, 'b': False, 'c': True, 'd': False, 'k': 0} (the tests of this commit on the code of a9b539a) |
| T-38 | red-first | red | 1066f98 | AssertionError: 'list' not found in '' : OrderAccess.Var: on OrderAccess.Var (the tests of this commit on the code of a9b539a) |
| T-39 | red-first | red | 1066f98 | AssertionError: ['on Order.save\nset Order.Paid = 1'] is not false : Var (the tests of this commit on the code of a9b539a) |
| T-40 | red-first | red | 1066f98 | AssertionError: 'can leave before' not found in '' : Each: on OrderAccess.Each (the tests of this commit on the code of a9b539a) |
| T-41 | red-first | red | 1066f98 | AssertionError: the scan of Access/OrderAccess.cs with long breaks takes more than ten seconds (the tests of this commit on the code of a9b539a) |
| T-38 | red-first | red | 0744081 | `'list' not found in ''`: `Grown`, `Step` and `Ref`, on the code of 1066f98 |
| T-39 | red-first | red | 0ff272f | `['on Order.save…'] is not false`: `Break`, `Return`, `Context`, `Helper` and `ContextVar`, on the code of 699a77a |
| T-39 | red-first | red | df2a252 | the same assertion: `Caught` and `Second`, on the code of c2bfb94 |
| T-39 | red-first | red | 9008491 | `Given` has the text `on Order.save`, on the code of 56aa9d2 |
| T-1 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-2 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-3 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-4 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-5 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-6 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-7 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-8 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-9 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-10 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-11 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-12 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-13 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-14 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-15 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-16 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-17 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-18 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-19 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-20 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-21 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-22 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-23 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-24 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-25 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-26 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-27 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-28 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-29 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-30 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-31 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-32 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-33 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-34 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-35 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-36 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-37 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-38 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-39 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-40 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-41 | green | pass | 8c2a1df | this test alone, exit 0 |
| T-1 | mutant | killed | 8c2a1df | a kind is missing |
| T-2 | mutant | killed | 8c2a1df | "can" and "cannot" change places |
| T-3 | mutant | killed | 8c2a1df | a range is accepted |
| T-4 | mutant | killed | 8c2a1df | `when` without a block is accepted everywhere |
| T-5 | mutant | killed | 8c2a1df | `HasValue` means "is missing" |
| T-6 | mutant | killed | 8c2a1df | an unknown method call is copied |
| T-7 | mutant | killed | 8c2a1df | MaxLength refuses a missing value |
| T-8 | mutant | killed | 8c2a1df | `unknown: skip` is turned around |
| T-9 | mutant | killed | 8c2a1df | each cast is ignored |
| T-10 | mutant | killed | 8c2a1df | the conditions around a write are lost |
| T-11 | mutant | killed | 8c2a1df | the conditions around a call are lost |
| T-12 | mutant | killed | 8c2a1df | an earlier branch is not negated |
| T-12 | mutant | killed | 8c2a1df | the filter of a catch is lost |
| T-12 | mutant | killed | 8c2a1df | two places with different details give one text |
| T-13 | mutant | killed | 8c2a1df | parentheses are lost and the own check is off |
| T-14 | mutant | killed | 8c2a1df | atomic is turned around |
| T-15 | mutant | killed | 8c2a1df | grouped defaults show no DSL |
| T-15 | mutant | killed | 8c2a1df | a gap shows no reason |
| T-16 | mutant | killed | 8c2a1df | the rule row has no DSL cell |
| T-17 | mutant | killed | 8c2a1df | the operation page has no DSL section |
| T-17 | mutant | killed | 8c2a1df | the entity page has no DSL block |
| T-18 | mutant | killed | 8c2a1df | an older model shows an empty cell |
| T-19 | mutant | killed | 8c2a1df | one stored rule has no DSL text |
| T-20 | mutant | killed | 8c2a1df | an example in the reference is wrong |
| T-3 | mutant | killed | 8c2a1df | a condition may have two lines |
| T-6 | mutant | killed | 8c2a1df | a cast before a minus is a subtraction |
| T-21 | mutant | killed | 8c2a1df | the exits before a statement are lost |
| T-21 | mutant | killed | 8c2a1df | a condition inside an expression is lost |
| T-21 | mutant | killed | 8c2a1df | an exit with its own rule is stated two times |
| T-21 | mutant | killed | 8c2a1df | a case takes the statements of the section before it |
| T-22 | mutant | killed | 8c2a1df | a second catch has no reason |
| T-22 | mutant | killed | 8c2a1df | a check in a block is certain |
| T-22 | mutant | killed | 8c2a1df | the end of a catch block is always certain |
| T-22 | mutant | killed | 8c2a1df | a derived argument has no conditions |
| T-23 | mutant | killed | 8c2a1df | an earlier branch is not negated |
| T-21 | mutant | killed | 8c2a1df | a break in an inner loop leaves the outer one |
| T-23 | mutant | killed | 8c2a1df | a loop condition is lost |
| T-24 | mutant | killed | 8c2a1df | a SQL function without parentheses is a column |
| T-24 | mutant | killed | 8c2a1df | only the first definition counts |
| T-24 | mutant | killed | 8c2a1df | a condition without an exception skips the method |
| T-21 | mutant | killed | 8c2a1df | an exit of a lambda is stated by its reject rule |
| T-25 | mutant | killed | 8c2a1df | the escaped form is not checked in the domain layer |
| T-25 | mutant | killed | 8c2a1df | the escaped form is not checked in the behaviour layer |
| T-26 | mutant | killed | 8c2a1df | a calculation around a call is lost |
| T-26 | mutant | killed | 8c2a1df | two variables with one name are one |
| T-26 | mutant | killed | 8c2a1df | a change after the second call is lost |
| T-26 | mutant | killed | 8c2a1df | the first call has the conditions of the second |
| T-27 | mutant | killed | 8c2a1df | an earlier `case … when` is lost |
| T-27 | mutant | killed | 8c2a1df | each earlier `case … when` gives a gap |
| T-27 | mutant | killed | 8c2a1df | a lambda in a variable has a text |
| T-27 | mutant | killed | 8c2a1df | the body of a `do` is lost |
| T-27 | mutant | killed | 8c2a1df | FindAll is not a filter |
| T-28 | mutant | killed | 8c2a1df | the `?` of a type is lost |
| T-28 | mutant | killed | 8c2a1df | a constant P is the property |
| T-29 | mutant | killed | 8c2a1df | the exits before a check are lost |
| T-29 | mutant | killed | 8c2a1df | each event belongs to each state change |
| T-29 | mutant | killed | 8c2a1df | a later change before the event is lost |
| T-29 | mutant | killed | 8c2a1df | a change in a branch is certain |
| T-30 | mutant | killed | 8c2a1df | the condition around a configuration is lost |
| T-30 | mutant | killed | 8c2a1df | a check that is off is written as active |
| T-30 | mutant | killed | 8c2a1df | a comparison that is not read is lost |
| T-30 | mutant | killed | 8c2a1df | a `try` or a `throw` in a `try` is lost |
| T-30 | mutant | killed | 8c2a1df | an own method in a handler is lost |
| T-30 | mutant | killed | 8c2a1df | a tab is not escaped in the leak check |
| T-30 | mutant | killed | 8c2a1df | a caught `throw` leaves the method |
| T-29 | mutant | killed | 8c2a1df | a caught `throw` ends the operation |
| T-31 | mutant | killed | 8c2a1df | an uncertain object is certain |
| T-31 | mutant | killed | 8c2a1df | two variables with one name are one object |
| T-31 | mutant | killed | 8c2a1df | a query that goes to another entity keeps the first |
| T-31 | mutant | killed | 8c2a1df | each object with a DbSet name is a context |
| T-31 | mutant | killed | 8c2a1df | a hidden change before the event is lost |
| T-31 | mutant | killed | 8c2a1df | a pattern on the state is lost |
| T-31 | mutant | killed | 8c2a1df | a write after the save is before it |
| T-31 | mutant | killed | 8c2a1df | a new object is the saved row |
| T-31 | mutant | killed | 8c2a1df | a soft delete always keeps the row |
| T-31 | mutant | killed | 8c2a1df | an owned type is the entity |
| T-31 | mutant | killed | 8c2a1df | a default is calculated for each row |
| T-31 | mutant | killed | 8c2a1df | a check from parts is whole |
| T-31 | mutant | killed | 8c2a1df | a refused value is a state |
| T-31 | mutant | killed | 8c2a1df | a token that is off is on |
| T-31 | mutant | killed | 8c2a1df | a callback after a failure always runs |
| T-31 | mutant | killed | 8c2a1df | the name of a type is a value |
| T-31 | mutant | killed | 8c2a1df | a parameter keeps its value |
| T-31 | mutant | killed | 8c2a1df | an own HasValue is the one of .NET |
| T-31 | mutant | killed | 8c2a1df | a property blocks a method with its name |
| T-31 | mutant | killed | 8c2a1df | an own Any is the one of .NET in the domain layer |
| T-32 | mutant | killed | 8c2a1df | an own Any is the one of .NET |
| T-32 | mutant | killed | 8c2a1df | a name that is not of .NET is a library |
| T-32 | mutant | killed | 8c2a1df | a branch with an unknown call is `skip` |
| T-32 | mutant | killed | 8c2a1df | a hidden use of a component is lost |
| T-32 | mutant | killed | 8c2a1df | a component with two classes is lost |
| T-32 | mutant | killed | 8c2a1df | a variable of the method is the component |
| T-32 | mutant | killed | 8c2a1df | the first operation with the name has the parameter |
| T-32 | mutant | killed | 8c2a1df | a component is a list |
| T-32 | mutant | killed | 8c2a1df | the calls are in the order of the names |
| T-32 | mutant | killed | 8c2a1df | the name of a type is a branch |
| T-32 | mutant | killed | 8c2a1df | the `try` waits for each task |
| T-32 | mutant | killed | 8c2a1df | `Range` with whole numbers does not round |
| T-32 | mutant | killed | 8c2a1df | each pattern takes the whole text |
| T-32 | mutant | killed | 8c2a1df | a negative length is a limit |
| T-32 | mutant | killed | 8c2a1df | a validator reads the time for each request |
| T-32 | mutant | killed | 8c2a1df | a handler with an unknown component is complete |
| T-32 | mutant | killed | 8c2a1df | no parameter has the name of the parameter |
| T-32 | mutant | killed | 8c2a1df | an awaited task is not awaited |
| T-33 | mutant | killed | 8c2a1df | each comma ends a condition |
| T-33 | mutant | killed | 8c2a1df | a comma in type arguments ends a condition |
| T-33 | mutant | killed | 8c2a1df | a comma in a query ends a condition |
| T-33 | mutant | killed | 8c2a1df | a comma in type arguments ends an argument |
| T-33 | mutant | killed | 8c2a1df | each `<` opens type arguments |
| T-33 | mutant | killed | 8c2a1df | a query with a type is no query |
| T-33 | mutant | killed | 8c2a1df | an own method always runs its lambda |
| T-34 | mutant | killed | 8c2a1df | each comma ends a condition |
| T-33 | mutant | killed | 8c2a1df | no comma ends a condition |
| T-35 | mutant | killed | 8c2a1df | white space in a text becomes one space |
| T-35 | mutant | killed | 8c2a1df | two lines of a text are one line |
| T-35 | mutant | killed | 8c2a1df | the domain check needs the same white space |
| T-35 | mutant | killed | 8c2a1df | the behaviour check needs the same white space |
| T-35 | mutant | killed | 8c2a1df | a pattern in an attribute has one space |
| T-35 | mutant | killed | 8c2a1df | an id has the white space of a value |
| T-36 | mutant | killed | 8c2a1df | a throw in a head does not leave |
| T-36 | mutant | killed | 8c2a1df | `Throw()` does not leave |
| T-33 | mutant | killed | 8c2a1df | each lambda always runs |
| T-36 | mutant | killed | 8c2a1df | `Now` in a validator is the time of the request |
| T-36 | mutant | killed | 8c2a1df | an unknown call beside a known call is lost |
| T-36 | mutant | killed | 8c2a1df | an own method beside a known call is lost |
| T-36 | mutant | killed | 8c2a1df | a call on the result of a component is known |
| T-37 | mutant | killed | 8c2a1df | a long comment is read again and again |
| T-38 | mutant | killed | 8c2a1df | a list in a variable has no condition |
| T-38 | mutant | killed | 8c2a1df | a call that adds or removes items is not seen |
| T-38 | mutant | killed | 8c2a1df | a second name for a list is not seen |
| T-38 | mutant | killed | 8c2a1df | a second value is not seen |
| T-38 | mutant | killed | 8c2a1df | a list from a pattern has no condition |
| T-38 | mutant | killed | 8c2a1df | a `for` always takes each item |
| T-38 | mutant | killed | 8c2a1df | `SelectMany` keeps each item |
| T-38 | mutant | killed | 8c2a1df | `OrderBy` drops items |
| T-38 | mutant | killed | 8c2a1df | a change after the loop counts |
| T-38 | mutant | killed | 8c2a1df | the list of a lambda has no condition |
| T-38 | mutant | killed | 8c2a1df | an index gives a whole list |
| T-38 | mutant | killed | 8c2a1df | an empty list instead of null is a choice |
| T-39 | mutant | killed | 8c2a1df | each write in a save hook is for every row |
| T-39 | mutant | killed | 8c2a1df | no write in a save hook is for every row |
| T-39 | mutant | killed | 8c2a1df | a list in a variable is not every row |
| T-40 | mutant | killed | 8c2a1df | a throw in a lambda does not leave |
| T-23 | mutant | killed | 8c2a1df | a throw in a lambda does not leave |
| T-23 | mutant | killed | 8c2a1df | a list in a variable has no condition |
| T-41 | mutant | killed | 8c2a1df | a name has white space at two places |
| T-41 | mutant | killed | 8c2a1df | a comment fills the window |
| T-38 | mutant | killed | 8c2a1df | a counter that a condition changes is not seen |
| T-38 | mutant | killed | 8c2a1df | a `ref` argument is not seen |
| T-38 | mutant | killed | 8c2a1df | a choice in the step is not seen |
| T-39 | mutant | killed | 8c2a1df | a loop that stops takes every row |
| T-39 | mutant | killed | 8c2a1df | each context is the one of the save |
| T-39 | mutant | killed | 8c2a1df | a `catch` in the hook takes no exception |
| T-39 | mutant | killed | 8c2a1df | a context has one value |
| T-38 | red-first | red | d7d0f64 | AssertionError: 'list' not found in '' : OrderAccess.Span: on OrderAccess.Span (the tests of this commit, before the code) |
| T-42 | red-first | red | d7d0f64 | re.PatternError: unterminated character set at position 15 (the tests of this commit, before the code) |
| T-43 | red-first | red | d7d0f64 | AssertionError: 'always stays in the table' not found in '' : Again: on Order.delete (the tests of this commit, before the code) |
| T-44 | red-first | red | d7d0f64 | AssertionError: 'dsl' unexpectedly found in {'checks': ['RuleFor(x => x.Items).LessThanOrEqualTo(MaxItems)'], 'dsl': 'every PlaceOrderRequest:\n requi (the tests of this commit, before the code) |
| T-38 | red-first | red | 21e88e0 | `'list' not found in ''`: `NewSpan` and `Read`, on the code of 69c519b |
| T-43 | red-first | red | 21e88e0 | `'always stays in the table' not found in ''`: `Pair`, `Related`, `Lines`, `Helper`, `Reload` and `Sql`, on the code of 69c519b |
| T-43 | red-first | red | 59948d6 | the same assertion: `Inner`, `Tried`, `Bits`, `Typed` and `Bulk` |
| T-43 | red-first | red | eea8f91 | the same assertion: `OfEntity`, `OfVar`, `Sure`, `Label`, `ByRef`, `Items`, `Copy`, `Own`, `Moved` and `Nested`, on the code of ffdc79c |
| T-44 | red-first | red | 21e88e0 | `'dsl' unexpectedly found`: a property of a base class, `-MaxItems`, `(MaxItems)` and `Limits.MaxItems`, on the code of 69c519b |
| T-45 | red-first | red | 21e88e0 | the scan of a method with 120 loops takes more than 15 seconds, on the code of 69c519b |
| T-1 | green | pass | 96942c5 | this test alone, exit 0 |
| T-2 | green | pass | 96942c5 | this test alone, exit 0 |
| T-3 | green | pass | 96942c5 | this test alone, exit 0 |
| T-4 | green | pass | 96942c5 | this test alone, exit 0 |
| T-5 | green | pass | 96942c5 | this test alone, exit 0 |
| T-6 | green | pass | 96942c5 | this test alone, exit 0 |
| T-7 | green | pass | 96942c5 | this test alone, exit 0 |
| T-8 | green | pass | 96942c5 | this test alone, exit 0 |
| T-9 | green | pass | 96942c5 | this test alone, exit 0 |
| T-10 | green | pass | 96942c5 | this test alone, exit 0 |
| T-11 | green | pass | 96942c5 | this test alone, exit 0 |
| T-12 | green | pass | 96942c5 | this test alone, exit 0 |
| T-13 | green | pass | 96942c5 | this test alone, exit 0 |
| T-14 | green | pass | 96942c5 | this test alone, exit 0 |
| T-15 | green | pass | 96942c5 | this test alone, exit 0 |
| T-16 | green | pass | 96942c5 | this test alone, exit 0 |
| T-17 | green | pass | 96942c5 | this test alone, exit 0 |
| T-18 | green | pass | 96942c5 | this test alone, exit 0 |
| T-19 | green | pass | 96942c5 | this test alone, exit 0 |
| T-20 | green | pass | 96942c5 | this test alone, exit 0 |
| T-21 | green | pass | 96942c5 | this test alone, exit 0 |
| T-22 | green | pass | 96942c5 | this test alone, exit 0 |
| T-23 | green | pass | 96942c5 | this test alone, exit 0 |
| T-24 | green | pass | 96942c5 | this test alone, exit 0 |
| T-25 | green | pass | 96942c5 | this test alone, exit 0 |
| T-26 | green | pass | 96942c5 | this test alone, exit 0 |
| T-27 | green | pass | 96942c5 | this test alone, exit 0 |
| T-28 | green | pass | 96942c5 | this test alone, exit 0 |
| T-29 | green | pass | 96942c5 | this test alone, exit 0 |
| T-30 | green | pass | 96942c5 | this test alone, exit 0 |
| T-31 | green | pass | 96942c5 | this test alone, exit 0 |
| T-32 | green | pass | 96942c5 | this test alone, exit 0 |
| T-33 | green | pass | 96942c5 | this test alone, exit 0 |
| T-34 | green | pass | 96942c5 | this test alone, exit 0 |
| T-35 | green | pass | 96942c5 | this test alone, exit 0 |
| T-36 | green | pass | 96942c5 | this test alone, exit 0 |
| T-37 | green | pass | 96942c5 | this test alone, exit 0 |
| T-38 | green | pass | 96942c5 | this test alone, exit 0 |
| T-39 | green | pass | 96942c5 | this test alone, exit 0 |
| T-40 | green | pass | 96942c5 | this test alone, exit 0 |
| T-41 | green | pass | 96942c5 | this test alone, exit 0 |
| T-42 | green | pass | 96942c5 | this test alone, exit 0 |
| T-43 | green | pass | 96942c5 | this test alone, exit 0 |
| T-44 | green | pass | 96942c5 | this test alone, exit 0 |
| T-45 | green | pass | 96942c5 | this test alone, exit 0 |
| T-1 | mutant | killed | 96942c5 | a kind is missing |
| T-2 | mutant | killed | 96942c5 | "can" and "cannot" change places |
| T-3 | mutant | killed | 96942c5 | a range is accepted |
| T-4 | mutant | killed | 96942c5 | `when` without a block is accepted everywhere |
| T-5 | mutant | killed | 96942c5 | `HasValue` means "is missing" |
| T-6 | mutant | killed | 96942c5 | an unknown method call is copied |
| T-7 | mutant | killed | 96942c5 | MaxLength refuses a missing value |
| T-8 | mutant | killed | 96942c5 | `unknown: skip` is turned around |
| T-9 | mutant | killed | 96942c5 | each cast is ignored |
| T-10 | mutant | killed | 96942c5 | the conditions around a write are lost |
| T-11 | mutant | killed | 96942c5 | the conditions around a call are lost |
| T-12 | mutant | killed | 96942c5 | an earlier branch is not negated |
| T-12 | mutant | killed | 96942c5 | the filter of a catch is lost |
| T-12 | mutant | killed | 96942c5 | two places with different details give one text |
| T-13 | mutant | killed | 96942c5 | parentheses are lost and the own check is off |
| T-14 | mutant | killed | 96942c5 | atomic is turned around |
| T-15 | mutant | killed | 96942c5 | grouped defaults show no DSL |
| T-15 | mutant | killed | 96942c5 | a gap shows no reason |
| T-16 | mutant | killed | 96942c5 | the rule row has no DSL cell |
| T-17 | mutant | killed | 96942c5 | the operation page has no DSL section |
| T-17 | mutant | killed | 96942c5 | the entity page has no DSL block |
| T-18 | mutant | killed | 96942c5 | an older model shows an empty cell |
| T-19 | mutant | killed | 96942c5 | one stored rule has no DSL text |
| T-20 | mutant | killed | 96942c5 | an example in the reference is wrong |
| T-3 | mutant | killed | 96942c5 | a condition may have two lines |
| T-6 | mutant | killed | 96942c5 | a cast before a minus is a subtraction |
| T-21 | mutant | killed | 96942c5 | the exits before a statement are lost |
| T-21 | mutant | killed | 96942c5 | a condition inside an expression is lost |
| T-21 | mutant | killed | 96942c5 | an exit with its own rule is stated two times |
| T-21 | mutant | killed | 96942c5 | a case takes the statements of the section before it |
| T-22 | mutant | killed | 96942c5 | a second catch has no reason |
| T-22 | mutant | killed | 96942c5 | a check in a block is certain |
| T-22 | mutant | killed | 96942c5 | the end of a catch block is always certain |
| T-22 | mutant | killed | 96942c5 | a derived argument has no conditions |
| T-23 | mutant | killed | 96942c5 | an earlier branch is not negated |
| T-21 | mutant | killed | 96942c5 | a break in an inner loop leaves the outer one |
| T-23 | mutant | killed | 96942c5 | a loop condition is lost |
| T-24 | mutant | killed | 96942c5 | a SQL function without parentheses is a column |
| T-24 | mutant | killed | 96942c5 | only the first definition counts |
| T-24 | mutant | killed | 96942c5 | a condition without an exception skips the method |
| T-21 | mutant | killed | 96942c5 | an exit of a lambda is stated by its reject rule |
| T-25 | mutant | killed | 96942c5 | the escaped form is not checked in the domain layer |
| T-25 | mutant | killed | 96942c5 | the escaped form is not checked in the behaviour layer |
| T-26 | mutant | killed | 96942c5 | a calculation around a call is lost |
| T-26 | mutant | killed | 96942c5 | two variables with one name are one |
| T-26 | mutant | killed | 96942c5 | a change after the second call is lost |
| T-26 | mutant | killed | 96942c5 | the first call has the conditions of the second |
| T-27 | mutant | killed | 96942c5 | an earlier `case … when` is lost |
| T-27 | mutant | killed | 96942c5 | each earlier `case … when` gives a gap |
| T-27 | mutant | killed | 96942c5 | a lambda in a variable has a text |
| T-27 | mutant | killed | 96942c5 | the body of a `do` is lost |
| T-27 | mutant | killed | 96942c5 | FindAll is not a filter |
| T-28 | mutant | killed | 96942c5 | the `?` of a type is lost |
| T-28 | mutant | killed | 96942c5 | a constant P is the property |
| T-29 | mutant | killed | 96942c5 | the exits before a check are lost |
| T-29 | mutant | killed | 96942c5 | each event belongs to each state change |
| T-29 | mutant | killed | 96942c5 | a later change before the event is lost |
| T-29 | mutant | killed | 96942c5 | a change in a branch is certain |
| T-30 | mutant | killed | 96942c5 | the condition around a configuration is lost |
| T-30 | mutant | killed | 96942c5 | a check that is off is written as active |
| T-30 | mutant | killed | 96942c5 | a comparison that is not read is lost |
| T-30 | mutant | killed | 96942c5 | a `try` or a `throw` in a `try` is lost |
| T-30 | mutant | killed | 96942c5 | an own method in a handler is lost |
| T-30 | mutant | killed | 96942c5 | a tab is not escaped in the leak check |
| T-30 | mutant | killed | 96942c5 | a caught `throw` leaves the method |
| T-29 | mutant | killed | 96942c5 | a caught `throw` ends the operation |
| T-31 | mutant | killed | 96942c5 | an uncertain object is certain |
| T-31 | mutant | killed | 96942c5 | two variables with one name are one object |
| T-31 | mutant | killed | 96942c5 | a query that goes to another entity keeps the first |
| T-31 | mutant | killed | 96942c5 | each object with a DbSet name is a context |
| T-31 | mutant | killed | 96942c5 | a hidden change before the event is lost |
| T-31 | mutant | killed | 96942c5 | a pattern on the state is lost |
| T-31 | mutant | killed | 96942c5 | a write after the save is before it |
| T-31 | mutant | killed | 96942c5 | a new object is the saved row |
| T-31 | mutant | killed | 96942c5 | a soft delete always keeps the row |
| T-31 | mutant | killed | 96942c5 | an owned type is the entity |
| T-31 | mutant | killed | 96942c5 | a default is calculated for each row |
| T-31 | mutant | killed | 96942c5 | a check from parts is whole |
| T-31 | mutant | killed | 96942c5 | a refused value is a state |
| T-31 | mutant | killed | 96942c5 | a token that is off is on |
| T-31 | mutant | killed | 96942c5 | a callback after a failure always runs |
| T-31 | mutant | killed | 96942c5 | the name of a type is a value |
| T-31 | mutant | killed | 96942c5 | a parameter keeps its value |
| T-31 | mutant | killed | 96942c5 | an own HasValue is the one of .NET |
| T-31 | mutant | killed | 96942c5 | a property blocks a method with its name |
| T-31 | mutant | killed | 96942c5 | an own Any is the one of .NET in the domain layer |
| T-32 | mutant | killed | 96942c5 | an own Any is the one of .NET |
| T-32 | mutant | killed | 96942c5 | a name that is not of .NET is a library |
| T-32 | mutant | killed | 96942c5 | a branch with an unknown call is `skip` |
| T-32 | mutant | killed | 96942c5 | a hidden use of a component is lost |
| T-32 | mutant | killed | 96942c5 | a component with two classes is lost |
| T-32 | mutant | killed | 96942c5 | a variable of the method is the component |
| T-32 | mutant | killed | 96942c5 | the first operation with the name has the parameter |
| T-32 | mutant | killed | 96942c5 | a component is a list |
| T-32 | mutant | killed | 96942c5 | the calls are in the order of the names |
| T-32 | mutant | killed | 96942c5 | the name of a type is a branch |
| T-32 | mutant | killed | 96942c5 | the `try` waits for each task |
| T-32 | mutant | killed | 96942c5 | `Range` with whole numbers does not round |
| T-32 | mutant | killed | 96942c5 | each pattern takes the whole text |
| T-32 | mutant | killed | 96942c5 | a negative length is a limit |
| T-32 | mutant | killed | 96942c5 | a validator reads the time for each request |
| T-32 | mutant | killed | 96942c5 | a handler with an unknown component is complete |
| T-32 | mutant | killed | 96942c5 | no parameter has the name of the parameter |
| T-32 | mutant | killed | 96942c5 | an awaited task is not awaited |
| T-33 | mutant | killed | 96942c5 | each comma ends a condition |
| T-33 | mutant | killed | 96942c5 | a comma in type arguments ends a condition |
| T-33 | mutant | killed | 96942c5 | a comma in a query ends a condition |
| T-33 | mutant | killed | 96942c5 | a comma in type arguments ends an argument |
| T-33 | mutant | killed | 96942c5 | each `<` opens type arguments |
| T-33 | mutant | killed | 96942c5 | a query with a type is no query |
| T-33 | mutant | killed | 96942c5 | an own method always runs its lambda |
| T-34 | mutant | killed | 96942c5 | each comma ends a condition |
| T-33 | mutant | killed | 96942c5 | no comma ends a condition |
| T-35 | mutant | killed | 96942c5 | white space in a text becomes one space |
| T-35 | mutant | killed | 96942c5 | two lines of a text are one line |
| T-35 | mutant | killed | 96942c5 | the domain check needs the same white space |
| T-35 | mutant | killed | 96942c5 | the behaviour check needs the same white space |
| T-35 | mutant | killed | 96942c5 | a pattern in an attribute has one space |
| T-35 | mutant | killed | 96942c5 | an id has the white space of a value |
| T-36 | mutant | killed | 96942c5 | a throw in a head does not leave |
| T-36 | mutant | killed | 96942c5 | `Throw()` does not leave |
| T-33 | mutant | killed | 96942c5 | each lambda always runs |
| T-36 | mutant | killed | 96942c5 | `Now` in a validator is the time of the request |
| T-36 | mutant | killed | 96942c5 | an unknown call beside a known call is lost |
| T-36 | mutant | killed | 96942c5 | an own method beside a known call is lost |
| T-36 | mutant | killed | 96942c5 | a call on the result of a component is known |
| T-37 | mutant | killed | 96942c5 | a long comment is read again and again |
| T-38 | mutant | killed | 96942c5 | a list in a variable has no condition |
| T-38 | mutant | killed | 96942c5 | a call that adds or removes items is not seen |
| T-38 | mutant | killed | 96942c5 | a second name for a list is not seen |
| T-38 | mutant | killed | 96942c5 | a second value is not seen |
| T-38 | mutant | killed | 96942c5 | a list from a pattern has no condition |
| T-38 | mutant | killed | 96942c5 | a `for` always takes each item |
| T-38 | mutant | killed | 96942c5 | `SelectMany` keeps each item |
| T-38 | mutant | killed | 96942c5 | `OrderBy` drops items |
| T-38 | mutant | killed | 96942c5 | a change after the loop counts |
| T-38 | mutant | killed | 96942c5 | the list of a lambda has no condition |
| T-38 | mutant | killed | 96942c5 | an index gives a whole list |
| T-38 | mutant | killed | 96942c5 | an empty list instead of null is a choice |
| T-39 | mutant | killed | 96942c5 | each write in a save hook is for every row |
| T-39 | mutant | killed | 96942c5 | no write in a save hook is for every row |
| T-39 | mutant | killed | 96942c5 | a list in a variable is not every row |
| T-40 | mutant | killed | 96942c5 | a throw in a lambda does not leave |
| T-23 | mutant | killed | 96942c5 | a throw in a lambda does not leave |
| T-23 | mutant | killed | 96942c5 | a list in a variable has no condition |
| T-41 | mutant | killed | 96942c5 | a name has white space at two places |
| T-41 | mutant | killed | 96942c5 | a comment fills the window |
| T-38 | mutant | killed | 96942c5 | a counter that a condition changes is not seen |
| T-38 | mutant | killed | 96942c5 | a `ref` argument is not seen |
| T-38 | mutant | killed | 96942c5 | a choice in the step is not seen |
| T-39 | mutant | killed | 96942c5 | a loop that stops takes every row |
| T-39 | mutant | killed | 96942c5 | each context is the one of the save |
| T-39 | mutant | killed | 96942c5 | a `catch` in the hook takes no exception |
| T-39 | mutant | killed | 96942c5 | a context has one value |
| T-42 | mutant | killed | 96942c5 | a part of an expression is a name in a pattern |
| T-42 | mutant | killed | 96942c5 | a context from an index is a name in a pattern |
| T-43 | mutant | killed | 96942c5 | a later state is not seen |
| T-43 | mutant | killed | 96942c5 | a condition in the value of the state is not seen |
| T-43 | mutant | killed | 96942c5 | `Remove` is not seen |
| T-43 | mutant | killed | 96942c5 | each later state takes the row away |
| T-44 | mutant | killed | 96942c5 | a constant with the name of a property has a text |
| T-44 | mutant | killed | 96942c5 | `this.` hides the name |
| T-44 | mutant | killed | 96942c5 | each name of a validator has a gap |
| T-38 | mutant | killed | 96942c5 | `AsSpan` with a start is not seen |
| T-38 | mutant | killed | 96942c5 | `ArraySegment` is not seen |
| T-38 | mutant | killed | 96942c5 | `AsSpan()` is a part |
| T-43 | mutant | killed | 96942c5 | the row that stays is not compared |
| T-43 | mutant | killed | 96942c5 | the loop and the `try` block around the state are not compared |
| T-43 | mutant | killed | 96942c5 | another method with the row is not seen |
| T-43 | mutant | killed | 96942c5 | a variable with the entity is another row |
| T-44 | mutant | killed | 96942c5 | the properties of a base class are not known |
| T-44 | mutant | killed | 96942c5 | the name of an enum is a property |
| T-45 | mutant | killed | 96942c5 | the search before a pattern reads the complete method |
| T-38 | mutant | killed | 96942c5 | a new `Span` is not a part |
| T-43 | mutant | killed | 96942c5 | a method of the row is not seen |
| T-43 | mutant | killed | 96942c5 | a variable that changes is the same row |
| T-43 | mutant | killed | 96942c5 | each name with `Delete` in it deletes |
| T-46 | red-first | red | 7e4d960 | `KeyError: 7508`: the scan stops, as in F-6.1 (the test of this commit, before the code) |
| T-46 | red-first | red | d68899c | `'dsl_gap' not found`: 20 rules of a method with a `where` clause have a text, on the code of 993aa80 |
| T-46 | red-first | red | d577a83 | `'dsl_gap' not found`: a `delegate` block in a base call has a text; 40 forms with a normal body after a `=>` in brackets or in the name of a region have no text, on the code of 15c4281 |
| T-46 | red-first | red | 745260c | `'dsl_gap' not found` for a `delegate` block after a `#region`, and `False != True` for a method after a `#region` with a `;` or a bracket in its name, on the code of 13c48e1 |
| T-1 | green | pass | 072ed15 | this test alone, exit 0 |
| T-2 | green | pass | 072ed15 | this test alone, exit 0 |
| T-3 | green | pass | 072ed15 | this test alone, exit 0 |
| T-4 | green | pass | 072ed15 | this test alone, exit 0 |
| T-5 | green | pass | 072ed15 | this test alone, exit 0 |
| T-6 | green | pass | 072ed15 | this test alone, exit 0 |
| T-7 | green | pass | 072ed15 | this test alone, exit 0 |
| T-8 | green | pass | 072ed15 | this test alone, exit 0 |
| T-9 | green | pass | 072ed15 | this test alone, exit 0 |
| T-10 | green | pass | 072ed15 | this test alone, exit 0 |
| T-11 | green | pass | 072ed15 | this test alone, exit 0 |
| T-12 | green | pass | 072ed15 | this test alone, exit 0 |
| T-13 | green | pass | 072ed15 | this test alone, exit 0 |
| T-14 | green | pass | 072ed15 | this test alone, exit 0 |
| T-15 | green | pass | 072ed15 | this test alone, exit 0 |
| T-16 | green | pass | 072ed15 | this test alone, exit 0 |
| T-17 | green | pass | 072ed15 | this test alone, exit 0 |
| T-18 | green | pass | 072ed15 | this test alone, exit 0 |
| T-19 | green | pass | 072ed15 | this test alone, exit 0 |
| T-20 | green | pass | 072ed15 | this test alone, exit 0 |
| T-21 | green | pass | 072ed15 | this test alone, exit 0 |
| T-22 | green | pass | 072ed15 | this test alone, exit 0 |
| T-23 | green | pass | 072ed15 | this test alone, exit 0 |
| T-24 | green | pass | 072ed15 | this test alone, exit 0 |
| T-25 | green | pass | 072ed15 | this test alone, exit 0 |
| T-26 | green | pass | 072ed15 | this test alone, exit 0 |
| T-27 | green | pass | 072ed15 | this test alone, exit 0 |
| T-28 | green | pass | 072ed15 | this test alone, exit 0 |
| T-29 | green | pass | 072ed15 | this test alone, exit 0 |
| T-30 | green | pass | 072ed15 | this test alone, exit 0 |
| T-31 | green | pass | 072ed15 | this test alone, exit 0 |
| T-32 | green | pass | 072ed15 | this test alone, exit 0 |
| T-33 | green | pass | 072ed15 | this test alone, exit 0 |
| T-34 | green | pass | 072ed15 | this test alone, exit 0 |
| T-35 | green | pass | 072ed15 | this test alone, exit 0 |
| T-36 | green | pass | 072ed15 | this test alone, exit 0 |
| T-37 | green | pass | 072ed15 | this test alone, exit 0 |
| T-38 | green | pass | 072ed15 | this test alone, exit 0 |
| T-39 | green | pass | 072ed15 | this test alone, exit 0 |
| T-40 | green | pass | 072ed15 | this test alone, exit 0 |
| T-41 | green | pass | 072ed15 | this test alone, exit 0 |
| T-42 | green | pass | 072ed15 | this test alone, exit 0 |
| T-43 | green | pass | 072ed15 | this test alone, exit 0 |
| T-44 | green | pass | 072ed15 | this test alone, exit 0 |
| T-45 | green | pass | 072ed15 | this test alone, exit 0 |
| T-46 | green | pass | 072ed15 | this test alone, exit 0 |
| T-1 | mutant | killed | 072ed15 | a kind is missing |
| T-2 | mutant | killed | 072ed15 | "can" and "cannot" change places |
| T-3 | mutant | killed | 072ed15 | a range is accepted |
| T-4 | mutant | killed | 072ed15 | `when` without a block is accepted everywhere |
| T-5 | mutant | killed | 072ed15 | `HasValue` means "is missing" |
| T-6 | mutant | killed | 072ed15 | an unknown method call is copied |
| T-7 | mutant | killed | 072ed15 | MaxLength refuses a missing value |
| T-8 | mutant | killed | 072ed15 | `unknown: skip` is turned around |
| T-9 | mutant | killed | 072ed15 | each cast is ignored |
| T-10 | mutant | killed | 072ed15 | the conditions around a write are lost |
| T-11 | mutant | killed | 072ed15 | the conditions around a call are lost |
| T-12 | mutant | killed | 072ed15 | an earlier branch is not negated |
| T-12 | mutant | killed | 072ed15 | the filter of a catch is lost |
| T-12 | mutant | killed | 072ed15 | two places with different details give one text |
| T-13 | mutant | killed | 072ed15 | parentheses are lost and the own check is off |
| T-14 | mutant | killed | 072ed15 | atomic is turned around |
| T-15 | mutant | killed | 072ed15 | grouped defaults show no DSL |
| T-15 | mutant | killed | 072ed15 | a gap shows no reason |
| T-16 | mutant | killed | 072ed15 | the rule row has no DSL cell |
| T-17 | mutant | killed | 072ed15 | the operation page has no DSL section |
| T-17 | mutant | killed | 072ed15 | the entity page has no DSL block |
| T-18 | mutant | killed | 072ed15 | an older model shows an empty cell |
| T-19 | mutant | killed | 072ed15 | one stored rule has no DSL text |
| T-20 | mutant | killed | 072ed15 | an example in the reference is wrong |
| T-3 | mutant | killed | 072ed15 | a condition may have two lines |
| T-6 | mutant | killed | 072ed15 | a cast before a minus is a subtraction |
| T-21 | mutant | killed | 072ed15 | the exits before a statement are lost |
| T-21 | mutant | killed | 072ed15 | a condition inside an expression is lost |
| T-21 | mutant | killed | 072ed15 | an exit with its own rule is stated two times |
| T-21 | mutant | killed | 072ed15 | a case takes the statements of the section before it |
| T-22 | mutant | killed | 072ed15 | a second catch has no reason |
| T-22 | mutant | killed | 072ed15 | a check in a block is certain |
| T-22 | mutant | killed | 072ed15 | the end of a catch block is always certain |
| T-22 | mutant | killed | 072ed15 | a derived argument has no conditions |
| T-23 | mutant | killed | 072ed15 | an earlier branch is not negated |
| T-21 | mutant | killed | 072ed15 | a break in an inner loop leaves the outer one |
| T-23 | mutant | killed | 072ed15 | a loop condition is lost |
| T-24 | mutant | killed | 072ed15 | a SQL function without parentheses is a column |
| T-24 | mutant | killed | 072ed15 | only the first definition counts |
| T-24 | mutant | killed | 072ed15 | a condition without an exception skips the method |
| T-21 | mutant | killed | 072ed15 | an exit of a lambda is stated by its reject rule |
| T-25 | mutant | killed | 072ed15 | the escaped form is not checked in the domain layer |
| T-25 | mutant | killed | 072ed15 | the escaped form is not checked in the behaviour layer |
| T-26 | mutant | killed | 072ed15 | a calculation around a call is lost |
| T-26 | mutant | killed | 072ed15 | two variables with one name are one |
| T-26 | mutant | killed | 072ed15 | a change after the second call is lost |
| T-26 | mutant | killed | 072ed15 | the first call has the conditions of the second |
| T-27 | mutant | killed | 072ed15 | an earlier `case … when` is lost |
| T-27 | mutant | killed | 072ed15 | each earlier `case … when` gives a gap |
| T-27 | mutant | killed | 072ed15 | a lambda in a variable has a text |
| T-27 | mutant | killed | 072ed15 | the body of a `do` is lost |
| T-27 | mutant | killed | 072ed15 | FindAll is not a filter |
| T-28 | mutant | killed | 072ed15 | the `?` of a type is lost |
| T-28 | mutant | killed | 072ed15 | a constant P is the property |
| T-29 | mutant | killed | 072ed15 | the exits before a check are lost |
| T-29 | mutant | killed | 072ed15 | each event belongs to each state change |
| T-29 | mutant | killed | 072ed15 | a later change before the event is lost |
| T-29 | mutant | killed | 072ed15 | a change in a branch is certain |
| T-30 | mutant | killed | 072ed15 | the condition around a configuration is lost |
| T-30 | mutant | killed | 072ed15 | a check that is off is written as active |
| T-30 | mutant | killed | 072ed15 | a comparison that is not read is lost |
| T-30 | mutant | killed | 072ed15 | a `try` or a `throw` in a `try` is lost |
| T-30 | mutant | killed | 072ed15 | an own method in a handler is lost |
| T-30 | mutant | killed | 072ed15 | a tab is not escaped in the leak check |
| T-30 | mutant | killed | 072ed15 | a caught `throw` leaves the method |
| T-29 | mutant | killed | 072ed15 | a caught `throw` ends the operation |
| T-31 | mutant | killed | 072ed15 | an uncertain object is certain |
| T-31 | mutant | killed | 072ed15 | two variables with one name are one object |
| T-31 | mutant | killed | 072ed15 | a query that goes to another entity keeps the first |
| T-31 | mutant | killed | 072ed15 | each object with a DbSet name is a context |
| T-31 | mutant | killed | 072ed15 | a hidden change before the event is lost |
| T-31 | mutant | killed | 072ed15 | a pattern on the state is lost |
| T-31 | mutant | killed | 072ed15 | a write after the save is before it |
| T-31 | mutant | killed | 072ed15 | a new object is the saved row |
| T-31 | mutant | killed | 072ed15 | a soft delete always keeps the row |
| T-31 | mutant | killed | 072ed15 | an owned type is the entity |
| T-31 | mutant | killed | 072ed15 | a default is calculated for each row |
| T-31 | mutant | killed | 072ed15 | a check from parts is whole |
| T-31 | mutant | killed | 072ed15 | a refused value is a state |
| T-31 | mutant | killed | 072ed15 | a token that is off is on |
| T-31 | mutant | killed | 072ed15 | a callback after a failure always runs |
| T-31 | mutant | killed | 072ed15 | the name of a type is a value |
| T-31 | mutant | killed | 072ed15 | a parameter keeps its value |
| T-31 | mutant | killed | 072ed15 | an own HasValue is the one of .NET |
| T-31 | mutant | killed | 072ed15 | a property blocks a method with its name |
| T-31 | mutant | killed | 072ed15 | an own Any is the one of .NET in the domain layer |
| T-32 | mutant | killed | 072ed15 | an own Any is the one of .NET |
| T-32 | mutant | killed | 072ed15 | a name that is not of .NET is a library |
| T-32 | mutant | killed | 072ed15 | a branch with an unknown call is `skip` |
| T-32 | mutant | killed | 072ed15 | a hidden use of a component is lost |
| T-32 | mutant | killed | 072ed15 | a component with two classes is lost |
| T-32 | mutant | killed | 072ed15 | a variable of the method is the component |
| T-32 | mutant | killed | 072ed15 | the first operation with the name has the parameter |
| T-32 | mutant | killed | 072ed15 | a component is a list |
| T-32 | mutant | killed | 072ed15 | the calls are in the order of the names |
| T-32 | mutant | killed | 072ed15 | the name of a type is a branch |
| T-32 | mutant | killed | 072ed15 | the `try` waits for each task |
| T-32 | mutant | killed | 072ed15 | `Range` with whole numbers does not round |
| T-32 | mutant | killed | 072ed15 | each pattern takes the whole text |
| T-32 | mutant | killed | 072ed15 | a negative length is a limit |
| T-32 | mutant | killed | 072ed15 | a validator reads the time for each request |
| T-32 | mutant | killed | 072ed15 | a handler with an unknown component is complete |
| T-32 | mutant | killed | 072ed15 | no parameter has the name of the parameter |
| T-32 | mutant | killed | 072ed15 | an awaited task is not awaited |
| T-33 | mutant | killed | 072ed15 | each comma ends a condition |
| T-33 | mutant | killed | 072ed15 | a comma in type arguments ends a condition |
| T-33 | mutant | killed | 072ed15 | a comma in a query ends a condition |
| T-33 | mutant | killed | 072ed15 | a comma in type arguments ends an argument |
| T-33 | mutant | killed | 072ed15 | each `<` opens type arguments |
| T-33 | mutant | killed | 072ed15 | a query with a type is no query |
| T-33 | mutant | killed | 072ed15 | an own method always runs its lambda |
| T-34 | mutant | killed | 072ed15 | each comma ends a condition |
| T-33 | mutant | killed | 072ed15 | no comma ends a condition |
| T-35 | mutant | killed | 072ed15 | white space in a text becomes one space |
| T-35 | mutant | killed | 072ed15 | two lines of a text are one line |
| T-35 | mutant | killed | 072ed15 | the domain check needs the same white space |
| T-35 | mutant | killed | 072ed15 | the behaviour check needs the same white space |
| T-35 | mutant | killed | 072ed15 | a pattern in an attribute has one space |
| T-35 | mutant | killed | 072ed15 | an id has the white space of a value |
| T-36 | mutant | killed | 072ed15 | a throw in a head does not leave |
| T-36 | mutant | killed | 072ed15 | `Throw()` does not leave |
| T-33 | mutant | killed | 072ed15 | each lambda always runs |
| T-36 | mutant | killed | 072ed15 | `Now` in a validator is the time of the request |
| T-36 | mutant | killed | 072ed15 | an unknown call beside a known call is lost |
| T-36 | mutant | killed | 072ed15 | an own method beside a known call is lost |
| T-36 | mutant | killed | 072ed15 | a call on the result of a component is known |
| T-37 | mutant | killed | 072ed15 | a long comment is read again and again |
| T-38 | mutant | killed | 072ed15 | a list in a variable has no condition |
| T-38 | mutant | killed | 072ed15 | a call that adds or removes items is not seen |
| T-38 | mutant | killed | 072ed15 | a second name for a list is not seen |
| T-38 | mutant | killed | 072ed15 | a second value is not seen |
| T-38 | mutant | killed | 072ed15 | a list from a pattern has no condition |
| T-38 | mutant | killed | 072ed15 | a `for` always takes each item |
| T-38 | mutant | killed | 072ed15 | `SelectMany` keeps each item |
| T-38 | mutant | killed | 072ed15 | `OrderBy` drops items |
| T-38 | mutant | killed | 072ed15 | a change after the loop counts |
| T-38 | mutant | killed | 072ed15 | the list of a lambda has no condition |
| T-38 | mutant | killed | 072ed15 | an index gives a whole list |
| T-38 | mutant | killed | 072ed15 | an empty list instead of null is a choice |
| T-39 | mutant | killed | 072ed15 | each write in a save hook is for every row |
| T-39 | mutant | killed | 072ed15 | no write in a save hook is for every row |
| T-39 | mutant | killed | 072ed15 | a list in a variable is not every row |
| T-40 | mutant | killed | 072ed15 | a throw in a lambda does not leave |
| T-23 | mutant | killed | 072ed15 | a throw in a lambda does not leave |
| T-23 | mutant | killed | 072ed15 | a list in a variable has no condition |
| T-41 | mutant | killed | 072ed15 | a name has white space at two places |
| T-41 | mutant | killed | 072ed15 | a comment fills the window |
| T-38 | mutant | killed | 072ed15 | a counter that a condition changes is not seen |
| T-38 | mutant | killed | 072ed15 | a `ref` argument is not seen |
| T-38 | mutant | killed | 072ed15 | a choice in the step is not seen |
| T-39 | mutant | killed | 072ed15 | a loop that stops takes every row |
| T-39 | mutant | killed | 072ed15 | each context is the one of the save |
| T-39 | mutant | killed | 072ed15 | a `catch` in the hook takes no exception |
| T-39 | mutant | killed | 072ed15 | a context has one value |
| T-42 | mutant | killed | 072ed15 | a part of an expression is a name in a pattern |
| T-42 | mutant | killed | 072ed15 | a context from an index is a name in a pattern |
| T-43 | mutant | killed | 072ed15 | a later state is not seen |
| T-43 | mutant | killed | 072ed15 | a condition in the value of the state is not seen |
| T-43 | mutant | killed | 072ed15 | `Remove` is not seen |
| T-43 | mutant | killed | 072ed15 | each later state takes the row away |
| T-44 | mutant | killed | 072ed15 | a constant with the name of a property has a text |
| T-44 | mutant | killed | 072ed15 | `this.` hides the name |
| T-44 | mutant | killed | 072ed15 | each name of a validator has a gap |
| T-38 | mutant | killed | 072ed15 | `AsSpan` with a start is not seen |
| T-38 | mutant | killed | 072ed15 | `ArraySegment` is not seen |
| T-38 | mutant | killed | 072ed15 | `AsSpan()` is a part |
| T-43 | mutant | killed | 072ed15 | the row that stays is not compared |
| T-43 | mutant | killed | 072ed15 | the loop and the `try` block around the state are not compared |
| T-43 | mutant | killed | 072ed15 | another method with the row is not seen |
| T-43 | mutant | killed | 072ed15 | a variable with the entity is another row |
| T-44 | mutant | killed | 072ed15 | the properties of a base class are not known |
| T-44 | mutant | killed | 072ed15 | the name of an enum is a property |
| T-45 | mutant | killed | 072ed15 | the search before a pattern reads the complete method |
| T-38 | mutant | killed | 072ed15 | a new `Span` is not a part |
| T-43 | mutant | killed | 072ed15 | a method of the row is not seen |
| T-43 | mutant | killed | 072ed15 | a variable that changes is the same row |
| T-43 | mutant | killed | 072ed15 | each name with `Delete` in it deletes |
| T-46 | mutant | killed | 072ed15 | a lambda always has its end |
| T-46 | mutant | killed | 072ed15 | a method that is cut off can be read |
| T-46 | mutant | killed | 072ed15 | the block of a lambda is the body |
| T-46 | mutant | killed | 072ed15 | an arrow in brackets counts |
| T-46 | mutant | killed | 072ed15 | a block in an open argument is the body |
| T-46 | mutant | killed | 072ed15 | the name of a region counts |
| T-46 | mutant | killed | 072ed15 | a character in the name of a region ends a member |
| T-47 | red-first | red | 9a389f3 | `'can leave before' not found`: a lambda in a variable has the text `require get != null`, as in F-7.1 |
| T-48 | red-first | red | 9a389f3 | `'does more than the record holds' not found`: a `catch` with `this._orders.Cancel(1)` has a text without that call, as in F-7.2 |
| T-49 | red-first | red | 9a389f3 | the `other` branch holds the call after the `if`, as in F-7.4 |
| T-50 | red-first | red | 9a389f3 | `'a word of the DSL' not found`: the variable `other` is written as the last branch, as in F-7.5 |
| T-48 | red-first | red | 6b34f06 | `'does more than the record holds' not found`: a `catch` with `_undo.Invoke(1)` has a text without that call |
| T-48 | red-first | red | 9a8cf63 | `'dsl' not found`: a `catch` with `this._log.LogError(…)` has a gap |
| T-1 | green | pass | e218a13 | this test alone, exit 0 |
| T-2 | green | pass | e218a13 | this test alone, exit 0 |
| T-3 | green | pass | e218a13 | this test alone, exit 0 |
| T-4 | green | pass | e218a13 | this test alone, exit 0 |
| T-5 | green | pass | e218a13 | this test alone, exit 0 |
| T-6 | green | pass | e218a13 | this test alone, exit 0 |
| T-7 | green | pass | e218a13 | this test alone, exit 0 |
| T-8 | green | pass | e218a13 | this test alone, exit 0 |
| T-9 | green | pass | e218a13 | this test alone, exit 0 |
| T-10 | green | pass | e218a13 | this test alone, exit 0 |
| T-11 | green | pass | e218a13 | this test alone, exit 0 |
| T-12 | green | pass | e218a13 | this test alone, exit 0 |
| T-13 | green | pass | e218a13 | this test alone, exit 0 |
| T-14 | green | pass | e218a13 | this test alone, exit 0 |
| T-15 | green | pass | e218a13 | this test alone, exit 0 |
| T-16 | green | pass | e218a13 | this test alone, exit 0 |
| T-17 | green | pass | e218a13 | this test alone, exit 0 |
| T-18 | green | pass | e218a13 | this test alone, exit 0 |
| T-19 | green | pass | e218a13 | this test alone, exit 0 |
| T-20 | green | pass | e218a13 | this test alone, exit 0 |
| T-21 | green | pass | e218a13 | this test alone, exit 0 |
| T-22 | green | pass | e218a13 | this test alone, exit 0 |
| T-23 | green | pass | e218a13 | this test alone, exit 0 |
| T-24 | green | pass | e218a13 | this test alone, exit 0 |
| T-25 | green | pass | e218a13 | this test alone, exit 0 |
| T-26 | green | pass | e218a13 | this test alone, exit 0 |
| T-27 | green | pass | e218a13 | this test alone, exit 0 |
| T-28 | green | pass | e218a13 | this test alone, exit 0 |
| T-29 | green | pass | e218a13 | this test alone, exit 0 |
| T-30 | green | pass | e218a13 | this test alone, exit 0 |
| T-31 | green | pass | e218a13 | this test alone, exit 0 |
| T-32 | green | pass | e218a13 | this test alone, exit 0 |
| T-33 | green | pass | e218a13 | this test alone, exit 0 |
| T-34 | green | pass | e218a13 | this test alone, exit 0 |
| T-35 | green | pass | e218a13 | this test alone, exit 0 |
| T-36 | green | pass | e218a13 | this test alone, exit 0 |
| T-37 | green | pass | e218a13 | this test alone, exit 0 |
| T-38 | green | pass | e218a13 | this test alone, exit 0 |
| T-39 | green | pass | e218a13 | this test alone, exit 0 |
| T-40 | green | pass | e218a13 | this test alone, exit 0 |
| T-41 | green | pass | e218a13 | this test alone, exit 0 |
| T-42 | green | pass | e218a13 | this test alone, exit 0 |
| T-43 | green | pass | e218a13 | this test alone, exit 0 |
| T-44 | green | pass | e218a13 | this test alone, exit 0 |
| T-45 | green | pass | e218a13 | this test alone, exit 0 |
| T-46 | green | pass | e218a13 | this test alone, exit 0 |
| T-47 | green | pass | e218a13 | this test alone, exit 0 |
| T-48 | green | pass | e218a13 | this test alone, exit 0 |
| T-49 | green | pass | e218a13 | this test alone, exit 0 |
| T-50 | green | pass | e218a13 | this test alone, exit 0 |
| T-1 | mutant | killed | 470c8dc | a kind is missing |
| T-2 | mutant | killed | 470c8dc | "can" and "cannot" change places |
| T-3 | mutant | killed | 470c8dc | a range is accepted |
| T-4 | mutant | killed | 470c8dc | `when` without a block is accepted everywhere |
| T-5 | mutant | killed | 470c8dc | `HasValue` means "is missing" |
| T-6 | mutant | killed | 470c8dc | an unknown method call is copied |
| T-7 | mutant | killed | 470c8dc | MaxLength refuses a missing value |
| T-8 | mutant | killed | 470c8dc | `unknown: skip` is turned around |
| T-9 | mutant | killed | 470c8dc | each cast is ignored |
| T-10 | mutant | killed | 470c8dc | the conditions around a write are lost |
| T-11 | mutant | killed | 470c8dc | the conditions around a call are lost |
| T-12 | mutant | killed | 470c8dc | an earlier branch is not negated |
| T-12 | mutant | killed | 470c8dc | the filter of a catch is lost |
| T-12 | mutant | killed | 470c8dc | two places with different details give one text |
| T-13 | mutant | killed | 470c8dc | parentheses are lost and the own check is off |
| T-14 | mutant | killed | 470c8dc | atomic is turned around |
| T-15 | mutant | killed | 470c8dc | grouped defaults show no DSL |
| T-15 | mutant | killed | 470c8dc | a gap shows no reason |
| T-16 | mutant | killed | 470c8dc | the rule row has no DSL cell |
| T-17 | mutant | killed | 470c8dc | the operation page has no DSL section |
| T-17 | mutant | killed | 470c8dc | the entity page has no DSL block |
| T-18 | mutant | killed | 470c8dc | an older model shows an empty cell |
| T-19 | mutant | killed | 470c8dc | one stored rule has no DSL text |
| T-20 | mutant | killed | 470c8dc | an example in the reference is wrong |
| T-3 | mutant | killed | 470c8dc | a condition may have two lines |
| T-6 | mutant | killed | 470c8dc | a cast before a minus is a subtraction |
| T-21 | mutant | killed | 470c8dc | the exits before a statement are lost |
| T-21 | mutant | killed | 470c8dc | a condition inside an expression is lost |
| T-21 | mutant | killed | 470c8dc | an exit with its own rule is stated two times |
| T-21 | mutant | killed | 470c8dc | a case takes the statements of the section before it |
| T-22 | mutant | killed | 470c8dc | a second catch has no reason |
| T-22 | mutant | killed | 470c8dc | a check in a block is certain |
| T-22 | mutant | killed | 470c8dc | the end of a catch block is always certain |
| T-22 | mutant | killed | 470c8dc | a derived argument has no conditions |
| T-23 | mutant | killed | 470c8dc | an earlier branch is not negated |
| T-21 | mutant | killed | 470c8dc | a break in an inner loop leaves the outer one |
| T-23 | mutant | killed | 470c8dc | a loop condition is lost |
| T-24 | mutant | killed | 470c8dc | a SQL function without parentheses is a column |
| T-24 | mutant | killed | 470c8dc | only the first definition counts |
| T-24 | mutant | killed | 470c8dc | a condition without an exception skips the method |
| T-21 | mutant | killed | 470c8dc | an exit of a lambda is stated by its reject rule |
| T-25 | mutant | killed | 470c8dc | the escaped form is not checked in the domain layer |
| T-25 | mutant | killed | 470c8dc | the escaped form is not checked in the behaviour layer |
| T-26 | mutant | killed | 470c8dc | a calculation around a call is lost |
| T-26 | mutant | killed | 470c8dc | two variables with one name are one |
| T-26 | mutant | killed | 470c8dc | a change after the second call is lost |
| T-26 | mutant | killed | 470c8dc | the first call has the conditions of the second |
| T-27 | mutant | killed | 470c8dc | an earlier `case … when` is lost |
| T-27 | mutant | killed | 470c8dc | each earlier `case … when` gives a gap |
| T-27 | mutant | killed | 470c8dc | a lambda in a variable has a text |
| T-27 | mutant | killed | 470c8dc | the body of a `do` is lost |
| T-27 | mutant | killed | 470c8dc | FindAll is not a filter |
| T-28 | mutant | killed | 470c8dc | the `?` of a type is lost |
| T-28 | mutant | killed | 470c8dc | a constant P is the property |
| T-29 | mutant | killed | 470c8dc | the exits before a check are lost |
| T-29 | mutant | killed | 470c8dc | each event belongs to each state change |
| T-29 | mutant | killed | 470c8dc | a later change before the event is lost |
| T-29 | mutant | killed | 470c8dc | a change in a branch is certain |
| T-30 | mutant | killed | 470c8dc | the condition around a configuration is lost |
| T-30 | mutant | killed | 470c8dc | a check that is off is written as active |
| T-30 | mutant | killed | 470c8dc | a comparison that is not read is lost |
| T-30 | mutant | killed | e218a13 | a `try` or a `throw` in a `try` is lost |
| T-30 | mutant | killed | 470c8dc | an own method in a handler is lost |
| T-30 | mutant | killed | 470c8dc | a tab is not escaped in the leak check |
| T-30 | mutant | killed | 470c8dc | a caught `throw` leaves the method |
| T-29 | mutant | killed | 470c8dc | a caught `throw` ends the operation |
| T-31 | mutant | killed | 470c8dc | an uncertain object is certain |
| T-31 | mutant | killed | 470c8dc | two variables with one name are one object |
| T-31 | mutant | killed | 470c8dc | a query that goes to another entity keeps the first |
| T-31 | mutant | killed | 470c8dc | each object with a DbSet name is a context |
| T-31 | mutant | killed | 470c8dc | a hidden change before the event is lost |
| T-31 | mutant | killed | 470c8dc | a pattern on the state is lost |
| T-31 | mutant | killed | 470c8dc | a write after the save is before it |
| T-31 | mutant | killed | 470c8dc | a new object is the saved row |
| T-31 | mutant | killed | 470c8dc | a soft delete always keeps the row |
| T-31 | mutant | killed | 470c8dc | an owned type is the entity |
| T-31 | mutant | killed | 470c8dc | a default is calculated for each row |
| T-31 | mutant | killed | 470c8dc | a check from parts is whole |
| T-31 | mutant | killed | 470c8dc | a refused value is a state |
| T-31 | mutant | killed | 470c8dc | a token that is off is on |
| T-31 | mutant | killed | 470c8dc | a callback after a failure always runs |
| T-31 | mutant | killed | 470c8dc | the name of a type is a value |
| T-31 | mutant | killed | 470c8dc | a parameter keeps its value |
| T-31 | mutant | killed | 470c8dc | an own HasValue is the one of .NET |
| T-31 | mutant | killed | 470c8dc | a property blocks a method with its name |
| T-31 | mutant | killed | 470c8dc | an own Any is the one of .NET in the domain layer |
| T-32 | mutant | killed | 470c8dc | an own Any is the one of .NET |
| T-32 | mutant | killed | 470c8dc | a name that is not of .NET is a library |
| T-32 | mutant | killed | 470c8dc | a branch with an unknown call is `skip` |
| T-32 | mutant | killed | 470c8dc | a hidden use of a component is lost |
| T-32 | mutant | killed | 470c8dc | a component with two classes is lost |
| T-32 | mutant | killed | 470c8dc | a variable of the method is the component |
| T-32 | mutant | killed | 470c8dc | the first operation with the name has the parameter |
| T-32 | mutant | killed | 470c8dc | a component is a list |
| T-32 | mutant | killed | 470c8dc | the calls are in the order of the names |
| T-32 | mutant | killed | 470c8dc | the name of a type is a branch |
| T-32 | mutant | killed | 470c8dc | the `try` waits for each task |
| T-32 | mutant | killed | 470c8dc | `Range` with whole numbers does not round |
| T-32 | mutant | killed | 470c8dc | each pattern takes the whole text |
| T-32 | mutant | killed | 470c8dc | a negative length is a limit |
| T-32 | mutant | killed | 470c8dc | a validator reads the time for each request |
| T-32 | mutant | killed | 470c8dc | a handler with an unknown component is complete |
| T-32 | mutant | killed | 470c8dc | no parameter has the name of the parameter |
| T-32 | mutant | killed | 470c8dc | an awaited task is not awaited |
| T-33 | mutant | killed | 470c8dc | each comma ends a condition |
| T-33 | mutant | killed | 470c8dc | a comma in type arguments ends a condition |
| T-33 | mutant | killed | 470c8dc | a comma in a query ends a condition |
| T-33 | mutant | killed | 470c8dc | a comma in type arguments ends an argument |
| T-33 | mutant | killed | 470c8dc | each `<` opens type arguments |
| T-33 | mutant | killed | 470c8dc | a query with a type is no query |
| T-33 | mutant | killed | 470c8dc | an own method always runs its lambda |
| T-34 | mutant | killed | 470c8dc | each comma ends a condition |
| T-33 | mutant | killed | 470c8dc | no comma ends a condition |
| T-35 | mutant | killed | 470c8dc | white space in a text becomes one space |
| T-35 | mutant | killed | 470c8dc | two lines of a text are one line |
| T-35 | mutant | killed | 470c8dc | the domain check needs the same white space |
| T-35 | mutant | killed | 470c8dc | the behaviour check needs the same white space |
| T-35 | mutant | killed | 470c8dc | a pattern in an attribute has one space |
| T-35 | mutant | killed | 470c8dc | an id has the white space of a value |
| T-36 | mutant | killed | 470c8dc | a throw in a head does not leave |
| T-36 | mutant | killed | 470c8dc | `Throw()` does not leave |
| T-33 | mutant | killed | 470c8dc | each lambda always runs |
| T-36 | mutant | killed | 470c8dc | `Now` in a validator is the time of the request |
| T-36 | mutant | killed | 470c8dc | an unknown call beside a known call is lost |
| T-36 | mutant | killed | 470c8dc | an own method beside a known call is lost |
| T-36 | mutant | killed | 470c8dc | a call on the result of a component is known |
| T-37 | mutant | killed | 470c8dc | a long comment is read again and again |
| T-38 | mutant | killed | 470c8dc | a list in a variable has no condition |
| T-38 | mutant | killed | 470c8dc | a call that adds or removes items is not seen |
| T-38 | mutant | killed | 470c8dc | a second name for a list is not seen |
| T-38 | mutant | killed | 470c8dc | a second value is not seen |
| T-38 | mutant | killed | 470c8dc | a list from a pattern has no condition |
| T-38 | mutant | killed | 470c8dc | a `for` always takes each item |
| T-38 | mutant | killed | 470c8dc | `SelectMany` keeps each item |
| T-38 | mutant | killed | 470c8dc | `OrderBy` drops items |
| T-38 | mutant | killed | 470c8dc | a change after the loop counts |
| T-38 | mutant | killed | 470c8dc | the list of a lambda has no condition |
| T-38 | mutant | killed | 470c8dc | an index gives a whole list |
| T-38 | mutant | killed | 470c8dc | an empty list instead of null is a choice |
| T-39 | mutant | killed | 470c8dc | each write in a save hook is for every row |
| T-39 | mutant | killed | 470c8dc | no write in a save hook is for every row |
| T-39 | mutant | killed | 470c8dc | a list in a variable is not every row |
| T-40 | mutant | killed | 470c8dc | a throw in a lambda does not leave |
| T-23 | mutant | killed | 470c8dc | a throw in a lambda does not leave |
| T-23 | mutant | killed | 470c8dc | a list in a variable has no condition |
| T-41 | mutant | killed | 470c8dc | a name has white space at two places |
| T-41 | mutant | killed | 470c8dc | a comment fills the window |
| T-38 | mutant | killed | 470c8dc | a counter that a condition changes is not seen |
| T-38 | mutant | killed | 470c8dc | a `ref` argument is not seen |
| T-38 | mutant | killed | 470c8dc | a choice in the step is not seen |
| T-39 | mutant | killed | 470c8dc | a loop that stops takes every row |
| T-39 | mutant | killed | 470c8dc | each context is the one of the save |
| T-39 | mutant | killed | 470c8dc | a `catch` in the hook takes no exception |
| T-39 | mutant | killed | 470c8dc | a context has one value |
| T-42 | mutant | killed | 470c8dc | a part of an expression is a name in a pattern |
| T-42 | mutant | killed | 470c8dc | a context from an index is a name in a pattern |
| T-43 | mutant | killed | 470c8dc | a later state is not seen |
| T-43 | mutant | killed | 470c8dc | a condition in the value of the state is not seen |
| T-43 | mutant | killed | 470c8dc | `Remove` is not seen |
| T-43 | mutant | killed | 470c8dc | each later state takes the row away |
| T-44 | mutant | killed | 470c8dc | a constant with the name of a property has a text |
| T-44 | mutant | killed | 470c8dc | `this.` hides the name |
| T-44 | mutant | killed | 470c8dc | each name of a validator has a gap |
| T-38 | mutant | killed | 470c8dc | `AsSpan` with a start is not seen |
| T-38 | mutant | killed | 470c8dc | `ArraySegment` is not seen |
| T-38 | mutant | killed | 470c8dc | `AsSpan()` is a part |
| T-43 | mutant | killed | 470c8dc | the row that stays is not compared |
| T-43 | mutant | killed | 470c8dc | the loop and the `try` block around the state are not compared |
| T-43 | mutant | killed | 470c8dc | another method with the row is not seen |
| T-43 | mutant | killed | 470c8dc | a variable with the entity is another row |
| T-44 | mutant | killed | 470c8dc | the properties of a base class are not known |
| T-44 | mutant | killed | 470c8dc | the name of an enum is a property |
| T-45 | mutant | killed | 470c8dc | the search before a pattern reads the complete method |
| T-38 | mutant | killed | 470c8dc | a new `Span` is not a part |
| T-43 | mutant | killed | 470c8dc | a method of the row is not seen |
| T-43 | mutant | killed | 470c8dc | a variable that changes is the same row |
| T-43 | mutant | killed | 470c8dc | each name with `Delete` in it deletes |
| T-46 | mutant | killed | 470c8dc | a lambda always has its end |
| T-46 | mutant | killed | 470c8dc | a method that is cut off can be read |
| T-46 | mutant | killed | 470c8dc | the block of a lambda is the body |
| T-46 | mutant | killed | 470c8dc | an arrow in brackets counts |
| T-46 | mutant | killed | 470c8dc | a block in an open argument is the body |
| T-46 | mutant | killed | 470c8dc | the name of a region counts |
| T-46 | mutant | killed | 470c8dc | a character in the name of a region ends a member |
| T-47 | mutant | killed | 470c8dc | each value is one value |
| T-47 | mutant | killed | 470c8dc | no member after the value |
| T-47 | mutant | killed | 470c8dc | no `as` after the value |
| T-47 | mutant | killed | 470c8dc | no cast before the value |
| T-47 | mutant | killed | 470c8dc | no `await` before the value |
| T-48 | mutant | killed | 470c8dc | a handler takes only the first result |
| T-48 | mutant | killed | 470c8dc | `this.` hides a component |
| T-48 | mutant | killed | 470c8dc | a hidden component in a `try` does not count |
| T-48 | mutant | killed | 470c8dc | a `finally` does not see its other call |
| T-48 | mutant | killed | 470c8dc | `this.` before a logger gives a gap |
| T-48 | mutant | killed | 470c8dc | a delegate is an object from a library |
| T-49 | mutant | killed | e218a13 | a search in the text ends a branch |
| T-49 | mutant | killed | e218a13 | a search in the text ends the `else` |
| T-49 | mutant | killed | e218a13 | a `#` line hides the `else` |
| T-49 | mutant | killed | e218a13 | a `#` line after `else` |
| T-49 | mutant | killed | e218a13 | a `#` line before the branch |
| T-49 | mutant | killed | e218a13 | an `else if` starts a second chain |
| T-49 | mutant | killed | e218a13 | a search in the text finds the labels |
| T-50 | mutant | killed | 470c8dc | the words of the DSL are free |
| T-50 | mutant | killed | 470c8dc | only `other` is a word of the DSL |
| T-51 | red-first | red | a7a03ca | the branch with an own method or a delegate has the text `other: skip`, as in F-8.1 |
| T-52 | red-first | red | a7a03ca | a gap for `_db.Orders.Add` in the `try`, as in F-8.2 |
| T-53 | red-first | red | a7a03ca | `'dsl_gap' not found`: the text connects `id` to the lambda parameter, as in F-8.3 |
| T-54 | red-first | red | a7a03ca | the pattern takes more than ten seconds, as in F-8.5 |
| T-1 | green | pass | 0d55847 | this test alone, exit 0 |
| T-2 | green | pass | 0d55847 | this test alone, exit 0 |
| T-3 | green | pass | 0d55847 | this test alone, exit 0 |
| T-4 | green | pass | 0d55847 | this test alone, exit 0 |
| T-5 | green | pass | 0d55847 | this test alone, exit 0 |
| T-6 | green | pass | 0d55847 | this test alone, exit 0 |
| T-7 | green | pass | 0d55847 | this test alone, exit 0 |
| T-8 | green | pass | 0d55847 | this test alone, exit 0 |
| T-9 | green | pass | 0d55847 | this test alone, exit 0 |
| T-10 | green | pass | 0d55847 | this test alone, exit 0 |
| T-11 | green | pass | 0d55847 | this test alone, exit 0 |
| T-12 | green | pass | 0d55847 | this test alone, exit 0 |
| T-13 | green | pass | 0d55847 | this test alone, exit 0 |
| T-14 | green | pass | 0d55847 | this test alone, exit 0 |
| T-15 | green | pass | 0d55847 | this test alone, exit 0 |
| T-16 | green | pass | 0d55847 | this test alone, exit 0 |
| T-17 | green | pass | 0d55847 | this test alone, exit 0 |
| T-18 | green | pass | 0d55847 | this test alone, exit 0 |
| T-19 | green | pass | 0d55847 | this test alone, exit 0 |
| T-20 | green | pass | 0d55847 | this test alone, exit 0 |
| T-21 | green | pass | 0d55847 | this test alone, exit 0 |
| T-22 | green | pass | 0d55847 | this test alone, exit 0 |
| T-23 | green | pass | 0d55847 | this test alone, exit 0 |
| T-24 | green | pass | 0d55847 | this test alone, exit 0 |
| T-25 | green | pass | 0d55847 | this test alone, exit 0 |
| T-26 | green | pass | 0d55847 | this test alone, exit 0 |
| T-27 | green | pass | 0d55847 | this test alone, exit 0 |
| T-28 | green | pass | 0d55847 | this test alone, exit 0 |
| T-29 | green | pass | 0d55847 | this test alone, exit 0 |
| T-30 | green | pass | 0d55847 | this test alone, exit 0 |
| T-31 | green | pass | 0d55847 | this test alone, exit 0 |
| T-32 | green | pass | 0d55847 | this test alone, exit 0 |
| T-33 | green | pass | 0d55847 | this test alone, exit 0 |
| T-34 | green | pass | 0d55847 | this test alone, exit 0 |
| T-35 | green | pass | 0d55847 | this test alone, exit 0 |
| T-36 | green | pass | 0d55847 | this test alone, exit 0 |
| T-37 | green | pass | 0d55847 | this test alone, exit 0 |
| T-38 | green | pass | 0d55847 | this test alone, exit 0 |
| T-39 | green | pass | 0d55847 | this test alone, exit 0 |
| T-40 | green | pass | 0d55847 | this test alone, exit 0 |
| T-41 | green | pass | 0d55847 | this test alone, exit 0 |
| T-42 | green | pass | 0d55847 | this test alone, exit 0 |
| T-43 | green | pass | 0d55847 | this test alone, exit 0 |
| T-44 | green | pass | 0d55847 | this test alone, exit 0 |
| T-45 | green | pass | 0d55847 | this test alone, exit 0 |
| T-46 | green | pass | 0d55847 | this test alone, exit 0 |
| T-47 | green | pass | 0d55847 | this test alone, exit 0 |
| T-48 | green | pass | 0d55847 | this test alone, exit 0 |
| T-49 | green | pass | 0d55847 | this test alone, exit 0 |
| T-50 | green | pass | 0d55847 | this test alone, exit 0 |
| T-51 | green | pass | 0d55847 | this test alone, exit 0 |
| T-52 | green | pass | 0d55847 | this test alone, exit 0 |
| T-53 | green | pass | 0d55847 | this test alone, exit 0 |
| T-54 | green | pass | 0d55847 | this test alone, exit 0 |
| T-1 | mutant | killed | 0d55847 | a kind is missing |
| T-2 | mutant | killed | 0d55847 | "can" and "cannot" change places |
| T-3 | mutant | killed | 0d55847 | a range is accepted |
| T-4 | mutant | killed | 0d55847 | `when` without a block is accepted everywhere |
| T-5 | mutant | killed | 0d55847 | `HasValue` means "is missing" |
| T-6 | mutant | killed | 0d55847 | an unknown method call is copied |
| T-7 | mutant | killed | 0d55847 | MaxLength refuses a missing value |
| T-8 | mutant | killed | 0d55847 | `unknown: skip` is turned around |
| T-9 | mutant | killed | 0d55847 | each cast is ignored |
| T-10 | mutant | killed | 0d55847 | the conditions around a write are lost |
| T-11 | mutant | killed | 0d55847 | the conditions around a call are lost |
| T-12 | mutant | killed | 0d55847 | an earlier branch is not negated |
| T-12 | mutant | killed | 0d55847 | the filter of a catch is lost |
| T-12 | mutant | killed | 0d55847 | two places with different details give one text |
| T-13 | mutant | killed | 0d55847 | parentheses are lost and the own check is off |
| T-14 | mutant | killed | 0d55847 | atomic is turned around |
| T-15 | mutant | killed | 0d55847 | grouped defaults show no DSL |
| T-15 | mutant | killed | 0d55847 | a gap shows no reason |
| T-16 | mutant | killed | 0d55847 | the rule row has no DSL cell |
| T-17 | mutant | killed | 0d55847 | the operation page has no DSL section |
| T-17 | mutant | killed | 0d55847 | the entity page has no DSL block |
| T-18 | mutant | killed | 0d55847 | an older model shows an empty cell |
| T-19 | mutant | killed | 0d55847 | one stored rule has no DSL text |
| T-20 | mutant | killed | 0d55847 | an example in the reference is wrong |
| T-3 | mutant | killed | 0d55847 | a condition may have two lines |
| T-6 | mutant | killed | 0d55847 | a cast before a minus is a subtraction |
| T-21 | mutant | killed | 0d55847 | the exits before a statement are lost |
| T-21 | mutant | killed | 0d55847 | a condition inside an expression is lost |
| T-21 | mutant | killed | 0d55847 | an exit with its own rule is stated two times |
| T-21 | mutant | killed | 0d55847 | a case takes the statements of the section before it |
| T-22 | mutant | killed | 0d55847 | a second catch has no reason |
| T-22 | mutant | killed | 0d55847 | a check in a block is certain |
| T-22 | mutant | killed | 0d55847 | the end of a catch block is always certain |
| T-22 | mutant | killed | 0d55847 | a derived argument has no conditions |
| T-23 | mutant | killed | 0d55847 | an earlier branch is not negated |
| T-21 | mutant | killed | 0d55847 | a break in an inner loop leaves the outer one |
| T-23 | mutant | killed | 0d55847 | a loop condition is lost |
| T-24 | mutant | killed | 0d55847 | a SQL function without parentheses is a column |
| T-24 | mutant | killed | 0d55847 | only the first definition counts |
| T-24 | mutant | killed | 0d55847 | a condition without an exception skips the method |
| T-21 | mutant | killed | 0d55847 | an exit of a lambda is stated by its reject rule |
| T-25 | mutant | killed | 0d55847 | the escaped form is not checked in the domain layer |
| T-25 | mutant | killed | 0d55847 | the escaped form is not checked in the behaviour layer |
| T-26 | mutant | killed | 0d55847 | a calculation around a call is lost |
| T-26 | mutant | killed | 0d55847 | two variables with one name are one |
| T-26 | mutant | killed | 0d55847 | a change after the second call is lost |
| T-26 | mutant | killed | 0d55847 | the first call has the conditions of the second |
| T-27 | mutant | killed | 0d55847 | an earlier `case … when` is lost |
| T-27 | mutant | killed | 0d55847 | each earlier `case … when` gives a gap |
| T-27 | mutant | killed | 0d55847 | a lambda in a variable has a text |
| T-27 | mutant | killed | 0d55847 | the body of a `do` is lost |
| T-27 | mutant | killed | 0d55847 | FindAll is not a filter |
| T-28 | mutant | killed | 0d55847 | the `?` of a type is lost |
| T-28 | mutant | killed | 0d55847 | a constant P is the property |
| T-29 | mutant | killed | 0d55847 | the exits before a check are lost |
| T-29 | mutant | killed | 0d55847 | each event belongs to each state change |
| T-29 | mutant | killed | 0d55847 | a later change before the event is lost |
| T-29 | mutant | killed | 0d55847 | a change in a branch is certain |
| T-30 | mutant | killed | 0d55847 | the condition around a configuration is lost |
| T-30 | mutant | killed | 0d55847 | a check that is off is written as active |
| T-30 | mutant | killed | 0d55847 | a comparison that is not read is lost |
| T-30 | mutant | killed | 0d55847 | a `try` or a `throw` in a `try` is lost |
| T-30 | mutant | killed | 0d55847 | an own method in a handler is lost |
| T-30 | mutant | killed | 0d55847 | a tab is not escaped in the leak check |
| T-30 | mutant | killed | 0d55847 | a caught `throw` leaves the method |
| T-29 | mutant | killed | 0d55847 | a caught `throw` ends the operation |
| T-31 | mutant | killed | 0d55847 | an uncertain object is certain |
| T-31 | mutant | killed | 0d55847 | two variables with one name are one object |
| T-31 | mutant | killed | 0d55847 | a query that goes to another entity keeps the first |
| T-31 | mutant | killed | 0d55847 | each object with a DbSet name is a context |
| T-31 | mutant | killed | 0d55847 | a hidden change before the event is lost |
| T-31 | mutant | killed | 0d55847 | a pattern on the state is lost |
| T-31 | mutant | killed | 0d55847 | a write after the save is before it |
| T-31 | mutant | killed | 0d55847 | a new object is the saved row |
| T-31 | mutant | killed | 0d55847 | a soft delete always keeps the row |
| T-31 | mutant | killed | 0d55847 | an owned type is the entity |
| T-31 | mutant | killed | 0d55847 | a default is calculated for each row |
| T-31 | mutant | killed | 0d55847 | a check from parts is whole |
| T-31 | mutant | killed | 0d55847 | a refused value is a state |
| T-31 | mutant | killed | 0d55847 | a token that is off is on |
| T-31 | mutant | killed | 0d55847 | a callback after a failure always runs |
| T-31 | mutant | killed | 0d55847 | the name of a type is a value |
| T-31 | mutant | killed | 0d55847 | a parameter keeps its value |
| T-31 | mutant | killed | 0d55847 | an own HasValue is the one of .NET |
| T-31 | mutant | killed | 0d55847 | a property blocks a method with its name |
| T-31 | mutant | killed | 0d55847 | an own Any is the one of .NET in the domain layer |
| T-33 | mutant | killed | 0d55847 | each comma ends a condition |
| T-33 | mutant | killed | 0d55847 | a comma in type arguments ends a condition |
| T-33 | mutant | killed | 0d55847 | a comma in a query ends a condition |
| T-33 | mutant | killed | 0d55847 | a comma in type arguments ends an argument |
| T-33 | mutant | killed | 0d55847 | each `<` opens type arguments |
| T-33 | mutant | killed | 0d55847 | a query with a type is no query |
| T-33 | mutant | killed | 0d55847 | an own method always runs its lambda |
| T-34 | mutant | killed | 0d55847 | each comma ends a condition |
| T-33 | mutant | killed | 0d55847 | no comma ends a condition |
| T-35 | mutant | killed | 0d55847 | white space in a text becomes one space |
| T-35 | mutant | killed | 0d55847 | two lines of a text are one line |
| T-35 | mutant | killed | 0d55847 | the domain check needs the same white space |
| T-35 | mutant | killed | 0d55847 | the behaviour check needs the same white space |
| T-35 | mutant | killed | 0d55847 | a pattern in an attribute has one space |
| T-35 | mutant | killed | 0d55847 | an id has the white space of a value |
| T-36 | mutant | killed | 0d55847 | a throw in a head does not leave |
| T-36 | mutant | killed | 0d55847 | `Throw()` does not leave |
| T-33 | mutant | killed | 0d55847 | each lambda always runs |
| T-36 | mutant | killed | 0d55847 | `Now` in a validator is the time of the request |
| T-36 | mutant | killed | 0d55847 | an unknown call beside a known call is lost |
| T-36 | mutant | killed | 0d55847 | an own method beside a known call is lost |
| T-36 | mutant | killed | 0d55847 | a call on the result of a component is known |
| T-37 | mutant | killed | 0d55847 | a long comment is read again and again |
| T-38 | mutant | killed | 0d55847 | a list in a variable has no condition |
| T-38 | mutant | killed | 0d55847 | a call that adds or removes items is not seen |
| T-38 | mutant | killed | 0d55847 | a second name for a list is not seen |
| T-38 | mutant | killed | 0d55847 | a second value is not seen |
| T-38 | mutant | killed | 0d55847 | a list from a pattern has no condition |
| T-38 | mutant | killed | 0d55847 | a `for` always takes each item |
| T-38 | mutant | killed | 0d55847 | `SelectMany` keeps each item |
| T-38 | mutant | killed | 0d55847 | `OrderBy` drops items |
| T-38 | mutant | killed | 0d55847 | a change after the loop counts |
| T-38 | mutant | killed | 0d55847 | the list of a lambda has no condition |
| T-38 | mutant | killed | 0d55847 | an index gives a whole list |
| T-38 | mutant | killed | 0d55847 | an empty list instead of null is a choice |
| T-39 | mutant | killed | 0d55847 | each write in a save hook is for every row |
| T-39 | mutant | killed | 0d55847 | no write in a save hook is for every row |
| T-39 | mutant | killed | 0d55847 | a list in a variable is not every row |
| T-40 | mutant | killed | 0d55847 | a throw in a lambda does not leave |
| T-23 | mutant | killed | 0d55847 | a throw in a lambda does not leave |
| T-23 | mutant | killed | 0d55847 | a list in a variable has no condition |
| T-41 | mutant | killed | 0d55847 | a name has white space at two places |
| T-41 | mutant | killed | 0d55847 | a comment fills the window |
| T-38 | mutant | killed | 0d55847 | a counter that a condition changes is not seen |
| T-38 | mutant | killed | 0d55847 | a `ref` argument is not seen |
| T-38 | mutant | killed | 0d55847 | a choice in the step is not seen |
| T-39 | mutant | killed | 0d55847 | a loop that stops takes every row |
| T-39 | mutant | killed | 0d55847 | each context is the one of the save |
| T-39 | mutant | killed | 0d55847 | a `catch` in the hook takes no exception |
| T-39 | mutant | killed | 0d55847 | a context has one value |
| T-42 | mutant | killed | 0d55847 | a part of an expression is a name in a pattern |
| T-42 | mutant | killed | 0d55847 | a context from an index is a name in a pattern |
| T-43 | mutant | killed | 0d55847 | a later state is not seen |
| T-43 | mutant | killed | 0d55847 | a condition in the value of the state is not seen |
| T-43 | mutant | killed | 0d55847 | `Remove` is not seen |
| T-43 | mutant | killed | 0d55847 | each later state takes the row away |
| T-44 | mutant | killed | 0d55847 | a constant with the name of a property has a text |
| T-44 | mutant | killed | 0d55847 | `this.` hides the name |
| T-44 | mutant | killed | 0d55847 | each name of a validator has a gap |
| T-38 | mutant | killed | 0d55847 | `AsSpan` with a start is not seen |
| T-38 | mutant | killed | 0d55847 | `ArraySegment` is not seen |
| T-38 | mutant | killed | 0d55847 | `AsSpan()` is a part |
| T-43 | mutant | killed | 0d55847 | the row that stays is not compared |
| T-43 | mutant | killed | 0d55847 | the loop and the `try` block around the state are not compared |
| T-43 | mutant | killed | 0d55847 | another method with the row is not seen |
| T-43 | mutant | killed | 0d55847 | a variable with the entity is another row |
| T-44 | mutant | killed | 0d55847 | the properties of a base class are not known |
| T-44 | mutant | killed | 0d55847 | the name of an enum is a property |
| T-45 | mutant | killed | 0d55847 | the search before a pattern reads the complete method |
| T-38 | mutant | killed | 0d55847 | a new `Span` is not a part |
| T-43 | mutant | killed | 0d55847 | a method of the row is not seen |
| T-43 | mutant | killed | 0d55847 | a variable that changes is the same row |
| T-43 | mutant | killed | 0d55847 | each name with `Delete` in it deletes |
| T-46 | mutant | killed | 0d55847 | a lambda always has its end |
| T-46 | mutant | killed | 0d55847 | a method that is cut off can be read |
| T-46 | mutant | killed | 0d55847 | the block of a lambda is the body |
| T-46 | mutant | killed | 0d55847 | an arrow in brackets counts |
| T-46 | mutant | killed | 0d55847 | a block in an open argument is the body |
| T-46 | mutant | killed | 0d55847 | the name of a region counts |
| T-46 | mutant | killed | 0d55847 | a character in the name of a region ends a member |
| T-47 | mutant | killed | 0d55847 | each value is one value |
| T-47 | mutant | killed | 0d55847 | no member after the value |
| T-47 | mutant | killed | 0d55847 | no `as` after the value |
| T-47 | mutant | killed | 0d55847 | no cast before the value |
| T-47 | mutant | killed | 0d55847 | no `await` before the value |
| T-49 | mutant | killed | 0d55847 | a search in the text ends a branch |
| T-49 | mutant | killed | 0d55847 | a search in the text ends the `else` |
| T-49 | mutant | killed | 0d55847 | a `#` line hides the `else` |
| T-49 | mutant | killed | 0d55847 | a `#` line after `else` |
| T-49 | mutant | killed | 0d55847 | a `#` line before the branch |
| T-49 | mutant | killed | 0d55847 | an `else if` starts a second chain |
| T-49 | mutant | killed | 0d55847 | a search in the text finds the labels |
| T-50 | mutant | killed | 0d55847 | the words of the DSL are free |
| T-50 | mutant | killed | 0d55847 | only `other` is a word of the DSL |
| T-32 | mutant | killed | 0d55847 | an own Any is the one of .NET |
| T-32 | mutant | killed | 0d55847 | a branch with an unknown call is `skip` |
| T-32 | mutant | killed | 0d55847 | a hidden use of a component is lost |
| T-32 | mutant | killed | 0d55847 | a component with two classes is lost |
| T-32 | mutant | killed | 0d55847 | a variable of the method is the component |
| T-32 | mutant | killed | 0d55847 | the first operation with the name has the parameter |
| T-32 | mutant | killed | 0d55847 | a component is a list |
| T-32 | mutant | killed | 0d55847 | the calls are in the order of the names |
| T-32 | mutant | killed | 0d55847 | the name of a type is a branch |
| T-32 | mutant | killed | 0d55847 | the `try` waits for each task |
| T-32 | mutant | killed | 0d55847 | `Range` with whole numbers does not round |
| T-32 | mutant | killed | 0d55847 | each pattern takes the whole text |
| T-32 | mutant | killed | 0d55847 | a negative length is a limit |
| T-32 | mutant | killed | 0d55847 | a validator reads the time for each request |
| T-32 | mutant | killed | 0d55847 | a handler with an unknown component is complete |
| T-32 | mutant | killed | 0d55847 | no parameter has the name of the parameter |
| T-32 | mutant | killed | 0d55847 | an awaited task is not awaited |
| T-48 | mutant | killed | 0d55847 | a handler takes only the first result |
| T-48 | mutant | killed | 0d55847 | `this.` hides a component |
| T-48 | mutant | killed | 0d55847 | a hidden component in a `try` does not count |
| T-48 | mutant | killed | 0d55847 | a `finally` does not see its other call |
| T-48 | mutant | killed | 0d55847 | `this.` before a logger gives a gap |
| T-51 | mutant | killed | 0d55847 | a delegate is an object from a library |
| T-51 | mutant | killed | 0d55847 | a name without a bracket is no call |
| T-51 | mutant | killed | 0d55847 | a delegate from a list does not run |
| T-51 | mutant | killed | 0d55847 | an item of a list does not run |
| T-52 | mutant | killed | 0d55847 | a `try` also takes a call with `this.` |
| T-52 | mutant | killed | 0d55847 | `Log` is not a class of a library |
| T-52 | mutant | killed | 0d55847 | a `try` takes no component |
| T-54 | mutant | killed | 0d55847 | the type arguments can end at each `>` |
| T-51 | mutant | killed | 0d55847 | the methods of a base class are not own methods |
| T-51 | mutant | killed | 0d55847 | a local function is not own code |
| T-51 | mutant | killed | 0d55847 | a variable with a lambda is not own code |
| T-51 | mutant | killed | 0d55847 | a static class has no methods |
| T-51 | mutant | killed | 0d55847 | each name of a method is own code |
| T-51 | mutant | killed | 0d55847 | the type of a list does not count |
| T-51 | mutant | killed | 0d55847 | a cast runs a delegate |
| T-51 | mutant | killed | 0d55847 | a delegate in a field is not known |
| T-51 | mutant | killed | 0d55847 | a method that gives a delegate is not known |
| T-51 | mutant | killed | 0d55847 | `using static` is not read |
| T-51 | mutant | killed | 0d55847 | a delegate type of the project is not known |
| T-51 | mutant | killed | 0d55847 | a task that is made does not run a lambda |
| T-51 | mutant | killed | 0d55847 | `delegate (…)` is no lambda |
| T-51 | mutant | killed | 0d55847 | a `static` lambda is no lambda |
| T-51 | mutant | killed | 0d55847 | a variable with an own method is not own code |
| T-51 | mutant | killed | 0d55847 | each `>` ends type arguments |
| T-51 | mutant | killed | 0d55847 | the arguments of a call go to the variable |
| T-51 | mutant | killed | 0d55847 | brackets around a call are a cast |
| T-51 | mutant | killed | 0d55847 | a property that is not public is not known |
| T-52 | mutant | killed | 0d55847 | a context is a component |
| T-52 | mutant | killed | 0d55847 | each class with a list of rows is a context |
| T-52 | mutant | killed | 0d55847 | a property of a component is a call |
| T-52 | mutant | killed | 0d55847 | a property with the name of a method is a method |
| T-52 | mutant | killed | 0d55847 | the type of a transaction is not known |
| T-52 | mutant | killed | 0d55847 | the type of a clock is not known |
| T-52 | mutant | killed | 0d55847 | a second name for a component is not seen |
| T-52 | mutant | killed | 0d55847 | a second name for a property that is a component is not seen |
| T-53 | mutant | killed | 0d55847 | a lambda parameter does not count |
| T-53 | mutant | killed | 0d55847 | a lambda parameter in brackets does not count |
| T-53 | mutant | killed | 0d55847 | a pair in a `foreach` does not count |
| T-53 | mutant | killed | 0d55847 | a name in a query does not count |
| T-53 | mutant | killed | 0d55847 | a name of a pattern does not count |
| T-53 | mutant | killed | 0d55847 | a call before `=>` is a lambda |
| T-32 | mutant | killed | 0d55847 | a name that is not of .NET is a library |
| T-51 | mutant | killed | 0d55847 | `nameof` gives a method |
| T-51 | mutant | killed | 0d55847 | a property with the name of a method is a method |
| T-51 | mutant | killed | 0d55847 | an event runs the method at once |
| T-51 | mutant | killed | 0d55847 | an item of a list has a type that is known |
| T-51 | mutant | killed | 0d55847 | a property `Action` is a delegate type |
| T-51 | mutant | killed | 0d55847 | an interface with only properties is a component |
| T-51 | mutant | killed | 0d55847 | `nameof` sees only one name |
| T-52 | mutant | killed | 0d55847 | each property is a plain value |
| T-52 | mutant | killed | 0d55847 | a value with a choice has one type |
| T-52 | mutant | killed | 0d55847 | a value with a `switch` has one type |
| T-52 | mutant | killed | 0d55847 | a class of .NET hides a member with its name |
| T-52 | mutant | killed | 0d55847 | a component in a chain is not seen |
| T-52 | mutant | killed | 0d55847 | a variable with a property that is not plain is not seen |

All suites of the toolkit at 90e6e91, at 760ea79, at ea81632, at ef88ec2, at 8c2a1df, at 96942c5, at 072ed15, at e218a13 and at 0d55847: no unexpected failure, every suite ran, `scripts/check_guardrails.py` passes. One existing test, `test_accepted_difference_binary_file_that_is_valid_utf8`, cannot run on this Windows computer, because it creates a file with the reserved name `nul.dat`. This change does not touch it.

<a id="outcome"></a>
## Outcome

Each rule of the domain and behaviour layers has a formal text that the checker accepts, or a sentence that says why it has none. Both views show it next to the STE text.

<a id="open-items"></a>
## Open Items

| # | Item |
|---|---|
| P05-1 | The STE text and `guards` of a transition do not show an early `return` or a braceless `else` before the write; the DSL text does. This was so before this change, and only the STE text is less complete than the DSL. |
| P05-2 | Existing: a save hook with a guard that throws is explained as "when"; `rethrows` is also true for `throw new …` of a different exception; "changes on each update" is also said for `[ConcurrencyCheck]`; a write in a `default:` section is reported at the last case. |
| P05-3 | In a normal Windows checkout the existing sample tests fail on line endings. The run used LF files. |
