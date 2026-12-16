---
type: Index
---

# Service contract sidebar and consumer highlighting for the component ontology view — Analysis Bundle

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
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | The component view's left pane lists every component's service contract, every contract method is traceable (option B), and a clicked component highlights its consumers |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Feature — pane lists every component's contract, every contract method traceable (option B), a click highlights direct consumers |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | The pane lists operations and one line per component; chains exist only for operations; calls already carry every consumer; app.js has no testable seam |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | The data already supports the request; chains exist only for operations and are documented per operation; app.js has no test seam |
