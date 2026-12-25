---
type: Phase
phase: "05 — Implementation"
status: COMPLETE
description: Sequence diagrams generated for each operation; configuration values left out; four local deviations
---

<a id="phase-top"></a>
# Operation sequence diagrams — Implementation

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Applied | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

## Project Conventions Re-Confirmation (Phase 05)

#### `.github/SECURITY.md`
**Re-Read:** ✓ — it has no rule for code. There is no `.claude/` folder. The decisions that apply are in [Phase 03](../phase-03-compliance-review/phase.md#adrs).

**Plan confirmed by the delegate** — 2026-12-25.

<a id="implementation-summary"></a>
## Implementation Summary

| Part | Result |
|---|---|
| Failing tests | T-1 to T-8 in `tests/arch-ontology/test_sequence_diagrams.py`; each seen red |
| Flow facts | `scan_flow.py` (new, loaded by `scan_behaviour.py`): calls, own methods, methods that get a component, stops, `catch` clauses, events; two public methods in `csharp_path.py` |
| Model | `flows` in `behaviour.json`, `flow` on each operation; lines under "Needs attention" for calls without a record; the limit of the step tree |
| Drawing | `render_sequence.py` (new): SVG text, no script; a card has the full width |
| Configuration values | `config_values.py` (new), used by the three commands; a clearer message when a given name is the cause |
| Line endings | LF from each writer of the ontology |
| Example | `CateringManager.RepeatForSeason` has each kind of step; all four sample ontologies rebuilt |
| Documents | three skills, `README.md`, `ARCHITECTURE.md`, `examples/README.md`, `system-ontology.md` |

Commits: 1ddbe4d, and the commit after it for the line endings of one sample builder. The red run is not a commit of its own.

**Comparison with the mock-up.** The three commands ran on the codebase of the mock-up, outside this repository. They write; no
value of its configuration is in a file. The generated import flow has 15 of the 17 steps of the mock-up, in the same order, with the
same lanes, the ignored fault of the save in red, and "no rule" at the checks that the mock-up marks as open. It has more detail: also
the stops in the called components. The two other steps are the event after the import and its handler. The code takes this event
from a list at run time, so its text does not show which event it is (P05-1).

**Scan time** on 2,710 files: 111 s with the flows, 108 s without them, measured side by side.

**Suites.** `tests/arch-ontology`: 237 tests on Windows and in a clone with LF; one failure, `test_layout_sizes_per_level`, which also fails on the
unchanged code on this computer. `tests/code-review` and `tests/software-factory` pass. `tests/sdd-implementation` has the same 5 errors as the unchanged
code: Windows reads a UTF-8 output with another encoding.

**Looked at in a browser:** three diagrams, in light and dark. Corrected after that: boxes that overlapped on the last lane, names broken in the middle, and "yes" at a stop without a test.

**Retrospective repair 1** (commits f9d921f and 0b364c1). The place of a stop, the forms of a call, the clause of a stop, the type of the object, and the forms of a
configuration value. `tests/arch-ontology` has 242 tests now: on Windows and with LF only `test_layout_sizes_per_level` fails, as before. On the checked
codebase the flows have more steps (own methods with `this.`, and an interface with three classes); no component call or stop that was there before is lost. The first version also
showed methods that extend a data object as calls of a component; that is corrected. The import flow still has the same 15 steps of the mock-up, in the same order.

**Retrospective repair 2** (commit 572987c). The class that runs selects the method; an overload opens only when it takes the number of arguments; an
inherited call after `=>`, `?` or `??` is a step; `nameof` and a local function are not. All six findings of the second review are repaired. `tests/arch-ontology` has 244 tests now, with the
same one failure as before, on Windows and with LF. On the checked codebase no step was lost, and seven more methods are open below an operation.

**Retrospective repair 3** (commit d4aa670). Fields and properties of a base class; one rule for a local function; type arguments of three levels; an own
method as an argument; code in an interpolated text; the class that runs for an abstract class. `tests/arch-ontology` has 246 tests now, with the same one failure as before, on Windows
and with LF. On the checked codebase no step was lost, and one call in an interpolated text is new.

**Small repairs after the approval** (commits 1362357 and a471629, [DD-18](../decisions.md#dd-18)). A method that the code uses as a value is a step in each common form. T-16 has 56 forms now; each new
row was red before its repair. The full suite and the checked codebase give the same result as before.

<a id="deviations"></a>
## Deviations

### Deviation 1 — 2026-12-25

| | |
|---|---|
| **Plan item** | R-6, large operations |
| **Reason** | The step tree in `behaviour.json` and in the pages existed before this change. It doubles with each repeated call, so the command never ended on the code of T-6. The plan spoke of the diagram only |
| **Change** | After 2,000 steps of one operation, a method that is in the tree already is not opened again: `steps` is empty and `repeated` is true. No example and no operation of the checked codebase gets there |
| **Why** | The plan's Why holds: a scan must end. It is the rule of DD-7 for the tree |
| **Reach** | local |
| **Decision** | APPROVED (delegated) — an addition; a tree below the limit does not change |

### Deviation 2 — 2026-12-25

| | |
|---|---|
| **Plan item** | DD-8, the files with LF |
| **Reason** | A sample holds files of more than one writer, and the tests compare all of them |
| **Change** | The data store page writers, the shared index and the data store sample write LF too |
| **Why** | DD-8 says "the commands"; these are the files that the same commands write |
| **Reach** | local |
| **Decision** | APPROVED (delegated) — the same decision, in the places that it needs |

### Deviation 3 — 2026-12-25

| | |
|---|---|
| **Plan item** | The three earlier tests that expect exit code 4 |
| **Reason** | Two more tests had the same expectation: `test_files_determinism_leak_and_certification` and `test_code_that_the_text_cannot_show` |
| **Change** | All five now demand: exit code 0, no form of the value in any file, and the fixed word where the value was. Also: 48 chains in the sample (was 45), and the page reader of a test skips the text of tooltips |
| **Why** | The scope that the Architect confirmed changes this result |
| **Reach** | local |
| **Decision** | APPROVED (delegated) — the assertion that no value is written stays, and looks at more forms |

### Deviation 4 — 2026-12-25

| | |
|---|---|
| **Plan item** | T-6 and T-7 as written |
| **Reason** | Mistakes in the setup of the tests: the circle was not reachable from an operation, and one case ran no command |
| **Change** | A manager calls the circle; the refused case runs the command with the value as the name of the codebase. Links are compared after decoding |
| **Why** | The scenarios R-6 and R-7 do not change |
| **Reach** | local |
| **Decision** | APPROVED (delegated) — no assertion is weaker |

<a id="adrs-raised"></a>
## ADRs raised in this phase

None.

<a id="test-runs"></a>
## Test runs

| ID | Check | Result | Commit | Evidence |
|---|---|---|---|---|
| T-1 | red-first | red | f6397a0 | no diagram in the page — seen before the code, in the working tree |
| T-2 | red-first | red | f6397a0 | no diagram in the page — seen before the code, in the working tree |
| T-3 | red-first | red | f6397a0 | no diagram in the page — seen before the code, in the working tree |
| T-4 | red-first | red | f6397a0 | no diagram in the page — seen before the code, in the working tree |
| T-5 | red-first | red | f6397a0 | no diagram in the page — seen before the code, in the working tree |
| T-6 | red-first | red | f6397a0 | the command did not end in 100 s; the step tree doubles with each method — seen before the code, in the working tree |
| T-7 | red-first | red | f6397a0 | exit code 4, "would contain a configuration value" — seen before the code, in the working tree |
| T-8 | red-first | red | f6397a0 | no diagram in the committed example — seen before the code, in the working tree |
| T-1 | green | pass | 1ddbe4d | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-2 | green | pass | 1ddbe4d | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-3 | green | pass | 1ddbe4d | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-4 | green | pass | 1ddbe4d | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-5 | green | pass | 1ddbe4d | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-6 | green | pass | 1ddbe4d | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-7 | green | pass | 1ddbe4d | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-8 | green | pass | 1ddbe4d | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-9 | red-first | red | 43debfe | the stop came before `Find` — seen before the repair, in the working tree |
| T-10 | red-first | red | 43debfe | no step for the interface with two classes — seen before the repair, in the working tree |
| T-11 | red-first | red | 43debfe | the filter was not in the text — seen before the repair, in the working tree |
| T-12 | red-first | red | 43debfe | the steps of another class were shown — seen before the repair, in the working tree |
| T-13 | red-first | red | 43debfe | `cd{12345` was in `behaviour.json` — seen before the repair, in the working tree |
| T-1 | green | pass | 0b364c1 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-2 | green | pass | 0b364c1 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-3 | green | pass | 0b364c1 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-4 | green | pass | 0b364c1 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-5 | green | pass | 0b364c1 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-6 | green | pass | 0b364c1 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-7 | green | pass | 0b364c1 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-8 | green | pass | 0b364c1 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-9 | green | pass | 0b364c1 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-10 | green | pass | 0b364c1 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-11 | green | pass | 0b364c1 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-12 | green | pass | 0b364c1 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-13 | green | pass | 0b364c1 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-14 | red-first | red | fa9e243 | the base version of `After` was shown — seen before the repair, in the working tree |
| T-15 | red-first | red | fa9e243 | no step for `Log` after `=>` — seen before the repair, in the working tree |
| T-1 | green | pass | 572987c | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-2 | green | pass | 572987c | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-3 | green | pass | 572987c | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-4 | green | pass | 572987c | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-5 | green | pass | 572987c | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-6 | green | pass | 572987c | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-7 | green | pass | 572987c | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-8 | green | pass | 572987c | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-9 | green | pass | 572987c | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-10 | green | pass | 572987c | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-11 | green | pass | 572987c | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-12 | green | pass | 572987c | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-13 | green | pass | 572987c | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-14 | green | pass | 572987c | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-15 | green | pass | 572987c | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-16 | red-first | red | 572987c | 11 of the 43 forms were wrong — the new tests on the code before the repair |
| T-17 | red-first | red | 572987c | the base version of `Notify` was open — the new tests on the code before the repair |
| T-1 | green | pass | d4aa670 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-2 | green | pass | d4aa670 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-3 | green | pass | d4aa670 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-4 | green | pass | d4aa670 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-5 | green | pass | d4aa670 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-6 | green | pass | d4aa670 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-7 | green | pass | d4aa670 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-8 | green | pass | d4aa670 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-9 | green | pass | d4aa670 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-10 | green | pass | d4aa670 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-11 | green | pass | d4aa670 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-12 | green | pass | d4aa670 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-13 | green | pass | d4aa670 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-14 | green | pass | d4aa670 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-15 | green | pass | d4aa670 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-16 | green | pass | d4aa670 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-17 | green | pass | d4aa670 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-1 | green | pass | a471629 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-2 | green | pass | a471629 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-3 | green | pass | a471629 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-4 | green | pass | a471629 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-5 | green | pass | a471629 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-6 | green | pass | a471629 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-7 | green | pass | a471629 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-8 | green | pass | a471629 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-9 | green | pass | a471629 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-10 | green | pass | a471629 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-11 | green | pass | a471629 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-12 | green | pass | a471629 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-13 | green | pass | a471629 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-14 | green | pass | a471629 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-15 | green | pass | a471629 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-16 | green | pass | a471629 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |
| T-17 | green | pass | a471629 | `python -I -m unittest discover -s tests/arch-ontology -p test_sequence_diagrams.py`; Windows and LF |

<a id="outcome"></a>
## Outcome

`view.html` of the behaviour layer has a generated sequence diagram for each operation, and the scan no longer refuses code because of configuration values.

<a id="open-items"></a>
## Open Items

| # | Item | Where it goes |
|---|---|---|
| P05-1 | [P05-1 \| An event that the code takes from a list or a mapper is not in a diagram] | pull request; documented in the skill |
| P05-2 | [P05-2 \| The components layer has no record of a call through a lazy field or a given component, so no rule covers it] | pull request |
