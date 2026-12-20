---
type: Index
---

# arch-ontology-components-behaviour — Analysis Bundle

## Bundle Control

| File | Type | Description |
|---|---|---|
| [STATE](./STATE.md) | State | Live workflow state |
| [log](./log.md) | Log | Prompt log & transition history |
| [decisions](./decisions.md) | Decisions | Decisions taken under delegation — review, adopt or override |
| [speccen-config](./speccen-config.yaml) | Config | Bundle overrides of the project configuration |

## Phases

### Phase 01 — Feature Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | The arch-ontology-components-behaviour skill that inventories the integration rules (gate, route, reject, sequence, derive) along the operations' call chains of a .NET / EF Core codebase, in the shared rule model, for agents |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Feature — the behaviour skill inventories gate/route/reject/sequence/derive rules on call chains, anchored on components, linked to domain; 3 binding decisions to Phase 03 |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | The domain scanner's text helpers already see conditions and guard clauses around any statement; components.json keeps one call per caller–callee pair, so the behaviour scanner must find call sites itself; no sample has integration rules |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | Conditions are visible with existing helpers, call sites are not (one call record per pair); three new readers, one additive element type, a new fixture; DD-6 per-operation explanation |
