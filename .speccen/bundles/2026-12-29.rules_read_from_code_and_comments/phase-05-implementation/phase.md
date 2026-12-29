---
type: Phase
phase: "05 — Implementation"
status: COMPLETE
description: The rules layer with its proof module, pages, start page list, skill and example; T-1 to T-8 are green
---

<a id="phase-top"></a>
# Rules read from code and comments — Implementation

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

### Project Conventions Re-Confirmation (Phase 05)

There is no `CLAUDE.md` and no `.claude/` file in the repository. `.github/SECURITY.md` has no rule for code. The active decisions named in
[Phase 02](../phase-02-code-analysis/phase.md#conventions) were read again. They give these limits: Python standard library only; anchors come from
`ontology_links.py`; every link has a provenance; outputs have no time stamp; no configuration value in an output; a format changes only by addition.

**Plan confirmed by the delegate** — 2026-12-29, on the basis of the brief and DD-1 to DD-9.

<a id="implementation-summary"></a>
## Implementation summary

| Plan phase | Result | Commit |
|---|---|---|
| 1 Seams and failing tests | two empty modules; 30 tests in 8 classes, all red | `a19c3ee` |
| 2 The proof | `skills/arch/proof.py` | `c614a44` |
| 3 The layer | `build_rules.py`, `render_rules.py` | `c614a44` |
| 4 Index, links and start page | one more layer; a search item can have an id; the list of differences with its filter, probable bugs first | `c614a44` |
| 5 Skill, example, documents | `SKILL.md`; 7 rules, 3 differences and 1 closed key in the example; the documents and the CI paths | `c614a44` |

The production code was drafted in a scratch folder while a separate test writer wrote the tests from the specification. The test writer did not see
the draft. The draft came into the repository only after the tests were red.

Both pages were looked at in a browser, in the light and in the dark theme.

<a id="deviations"></a>
## Deviations

### Deviation 1 — 2026-12-29

|     | Info |
| --- | --- |
| **Planned** | No change to the tests of the other layers. |
| **Actual** | `test_ontology_navigation.py` expects five views in the example and not four. It also checks each link from a view into the source: the line must exist. |
| **Reason** | The example has one more view, and it is the first view with links to source files. |
| **Impact** | None on the plan. The test checks more than before. |
| **Purpose preserved?** | Yes |
| **Reach** | `local` |
| **Decision** | APPROVED (delegated) — the example grew as the brief asks; no assertion is weaker |

<a id="adrs-raised"></a>
## ADRs raised in this phase

| ADR | Status | Reach | Decision |
|---|---|---|---|
| — | — | — | none |

<a id="test-runs"></a>
## Test runs

| ID | Check | Result | Commit | Evidence |
|---|---|---|---|---|
| T-1 | red-first | red | a19c3ee | `NotImplementedError` from `Reader.find` |
| T-2 | red-first | red | a19c3ee | `NotImplementedError` from `build_rules.main` |
| T-3 | red-first | red | a19c3ee | `NotImplementedError` from `build_rules.main` |
| T-4 | red-first | red | a19c3ee | `NotImplementedError` from `build_rules.main` |
| T-5 | red-first | red | a19c3ee | `NotImplementedError` from `build_rules.main` |
| T-6 | red-first | red | a19c3ee | `NotImplementedError` from `build_rules.main` |
| T-7 | red-first | red | a19c3ee | `NotImplementedError` from `build_rules.main` |
| T-8 | red-first | red | a19c3ee | assertion: the skill has no `SKILL.md`, the example has no `rules.txt` |
| T-1 | green | pass | c614a44 | `test_rules_reading.py`: 30 tests, OK |
| T-2 | green | pass | c614a44 | `test_rules_reading.py`: 30 tests, OK |
| T-3 | green | pass | c614a44 | `test_rules_reading.py`: 30 tests, OK |
| T-4 | green | pass | c614a44 | `test_rules_reading.py`: 30 tests, OK |
| T-5 | green | pass | c614a44 | `test_rules_reading.py`: 30 tests, OK |
| T-6 | green | pass | c614a44 | `test_rules_reading.py`: 30 tests, OK |
| T-7 | green | pass | c614a44 | `test_rules_reading.py`: 30 tests, OK |
| T-8 | green | pass | c614a44 | `test_rules_reading.py`: 30 tests, OK |
| T-1 | mutant | killed | c614a44 | `<<` takes the first hit and not the nearest one, `proof.py` `find`: line 3 in the place of 9 |

**Other suites.** All parts of `tests/arch-ontology` pass, also the guardrail check. `tests/code-review` (62) and `tests/software-factory` (144)
pass. `tests/sdd-implementation` (87) has 5 errors on this Windows computer. The same 5 errors are there at the base commit `26e7d55`.

<a id="open-items"></a>
## Open Items

| # | Item | Where it goes |
|---|---|---|
| P05-1 | [P05-1 \| Five tests of `tests/sdd-implementation` fail on Windows, also without this change] | the pull request, out of scope |

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Status | Evidence |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="outcome"></a>
## Outcome

The layer works from `rules.txt` to the start page. Each requirement has a green test.
