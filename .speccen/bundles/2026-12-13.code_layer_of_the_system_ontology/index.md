---
type: Index
---

# code layer of the system ontology — Analysis Bundle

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
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | A new arch-ontology skill maps a .NET / EF Core codebase by a pluggable component taxonomy — operations, call chains and links to tables and external APIs — as the middle layer between data store and business ontology |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Feature — a read-only skill maps .NET / EF Core code by a pluggable taxonomy into operations, call chains and data/API links with evidence and provenance; method, format and layout carried as hypotheses |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | The code layer can follow the data-store skill's pattern, but the ontology index and the store's System ontology line know only data stores; extraction needs a choice between stdlib heuristics, the agent, and Roslyn |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | The code layer can follow the data-store pattern, but the ontology index is single-layer; extraction method, index, secrets and a viewer go to Phase 03 |
| [doc-evolution-gap](./phase-02-code-analysis/doc-evolution-gap.md) | Doc (executive) | AWAITING ARCHITECT REVIEW | The system ontology can hold only one layer today; a second layer needs a shared, layer-aware index first |
