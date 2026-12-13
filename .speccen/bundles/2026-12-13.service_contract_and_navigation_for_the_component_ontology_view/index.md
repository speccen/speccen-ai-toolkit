---
type: Index
---

# service contract and navigation for the component ontology view — Analysis Bundle

## Architecture Decision Records

| ADR | Date | Status | Description |
|---|---|---|---|
| [2026-12-13.additive_components_format](./adrs/2026-12-13.additive_components_format.md) | 2026-12-13 | DECIDED | Does the components.json format change, or are the contract keys added under speccen.ontology.components/1? |
| [2026-12-13.contract_method_record](./adrs/2026-12-13.contract_method_record.md) | 2026-12-13 | DECIDED | What does the layer record for a contract method, an operation and a call? |
| [2026-12-13.service_contract_for_every_component](./adrs/2026-12-13.service_contract_for_every_component.md) | 2026-12-13 | DECIDED | What is a component's service contract, and which components have one? |
| [2026-12-13.view_logic_tested_with_node](./adrs/2026-12-13.view_logic_tested_with_node.md) | 2026-12-13 | DECIDED | Do the Python unit tests run the viewer's pure layout logic in Node to prove the detail levels? |

## Bundle Control

| File | Type | Description |
|---|---|---|
| [STATE](./STATE.md) | State | Live workflow state |
| [log](./log.md) | Log | Prompt log & transition history |
| [delegated-decisions](./delegated-decisions.md) | DelegatedDecisions | Decisions taken under delegation — review, adopt or override |
| [test-register](./test-register.md) | TestRegister | Every planned test, its class and its runs |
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

### Phase 03 — Compliance & Review

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-03-compliance-review/phase.md) | Phase | COMPLETE | Three binding placeholder ADRs (contract rule, method record, additive format) and eleven delegated answers settle every open item; standing ADRs are met; Definition of Ready met in iteration 1 |
| [summary](./phase-03-compliance-review/summary.md) | Summary | COMPLETE | Definition of Ready met in iteration 1 — contract rule, method record and additive format held in three binding placeholder ADRs; minimap copy, detail levels, sizes and tests decided under delegation |

### Phase 04 — Specification

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-04-specification/phase.md) | Phase | COMPLETE | Seven-phase plan — fixture, seams and failing tests; scanner; contract and signatures in the model; pages; the restructured viewer with detail levels, minimap and navigation; documents and sample; validation — eleven requirements, eleven tests at level light |
| [summary](./phase-04-specification/summary.md) | Summary | COMPLETE | Plan of seven phases — fixture and failing tests, scanner, contract and signatures, pages, the restructured viewer with levels and minimap, documents and sample, validation; eleven requirements, eleven Proof tests at level light |
| [doc-executive](./phase-04-specification/doc-executive.md) | Doc (executive) | COMPLETE | The component map will show what each component offers its callers, with full method signatures, and will be as easy to move around as the data map |
| [doc-business](./phase-04-specification/doc-business.md) | Doc (business) | COMPLETE | Architects and agents will see each component's service contract with full signatures, and will move around the component view with detail levels and an overview map |
| [specification](./phase-04-specification/specification.html) | Specification | COMPLETE | Intent specification — the components layer records every component's service contract with full signatures, and its view gets Names / Contract / Signatures levels, a minimap and the data-store view's navigation |
| [specification (md)](./phase-04-specification/specification.md) | Specification | COMPLETE | Reduced Markdown projection of specification.html |

### Phase 05 — Implementation

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-05-implementation/phase.md) | Phase | COMPLETE | Implementation of the service contract, signatures, pages and the restructured components viewer |
| [summary](./phase-05-implementation/summary.md) | Summary | COMPLETE | Implemented and accepted under delegation — contract and full signatures in the layer, Service contract on the pages, components view with Names / Contract / Signatures, minimap and the benchmark's navigation; 11 Proof tests red then green, no divergence |

### Phase 06 — Close-out

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-06-close-out/phase.md) | Phase | COMPLETE | Close-out under delegation — three outcome seeds, feature node with specification and test register, graduation proposal pending the Architect |
| [summary](./phase-06-close-out/summary.md) | Summary | COMPLETE | Every component now carries its service contract with full signatures; the components view has Names / Contract / Signatures and a minimap; review and graduation pending the Architect |
| [doc-executive](./phase-06-close-out/doc-executive.md) | Doc (executive) | COMPLETE | The component map now shows what each component offers its callers, with full method signatures, and is as easy to move around as the data map |
| [doc-business](./phase-06-close-out/doc-business.md) | Doc (business) | COMPLETE | Architects and agents now see each component's service contract with full signatures, and move around the component view with three detail levels and an overview map |
| [doc-technical](./phase-06-close-out/doc-technical.md) | Doc (technical) | COMPLETE | Scanner reads interface members and full parameters; the model records a service contract and signatures under format /1; pages and a restructured components viewer show them with three detail levels and a minimap |

### Phase 08 — Reference

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-08-reference/phase.md) | Phase | COMPLETE | Working notes for the technical reference of the service contract and the components view |
| [summary](./phase-08-reference/summary.md) | Summary | COMPLETE | Technical reference for the service contract, the signature record and the components view's detail levels and minimap — C4 descent, data model, decisions and why, limits, security and tests |
| [reference](./phase-08-reference/reference.md) | Reference | COMPLETE | Reduced Markdown projection of reference.html, the technical reference for the service contract, the signature record and the three detail levels with minimap in the components ontology view |
