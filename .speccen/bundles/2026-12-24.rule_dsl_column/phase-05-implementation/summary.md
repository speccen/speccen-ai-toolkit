---
type: Summary
phase: "05 — Implementation"
status: COMPLETE
phase_file: ./phase.md
description: The rule DSL column is built; 54 tests green, each seen red first and each mutant killed; five local deviations; eight retrospective repairs
---

# Phase 05 Summary — Implementation

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** the checker, the writer, the five new kinds, the two columns in both views, the DSL blocks on the pages, the reference and the new samples.

**Outcome:** each rule of both layers has a DSL text that the checker accepts, or a sentence that says why it has none → [full detail](./phase.md#implementation-summary)

**Tests:** 54 planned, 54 green, none waived; each was red first, and each has a killed mutant → [test-register.md](../test-register.md)

**Deviations:** 5, decided by the delegate → [detail](./phase.md#deviations)

**ADRs raised in this phase:** none → [detail](./phase.md#adrs-raised)

**Open items carried forward:** 3 → [detail](./phase.md#open-items)

## Delegate gate check

Self-check: done — 1 corrections.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions | pass | no `.speccen/extensions/implementation/` | n/a — self-check |
| 2 | Conventions re-read | pass | [phase.md](./phase.md) | n/a — bundle-internal |
| 3 | All plan items ticked | pass | [plan](../phase-04-specification/phase.md#implementation-plan) | n/a — bundle-internal |
| 4 | Deviation has a decision, a reach and a Why | pass | [Deviation 1](./phase.md#deviations), DD-17 | n/a — bundle-internal |
| 5 | The delivered behaviour matches the plan | pass | commits 2f9bb67 to 90e6e91 | confirmed (run 1) |
| 6 | Each plan phase ended with a validation | pass | [summary table](./phase.md#implementation-summary) | n/a — bundle-internal |
| 7 | Planned tests written and passing | pass | [test runs](./phase.md#test-runs) | confirmed (run 1) |
| 8 | No assertion, class, scenario or requirement weakened | pass | T-12 is stricter; only the planned edit in `test_ontology_navigation.py` | confirmed (run 1) |
| 9 | Each `first` test red for the right reason; each mutant killed | pass | 24 mutants for 20 tests, all killed | n/a — self-check |
| 10 | Each scenario has a passing planned test | pass | R-1 T-1; R-2 T-2; R-3 T-3, T-4; R-4 T-5, T-6, T-7; R-5 T-8, T-9; R-6 T-10 to T-13; R-7 T-14; R-8 T-15, T-16; R-9 T-17; R-10 T-18; R-11 T-19; R-12 T-20 | confirmed (run 1) |
| 11 | `test_register.py sync --final` at level full | pass | `ok`, exit 0, 0 divergences | n/a — self-check |
| 12 | No new dependency | pass | standard library only | confirmed (run 1) |
| 13 | No waiver | pass | none | n/a — bundle-internal |
| 14 | All suites and the guardrail check | pass | no unexpected failure; exception stated in [test runs](./phase.md#test-runs) | n/a — self-check |
| 15 | Fences | pass | FR-17 to FR-19; none crossed | n/a — bundle-internal |
| 16 | State and index | pass | updated with this commit | n/a — bundle-internal |

**Claims**

- I-1 (row 5) · 3 families with 7, 8 and 2 kinds · read `rule_model.py` · yes → confirmed (run 1)
- I-2 (row 7) · 20 markers, T-1 to T-20 · grep · 20 → confirmed (run 1)
- I-3 (row 10) · `test_no_wrong_text` passes · single run · OK → confirmed (run 1)
- I-4 (row 10) · `test_random_conditions` passes · single run · OK → confirmed (run 1)
- I-5 (row 10) · `test_samples_show_the_dsl` passes · single run · OK → confirmed (run 1)
- I-6 (row 10) · `test_documents` passes · single run · OK → confirmed (run 1)
- I-7 (row 10) · `test_older_model` passes · single run · OK → confirmed (run 1)
- I-8 (row 12) · the two modules import only the standard library · grep · yes → confirmed (run 1)
- I-9 (row 10) · 0 wrong texts in the samples; 23 of 23 and 15 of 17 rules with a text · `rule_dsl.py <file>` · yes → confirmed (run 1)
- I-10 (row 5) · only `rule_dsl_text.py` makes the two keys (`text` and `merge`); both layers store the result on each record · grep · yes → slip, corrected: `merge` was not named (run 1)
- I-11 (row 5) · no script in the two views · grep · none → confirmed (run 1)
- I-12 (row 8) · only the planned test files changed · `git diff --stat` · yes → confirmed (run 1)
- I-13 (row 5) · the data-store and components samples did not change · `git diff --stat` · none → confirmed (run 1)

<a id="retrospective-repair-1"></a>
# Retrospective repair 1

**Work completed:** a reader for C# statements replaces the text patterns that found the path to a statement; five new tests → [full detail](./phase.md#retrospective-repair-1)

## Delegate gate check — repair 1

Self-check: done — 0 corrections.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions | pass | no `.speccen/extensions/implementation/` | n/a — self-check |
| 2 | Repair plan items ticked | pass | [plan](../phase-04-specification/phase.md#retrospective-repair-1) | n/a — bundle-internal |
| 3 | Each finding F-1.1 to F-1.14 and F-1.16 to F-1.18 corrected; F-1.15 answered with T-21 to T-25 | pass | [Retrospective repair 1](./phase.md#retrospective-repair-1) | confirmed (run 2) |
| 4 | Planned tests written and passing | pass | [test runs](./phase.md#test-runs) | confirmed (run 2) |
| 5 | No assertion, class, scenario or requirement weakened | pass | only the size of T-23, new in this repair, changed: fewer bodies, more kinds of statement | confirmed (run 2) |
| 6 | Each `first` test red for the right reason; each mutant killed | pass | 43 mutants for 25 tests, all killed | n/a — self-check |
| 7 | `test_register.py sync --final` at level full | pass | `ok`, exit 0, 0 divergences | n/a — self-check |
| 8 | No new dependency | pass | `csharp_path.py` imports `re` only | confirmed (run 2) |
| 9 | No waiver | pass | none | n/a — bundle-internal |
| 10 | All suites and the guardrail check | pass | no unexpected failure; exception stated in [test runs](./phase.md#test-runs) | n/a — self-check |
| 11 | Samples | pass | regenerated; no file changed; 0 wrong texts | confirmed (run 2) |
| 12 | Fences | pass | FR-20 to FR-22; none crossed; DD-26 touches no fence | n/a — bundle-internal |
| 13 | State and index | pass | updated with this commit | n/a — bundle-internal |
| noticed-1 | A fixture method had no assertion | corrected | 50dce51 | — |

**Claims**

- J-1 (row 4) · 25 markers, T-1 to T-25 · grep · 25 → confirmed (run 2)
- J-2 to J-6 (row 4) · T-21 to T-25 pass · five single runs · OK → confirmed (run 2)
- J-7 (row 4) · `test_no_wrong_text`, `test_samples_show_the_dsl`, `test_documents` pass · three single runs · OK → confirmed (run 2)
- J-8 (row 8) · only the standard library · read the imports · yes → confirmed (run 2)
- J-9 (row 3) · both scanners use one class for the path; the old functions are gone · grep · yes → confirmed (run 2)
- J-10 (row 5) · no assertion removed or weaker since 76a01dc · git diff · yes → confirmed (run 2)
- J-11 (row 11) · no sample changed since 76a01dc · git diff --stat · yes → confirmed (run 2)
- J-12 (row 11) · 23 of 23 and 15 of 17 rules with a text, 0 wrong · `rule_dsl.py <file>` · yes → confirmed (run 2)
- J-13 (row 3) · the documents name `csharp_path.py` · grep · yes → confirmed (run 2)

<a id="retrospective-repair-2"></a>
# Retrospective repair 2

**Work completed:** a text needs a certain object, a certain component and a certain order; seven new tests → [full detail](./phase.md#retrospective-repair-2)

## Delegate gate check — repair 2

Self-check: done — 0 corrections.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions | pass | no `.speccen/extensions/implementation/` | n/a — self-check |
| 2 | Repair plan items ticked | pass | [plan](../phase-04-specification/phase.md#retrospective-repair-2) | n/a — bundle-internal |
| 3 | Each HIGH finding of iteration 2 (F-2.1 to F-2.5) and F-2.6 to F-2.8, F-2.10 to F-2.15 corrected; F-2.16 has a gap; F-2.17 stated as a limit | pass | [Retrospective repair 2](./phase.md#retrospective-repair-2) | confirmed (run 3) |
| 4 | Deviation 2 has a decision, a reach and a Why | pass | [Deviation 2](./phase.md#deviations), DD-33 | n/a — bundle-internal |
| 5 | Planned tests written and passing | pass | [test runs](./phase.md#test-runs) | confirmed (run 3) |
| 6 | No assertion, class, scenario or requirement weakened | pass | one assertion of T-23 changed before it ever passed | confirmed (run 3) |
| 7 | Each `first` test red for the right reason; each mutant killed | pass | 104 mutants for 32 tests, all killed; four inputs of T-31 and T-32 came after the code → [detail](./phase.md#retrospective-repair-2) | n/a — self-check |
| 8 | `test_register.py sync --final` at level full | pass | `ok`, exit 0, 0 divergences | n/a — self-check |
| 9 | No new dependency | pass | standard library only | confirmed (run 3) |
| 10 | No waiver | pass | none | n/a — bundle-internal |
| 11 | All suites and the guardrail check | pass | at ea81632: no unexpected failure; exception stated in [test runs](./phase.md#test-runs) | n/a — self-check |
| 12 | Samples | pass | regenerated; no file changed; 0 wrong texts | confirmed (run 3) |
| 13 | Fences | pass | FR-23 to FR-27; none crossed | n/a — bundle-internal |
| 14 | State and index | pass | updated with this commit | n/a — bundle-internal |
| noticed-1 | While the records were written, a wrong text was found: `HasValue` on a type of the codebase | corrected, with red tests first | 387ab3e, ea81632 | — |

**Claims**

- K-1 (row 5) · 32 markers, T-1 to T-32 · grep · 32 → confirmed (run 3)
- K-2 (row 5) · T-26 to T-32 pass · single runs · OK → confirmed (run 3)
- K-3 (row 5) · `test_random_method_bodies` passes · single run · OK → confirmed (run 3)
- K-4 (row 5) · `test_samples_show_the_dsl` and `test_documents` pass · single runs · OK → confirmed (run 3)
- K-5 (row 6) · no assertion removed or weaker since e0e5e8b, with the exception of row 6 · git diff · yes → confirmed (run 3)
- K-6 (row 12) · no sample changed since e0e5e8b · git diff --stat · yes → confirmed (run 3)
- K-7 (row 9) · the scripts of the components layer did not change · git diff --stat · yes → confirmed (run 3)
- K-8 (row 9) · only the standard library · read the imports · yes → confirmed (run 3)
- K-9 (row 3) · the new facts go only to the writer; a record gets no other new key · read · yes → confirmed (run 3)
- K-11 (row 5) · T-31 and T-32 pass on ea81632; a property `Count` of an own type does not block `Count()` · single runs; read `own_members` and `of_dotnet` · yes → confirmed (run 3)
- K-12 (row 6) · no assertion removed or weaker between d233d2f and ea81632 · git diff · yes → confirmed (run 3)
- K-13 (row 3) · both layers give the own members to the writer · read · yes → confirmed (run 3)
- K-10 (row 12) · 0 wrong texts in the samples · `rule_dsl.py <file>` · yes → confirmed (run 3)

<a id="retrospective-repair-3"></a>
# Retrospective repair 3

**Work completed:** a comma, a lambda, a `throw` and the white space of a text can no longer make a text wrong; five new tests → [full detail](./phase.md#retrospective-repair-3)

## Delegate gate check — repair 3

Self-check: done — 1 corrections.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions | pass | no `.speccen/extensions/implementation/` | n/a — self-check |
| 2 | Repair plan items ticked | pass | [plan](../phase-04-specification/phase.md#retrospective-repair-3) | n/a — bundle-internal |
| 3 | F-3.1 to F-3.8 corrected; F-3.9 faster; F-3.10 answered with T-33 to T-37 | pass | [Retrospective repair 3](./phase.md#retrospective-repair-3) | confirmed (run 4) |
| 4 | Deviation 3 has a decision, a reach and a Why | pass | [Deviation 3](./phase.md#deviations), DD-40 | n/a — bundle-internal |
| 5 | Planned tests written and passing | pass | [test runs](./phase.md#test-runs) | confirmed (run 4) |
| 6 | No assertion, class, scenario or requirement weakened | pass | T-1 to T-32 did not change; expectations of T-35 to T-37 were corrected before they passed for the first time → [notes](./phase.md#retrospective-repair-3) | confirmed (run 4) |
| 7 | Each `first` test red for the right reason; each mutant killed | pass | 127 mutants for 37 tests, all killed; four inputs were not seen red → [notes](./phase.md#retrospective-repair-3) | n/a — self-check |
| 8 | `test_register.py sync --final` at level full | pass | `ok`, exit 0, 0 divergences | n/a — self-check |
| 9 | No new dependency | pass | standard library only | confirmed (run 4) |
| 10 | No waiver | pass | none | n/a — bundle-internal |
| 11 | All suites and the guardrail check | pass | at ef88ec2: no unexpected failure; exception stated in [test runs](./phase.md#test-runs) | n/a — self-check |
| 12 | Samples | pass | regenerated; no file changed; 0 wrong texts | confirmed (run 4) |
| 13 | Fences | pass | FR-28 to FR-33; none crossed | n/a — bundle-internal |
| 14 | State and index | pass | updated with this commit | n/a — bundle-internal |
| noticed-1 | `rule_id` does not shorten the white space of `where` | no change: `where` holds only names of types and methods, or a place in a file | `rule_model.py` | — |

**Claims**

- L-1 (row 5) · 37 markers, T-1 to T-37 · grep · 37 → confirmed (run 4)
- L-2 (row 5) · T-33 to T-37 pass · single runs · OK → confirmed (run 4)
- L-3 (row 5) · `test_samples_show_the_dsl` and `test_documents` pass · single runs · OK → confirmed (run 4)
- L-4 (row 6) · no assertion of T-1 to T-32 removed or weaker since 3e20f32 · git diff · yes → confirmed (run 4)
- L-5 (row 12) · no sample changed since 3e20f32 · git diff --stat · yes → confirmed (run 4)
- L-6 (row 9) · only the standard library, or files of this repository · read the imports · yes → confirmed (run 4)
- L-7 (row 3) · no key of a record is new or removed · git diff · yes → confirmed (run 4)
- L-8 (row 3) · the reference and the code have the same 27 methods for a lambda · compare · yes → confirmed (run 4)
- L-9 (row 3) · both leak checks ignore white space · read · yes → confirmed (run 4)
- L-10 (row 13) · an id shortens the white space of its subject · read · yes → confirmed (run 4)
- L-11 (row 12) · 0 wrong texts in the samples · `rule_dsl.py <file>` · yes → confirmed (run 4)

<a id="retrospective-repair-4"></a>
# Retrospective repair 4

**Work completed:** a list that the method selected before, a save hook for some rows and a `throw` in a lambda can no longer make a text wrong; four new tests → [full detail](./phase.md#retrospective-repair-4)

## Delegate gate check — repair 4

Self-check: done — 0 corrections.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions | pass | no `.speccen/extensions/implementation/` | n/a — self-check |
| 2 | Repair plan items ticked | pass | [plan](../phase-04-specification/phase.md#retrospective-repair-4) | n/a — bundle-internal |
| 3 | F-4.1 to F-4.3 corrected; F-4.4 answered with T-38 to T-41 | pass | [Retrospective repair 4](./phase.md#retrospective-repair-4) | confirmed (run 5) |
| 4 | Deviations | pass | no new one: each changed file is in the plan | confirmed (run 5) |
| 5 | Planned tests written and passing | pass | [test runs](./phase.md#test-runs) | confirmed (run 5) |
| 6 | No assertion, class, scenario or requirement weakened | pass | no assertion of T-1 to T-37 changed; T-23 compares more methods with an event (140, not 90), with the same limits → [notes](./phase.md#retrospective-repair-4) | confirmed (run 5) |
| 7 | Each `first` test red for the right reason; each mutant killed | pass | 154 mutants for 41 tests, all killed; two inputs of T-38 were not seen red → [notes](./phase.md#retrospective-repair-4) | n/a — self-check |
| 8 | `test_register.py sync --final` at level full | pass | `ok`, exit 0, 0 divergences | n/a — self-check |
| 9 | No new dependency | pass | standard library only | confirmed (run 5) |
| 10 | No waiver | pass | none | n/a — bundle-internal |
| 11 | All suites and the guardrail check | pass | at 8c2a1df: no unexpected failure; exception stated in [test runs](./phase.md#test-runs) | n/a — self-check |
| 12 | Samples | pass | regenerated; no file changed; 0 wrong texts | confirmed (run 5) |
| 13 | Fences | pass | FR-34 and FR-35; none crossed | n/a — bundle-internal |
| 14 | State and index | pass | updated with this commit | n/a — bundle-internal |
| noticed-1 | Five save hook forms with a wrong text | corrected, with a test first; the verifier checked the first four again | [notes](./phase.md#retrospective-repair-4) | — |
| noticed-2 | `ArgumentNullException.ThrowIfNull(…)` gives no gap | no change: the reference says that a text does not show an exception of another call | `skills/arch/rule-dsl.md` | — |

**Claims**

- L-1 (row 5) · 41 markers, T-1 to T-41 · grep · 41 → confirmed (run 5)
- L-2 (row 5) · T-23 and T-38 to T-41 pass · single runs · OK → confirmed (run 5)
- L-3 (row 5) · `test_samples_show_the_dsl` and `test_documents` pass · single runs · OK → confirmed (run 5)
- L-4 (row 6) · no assertion of T-1 to T-37 removed or weaker since a9b539a · git diff · yes; T-23 needs more methods for the same limit → confirmed (run 5)
- L-5 (row 12) · no sample changed since a9b539a · git diff --stat · yes → confirmed (run 5)
- L-6 (row 9) · only the standard library, or files of this repository · read the imports · yes → confirmed (run 5)
- L-7 (row 3) · no key of a record is new or removed · compare two models · yes → confirmed (run 5)
- L-8 (row 3) · the reference and the code agree about the list of a loop · 22 forms · yes → confirmed (run 5)
- L-9 (row 3) · `on X.save` alone only for a loop over each row · probes · yes → confirmed (run 5)
- L-10 (row 3) · a `throw` in an earlier lambda gives a gap · 9 forms · yes → confirmed (run 5)
- L-11 (row 12) · 0 wrong texts in the samples · `rule_dsl.py <file>` · yes → confirmed (run 5)
- L-12 (row 4) · each changed file is in the plan · git diff --stat · yes → confirmed (run 5)

<a id="retrospective-repair-5"></a>
# Retrospective repair 5

**Work completed:** an index or a range does not stop the scan; `keepRow`, a part of a list and a constant of a validator give no wrong text; four new tests → [full detail](./phase.md#retrospective-repair-5)

## Delegate gate check — repair 5

Self-check: done — 0 corrections.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions | pass | no `.speccen/extensions/implementation/` | n/a — self-check |
| 2 | Repair plan items ticked | pass | [plan](../phase-04-specification/phase.md#retrospective-repair-5) | n/a — bundle-internal |
| 3 | F-5.1 to F-5.4 corrected; F-5.5 answered with T-42 to T-45 | pass | [Retrospective repair 5](./phase.md#retrospective-repair-5) | confirmed (run 6) |
| 4 | Deviations | pass | one new, local: [Deviation 4](./phase.md#deviations) | n/a — bundle-internal |
| 5 | Planned tests written and passing | pass | [test runs](./phase.md#test-runs) | confirmed (run 6) |
| 6 | No assertion, class, scenario or requirement weakened | pass | the changes of the test file only add inputs and tests | confirmed (run 6) |
| 7 | Each `first` test red for the right reason; each mutant killed | pass | 177 mutants for 45 tests, all killed; one input of T-42 was not seen red → [notes](./phase.md#retrospective-repair-5) | n/a — self-check |
| 8 | `test_register.py sync --final` at level full | pass | `ok`, exit 0, 0 divergences | n/a — self-check |
| 9 | No new dependency | pass | standard library only | confirmed (run 6) |
| 10 | No waiver | pass | none | n/a — bundle-internal |
| 11 | All suites and the guardrail check | pass | at 96942c5: no unexpected failure; exception stated in [test runs](./phase.md#test-runs) | n/a — self-check |
| 12 | Samples | pass | regenerated; no file changed | confirmed (run 6) |
| 13 | Fences | pass | FR-36 and FR-37; none crossed | n/a — bundle-internal |
| 14 | State and index | pass | updated with this commit | n/a — bundle-internal |
| noticed-1 | Some rare ways to give a kept row to another method have a text, such as `Purge(_h ? e : other)` | no change: the reference says that a text does not show what a called method changes | `skills/arch/rule-dsl.md` | — |
| noticed-2 | A save hook with 40 loops needs 15 s for a scan (9 s before this repair, 0.9 s at a3074a8) | no change: a hook has one or two loops; in the pull request description | [notes](./phase.md#retrospective-repair-5) | — |
| noticed-3 | A new row with `State = Added` after the kept row gives a gap | no change: a gap is safe | T-43 | — |

**Claims**

- M-1 (row 5) · 45 markers, T-1 to T-45 · grep · 45 → confirmed (run 6)
- M-2 (row 5) · T-38 and T-42 to T-45 pass · single runs · OK → confirmed (run 6)
- M-3 (row 6) · no assertion of T-1 to T-41 removed or weaker since 8c2a1df · git diff · yes → confirmed (run 6)
- M-4 (row 12) · no sample changed since 8c2a1df · git diff --stat · yes → confirmed (run 6)
- M-5 (row 9) · only the standard library, or files of this repository · read the imports · yes → confirmed (run 6)
- M-6 (row 3) · no key of a record is new or removed · compare two models · yes → confirmed (run 6)
- M-7 (row 3) · an index, a range or a pointer does not stop the scan · probes in both layers · yes → confirmed (run 6)
- M-8 (row 3) · `keepRow` only when the hook always keeps the row · probes · yes → confirmed (run 6)
- M-9 (row 3) · a part of a list gives a gap · probes · yes → confirmed (run 6)
- M-10 (row 3) · a constant with the name of a property gives a gap; rule 7 agrees · probes · yes → confirmed (run 6)
- M-11 (row 4) · each changed file is in the plan or in Deviation 4 · git diff --stat · yes → confirmed (run 6)

<a id="retrospective-repair-6"></a>
# Retrospective repair 6

**Work completed:** a lambda in a member of any form does not stop the scan, and its block is never read as the body of the method; one new test → [full detail](./phase.md#retrospective-repair-6)

## Delegate gate check — repair 6

Self-check: done — 0 corrections.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions | pass | no `.speccen/extensions/implementation/` | n/a — self-check |
| 2 | Repair plan items ticked | pass | [plan](../phase-04-specification/phase.md#retrospective-repair-6) | n/a — bundle-internal |
| 3 | F-6.1 corrected; F-6.4 answered with T-46 | pass | [Retrospective repair 6](./phase.md#retrospective-repair-6) | confirmed (run 7) |
| 4 | Deviations | pass | one new, local: [Deviation 5](./phase.md#deviations) | n/a — bundle-internal |
| 5 | Planned tests written and passing | pass | [test runs](./phase.md#test-runs) | confirmed (run 7) |
| 6 | No assertion, class, scenario or requirement weakened | pass | the changes of the test file only add inputs and tests | confirmed (run 7) |
| 7 | Each `first` test red for the right reason; each mutant killed | pass | 184 mutants for 46 tests, all killed | n/a — self-check |
| 8 | `test_register.py sync --final` at level full | pass | `ok`, exit 0, 0 divergences | n/a — self-check |
| 9 | No new dependency | pass | standard library only | confirmed (run 7) |
| 10 | No waiver | pass | none | n/a — bundle-internal |
| 11 | All suites and the guardrail check | pass | at 072ed15: no unexpected failure; exception stated in [test runs](./phase.md#test-runs) | n/a — self-check |
| 12 | Samples | pass | regenerated; no file changed | confirmed (run 7) |
| 13 | Fences | pass | FR-38 and FR-39; none crossed | n/a — bundle-internal |
| 14 | State and index | pass | updated with this commit | n/a — bundle-internal |
| noticed-1 | A form feed or a no-break space before a `#region` with a `;` and a bracket in its name gives the next method a gap | no change: a gap is safe, and the form hardly occurs | `skills/arch/csharp_path.py` | — |
| noticed-2 | For a lambda that the method only stores or returns, the STE sentence of a `state-dependent` rule still says that the operation acts differently | no change: the sentence is older than this change; the reference limits the DSL text | `skills/arch/rule-dsl.md` | — |
| noticed-3 | A `#region` name in the form `Step (1; a) => b` is read as a method | no change: the member reader of the components scanner, as before this change | `skills/arch/arch-ontology-components/scripts/scan_csharp.py` | — |

**Claims**

- M-1 (row 5) · 46 markers, T-1 to T-46 · grep · 46 → confirmed (run 7)
- M-2 (row 5) · T-46 passes, and fails with the path module of 444d340 · two runs · OK, then red → confirmed (run 7)
- M-3 (row 6) · no assertion, class or limit of T-1 to T-45 removed or weaker since 444d340 · git diff · yes → confirmed (run 7)
- M-4 (row 12) · no sample changed since 444d340 · git diff --stat · yes → confirmed (run 7)
- M-5 (row 3) · a lambda or `delegate` block in a member of any form does not stop the scan, and its state changes and calls have no text · random members in both layers · yes → confirmed (run 7)
- M-6 (row 3) · a normal body keeps the text that it had at 444d340 · the same inputs on both versions · yes; two forms give a gap (noticed-1) → confirmed (run 7)
- M-7 (row 4) · each changed file is in the plan or in Deviation 5 · git diff --stat · yes → confirmed (run 7)
- M-8 (row 3) · the reference says what `depends on` does not show · inputs against the document · yes → confirmed (run 7)

<a id="retrospective-repair-7"></a>
# Retrospective repair 7

**Work completed:** the six forms of code of review 7 that gave a wrong text now give a right text or a gap; four new tests → [full detail](./phase.md#retrospective-repair-7)

## Self-check — repair 7

Self-check: done — 0 corrections.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions | pass | no `.speccen/extensions/implementation/` | n/a — self-check |
| 2 | Repair plan items ticked | pass | [plan](../phase-04-specification/phase.md#retrospective-repair-7) | n/a — bundle-internal |
| 3 | F-7.1 to F-7.7 corrected | pass | T-47 to T-50; [Retrospective repair 7](./phase.md#retrospective-repair-7) | n/a — self-check |
| 4 | Deviations | pass | none new; each changed file is in the plan | n/a — self-check |
| 5 | Planned tests written and passing | pass | [test runs](./phase.md#test-runs) | n/a — self-check |
| 6 | No assertion, class, scenario or requirement weakened | pass | the changes of the test file only add tests | n/a — self-check |
| 7 | Each `first` test red for the right reason; each mutant killed | pass | 204 mutants for 50 tests, all killed | n/a — self-check |
| 8 | `test_register.py sync --final` at level full | pass | `ok`, exit 0, 0 divergences | n/a — self-check |
| 9 | No new dependency | pass | standard library only | n/a — self-check |
| 10 | No waiver | pass | none | n/a — bundle-internal |
| 11 | All suites and the guardrail check | pass | at e218a13: no unexpected failure; exception stated in [test runs](./phase.md#test-runs) | n/a — self-check |
| 12 | Samples | pass | regenerated; no file changed | n/a — self-check |
| 13 | Fences | pass | FR-40 to FR-43; none crossed | n/a — bundle-internal |
| 14 | State and index | pass | updated with this commit | n/a — bundle-internal |

<a id="retrospective-repair-8"></a>
# Retrospective repair 8

**Work completed:** the forms of code of review 8 give a right text or a gap again, and the slow pattern is fast; four new tests → [full detail](./phase.md#retrospective-repair-8)

## Self-check — repair 8

Self-check: done — 0 corrections.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions | pass | no `.speccen/extensions/implementation/` | n/a — self-check |
| 2 | Repair plan items ticked | pass | [plan](../phase-04-specification/phase.md#retrospective-repair-8) | n/a — bundle-internal |
| 3 | F-8.1 to F-8.5 and F-8.7 corrected | pass | T-51 to T-54; [Retrospective repair 8](./phase.md#retrospective-repair-8) | n/a — self-check |
| 4 | Deviations | pass | none new; each changed file is in the plan | n/a — self-check |
| 5 | Planned tests written and passing | pass | [test runs](./phase.md#test-runs) | n/a — self-check |
| 6 | No assertion, class, scenario or requirement weakened | pass | the changes of the test file only add tests and inputs | n/a — self-check |
| 7 | Each `first` test red for the right reason; each mutant killed | pass | 257 mutants for 54 tests, all killed | n/a — self-check |
| 8 | `test_register.py sync --final` at level full | pass | `ok`, exit 0, 0 divergences | n/a — self-check |
| 9 | No new dependency | pass | standard library only | n/a — self-check |
| 10 | No waiver | pass | none | n/a — bundle-internal |
| 11 | All suites and the guardrail check | pass | at 0d55847: no unexpected failure; exception stated in [test runs](./phase.md#test-runs) | n/a — self-check |
| 12 | Samples | pass | regenerated; no file changed | n/a — self-check |
| 13 | Fences | pass | FR-44 to FR-47; none crossed | n/a — bundle-internal |
| 14 | State and index | pass | updated with this commit | n/a — bundle-internal |
