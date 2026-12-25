---
type: Index
---

# Operation sequence diagrams — Analysis Bundle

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
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | The behaviour view shows a generated sequence diagram for each operation, and a codebase with configuration values can be scanned |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Feature — a generated sequence diagram for each operation, and a scan that leaves configuration values out; four hypotheses to Phase 02 |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | The scanner has most facts of a diagram, the model keeps few of them; two writing styles hide calls from every operation |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | The facts exist for the most part; calls through lazy fields and through other classes are missed |

## Files

- [brief-operation-sequence-diagrams.md](./files/brief-operation-sequence-diagrams.md)
