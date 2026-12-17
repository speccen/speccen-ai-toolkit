---
type: Index
---

# add a fourth test level tests none — Analysis Bundle

## Architecture Decision Records

| ADR | Date | Status | Description |
|---|---|---|---|
| [2026-12-17.autonomous_accept_on_evidence_at_none](./adrs/2026-12-17.autonomous_accept_on_evidence_at_none.md) | 2026-12-17 | PENDING | At level none the autonomous Phase 05 accept relies on evidence |
| [2026-12-17.config_version_5_value_lines](./adrs/2026-12-17.config_version_5_value_lines.md) | 2026-12-17 | PENDING | Template version 5: an upgrade also inserts the comment line of a new value |
| [2026-12-17.existing_suite_runs_at_none](./adrs/2026-12-17.existing_suite_runs_at_none.md) | 2026-12-17 | PENDING | At level none the project's existing test suite still runs |
| [2026-12-17.none_lifts_not_forbids](./adrs/2026-12-17.none_lifts_not_forbids.md) | 2026-12-17 | PENDING | Level none lifts the obligation to plan tests; it does not forbid them |
| [2026-12-17.none_not_for_refactoring](./adrs/2026-12-17.none_not_for_refactoring.md) | 2026-12-17 | PENDING | Level none is allowed for feature, fix and idea, not for refactoring |
| [2026-12-17.tests_level_none](./adrs/2026-12-17.tests_level_none.md) | 2026-12-17 | PENDING | The no-tests level is a fourth value `none` of the `tests` key |

## Bundle Control

| File | Type | Description |
|---|---|---|
| [STATE](./STATE.md) | State | Live workflow state |
| [log](./log.md) | Log | Prompt log & transition history |
| [delegated-decisions](./delegated-decisions.md) | DelegatedDecisions | Decisions taken under delegation in autonomous mode — review, adopt or override |
| [speccen-config](./speccen-config.yaml) | Config | Bundle overrides of the project configuration |

## Phases

### Phase 01 — Feature Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | A feature — an opt-in test level `none` that lets a bundle run with no new tests; tests stay the default; four rules already decided by the Architect |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | A feature — an opt-in no-tests level; four rules already decided by the Architect; the design choices go to Phase 03 |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | The per-requirement Proof rule is enforced in 7 text sites and 2 script checks; the existing suite is never run explicitly; the guardrail check already fails on main |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | The Proof-per-requirement rule sits above the level in 7 text sites and 2 script checks; the existing suite is never run explicitly; the guardrail check fails on main |

### Phase 03 — Compliance & Review

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-03-compliance-review/phase.md) | Phase | COMPLETE | Ready for Specification — six binding placeholder ADRs, eleven delegated decisions; the guardrail failures are rewordings and can be locked |
| [summary](./phase-03-compliance-review/summary.md) | Summary | COMPLETE | Ready for Specification — six binding placeholder ADRs, eleven delegated decisions (three MATERIAL — unconfirmed) |

### Phase 04 — Specification

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-04-specification/phase.md) | Phase | COMPLETE | Five implementation phases add test level `none` to the register, the skills, the templates and the docs; 14 planned tests at level light |
| [summary](./phase-04-specification/summary.md) | Summary | COMPLETE | Five implementation phases, ten requirements, fourteen planned tests at level light; plan and Test Plan approved under delegation |
| [specification](./phase-04-specification/specification.html) | Specification | COMPLETE | Intent specification — a bundle can choose test level `none` and run with no new tests; tests stay the default |
| [specification (reduced)](./phase-04-specification/specification.md) | Specification | COMPLETE | Intent specification — a bundle can choose test level `none` and run with no new tests; tests stay the default |
| [doc-executive](./phase-04-specification/doc-executive.md) | Doc (executive) | COMPLETE | Small changes can go through speccen without new tests; tests stay the default |
| [doc-business](./phase-04-specification/doc-business.md) | Doc (business) | COMPLETE | A bundle can choose test level none at the start; the plan records why, and the existing suite still runs |

### Phase 05 — Implementation

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-05-implementation/phase.md) | Phase | COMPLETE | Test level none implemented in the register, nine skill files, README, ARCHITECTURE and the guardrail lock; 14 planned tests green, two local deviations |
| [summary](./phase-05-implementation/summary.md) | Summary | COMPLETE | 14 planned tests green, register with no divergence; accepted under delegation |
| [test-register](./test-register.md) | Test register | COMPLETE | 14 tests — 13 proof-1, 1 logic — with their runs; no divergence |

### Phase 06 — Close-out

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-06-close-out/phase.md) | Phase | COMPLETE | Three outcome seeds; feature node, specification and register graduated; 6 binding ADRs and the graduation proposal pending |
| [summary](./phase-06-close-out/summary.md) | Summary | COMPLETE | Test level none delivered — a bundle can run with no new tests; tests stay the default |
| [doc-executive](./phase-06-close-out/doc-executive.md) | Doc (executive) | COMPLETE | Small changes can go through speccen without new tests; tests stay the default |
| [doc-business](./phase-06-close-out/doc-business.md) | Doc (business) | COMPLETE | A bundle can choose test level none at the start; the plan records why, and the existing tests still run |
| [doc-technical](./phase-06-close-out/doc-technical.md) | Doc (technical) | COMPLETE | Test level none in the register script, nine skill files, the config template, README, ARCHITECTURE and the guardrail lock |

### Phase 08 — Reference

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-08-reference/phase.md) | Phase | COMPLETE | Depth-layered reference written (6 verified SVG diagrams); copied into the feature folder and cross-linked with the specification |
| [summary](./phase-08-reference/summary.md) | Summary | COMPLETE | Depth-layered reference for test level none — 6 verified SVG diagrams, decisions with their status, two register limits found |
| [reference](./phase-08-reference/reference.html) | Reference | COMPLETE | Technical reference for test level none — the config value and upgrade, the register changes, one run, decisions with status, deviations, tests and limits |
| [reference (reduced)](./phase-08-reference/reference.md) | Reference | COMPLETE | Reduced Markdown projection of reference.html |

## Files

| File | Description |
|---|---|
| [brief-tests-none.md](./files/brief-tests-none.md) | The Architect's request and answers, with the pre-bundle analysis they answer |
