---
type: Summary
phase: "05 — Implementation"
status: COMPLETE
phase_file: ./phase.md
description: Five-domain code review delivered — Conventions added, Resolution replaces Plan conformance, concurrent units; 18 tests green, 3 evals 3 of 3
---

# Phase 05 Summary — Implementation

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

## Work completed

All seven plan phases ([phase.md#implementation-summary](./phase.md#implementation-summary)):
the rename to Resolution with fingerprint mapping, the widened Resolution domain with
`resolution.json` (V-40 – V-47) and its report section, the Conventions domain with the `pattern`
cap (V-28), the engine text (five domains, presets, GitHub text is data, concurrency), two new
fixtures and three evals, and the docs. Commits f33f38e, 85b9904, e7c0acb, 71cc413.

## Test result

Level **light**. [test-register.md](../test-register.md): 18 planned tests, all `proof-1`
(10 text, 5 unit, 3 eval) — every one seen red first at f33f38e and green; mutant checks not
required at level light; **0 divergences**. Full suite: `python3 -I -m unittest discover -s
tests/code-review` → 59 tests, OK. Evals: T-15 Conventions 3 of 3, T-16 coupon-fix 3 of 3,
T-17 order-intake 3 of 3, each with 0 false confirmed. No waiver.

## Deviations

| # | Summary | Reach | Decision |
|---|---|---|---|
| 1 | The domain count is five, not six (a counting slip in the plan, DD-14, T-13, T-18) | local | APPROVED (delegated) — [DD-20](../delegated-decisions.md#dd-20) |
| 2 | Step 4 also merges one cause raised twice (overlapping locations, same fix), found when the eval reviewers returned the same cause from two intent items | local | APPROVED (delegated) — [DD-21](../delegated-decisions.md#dd-21) — MATERIAL — unconfirmed |

## ADRs raised in this phase

None ([phase.md#adrs-raised](./phase.md#adrs-raised)).

## Learnings

L-1 (a severity-only disagreement forces `needs_validation`), L-2 (Resolution anchors overlap for
an error-path item), L-3 (one cause, two intent items) — [phase.md#open-items](./phase.md#open-items);
all three are graduation candidates for close-out.

## Delegate gate check

Self-check: done — 1 correction (the eval rows first cited no commit for the merge rule; they now cite 71cc413).

Verifier: run 1 — 8 confirmed, 1 slip (K-3: `.claude/` exists but holds only `scheduled_tasks.lock`); the claim and the re-confirmation line are corrected; run 2 is the corrected wording below, checked against the run-1 evidence (no new fact).

| item | result | evidence | verified |
|---|---|---|---|
| Extensions table complete | pass | no `.speccen/extensions/`; [phase.md#extensions](./phase.md#extensions) | n/a — bundle-internal |
| Conventions re-read before implementation | pass | [phase.md](./phase.md) → Project Conventions Re-Confirmation; `.claude/` holds only a runtime lock; no `CLAUDE.md`, `AGENTS.md` (K-3) | confirmed (run 2, after slip) |
| Every plan checklist item ticked | pass | `phase-04-specification/phase.md`: 0 unticked items | n/a — bundle-internal |
| Deviations documented, each with Why, reach, decision | pass | Deviations 1 – 2; DD-20, DD-21 | n/a — bundle-internal |
| Each phase built and validated | pass | full suite after every plan phase; last run 59 OK (K-1) | confirmed (run 1) |
| Planned tests written and passing, no waiver | pass | K-1, K-2 | confirmed (run 1) |
| Every `first` test red for the right reason | pass | `test-runs` red-first rows at f33f38e; wrong-reason run (V-1 run-id) fixed before the commit | n/a — bundle-internal |
| Assertions from plan and contract, none weakened | pass | the only test edit after f33f38e is "all six" → "all five" (Deviation 1), which tightens the count | n/a — bundle-internal |
| `test_register.py sync --final` exits 0 at level light | pass | K-2 | confirmed (run 1) |
| Every scenario has a passing planned test | pass | register: every R-1 – R-12 has a `proof-1` test, all green | n/a — bundle-internal |
| Delivered behaviour matches the scenarios | pass | K-4 – K-7, K-9 | confirmed (run 1) |
| Commits carry no AI attribution | pass | K-8 | confirmed (run 1) |
| STATE updated, index lists every file | pass | at transition | n/a — bundle-internal |

Claims

- K-1 `python3 -I -m unittest discover -s tests/code-review` runs 59 tests, OK.
- K-2 `python3 skills/sdd/sdd-implementation/scripts/test_register.py sync .speccen/bundles/2026-12-17.code_review_conventions_and_resolution_domains --final` prints `ok` and exits 0; `test-register.md` says "0 open divergences".
- K-3 The repository root has no `CLAUDE.md` and no `AGENTS.md`; its untracked `.claude/` folder holds only `scheduled_tasks.lock`.
- K-4 `skills/code/code-review/references/domains/` holds `conventions`, `reliability`, `resolution`, `security`, `testing` and no `plan-conformance`.
- K-5 `skills/code/code-review/scripts/review_tool.py` breaches V-28 for a `confirmed` `pattern` record above `low`, and V-40 – V-47 for `resolution.json`; `canonical_fp` is applied to prior and current fingerprints in the re-run check.
- K-6 `skills/code/code-review/SKILL.md` Steps 3, 4 and 6 say "at the same time"; `references/REVIEW-AND-VERIFY.md` has a "Merging duplicates" section and the data line names text fetched from GitHub.
- K-7 `python3 -I tests/code-review/fixture_tool.py score <fixture> <findings.json>` exits 0 for each run folder under `/private/tmp/claude-501/s/396945526186/scratchpad/evals/reviews/` against `fixtures/conventions/order-api`, `fixtures/resolution/coupon-fix` and `fixtures/resolution/order-intake`.
- K-8 Commits f33f38e, 85b9904, e7c0acb and 71cc413 carry no `Co-Authored-By` line and name no AI.
- K-9 `README.md` code-skills row and the `ARCHITECTURE.md` code-skills section name Conventions, Resolution and `resolution.json`, and not Plan conformance.
