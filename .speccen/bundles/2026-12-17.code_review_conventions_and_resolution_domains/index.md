---
type: Index
---

# code-review conventions and resolution domains — Analysis Bundle

## Bundle Control

| File | Type | Description |
|---|---|---|
| [STATE](./STATE.md) | State | Live workflow state |
| [log](./log.md) | Log | Prompt log & transition history |
| [delegated-decisions](./delegated-decisions.md) | DelegatedDecisions | Decisions taken under delegation — review, adopt or override |
| [speccen-config](./speccen-config.yaml) | Config | Bundle overrides of the project configuration |

## Phases

### Phase 01 — Feature Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | Add a Conventions domain and widen Plan conformance into a Resolution domain in the code-review skill, run as parallel sub-agents |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Feature understood — Conventions domain plus Plan conformance widened to Resolution, run as parallel sub-agents |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | code-review is a pluggable domain engine; new domains slot in, but concurrency is unstated and the record schema has no place for a Resolution table |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | Pluggable engine; three gaps to close — unstated concurrency, no home for the Resolution table, and a gate that blocks consequence-free findings |
