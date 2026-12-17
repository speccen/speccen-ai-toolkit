---
type: Index
---

# add a fourth test level tests none — Analysis Bundle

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

## Files

| File | Description |
|---|---|
| [brief-tests-none.md](./files/brief-tests-none.md) | The Architect's request and answers, with the pre-bundle analysis they answer |
