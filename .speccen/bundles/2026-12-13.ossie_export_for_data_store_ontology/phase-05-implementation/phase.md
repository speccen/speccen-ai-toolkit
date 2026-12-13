---
type: Phase
phase: "05 — Implementation"
status: COMPLETE
description: ossie_export.py built and wired into write_outputs and regenerate; T-1 – T-10 red first, then green; official Ossie validator passes on three exports; three deviations decided under delegation
---

<a id="phase-top"></a>
# ossie export for data store ontology — Implementation

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| none | — | `.speccen/extensions/` does not exist |

## Project Conventions Re-Confirmation (Phase 05)

#### `.claude/`
**Read:** the folder does not exist.

#### `.github/SECURITY.md`
**Read:** ✓ — re-read; nothing binds this change beyond "Secrets or credentials committed to the
repository" (the export passes the existing leak check, R-7).

#### `.github/workflows/arch-ontology.yml`
**Read:** ✓ — `python -I -m unittest discover -s tests/arch-ontology`, no dependency installation;
the new test module runs under it unchanged.

Skill rules re-read: rule 5 "**Facts only.**" and rule 6 "No file has a timestamp" — both hold
for `ossie.json` (T-5, T-7).

Plan confirmed by the delegate — 2026-12-13.

<a id="implementation-summary"></a>
## Implementation Summary

| Plan phase | Commit | What was done |
|---|---|---|
| 1 Seams and failing tests | `f23e509` | vendored `ossie-schema.json` (byte-identical to Apache Ossie `fe77cfa`) with its README; `ossie_export.py` seams; `test_ossie_export.py` T-1 – T-10 with markers; all ten red, the 40 existing tests green |
| 2 The exporter | `a301a76` | `datatype`, `_regular`, `_quote`, `_unique`, `_keys`, `build`, `render`, `write_ossie`, CLI |
| 3 Wiring | `a301a76` | `write_outputs` renders `ossie.json` into `files` before the leak check, removes a stale one for an empty document, returns it; `ontology_files`: docstring, `_store_intro` link, `INDEX_INTRO` line, `build_index` link, `regenerate` calls `write_ossie` |
| 4 Documents and sample | `a301a76` | `SKILL.md` (description, tree, paragraph, "What the script records", regenerate note), `system-ontology.md` tree, `README.md`, `examples/README.md`; `make_sample.py` rerun: `ossie.json` added, `summary.md` and `index.md` link it, `view.html` unchanged |
| 5 Validation | `a301a76` | full suite 50/50; `node --check` on the viewer modules; official validator (below); test register |

**Official Ossie validator** (Apache Ossie `validation/validate.py` at `fe77cfa`, in a throwaway
virtual environment in the session scratchpad with `pyyaml 6.0.4`, `jsonschema 4.26.0`,
`sqlglot 30.40.0` — outside the repository, not in CI):

| Document | Result |
|---|---|
| `examples/.../harbour_events/ossie.json` (26 datasets, 34 relationships) | `Validation PASSED`, exit 0 |
| the fixture's export (4 datasets, 3 relationships) | `Validation PASSED`, exit 0 |
| the T-6 name-collision document plus a table `"Odd Name"` with column `"my col"` | `Validation PASSED`, exit 0, one warning: `'"ID"' is the source column, not the field 'Id' defined as '"Id"'` — the intended meaning: the field `ID_2` reads the source column `ID` |

<a id="deviations"></a>
## Deviations

### Deviation 1 — 2026-12-13

| | |
|---|---|
| **Plan item** | T-3 row and the R-3 scenario: "`source` `ontology_fixture.dbo.Venue`" |
| **Actual** | The fixture's database is `OntologyFixture`; `ontology_fixture` is its folder name. R-3's requirement text and DD-9 say `source` is `<database>.<schema>.<name>`, so the source is `OntologyFixture.dbo.Venue`. |
| **Impact** | None on behaviour: the scenario's example misrecorded the rule it illustrates. T-3 asserts `OntologyFixture.dbo.Venue`, which follows R-3's SHALL text. |
| **Decision** | APPROVED (delegated) — a repair of how the scenario recorded R-3; the requirement, the contract and the scope are unchanged — [DD-21](../delegated-decisions.md#dd-21) |

### Deviation 2 — 2026-12-13

| | |
|---|---|
| **Plan item** | DD-9 / plan 2.1: a field expression is bare when the column name is regular |
| **Actual** | When two columns of one table or view differ only in case (`Id`, `ID`), a bare name cannot tell them apart under Ossie's case-insensitive regular identifiers, so R-6's scenario ("its expression still names the exact column") would fail. Those columns are quoted (`"Id"`, `"ID"`) even though their names are regular. |
| **Impact** | Changes the expression text only for case-duplicate columns; every other name follows DD-9. The official validator accepts it (above). |
| **Decision** | APPROVED (delegated) — needed to meet R-6; the scenario, contract and scope are unchanged — [DD-22](../delegated-decisions.md#dd-22) |

### Deviation 3 — 2026-12-13

| | |
|---|---|
| **Plan item** | Plan 1.3: the test checker resolves `$ref` to `#/$defs/…` |
| **Actual** | The vendored schema also uses deeper pointers (`#/$defs/SemanticModel/properties/name`); the checker resolves any `#/…` JSON pointer. T-7 also gained an `is_file` assertion before it reads `ossie.json`, so it is red on an assertion rather than a `FileNotFoundError`. |
| **Impact** | Test helper only; no assertion of a Test Plan row changed. |
| **Decision** | APPROVED (delegated) — implementation detail of the test helper — [DD-23](../delegated-decisions.md#dd-23) |

<a id="test-runs"></a>
## Test runs

| ID | Check | Result | Commit | Evidence |
|---|---|---|---|---|
| T-1 | red-first | red | f23e509 | assertion: `ossie.json` is not a file |
| T-2 | red-first | red | f23e509 | `NotImplementedError` from the `build` seam |
| T-3 | red-first | red | f23e509 | `NotImplementedError` from the `build` seam |
| T-4 | red-first | red | f23e509 | `NotImplementedError` from the `build` seam |
| T-5 | red-first | red | f23e509 | `NotImplementedError` from the `build` seam |
| T-6 | red-first | red | f23e509 | `NotImplementedError` from the `build` seam |
| T-7 | red-first | error | 78fb2d8 | uncommitted test on top of 78fb2d8: `FileNotFoundError` reading `ossie.json` — wrong reason; assertion added (Deviation 3) |
| T-7 | red-first | red | f23e509 | assertion: "no ossie.json written" |
| T-8 | red-first | red | f23e509 | `NotImplementedError` from the `build` seam |
| T-9 | red-first | red | f23e509 | assertion: "SKILL.md does not name ossie.json" |
| T-10 | red-first | red | f23e509 | `NotImplementedError` from the `datatype` seam |
| T-1 | green | pass | a301a76 | `python3 -I -m unittest discover -s tests/arch-ontology` — 50 tests OK |
| T-2 | green | pass | a301a76 | same run |
| T-3 | green | pass | a301a76 | same run |
| T-4 | green | pass | a301a76 | same run |
| T-5 | green | pass | a301a76 | same run |
| T-6 | green | pass | a301a76 | same run |
| T-7 | green | pass | a301a76 | same run |
| T-8 | green | pass | a301a76 | same run |
| T-9 | green | pass | a301a76 | same run |
| T-10 | green | pass | a301a76 | same run |

Mutant checks: none required at level `light`.

<a id="adrs-raised"></a>
## ADRs raised in this phase

| ADR | Status | Reach | Decision |
|---|---|---|---|
| — | — | — | none |

DD-21 – DD-23 are local.

<a id="outcome"></a>
## Outcome

The export is built as planned: `ossie.json` next to `schema.json`, from both writers, inside the
leak check; the Proof tests went red first and are green; the official validator passes.

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| R-1 | `[R-1 \| Bare regular names on PostgreSQL]` — a bare mixed-case name such as `VenueId` is case-insensitive in Ossie, while PostgreSQL folds an unquoted name to lower case; a consumer that writes the expression unquoted into PostgreSQL SQL would miss a mixed-case column. DD-9 chose bare names; this is a residual risk for the review round | review round |
| ADRs | the five binding placeholders of Phase 03 | review round |
