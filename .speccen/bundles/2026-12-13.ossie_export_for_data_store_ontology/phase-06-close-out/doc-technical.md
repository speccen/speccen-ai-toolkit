---
type: Doc
audience: technical
expandable: true
status: COMPLETE
description: ossie_export.py writes each data store as an Apache Ossie 0.3.0.dev0 semantic model, ossie.json, from schema.json; both writers call it inside the leak check
---

# ossie export for data store ontology — Technical Documentation (seed)

## Files Created
| File | Description |
|---|---|
| `skills/arch/arch-ontology-data-store/scripts/ossie_export.py` | The exporter: `datatype`, `build`, `render`, `write_ossie`, a CLI. Standard library only. |
| `tests/arch-ontology/test_ossie_export.py` | T-1 – T-10 and a small JSON-schema checker for the subset the Ossie schema uses. |
| `tests/arch-ontology/fixtures/ossie/ossie-schema.json` | Apache Ossie `core-spec/ossie-schema.json` at `fe77cfa`, byte for byte. |
| `tests/arch-ontology/fixtures/ossie/README.md` | The source, commit and licence of the vendored schema. |
| `examples/data-store-ontology/ontology/data-stores/harbour_events/ossie.json` | The sample output: 26 datasets, 34 relationships. |

## Files Modified
| File | Changes |
|---|---|
| `skills/arch/arch-ontology-data-store/scripts/inspect_datastore.py` | `write_outputs` puts `ossie.json` in the files under the leak check, removes a stale one for an empty store, and returns it. The docstring lists the file. |
| `skills/arch/arch-ontology-data-store/scripts/ontology_files.py` | `regenerate` writes `ossie.json`. The summary intro, the index intro and the index row link it. |
| `skills/arch/arch-ontology-data-store/SKILL.md` | The description, the file tree, one paragraph on the export, "What the script records" and the regenerate note. |
| `skills/sdd/sdd-governing-workflow/references/system-ontology.md` | The file tree names `ossie.json`; a phase never reads it. |
| `README.md`, `examples/README.md` | Name `ossie.json`. |
| `examples/data-store-ontology/ontology/index.md`, `.../harbour_events/summary.md` | Regenerated: they link `ossie.json`. |

## Files Deleted
| File | Reason |
|---|---|
| — | None. |

## Data Stores Changed
None.

## Deviations from Plan
- [Deviation 1](../phase-05-implementation/phase.md#deviations) — the R-3 scenario wrote the folder name (`ontology_fixture`) for the database name (`OntologyFixture`). T-3 follows the R-3 rule. Approved under delegation (DD-21).
- [Deviation 2](../phase-05-implementation/phase.md#deviations) — columns that differ only in case are quoted, so each expression names one exact column (R-6). Approved under delegation (DD-22, unconfirmed).
- [Deviation 3](../phase-05-implementation/phase.md#deviations) — the test checker resolves any `#/…` pointer; T-7 asserts the file exists before it reads it. Approved under delegation (DD-23).

## Learnings & Pitfalls (this feature)
- Apache Ossie's validator needs `pyyaml` and `jsonschema`. The CI installs nothing. A vendored, pinned schema and a small standard-library checker keep CI free of dependencies; run the real validator once, outside the repository, as evidence.
- Ossie resolves regular names without case. Two columns that differ only in case need quotes, or the expression cannot name one of them.
- An example value in an acceptance scenario must come from the fixture, not from a derived name such as the folder name.
- Residual risk: a bare mixed-case name such as `VenueId` is case-insensitive in Ossie, but PostgreSQL folds an unquoted name to lower case. A consumer that copies the expression unquoted into PostgreSQL SQL can miss the column. DD-9 chose bare names; the review round decides.

## Results (if measured)
| Metric | Before | After | Improvement |
|---|---|---|---|
| Formats per data store that tools other than speccen read | 0 | 1 (Apache Ossie) | +1 |
| Tests in `tests/arch-ontology` | 40 | 50 | +10 |
| Official Ossie validator on the sample | — | PASSED | — |
