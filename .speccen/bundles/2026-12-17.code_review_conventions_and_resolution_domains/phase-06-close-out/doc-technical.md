---
type: Doc
audience: technical
expandable: true
status: COMPLETE
description: Conventions domain, Resolution domain replacing Plan conformance, resolution.json (V-40 – V-47), pattern cap (V-28), concurrent units; 59 tests, 3 evals 3 of 3
---

# code-review conventions and resolution domains — Technical Documentation (seed)

## Files Created
| File | Description |
|---|---|
| `skills/code/code-review/references/domains/conventions/DOMAIN.md` | Conventions domain: rule sources, inferred rules (≥ 2 sibling files), CI-enforced rules `not_applicable`, gate, anchors (no critical; `pattern` capped at low), anti-patterns |
| `skills/code/code-review/references/domains/conventions/CLASSES.md` | 8 classes: naming, error-handling, layer-boundary, dependency-use, idiom, test-convention, formatting-layout, documentation |
| `skills/code/code-review/references/domains/resolution/DOMAIN.md` | Resolution domain (from Plan conformance): Feature / Fix / Refactoring checks, boundary with Testing, item status, anchors, anti-patterns 1 – 9 |
| `skills/code/code-review/references/domains/resolution/CLASSES.md` | 12 classes: the 6 renamed ones plus item-unaddressed, fix-ineffective, fix-symptom-only, fix-unpinned, refactor-behaviour-change, refactor-goal-missed |
| `skills/code/code-review/references/domains/resolution/INTENT.md` | Six intent sources in order (bundle, feature node, analysis, named path, PR, issues), read-only `gh`, intent items, kind, conflict rule (from `BLUEPRINTS.md`) |
| `tests/code-review/fixtures/conventions/order-api/**` | T-15 fixture: CLAUDE.md rules + lint workflow; 3 planted breaks, 2 decoys |
| `tests/code-review/fixtures/resolution/coupon-fix/**` | T-16 fixture: issue #42 export; symptom-only fix, unpinned fix, unaddressed item; 2 decoys |
| `tests/code-review/fixtures/resolution/order-intake/**` | T-17 fixture, moved from `fixtures/plan-conformance/order-intake/`; `expected.json` now names `resolution` |

## Files Modified
| File | Changes |
|---|---|
| `skills/code/code-review/SKILL.md` | Five domains; `Standard` / `Pick` (`Intent`, `Risk`); Rule 2 names GitHub text; intent and `Kind` question in Step 2; "at the same time" in Steps 3, 4, 6; merge rule in Step 4; `resolution.json` in Step 5; item counts in Step 7 |
| `skills/code/code-review/references/REVIEW-AND-VERIFY.md` | Data line names GitHub text; concurrency and barriers; one reviewer per intent item; Merging duplicates; The verifiers |
| `skills/code/code-review/references/RECON.md` | §3 Find the intent; §3a the `Kind` question; no-intent-source rule |
| `skills/code/code-review/references/RECORDS.md` | `pattern` reference kind and V-28; `resolution.json` schema (V-40 – V-47); fingerprint mapping |
| `skills/code/code-review/references/OUTPUT.md` | Report lists the Resolution section |
| `skills/code/code-review/scripts/review_tool.py` | `canonical_fp` (plan-conformance → resolution) in V-30 / V-31; V-28 pattern cap; `load_resolution`, V-40 – V-47; `## Resolution` render section |
| `tests/code-review/helpers.py` | `resolution_json()`, `as_resolution()`, `make_run` writes `resolution.json`; base run uses `resolution` |
| `tests/code-review/test_review_tool.py` | T-3, T-5, T-7 – T-11; existing tests follow the rename |
| `tests/code-review/test_skill_text.py` | T-1, T-2, T-4, T-6, T-12 – T-14, T-18; five domain names |
| `README.md` | Code-skills row names five domains and `resolution.json` |
| `ARCHITECTURE.md` | Code-skills section: five domains, `resolution.json` |

## Files Deleted
| File | Reason |
|---|---|
| `skills/code/code-review/references/domains/plan-conformance/{DOMAIN,CLASSES,BLUEPRINTS}.md` | Moved to `domains/resolution/` (DD-1, DD-17) |
| `tests/code-review/fixtures/plan-conformance/order-intake/**` | Moved to `fixtures/resolution/order-intake/` |

## Data Stores Changed
None.

## Deviations from Plan
- [Deviation 1](../phase-05-implementation/phase.md#deviations) — the domain count is five, not six; local; DD-20.
- [Deviation 2](../phase-05-implementation/phase.md#deviations) — Step 4 merges one cause raised twice before verification; local; DD-21, material and unconfirmed.

## Learnings & Pitfalls (this feature)
- L-1: a severity-only disagreement between verifier, record check and second verifier forces `needs_validation`, although all agree the defect holds (coupon F-3: low / high / medium).
- L-2: the Resolution anchors overlap for an acceptance item on an error path (a message detail vs an error input the intent names vs a behaviour missing entirely).
- L-3: one reviewer per intent item returns one cause from two items; merge before verification (Deviation 2).
- A record check caught an unsupported consequence sentence (order-api C-2: "handlers that catch AppError") — the second check is worth its cost.
- Orchestrator pitfall: when folding reviewer unit statuses into the ledger, keep the reviewer's own `reviewed_paths`; generic paths make the coverage critic report false gaps.

## Results (if measured)
| Metric | Before | After | Improvement |
|---|---|---|---|
| `tests/code-review` unit tests | 40 (main) | 59 | +19 test methods for the 15 planned unit and text tests; all green |
| Domains available | 4 | 5 | + Conventions; Plan conformance widened to Resolution |
| Conventions eval (T-15) | n/a | 3 of 3 found, 0 false confirmed | threshold ≥ 2 met |
| Resolution fix eval (T-16) | n/a | 3 of 3 found, 0 false confirmed | threshold ≥ 2 met |
| Resolution plan eval (T-17) | 3 of 3 (as Plan conformance) | 3 of 3, 0 false confirmed | kept |
| Review lead time | [pending developer measurement] | [pending developer measurement] | concurrency is in the text; not timed |
