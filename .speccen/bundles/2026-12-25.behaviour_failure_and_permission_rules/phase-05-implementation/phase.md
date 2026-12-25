---
type: Phase
phase: "05 — Implementation"
status: COMPLETE
description: Failure and permission rules built as planned; one deviation: four older expectations changed
---

<a id="phase-top"></a>
# Behaviour failure and permission rules — Implementation

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Status | Evidence |
|---|---|---|---|
| — | — | — | No extensions for this phase |

## Project Conventions Re-Confirmation (Phase 05)

#### `.github/SECURITY.md`
**Re-Read:** ✓ — it has no rule for code. There is no `.claude/` folder. The decisions that apply are in [Phase 03](../phase-03-compliance-review/phase.md#adrs).

**Plan confirmed by the delegate** — 2026-12-25.

<a id="implementation-summary"></a>
## Implementation Summary

| Plan phase | Result |
|---|---|
| 1 Failing tests | T-1 to T-9 in `tests/arch-ontology/test_failure_and_permission.py`; each red on an assertion |
| 2 Scanner facts | calls with `this.`; `use` of a result; `does` of a `catch`; `access` attributes; `fault` member |
| 3 Rules and texts | the two kinds, three kinds of lines under "Needs attention", the texts and their gaps |
| 4 Pages, sample, documents | view, summary, index, counts; the invented `CateringManager`; ten documents |

Commit: eaa10c0. The red run is not a commit of its own: the output is in the table below.

**Sample.** The 17 rules that existed keep their id and their text (T-9). New: 6 `failure`, 3 `permission`, 3 `reject` and 2 `derive` rules, all on `CateringManager`.

**Suites.** `tests/arch-ontology`: 225 tests, 224 pass. The one failure, `test_layout_sizes_per_level`, also fails on the unchanged code. `tests/code-review` and
`tests/software-factory` pass. `tests/sdd-implementation` has 5 errors: Windows reads a UTF-8 output with another encoding. The same 5 occur on the unchanged code (eb8aab5).

<a id="retrospective-repair-1"></a>
### Retrospective repair 1

[Iteration 1](../phase-07-retrospective/retrospective-1.md) found two HIGH defects in scope. Commit 3360a58.

| Finding | Repair |
|---|---|
| F-1.1 | `_result_types` takes the overloads that accept the number of arguments; mixed results give one line and no rule |
| F-1.3 | one list of members and one count for each component of a contract |

The samples did not change. `tests/arch-ontology`: 227 tests, 226 pass; the one failure is the known one. `tests/code-review` and `tests/software-factory` pass.

<a id="deviations"></a>
## Deviations

### Deviation 1 — 2026-12-25

| | |
|---|---|
| **Plan item** | Phase 2, the existing behaviour tests stay green |
| **Reason** | Four older expectations describe the state before this change |
| **Change** | `test_rule_dsl.py`: a call `this._orders.Cancel(1)` in a handler was expected to be invisible; now it must be in the text. `test_ontology_navigation.py`: the old snapshot is compared without the two new kinds. `test_components_ontology.py`: the sample has 16 components with a contract and 45 chains (was 14 and 37) |
| **Why** | The plan's Why still holds: the first is the correction of P02-1, the others follow from new rules and a larger sample |
| **Reach** | local |
| **Decision** | APPROVED (delegated) — no scenario, contract or scope changes; the first expectation is stricter than before → [DD-7](../decisions.md#dd-7) |

<a id="adrs-raised"></a>
## ADRs raised in this phase

None.

<a id="test-runs"></a>
## Test runs

| ID | Check | Result | Commit | Evidence |
|---|---|---|---|---|
| T-1 | red-first | red | eaa10c0 | `AssertionError: 0 != 1` (no failure rule) — seen before the code, in the working tree |
| T-2 | red-first | red | eaa10c0 | `AssertionError: {} != {'Checked': ('return', None), …` — seen before the code, in the working tree |
| T-3 | red-first | red | eaa10c0 | `AssertionError: {} != {'Empty': ('ignore', None, …` — seen before the code, in the working tree |
| T-4 | red-first | red | eaa10c0 | `AssertionError: Lists differ: [] != ['on OrderManager.Read…` — seen before the code, in the working tree |
| T-5 | red-first | red | eaa10c0 | `AssertionError: 0 != 1` (no line) — seen before the code, in the working tree |
| T-6 | red-first | red | eaa10c0 | `AssertionError: 0 != 1 : Stored` — seen before the code, in the working tree |
| T-7 | red-first | red | eaa10c0 | `AssertionError: False is not true` (no failure rule); again later: the text of the sequence was a gap with `this.` — seen before the code, in the working tree |
| T-8 | red-first | red | eaa10c0 | `AssertionError: Tuples differ: (None, None) != (1, 1)` — seen before the code, in the working tree |
| T-9 | red-first | red | eaa10c0 | `AssertionError` (no failure rule in the sample) — seen before the code, in the working tree |
| T-1 | green | pass | eaa10c0 | `python -I -m unittest discover -s tests/arch-ontology -p test_failure_and_permission.py` |
| T-2 | green | pass | eaa10c0 | `python -I -m unittest discover -s tests/arch-ontology -p test_failure_and_permission.py` |
| T-3 | green | pass | eaa10c0 | `python -I -m unittest discover -s tests/arch-ontology -p test_failure_and_permission.py` |
| T-4 | green | pass | eaa10c0 | `python -I -m unittest discover -s tests/arch-ontology -p test_failure_and_permission.py` |
| T-5 | green | pass | eaa10c0 | `python -I -m unittest discover -s tests/arch-ontology -p test_failure_and_permission.py` |
| T-6 | green | pass | eaa10c0 | `python -I -m unittest discover -s tests/arch-ontology -p test_failure_and_permission.py` |
| T-7 | green | pass | eaa10c0 | `python -I -m unittest discover -s tests/arch-ontology -p test_failure_and_permission.py` |
| T-8 | green | pass | eaa10c0 | `python -I -m unittest discover -s tests/arch-ontology -p test_failure_and_permission.py` |
| T-9 | green | pass | eaa10c0 | `python -I -m unittest discover -s tests/arch-ontology -p test_failure_and_permission.py` |
| T-10 | red-first | red | 3360a58 | 4 of 7 cases: `Lists differ: [('failure:OrderManager.Place->OrderAccess.Save@fault', 'ignore')] != []` — seen before the repair, in the working tree |
| T-11 | red-first | red | 3360a58 | 3 of 4 cases: `Lists differ: [] != ['ArchiveManager.Cancel']` — seen before the repair, in the working tree |
| T-10 | green | pass | 3360a58 | `python -I -m unittest discover -s tests/arch-ontology -p test_failure_and_permission.py` |
| T-11 | green | pass | 3360a58 | the same command: 11 tests, OK |

<a id="outcome"></a>
## Outcome

The behaviour layer finds both kinds, in code with and without `this.`, and lists ignored faults and missing authorization.

<a id="open-items"></a>
## Open Items

| # | Item | Where it goes |
|---|---|---|
| P02-1 | [P02-1 \| The domain scanner also misses calls with `this.`] | pull request |
| P05-1 | [P05-1 \| `this.Helper()`: the calls in an own method called with `this.` are on no chain, in the components layer too] | pull request |
