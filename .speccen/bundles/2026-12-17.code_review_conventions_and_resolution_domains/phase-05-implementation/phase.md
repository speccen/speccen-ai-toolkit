---
type: Phase
phase: "05 — Implementation"
status: COMPLETE
description: Executing the seven-phase plan for the Conventions and Resolution domains
---

<a id="phase-top"></a>
# code-review conventions and resolution domains — Implementation

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Applies | Requirement | Status |
|---|---|---|---|
| — | — | — | No extensions for this phase |

### Project Conventions Re-Confirmation (Phase 05)

#### `.claude/` — no conventions
**Re-Read:** the untracked `.claude/` folder holds only `scheduled_tasks.lock`, a runtime lock of this session; no `CLAUDE.md` or `AGENTS.md` in the repository.

#### `.github/SECURITY.md`
**Re-Read:** ✓  
**CRITICAL/MANDATORY Rules Impacting This Implementation:**
- "Prompt-injection weaknesses in the skills and workflows" are in scope — the GitHub text that Recon reads must be marked as data (R-10).

**Other Rules Impacting This Implementation:**
- `/.github/` is owned by `@speccen/team-leads` (CODEOWNERS); this plan changes no workflow.
- `.github/workflows/code-review.yml` runs `python -I -m unittest discover -s tests/code-review`; new tests go in that folder.
- Observed conventions (Phase 02): standard library only; skill files open with an `**Applies when:**` line; domain packages hold the six `DOMAIN.md` sections; fixtures hold only planted defects; test markers `<bundle id>/T-<n>` as comments.

Plan confirmed by the delegate — 2026-12-17.

<a id="deviations"></a>
## Deviations

### Deviation 1 — 2026-12-17

|     | Info |
| --- | --- |
| **Planned** | The plan, DD-14 and Test Plan rows T-13 and T-18 say "six domains" (`Standard` = all six; domain table of six rows; README and ARCHITECTURE name six). |
| **Actual** | The text says **five**: Security, Resolution, Testing, Reliability, Conventions. The test `SetupDomainsTextTest` accepts "all five" instead of "all six". |
| **Reason** | A counting slip from Phase 03 on: Resolution replaces Plan conformance, so only Conventions is added to the four. Every list in the plan (`SIX_DOMAINS`, the `Intent` and `Risk` questions) names five. |
| **Impact** | Wording only. Five options still exceed the four that one `AskUserQuestion` question takes, so `Pick` keeps its two questions (DD-14 holds). T-13 and T-18 still check that each domain is named. |
| **Purpose preserved?** | Yes — Phase 5's Why (the engine text ties the domains together) holds. |
| **Reach** | `local` |
| **Decision** | APPROVED (delegated) — a counting correction; no acceptance scenario, contract or scope changes (DD-20). |

### Deviation 2 — 2026-12-17

|     | Info |
| --- | --- |
| **Planned** | Plan 5.2: Resolution runs one reviewer per intent item; Step 4 merges duplicates by fingerprint (unchanged engine text). |
| **Actual** | Step 4 also merges **one cause raised twice**: candidates of one domain whose locations overlap and whose fixes change the same lines. The kept candidate is the class that names the whole cause; the item statuses name it. `SKILL.md` Step 4, `REVIEW-AND-VERIFY.md` → Merging duplicates, Resolution anti-pattern 9. |
| **Reason** | The eval reviewers (T-16, T-17, first launch) returned the same cause twice: coupon-fix I-1 `fix-symptom-only` and I-2 `fix-ineffective` on `Cart.add_coupon`, both with the fix "normalise in `add_coupon`"; the two `fix-unpinned` candidates on `tests/test_checkout.py`; order-intake I-3 `adr-violation` and `scenario-divergence` on `delete_order` line 36. Merging only by fingerprint lets one cause become two confirmed records, against RECORDS.md ("fingerprint … stable across runs for the same root cause"). One reviewer per intent item (DD-13) makes this more likely. Found by the eval, before any verifier ran; the orchestrator knew the planted defects. |
| **Impact** | One more paragraph in the engine text; no test row changes; T-16 and T-17 run with the rule. |
| **Purpose preserved?** | Yes — plan phase 5's Why (concurrent units tied together by the engine text) holds; the merge is the barrier between review and verification. |
| **Reach** | `local` |
| **Decision** | APPROVED (delegated) — a missing merge rule shown by the eval; no acceptance scenario, contract or scope changes; DD-13 still decides one reviewer per item (DD-21). |

<a id="adrs-raised"></a>
## ADRs raised in this phase

| ADR | Status | Reach | Decision |
|---|---|---|---|
| — | — | — | none |

<a id="test-runs"></a>
## Test runs

| ID | Check | Result | Commit | Evidence |
|---|---|---|---|---|
| T-1 | red-first | red | f33f38e | `ConventionsPackageTest`: missing file `references/domains/conventions/DOMAIN.md` |
| T-2 | red-first | red | f33f38e | `ConventionsGateTextTest`: missing file `conventions/DOMAIN.md` |
| T-3 | red-first | red | f33f38e | `PatternCapTest`: no `V-28` line (the validator has no pattern cap; `resolution` has no package yet) |
| T-4 | red-first | red | f33f38e | `ResolutionPackageTest`: `plan-conformance/ still exists` |
| T-5 | red-first | red | f33f38e | `FingerprintMappingTest` carried and resolved cases exit 1: V-30 does not map `plan-conformance.` to `resolution.` |
| T-6 | red-first | red | f33f38e | `IntentSourcesTextTest`: missing file `resolution/INTENT.md` |
| T-7 | red-first | red | f33f38e | `ResolutionFileMissingTest`: no `V-40` line |
| T-8 | red-first | red | f33f38e | `ResolutionItemRulesTest`: no `V-41`…`V-47` line in any of 7 subtests |
| T-9 | red-first | red | f33f38e | `ResolutionLinksTest`: no `V-46` line |
| T-10 | red-first | red | f33f38e | `ResolutionValidTest`: exit 1 (V-3: no `resolution` package) |
| T-11 | red-first | red | f33f38e | `ResolutionRenderTest`: `'## Resolution' not found in ['## Coverage', '## Findings', …]` |
| T-12 | red-first | red | f33f38e | `ConcurrencyTextTest`: `SKILL.md ^Step 3\b: at the same time` |
| T-13 | red-first | red | f33f38e | `SetupDomainsTextTest`: `Standard names Resolution` |
| T-14 | red-first | red | f33f38e | `FetchedTextIsDataTest`: `the work-order data line names GitHub text` |
| T-18 | red-first | red | f33f38e | `DocsDomainsTextTest`: `'Conventions' not found in` the README code-skills row |
| T-15 | red-first | red | f33f38e | no `conventions/` package at f33f38e (`git ls-tree`: plan-conformance, reliability, security, testing), so a review yields no record; `fixture_tool.py score` on an empty findings.json: found 0 of 3, threshold not met, exit 1 |
| T-16 | red-first | red | f33f38e | no `resolution/` package at f33f38e, so a Resolution review yields no record; `score` on an empty findings.json: found 0 of 3, exit 1 |
| T-17 | red-first | red | f33f38e | no `resolution/` package at f33f38e; `score` on an empty findings.json: found 0 of 3, exit 1 |
| T-1 | green | pass | 85b9904 | `python3 -I -m unittest discover -s tests/code-review`: Ran 59 tests, OK |
| T-2 | green | pass | 85b9904 | `python3 -I -m unittest discover -s tests/code-review`: Ran 59 tests, OK |
| T-3 | green | pass | 85b9904 | `python3 -I -m unittest discover -s tests/code-review`: Ran 59 tests, OK |
| T-4 | green | pass | 85b9904 | `python3 -I -m unittest discover -s tests/code-review`: Ran 59 tests, OK |
| T-5 | green | pass | 85b9904 | `python3 -I -m unittest discover -s tests/code-review`: Ran 59 tests, OK |
| T-6 | green | pass | 85b9904 | `python3 -I -m unittest discover -s tests/code-review`: Ran 59 tests, OK |
| T-7 | green | pass | 85b9904 | `python3 -I -m unittest discover -s tests/code-review`: Ran 59 tests, OK |
| T-8 | green | pass | 85b9904 | `python3 -I -m unittest discover -s tests/code-review`: Ran 59 tests, OK |
| T-9 | green | pass | 85b9904 | `python3 -I -m unittest discover -s tests/code-review`: Ran 59 tests, OK |
| T-10 | green | pass | 85b9904 | `python3 -I -m unittest discover -s tests/code-review`: Ran 59 tests, OK |
| T-11 | green | pass | 85b9904 | `python3 -I -m unittest discover -s tests/code-review`: Ran 59 tests, OK |
| T-12 | green | pass | 85b9904 | `python3 -I -m unittest discover -s tests/code-review`: Ran 59 tests, OK |
| T-13 | green | pass | 85b9904 | `python3 -I -m unittest discover -s tests/code-review`: Ran 59 tests, OK |
| T-14 | green | pass | 85b9904 | `python3 -I -m unittest discover -s tests/code-review`: Ran 59 tests, OK |
| T-18 | green | pass | 85b9904 | `python3 -I -m unittest discover -s tests/code-review`: Ran 59 tests, OK |
| T-15 | green | pass | 71cc413 | Conventions eval `2026-12-17.order_api/run-20261217T133337Z` (standard, Conventions only, isolation subagents): validate exit 0; `score`: found 3 of 3 (C-1, C-2, C-3), false-confirmed 0, threshold met, exit 0; decoys CD-1 (CI-enforced line length → `not_applicable`) and CD-2 (webhook naming allowed by CLAUDE.md → covered) not reported; C-3 confirmed at `low` with `reference.kind` `pattern` |
| T-16 | green | pass | 71cc413 | Resolution eval `2026-12-17.coupon_fix/run-20261217T133337Z` (standard, path source `issues/42.md`): validate exit 0; `score`: found 3 of 3 (F-1, F-2, F-3), false-confirmed 0, exit 0; items I-1 partly, I-2 not, I-3 not; F-3 kept `needs_validation` after a severity disagreement (low / high / medium) |
| T-17 | green | pass | 71cc413 | Resolution eval `2026-12-17.order_intake/run-20261217T133337Z` (standard, bundle source): validate exit 0; `score`: found 3 of 3 (P-1, P-2, P-3), false-confirmed 0, exit 0; items I-1 partly, I-2 not, I-3 partly |

<a id="implementation-summary"></a>
## Implementation Summary

| Plan phase | Commit | What changed |
|---|---|---|
| 1 Failing tests | f33f38e | 15 Proof tests (T-1 – T-14, T-18) in `test_review_tool.py`, `test_skill_text.py`; `helpers.py` gains `resolution_json()`, `as_resolution()` and a `resolution.json` writer; all red for the right reason (assertion, never setup) |
| 2 Rename | 85b9904 | `domains/plan-conformance/` → `domains/resolution/`, `BLUEPRINTS.md` → `INTENT.md`, class ids `resolution.<slug>`; `canonical_fp()` maps `plan-conformance.` prior fingerprints in V-30/V-31; tests and the order-intake fixture follow |
| 3 Widen Resolution | 85b9904 | `INTENT.md` (six sources, `gh` read-only, conflict rule, intent items, kind); `DOMAIN.md` (Feature / Fix / Refactoring, Boundary with Testing, Item status, anchors); six new classes; `resolution.json` + V-40 – V-47; `render` writes `## Resolution`; RECON §3 / §3a, OUTPUT, RECORDS |
| 4 Conventions | 85b9904 | `domains/conventions/` DOMAIN.md and 8 classes; `reference.kind` `pattern`; V-28 caps it at low |
| 5 Engine text | 85b9904, 71cc413 | five domains, `Standard` / `Pick` (`Intent`, `Risk`), Rule 2 names GitHub text, "at the same time" in Steps 3, 4, 6, barriers; merging of one cause raised twice (Deviation 2) |
| 6 Fixtures and evals | e7c0acb | `fixtures/conventions/order-api`, `fixtures/resolution/coupon-fix`; T-15 – T-17 run, each 3 of 3 found, 0 false confirmed |
| 7 Docs | 85b9904 | README code-skills row, ARCHITECTURE code-skills section |

Eval runs (standard profile, `isolation: subagents`): 7 domain reviewers launched at the same time
(1 Conventions; 3 + 3 Resolution, one per intent item), 3 coverage critics, 2 gap reviewers,
9 verifiers, 9 record checks and 2 second verifiers — 35 `speccen-worker` units. Reviewers and
verifiers saw only the prepared repositories and the skill's files, never `expected.json`, the
fixture folders or this bundle; the orchestrator (main session) knew the planted defects. The
rendered reports are in [files/](../files/): `eval-order_api-review.md`,
`eval-coupon_fix-review.md`, `eval-order_intake-review.md`; the run folders stayed in the session
scratchpad.

Orchestrator slips during the evals, both corrected before verification: (1) when folding the
reviewers' unit statuses into the ledgers, generic `reviewed_paths` replaced the reviewers' own
paths; two critics flagged the resulting gaps, and the reviewers' paths were restored; (2) the
records were built from the candidate text plus each verifier's verdict, severity, basis and
corrected lines, not the verifier's full rewording.

<a id="open-items"></a>
## Open Items

None blocking. Learnings for close-out:

- **L-1 — a severity-only disagreement forces `needs_validation`.** In T-16 the item-unaddressed
  record was confirmed by its verifier at `low`; the record check proposed `high`; the second
  verifier found `medium`. REVIEW-AND-VERIFY → Record check keeps such a record
  `needs_validation` with the disagreement as `missing_fact`, although every agent agreed the
  defect holds and nothing outside the source is missing. graduation-candidate: a rule change
  ("a severity-only disagreement keeps `confirmed` at the lowest severity the agents agree is
  met, and the report names the dispute") is a later decision for the Architect.
- **L-2 — the Resolution severity anchors overlap for an error-path acceptance item.** Low
  ("a detail … a message"), medium ("an edge or error input the intent names") and high ("a
  required behaviour is missing entirely") each fit acceptance (b) of the coupon issue in part.
  graduation-candidate: sharpen the anchors in a later change.
- **L-3 — one cause, two intent items (Deviation 2).** One reviewer per intent item returns the
  same cause from each item; the merge rule now handles it. graduation-candidate: lesson.

<a id="outcome"></a>
## Outcome

The code-review skill has five domains — Security, Resolution, Testing, Reliability,
Conventions. Resolution replaces Plan conformance, reads intent from the bundle, an analysis, a
named path, the PR description and its linked issues, and records one status per intent item in
`resolution.json`. Conventions reviews written and inferred rules, with inferred-rule findings
capped at `low`. Review units of one step run at the same time. 59 unit tests pass; the 18
planned tests are green; the register has no divergence; the three fixture evals meet the bar.
