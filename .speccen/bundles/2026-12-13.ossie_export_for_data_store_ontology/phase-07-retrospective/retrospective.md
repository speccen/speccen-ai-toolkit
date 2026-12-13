---
type: Retrospective
phase: "07 — Retrospective"
status: COMPLETE
assessment: CHANGES REQUESTED
description: The Ossie export meets the plan, the five ADRs and the conventions; one MEDIUM defect (reserved-word identifiers unquoted) and nine minor findings
---

# ossie export for data store ontology — Retrospective

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Date:** 2026-12-13
**Reviewer:** Peter VYVEY (with Claude Opus 5.5 co-review)
**Branch/Commit:** `main` at `fc59471` (implementation `f23e509`, `a301a76`; merged `eb3539b`)

## Summary

| Field | Value |
|---|---|
| Overall Assessment | CHANGES REQUESTED — proposed; the Architect decides |
| Critical | 0 |
| High | 0 |
| Medium | 1 |
| Low | 7 |
| Info | 6 |

**Key findings:** the export does what the request, R-1 – R-9 and the five ADRs ask, and the delegated decisions hold. A table or column named like a SQL reserved word (`order`, `user`, `group`) is written unquoted, so its expression is not valid SQL (R-2). The quoting rule has no CI test.

## Findings by Severity

### MEDIUM

#### Reserved-word identifiers are written unquoted in `source` and `expression.sql`
| | |
|---|---|
| **File** | `skills/arch/arch-ontology-data-store/scripts/ossie_export.py:70-75, 127, 136` |
| **Description** | `_quote` quotes a name only when it is not a regular identifier (`[A-Za-z_][A-Za-z0-9_]*`). A table or column named `order`, `user`, `group`, `select` or `end` is written bare, which is not a valid SQL expression. The committed sample already holds bare `position`, `day` and `name`. |
| **Evidence** | Reproduced in the main session: table `public.order` with columns `user`, `group` gives `"source": "Db.public.order"`, `"expression": {"sql": "user"}`, `{"sql": "group"}`. The official validator was not run (sqlglot is not installed). |
| **Recommendation** | Quote every part of `source` and every column expression, or also quote reserved words. Quoting always also closes Phase 05 open item R-1 (mixed case on PostgreSQL). Add a test. |
| **Reference** | DD-9; ADR `ossie_names`; R-2 ("every name it refers to SHALL resolve"); Phase 05 open item R-1 |

### LOW

#### No CI test for the quoting rule
| | |
|---|---|
| **File** | `tests/arch-ontology/test_ossie_export.py (absent)` |
| **Description** | Phase 03 lists "a name that is not a regular identifier (quoted, DD-9)" as an edge case. The Test Plan dropped it; only the one-off official-validator run outside the repository exercised it. |
| **Evidence** | No test name, fixture or assertion holds a non-regular name, `"…"` quoting or `""` doubling. |
| **Recommendation** | Add one test: a name with a space, a dot and a `"`, and a reserved word. |
| **Reference** | phase-03 `#domain`; phase-04 Test Plan |

#### A dot in a schema, table or column name ends up in a dataset or field name
| | |
|---|---|
| **File** | `skills/arch/arch-ontology-data-store/scripts/ossie_export.py:118, 122` |
| **Description** | ADR `ossie_names` gives as context that a dot in a dataset name clashes with `dataset.field` qualification; the code does not handle it. |
| **Evidence** | Schema `a.b`, table `c`, column `x.y` give dataset `a.b_c` and field `x.y`. |
| **Recommendation** | Replace `.` in logical names with `_` and keep the physical name in `source` and the expression, or record that it is accepted. |
| **Reference** | ADR `ossie_names` (Context) |

#### New leak-check false positive from the export's fixed words
| | |
|---|---|
| **File** | `skills/arch/arch-ontology-data-store/scripts/ossie_export.py:172-177; inspect_datastore.py:680` |
| **Description** | Passwords are matched as substrings, and `ossie.json` adds fixed words that `schema.json` lacks (`metrics`, `Catalog`, `Opaque`, `ManyToOne`, `datatype`). A password equal to one of them now aborts the run (exit 4) with a message that blames a name. Nothing leaks. |
| **Evidence** | `find_secrets(render(fixture), {"metrics": "password"})` → `{'password'}`; on `schema.json` → `set()`. |
| **Recommendation** | Accept it and name it in the message, or check only the schema-derived parts. |
| **Reference** | R-7 |

#### Apache-2.0 file vendored without a licence copy
| | |
|---|---|
| **File** | `tests/arch-ontology/fixtures/ossie/README.md:7` |
| **Description** | The README names the licence but includes neither its text nor the upstream NOTICE. Apache-2.0 §4(a) requires a copy of the licence (§4(d) the NOTICE, if any). The repository is MIT. |
| **Evidence** | No `LICENSE`/`NOTICE` file in `tests/arch-ontology/fixtures/ossie/`. |
| **Recommendation** | Add `LICENSE-APACHE-2.0` (and the NOTICE, if upstream has one) next to the schema. |
| **Reference** | DD-20; ADR `ossie_validation_without_dependency` |

#### T-4 tests only the negative cases of R-4
| | |
|---|---|
| **File** | `tests/arch-ontology/test_ossie_export.py:209-222` |
| **Description** | No test shows that an unfiltered plain unique index (not the primary key) becomes a `unique_keys` entry, or that an expression index is left out. |
| **Evidence** | The code is right (reviewer repro: `[['b']]`); the test does not prove it. |
| **Recommendation** | Add the positive case to T-4. |
| **Reference** | R-4; DD-13 |

#### `_snake` duplicates `ontology_files.snake`
| | |
|---|---|
| **File** | `skills/arch/arch-ontology-data-store/scripts/ossie_export.py:183-186; ontology_files.py:33-36` |
| **Description** | Identical today; if they drift, the model `name` and the folder name differ. |
| **Evidence** | Both checked on 5 inputs. |
| **Recommendation** | Reuse one, or derive the name from the folder. |
| **Reference** | simplicity |

#### [Delegation] DD-9 (quoting) was rated not material
| | |
|---|---|
| **File** | `delegated-decisions.md#dd-9` |
| **Description** | DD-9 fixes the text of `source` and the expressions, which is part of the output contract; DD-22, which only refines it, was rated MATERIAL — unconfirmed. Its cited basis ("quote only when needed", ANSI `"`) does not cover reserved words, and the gap (finding 1) reached the Architect only in bulk adoption. |
| **Evidence** | DD-9 Materiality row: not material; DD-22: MATERIAL — unconfirmed. |
| **Recommendation** | Re-open DD-9 with finding 1. |
| **Reference** | DD-9; DD-22 |

### INFO

#### T-7 cannot show that `ossie.json` is in the leak check
| | |
|---|---|
| **File** | `tests/arch-ontology/test_ossie_export.py:141-151` |
| **Description** | The secret `Booking` is also in `schema.json`, so the run fails whether or not `ossie.json` is checked. The R-7 scenario (a leak writes nothing) holds; the ordering rests on gate-check K-4 and `inspect_datastore.py:676-680`. |
| **Evidence** | — |
| **Recommendation** | Accept (the export is a pure function of `schema.json`), or note it under Not covered. |
| **Reference** | R-7 |

#### Weak description assertion
| | |
|---|---|
| **File** | `tests/arch-ontology/test_ossie_export.py:245` |
| **Description** | `assertIn("1 foreign key", …)` also passes on "11 foreign keys". |
| **Evidence** | — |
| **Recommendation** | Assert the full sentence. |
| **Reference** | R-5 |

#### Unused variable in the schema checker
| | |
|---|---|
| **File** | `tests/arch-ontology/test_ossie_export.py:107` |
| **Description** | `need` is never used. |
| **Evidence** | — |
| **Recommendation** | Remove it. |
| **Reference** | code quality |

#### A missing referenced column passes through silently
| | |
|---|---|
| **File** | `skills/arch/arch-ontology-data-store/scripts/ossie_export.py:168` |
| **Description** | `fields_of[ref].get(c, c)` writes a non-field name when the referenced column is missing; line 167 fails hard in the same case. |
| **Evidence** | Reviewer repro: `['zz']`. |
| **Recommendation** | Use `[c]` for consistency. |
| **Reference** | code quality |

#### A foreign key that contains a declared key stays ManyToOne
| | |
|---|---|
| **File** | `skills/arch/arch-ontology-data-store/scripts/ossie_export.py:154, 160` |
| **Description** | FK `(a, b)` with primary key `(a)` gives `ManyToOne`. This follows DD-12 ("equal"); cardinality is informational in Ossie. |
| **Evidence** | — |
| **Recommendation** | No change. |
| **Reference** | DD-12 |

#### The CLI shows a traceback
| | |
|---|---|
| **File** | `skills/arch/arch-ontology-data-store/scripts/ossie_export.py:198, 213` |
| **Description** | `python ossie_export.py <folder>` without `schema.json` raises `FileNotFoundError`. |
| **Evidence** | — |
| **Recommendation** | Print a one-line error. |
| **Reference** | code quality |

## Compliance Assessment

- **Project conventions:** followed. Standard library only; deterministic output (sorted, indent 2, no timestamps; T-7 checks byte-identical reruns); generated, never edited; `ossie.json` joins the leak check before any write and a stale file is removed only after it (`inspect_datastore.py:676-688`); SKILL.md documents the file.
- **Implementation Plan alignment:** aligned. All plan items are in the code; the changed files match the plan (create 5, modify 8); three deviations recorded (DD-21 – DD-23); no scope creep, no new dependency.
- **ADR compliance:** all five honoured — `schema_json_stays_source` (nothing reads `ossie.json` back; T-1), `ossie_version_0_3_0_dev0` (`OSSIE_VERSION`, vendored schema unchanged), `ossie_file_json_next_to_schema`, `ossie_names` (with the dot caveat, finding 3), `ossie_validation_without_dependency` (the checker covers every keyword the vendored schema uses and fails loudly on others).
- **Delegation:** held up. DD-1 – DD-23 match the code (DD-8 – DD-18 checked one by one). The material decisions (DD-6, DD-7, DD-8, DD-15, DD-22) were taken under `stops: proceed` and adopted by the Architect. Six gate-check rows re-verified (Phase 02 K-1, K-9; Phase 04 row 2; Phase 05 test runs, K-5, K-6/K-9): all confirmed. One rating question: DD-9 (finding 8). DD-9's external basis (`expression_language.md:94`) could not be checked offline.
- **Tests:** T-1 – T-10 present with markers; classes fit (proof-1 rows seen red first — rerun at `f23e509` confirms 10 red); assertions trace to requirements, not to the code. Gaps: findings 2, 6, 9. Suite: 72 tests OK.

## Change Delta (`a301a76..fc59471`)

No change touched the export itself: `ossie_export.py`, the Ossie part of `inspect_datastore.py`, `test_ossie_export.py`, `fixtures/ossie/` and the sample `ossie.json` have no diff. The later edits came from the components-layer bundle.

| File | +/- | Type of change | Issue introduced? |
|---|---|---|---|
| `skills/arch/arch-ontology-data-store/scripts/ontology_files.py` | +10/-45 | refactor: index moved to the shared module | none — `write_ossie` call and `_store_intro` link kept |
| `skills/arch/ontology_index.py` | +140/-0 | new shared index | none — Ossie intro line and link kept |
| `skills/arch/arch-ontology-data-store/SKILL.md` | +2/-1 | store-line wording | none |
| `skills/sdd/sdd-governing-workflow/references/system-ontology.md` | +55/-10 | components-layer docs | none — `ossie.json` line kept |
| `README.md`, `examples/README.md` | +42/-6 | components rows | none |
| `examples/data-store-ontology/ontology/index.md` | +28/-13 | regenerated | none — sample test green |

## Recommendations

- **Must Fix (blocking):** none.
- **Should Fix (non-blocking):**
  1. Quote reserved words — or every identifier — in `source` and `expression.sql` (finding 1), with a test for non-regular names and reserved words (finding 2); decide whether this re-opens DD-9 / ADR `ossie_names` (finding 8).
  2. Add the Apache-2.0 licence copy next to the vendored schema (finding 5).
- **Consider (optional):** findings 3, 4, 6, 7 and the INFO items.

## Approval Status

| | |
|---|---|
| Status | CHANGES REQUESTED (proposed) |
| Rationale | The export is correct for regular names and meets the plan and ADRs; a common class of column names (reserved words) produces invalid SQL expressions, against R-2. |
| Next steps | The Architect decides the assessment and whether the quoting fix re-opens DD-9 / ADR `ossie_names`; a small follow-up bundle can fix findings 1, 2 and 5. |
