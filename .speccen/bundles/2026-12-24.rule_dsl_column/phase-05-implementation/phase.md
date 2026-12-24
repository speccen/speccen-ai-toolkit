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

<a id="adrs-raised"></a>
## ADRs raised in this phase

None. The deviation is local.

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

All suites of the toolkit at 90e6e91 and at 760ea79: no unexpected failure, every suite ran, `scripts/check_guardrails.py` passes. One existing test, `test_accepted_difference_binary_file_that_is_valid_utf8`, cannot run on this Windows computer, because it creates a file with the reserved name `nul.dat`. This change does not touch it.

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
