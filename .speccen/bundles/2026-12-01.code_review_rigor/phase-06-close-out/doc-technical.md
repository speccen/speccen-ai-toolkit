---
type: Doc
audience: technical
expandable: true
status: COMPLETE
description: code-review rewritten as a domain review engine — Recon, isolated reviewers, coverage critic, fresh verifiers, validated JSON records, derived report — with four domain packages and fixture evals
---

# code-review-rigor — Technical Documentation (seed)

## Files Created
| File | Description |
|---|---|
| `skills/code/code-review/references/RECORDS.md` | The schema of `run.json`, `coverage-ledger.json` and `findings.json`, rules V-1 – V-31. |
| `skills/code/code-review/references/RECON.md` | Scope to `base..head`, changed units (symbols and module-level code), blueprint, companions, prior run. |
| `skills/code/code-review/references/REVIEW-AND-VERIFY.md` | Work orders for the domain reviewer, the coverage critic, the verifier and the record check; the inline fallback; the profiles. |
| `skills/code/code-review/references/OUTPUT.md` | Render, the assessment, GitHub issues and the pull-request comment, each after a confirmation, bodies by `--body-file`. |
| `skills/code/code-review/references/domains/security/` (15 files) | `DOMAIN.md`, `CLASSES.md`, `PROVENANCE.md`; 11 Cloudflare files copied verbatim at `c1c8a8c`; `LICENSE-cloudflare.txt`. |
| `skills/code/code-review/references/domains/plan-conformance/` (3 files) | `DOMAIN.md`, `CLASSES.md`, `BLUEPRINTS.md`. |
| `skills/code/code-review/references/domains/testing/` (2 files) | `DOMAIN.md`, `CLASSES.md`. |
| `skills/code/code-review/references/domains/reliability/` (2 files) | `DOMAIN.md`, `CLASSES.md`. |
| `skills/code/code-review/scripts/review_tool.py` | Standard-library tool: `validate` (exit 0/1/2), `render` (writes `review.md`), `issues` (body files for confirmed records only). |
| `tests/code-review/fixture_tool.py` | `prepare` builds a base/head git repository from a fixture; `score` matches records to planted defects one-to-one. |
| `tests/code-review/fixtures/` (4 fixtures, 25 files) | One small service per domain, 3 planted defects and 2 decoys each, `expected.json` with the test marker. |
| `tests/code-review/helpers.py`, `test_review_tool.py`, `test_fixture_tool.py`, `test_skill_text.py` | 40 unit tests for T-1 – T-18 and T-23 – T-30. |
| `.github/workflows/code-review.yml` | Runs `tests/code-review` on pull requests that change the skill or its tests. |

## Files Modified
| File | Changes |
|---|---|
| `skills/code/code-review/SKILL.md` | Rewritten: 10 resident rules, the domains table, Steps 1–7, re-runs, quality criteria. |
| `skills/sdd/sdd-retrospective/SKILL.md` | Step 6: issue bodies in files, `--body-file`, `gh label list`, labels created only after the confirmation. |
| `agents/speccen-worker.md` | The description names the code-review units: domain review, coverage critic, candidate verification, record check. |
| `README.md` | The code-review row, the `.speccen/reviews/` tree line and the section intro. |
| `ARCHITECTURE.md` | The code-skills section and the `.speccen/reviews/` tree line. |
| `.gitignore` | `__pycache__/` and `*.pyc` (Deviation 1). |

## Files Deleted
| File | Reason |
|---|---|
| — | None. Four `tests/code-review/__pycache__/*.pyc` files committed in 456da1c were removed from the index in 2444292; they were never on `main`. |

## Deviations from Plan
- [Deviation 1](../phase-05-implementation/phase.md#deviations) — `.gitignore` and the untracked `.pyc` files; DD-36.
- [Deviation 2](../phase-05-implementation/phase.md#deviations) — the T-18 text check is stronger after its mutant survived; DD-37.
- [Deviation 3](../phase-05-implementation/phase.md#deviations) — the reliability fixture carried a defect it did not plant; the fixture was fixed and the eval ran again; DD-38 (MATERIAL — unconfirmed).
- [Deviation 4](../phase-05-implementation/phase.md#deviations) — `RECON.md` makes module-level changes a unit; DD-39.
- [Deviation 5](../phase-05-implementation/phase.md#deviations) — the eval mutant survived; one family-mutant attempt; DD-40 (MATERIAL — unconfirmed).
- [Deviation 6](../phase-05-implementation/phase.md#deviations) — the Architect waived the mutant check of T-19 and T-20.

## Learnings & Pitfalls (this feature)
- A fixture for an agent eval must hold no defect beyond the planted ones. Otherwise a correct review scores a false confirmed.
- A class-row mutant does not isolate a class. A domain reviewer moves a defect that it understands to a neighbouring class. Security (`wildcard`, `access-control`) and Plan conformance (every class compares against the blueprint) overlap most.
- The coverage critic finds real gaps: module-level code in 3 of 4 evals, and the extra defect in the reliability fixture.
- Seed module-level units in Recon. A split by symbol alone misses imports and constants such as an allowlist.
- A record check finds wording errors that the verifier misses (3 of 16 records changed; 2 changed the consequence and went to a second verifier, which agreed).
- On this host, a background agent's `output_file` stays empty. The result is in `subagents/agent-<id>.jsonl` of the session folder.
- Normalise CRLF before a hash or a text compare: the Windows checkout has CRLF, the scratch copies have LF.

## Results (if measured)
| Metric | Before | After | Improvement |
|---|---|---|---|
| Planted defects found per fixture eval (security, plan conformance, testing, reliability) | no measure (no fixtures, no domains) | 3/3, 3/3, 3/3, 3/3 | fixture bar (≥ 2 of 3) met in all four |
| False confirmed records per fixture eval | no measure | 0, 0, 0, 0 (reliability after the fixture fix) | bar (0) met |
| Unit tests in `tests/code-review` | 0 | 40, all pass | +40 |
| Unit-test mutants killed | — | 26 of 26 | — |
| Eval mutants killed | — | 2 of 4 (T-19, T-20 waived) | — |
