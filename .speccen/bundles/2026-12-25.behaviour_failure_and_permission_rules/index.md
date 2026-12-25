---
type: Index
---

# Behaviour failure and permission rules — Analysis Bundle

## Bundle Control

| File | Type | Description |
|---|---|---|
| [STATE](./STATE.md) | State | Live workflow state |
| [log](./log.md) | Log | Prompt log & transition history |
| [decisions](./decisions.md) | Decisions | Delegated decisions and fence records — review, adopt or override |
| [speccen-config](./speccen-config.yaml) | Config | Bundle overrides of the project configuration |

## Phases

### Phase 01 — Feature Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | The behaviour scan finds failure and permission rules, and lists ignored faults and operations without authorization under Needs attention |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Feature — detection of failure and permission rules, and two lists under Needs attention; three hypotheses to Phase 02 |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | The facts are available in the call records and the scanner; the scan misses calls written with this., which must be corrected first |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | The change fits the structure; calls written with this. are missed today and must be corrected first |

## Files

- [brief-behaviour-failure-permission.md](./files/brief-behaviour-failure-permission.md)
