---
type: Index
---

# Design language for the component ontology view — Analysis Bundle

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
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | The component ontology view adopts the Architect's role colour legend (IDesign-style, eight items) as its design language |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | The component view adopts the Architect's eight-item role legend as its design language; placement, recognition and values open for Phases 02–04 |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | The view gives every component box one neutral fill and gets only role names from components.json; the taxonomy already accepts an extra key per role, so no structural blocker |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | Component boxes share one neutral fill and components.json carries only role names; nothing resists an additive taxonomy → components.json → view path |
