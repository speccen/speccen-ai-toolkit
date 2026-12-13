---
type: Index
---

# ossie export for data store ontology — Analysis Bundle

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
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | A derived Apache Ossie semantic-model file per data store, written next to schema.json, which stays the source of truth |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Feature — a facts-only Ossie semantic-model export derived from schema.json; version, format, views, cardinality and validation carried as hypotheses |
