---
type: Phase
phase: "06 — Close-out"
status: COMPLETE
description: Three outcome seeds written; feature node, specification and test register graduated; 6 binding ADRs pending the review round; graduation proposal pending
---

<a id="phase-top"></a>
# add a fourth test level tests none — Close-out

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Requirements | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="documentation"></a>
## Documentation

- Checklist: every item of the Implementation Plan is ticked ([Phase 04 plan](../phase-04-specification/phase.md#implementation-plan), [Phase 05 progress](../phase-05-implementation/phase.md#implementation-plan-progress)). No item was skipped.
- Seeds: [doc-executive](./doc-executive.md), [doc-business](./doc-business.md), [doc-technical](./doc-technical.md). Each one links its Phase 04 intent seed where one exists.
- Record repair (`37ddb19`): `NoneLevelTests` subclassed `LevelTests`, so the 15 `LevelTests` cases ran twice. The Phase 05 count "Ran 55" was 40 distinct tests. The class now reuses the helpers without inheriting; 40 tests pass, no assertion changed, and `sync --final` still exits 0. This is a change to test code after the accept, and it is recorded here for the review. Corrected in [Phase 05](../phase-05-implementation/phase.md#test-runs).

Binding decisions: 6 · ADRs: 6 (decided 0, pending 6)

| Binding decision | ADR | Status |
|---|---|---|
| Architect answer 01/3 (existing suite still runs) | [2026-12-17.existing_suite_runs_at_none](../adrs/2026-12-17.existing_suite_runs_at_none.md) | PENDING — placeholder |
| Architect answer 01/4 (not for refactoring) | [2026-12-17.none_not_for_refactoring](../adrs/2026-12-17.none_not_for_refactoring.md) | PENDING — placeholder |
| Architect answer 01/5 (accept on evidence) | [2026-12-17.autonomous_accept_on_evidence_at_none](../adrs/2026-12-17.autonomous_accept_on_evidence_at_none.md) | PENDING — placeholder |
| [DD-4](../delegated-decisions.md#dd-4) (B-1) | [2026-12-17.tests_level_none](../adrs/2026-12-17.tests_level_none.md) | PENDING — placeholder |
| [DD-8](../delegated-decisions.md#dd-8) (B-1) — MATERIAL, unconfirmed | [2026-12-17.none_lifts_not_forbids](../adrs/2026-12-17.none_lifts_not_forbids.md) | PENDING — placeholder |
| [DD-10](../delegated-decisions.md#dd-10) (B-6) — MATERIAL, unconfirmed | [2026-12-17.config_version_5_value_lines](../adrs/2026-12-17.config_version_5_value_lines.md) | PENDING — placeholder |

Durable store (mechanical part, done): feature node `features/2026-12-17.add_a_fourth_test_level_tests_none/node.md` (spine; `produced` empty until the review), `specification.html` / `.md` and `test-register.md` copied (`test_register.py sync --write --final` exit 0), the store `index.md` Features list and `timeline.md` updated. No bundle ADR overrides a Tier-2 decision, so nothing graduates by necessity.

<a id="graduation-proposal"></a>
## Graduation Proposal

Pending — for the Architect in the review round. Nothing discretionary was written to `.speccen/`.

| # | Candidate | Proposed | Evidence |
|---|---|---|---|
| G-1 | [ADR 2026-12-17.tests_level_none \| The no-tests level is a fourth value none of the tests key] | promote, if the review decides the ADR | binding (B-1): every config file and the register accept the value; T-1, T-2 |
| G-2 | [ADR 2026-12-17.existing_suite_runs_at_none \| At level none the existing suite still runs] | promote, if the review decides the ADR | binding (B-1): Phase 05 Step 4.5; T-8 |
| G-3 | [ADR 2026-12-17.none_not_for_refactoring \| Level none is not for a refactoring] | promote, if the review decides the ADR | binding (B-1): register divergence and the session-start question; T-3, T-6 |
| G-4 | [ADR 2026-12-17.autonomous_accept_on_evidence_at_none \| The autonomous accept at none relies on evidence] | promote, if the review decides the ADR | binding (B-1): impl autonomous Step 7; T-9 |
| G-5 | [ADR 2026-12-17.none_lifts_not_forbids \| Level none lifts the obligation, it does not forbid tests] | promote, if the review decides the ADR | binding (B-1): planned tests at none are still checked; T-7 |
| G-6 | [ADR 2026-12-17.config_version_5_value_lines \| An upgrade also inserts the comment line of a new value] | promote, if the review decides the ADR | binding (B-6): extends the upgrade rule in config-upgrade.md; T-11 |
| G-7 | [Lesson \| A test class that subclasses another to reuse its fixture reruns that class's tests] | keep local | one occurrence (`37ddb19`) |
| G-8 | [Note \| No CI job runs tests/sdd-implementation] | keep local | a recommendation for the Architect (DD-7), not a decision |

<a id="outcome"></a>
## Outcome

Close-out done in autonomous mode. The core workflow is complete; the review round is pending.

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| O-1 | 6 binding placeholder ADRs; DD-6, DD-8, DD-10 (MATERIAL — unconfirmed); DD-1 – DD-19 | review round |
| O-2 | Graduation proposal G-1 – G-8 | review round |
| O-3 | A CI job for `tests/sdd-implementation` (DD-7: not added; `.github/` is owned by team leads) | Architect |
| O-4 | This repository's `.speccen/speccen-config.yaml` is at `version: 4`; the next session start upgrades it (DD-17) | next session |
