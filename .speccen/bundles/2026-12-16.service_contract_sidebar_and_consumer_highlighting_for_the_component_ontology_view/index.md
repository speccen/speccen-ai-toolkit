---
type: Index
---

# Service contract sidebar and consumer highlighting for the component ontology view — Analysis Bundle

## Architecture Decision Records

| ADR | Date | Status | Description |
|---|---|---|---|
| [2026-12-16.chain_for_every_contract_method](./adrs/2026-12-16.chain_for_every_contract_method.md) | 2026-12-16 | DECIDED | Every contract method has a trace chain recorded in components.json (option B), as an additive change |
| [2026-12-16.method_chains_key](./adrs/2026-12-16.method_chains_key.md) | 2026-12-16 | DECIDED | Method chains go under a new key method_chains, keyed Component.Method; chains keeps its per-operation meaning |

## Bundle Control

| File | Type | Description |
|---|---|---|
| [STATE](./STATE.md) | State | Live workflow state |
| [log](./log.md) | Log | Prompt log & transition history |
| [delegated-decisions](./delegated-decisions.md) | DelegatedDecisions | Decisions taken under delegation in autonomous mode — review, adopt or override |
| [test-register](./test-register.md) | TestRegister | Every planned test, its class and its runs |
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

### Phase 04 — Specification

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-04-specification/phase.md) | Phase | COMPLETE | Plan in five phases — method_chains in the model, pure pane / trace / consumer functions in layout.js, app.js wiring, docs and sample; 5 requirements, 5 Proof tests |
| [summary](./phase-04-specification/summary.md) | Summary | COMPLETE | Five-phase plan — method_chains, pure pane / trace / consumer functions in layout.js, app.js wiring, docs and sample; 5 requirements, 5 proof-1 tests at level light |
| [doc-executive](./phase-04-specification/doc-executive.md) | Doc (executive) | COMPLETE | Architects will navigate the component map by what each component offers, and will see who depends on a component |
| [doc-business](./phase-04-specification/doc-business.md) | Doc (business) | COMPLETE | The map sidebar lists every component's service; any method can be traced; a click on a component shows its consumers |
| [specification](./phase-04-specification/specification.html) | Specification | COMPLETE | Intent specification — the sidebar lists every component's service contract, any method can be traced from method_chains, and a click on a component marks its consumers |
| [specification (Markdown)](./phase-04-specification/specification.md) | Specification | COMPLETE | Intent specification (reduced Markdown projection of specification.html) |

### Phase 05 — Implementation

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-05-implementation/phase.md) | Phase | COMPLETE | method_chains, the service contract sidebar, a trace for any method and consumer highlighting implemented; T-1 – T-5 green; 98 tests pass |
| [summary](./phase-05-implementation/summary.md) | Summary | COMPLETE | method_chains, the service contract sidebar, a trace for any method and consumer highlighting implemented; T-1 – T-5 green; 98 tests pass; register without divergence |

### Phase 06 — Close-out

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-06-close-out/phase.md) | Phase | COMPLETE | Three outcome seeds written; feature node, specification and test register graduated; 2 binding ADRs decided; 2 decisions graduated |
| [summary](./phase-06-close-out/summary.md) | Summary | COMPLETE | The sidebar lists every component's service contract, any method traces from method_chains, and a click on a component marks its consumers |
| [doc-executive](./phase-06-close-out/doc-executive.md) | Doc (executive) | COMPLETE | Architects navigate the component map by what each component offers and see who depends on a component |
| [doc-business](./phase-06-close-out/doc-business.md) | Doc (business) | COMPLETE | The map sidebar lists every component's service; any method can be traced; a click on a component shows its consumers |
| [doc-technical](./phase-06-close-out/doc-technical.md) | Doc (technical) | COMPLETE | components.json gets method_chains; the viewer lists every contract, traces any method and marks a component's consumers; 5 new Proof tests |

### Phase 08 — Reference

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-08-reference/phase.md) | Phase | COMPLETE | Depth-layered reference written (5 verified SVG diagrams); reduced Markdown extracted; copied into the feature folder and cross-linked with the specification |
| [summary](./phase-08-reference/summary.md) | Summary | COMPLETE | Depth-layered technical reference for the service contract sidebar, method_chains and the consumer marks |
| [reference](./phase-08-reference/reference.md) | Reference | COMPLETE | Reduced Markdown projection of reference.html — the service contract sidebar, method_chains, a trace for any method and the consumer marks |
| [reference (HTML)](./phase-08-reference/reference.html) | Reference | COMPLETE | Technical reference for the service contract sidebar and consumer highlighting in the components ontology view |
