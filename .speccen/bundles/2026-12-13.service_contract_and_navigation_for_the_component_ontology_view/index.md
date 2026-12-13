---
type: Index
---

# service contract and navigation for the component ontology view — Analysis Bundle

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
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | The component ontology records each component's service contract — methods with ordered parameters and return type — and its view gets Names / Contract / Signatures detail levels and a mini-navigation canvas, with the data-store view as the benchmark |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Feature on arch-ontology-components — service contract with full signatures for every component, Names / Contract / Signatures detail levels and a mini-navigation canvas; contract definition, format change and minimap placement carried as hypotheses |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | The scanner already reads full signatures of class methods but skips every bodyless interface method; the model builder reduces signatures to model names; the components viewer is a fixed-size column layout without modes, minimap or a shared view state — all additive gaps, no structural blocker |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | The contract is lost in the scanner (bodyless interface members skipped) and the model builder (signatures cut to model names); the components viewer lacks a shared view state, content-sized boxes and a minimap — additive gaps, no evolution blocker |
