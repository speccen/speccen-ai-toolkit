---
type: Index
---

# Behaviour failure and permission rules — Analysis Bundle

## Architecture Decision Records

| ADR | Date | Status | Description |
|---|---|---|---|
| [2026-12-25.authorization_attributes_as_permission](./adrs/2026-12-25.authorization_attributes_as_permission.md) | 2026-12-25 | PENDING | Authorize states user.IsAuthenticated or a role test with the outcome NotAuthorized; AllowAnonymous is allow Anyone; a policy has a gap |
| [2026-12-25.failure_rules_from_certain_forms](./adrs/2026-12-25.failure_rules_from_certain_forms.md) | 2026-12-25 | PENDING | A failure rule comes only from a closed list of code forms; a second way to handle the same call gets a hash of the handling |
| [2026-12-25.fault_result_types](./adrs/2026-12-25.fault_result_types.md) | 2026-12-25 | PENDING | A return type holds a fault when its declaration has a known member, or when the code tests one on it |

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

### Phase 03 — Compliance & Review

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-03-compliance-review/phase.md) | Phase | COMPLETE | Three binding placeholders (result types, certain forms, authorization attributes); eleven standing decisions complied with; Definition of Ready met |
| [summary](./phase-03-compliance-review/summary.md) | Summary | COMPLETE | Five decisions answered (three binding, as placeholders); no standing decision crossed; ready for the specification |

## Files

- [brief-behaviour-failure-permission.md](./files/brief-behaviour-failure-permission.md)
