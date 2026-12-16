---
type: Index
---

# Service contract sidebar and consumer highlighting for the component ontology view — Analysis Bundle

## Architecture Decision Records

| ADR | Date | Status | Description |
|---|---|---|---|
| [2026-12-16.chain_for_every_contract_method](./adrs/2026-12-16.chain_for_every_contract_method.md) | 2026-12-16 | PENDING | Every contract method has a trace chain recorded in components.json (option B), as an additive change |
| [2026-12-16.method_chains_key](./adrs/2026-12-16.method_chains_key.md) | 2026-12-16 | PENDING | Method chains go under a new key method_chains, keyed Component.Method; chains keeps its per-operation meaning |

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

### Phase 03 — Compliance & Review

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-03-compliance-review/phase.md) | Phase | COMPLETE | Two binding placeholders (a chain per contract method; the method_chains key); pure pane and consumer logic in layout.js; Markdown pages unchanged; Definition of Ready met |
| [summary](./phase-03-compliance-review/summary.md) | Summary | COMPLETE | Definition of Ready met; method chains under a new key method_chains (binding placeholder); pure logic in layout.js; Markdown pages unchanged |
