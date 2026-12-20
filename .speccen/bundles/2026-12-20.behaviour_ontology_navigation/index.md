---
type: Index
---

# behaviour-ontology-navigation — Analysis Bundle

## Architecture Decision Records

| ADR | Date | Status | Description |
|---|---|---|---|
| [2026-12-20.anchor_keys_for_ontology_elements](./adrs/2026-12-20.anchor_keys_for_ontology_elements.md) | 2026-12-20 | DECIDED | Every ontology element is addressed as `<key>=<element id>`, with the keys of the JavaScript viewers plus `e=` and `r=` |
| [2026-12-20.shared_ontology_links_module](./adrs/2026-12-20.shared_ontology_links_module.md) | 2026-12-20 | DECIDED | Link helpers for every ontology layer live in one shared module, `skills/arch/ontology_links.py` |
| [2026-12-20.state_changes_joined_from_the_domain_layer](./adrs/2026-12-20.state_changes_joined_from_the_domain_layer.md) | 2026-12-20 | DECIDED | State changes on a behaviour step come from the domain layer's transition and reaction rules, joined by method |
| [2026-12-20.state_changes_stored_on_steps](./adrs/2026-12-20.state_changes_stored_on_steps.md) | 2026-12-20 | DECIDED | A step's state changes are stored additively in `behaviour.json` as `state_changes` |
| [2026-12-20.view_links_to_the_owning_layer](./adrs/2026-12-20.view_links_to_the_owning_layer.md) | 2026-12-20 | DECIDED | A layer's view links to the view of the layer that owns a fact and does not draw it again |
| [2026-12-20.views_link_by_relative_path_and_hash](./adrs/2026-12-20.views_link_by_relative_path_and_hash.md) | 2026-12-20 | DECIDED | The ontology views link to each other by relative path plus a deep-link hash; every view opens the element named in its hash |

## Bundle Control

| File | Type | Description |
|---|---|---|
| [STATE](./STATE.md) | State | Live workflow state |
| [log](./log.md) | Log | Prompt log & transition history |
| [decisions](./decisions.md) | Decisions | Decisions taken under delegation — review, adopt or override |
| [test-register](./test-register.md) | TestRegister | Every planned test, its class and its runs |
| [speccen-config](./speccen-config.yaml) | Config | Bundle overrides of the project configuration |

## Phases

### Phase 01 — Feature Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | Make the behaviour ontology readable and navigable for a person — cross-layer links, domain anchors, state changes on steps, a readable view — with the rule records unchanged |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Provisional refactoring — cross-layer links, domain anchors, state changes on steps and a readable behaviour view, rule records unchanged; 3 binding decisions to Phase 03 |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | The four views and the behaviour pages read; every link target and the state-change join exist in the data; the domain view has no anchors; a search box meets the no-JavaScript decision |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | Every link target and the state-change join exist in the models; the gaps are rendering only; the search box meets the no-JavaScript decision (O-8) |

### Phase 03 — Compliance & Review

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-03-compliance-review/phase.md) | Phase | COMPLETE | Five binding placeholders written (DD-2, 3, 4, 7, 11); open questions O-2, 3, 6, 7, 8, 9 answered under delegation; compliant with every standing ADR, no override; Definition of Ready met |
| [summary](./phase-03-compliance-review/summary.md) | Summary | COMPLETE | Compliant with every standing ADR, no override; 6 open questions answered under delegation; 5 binding placeholders wait for the review round; Definition of Ready met |

### Phase 04 — Specification

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-04-specification/phase.md) | Phase | COMPLETE | Six-phase plan — safety net and seams, shared link helpers and state changes, behaviour view, behaviour pages, domain view and pages, wiring and samples; 2 safety-net + 10 proof-1 + 1 logic tests |
| [summary](./phase-04-specification/summary.md) | Summary | COMPLETE | Six-phase plan; 8 requirements, 13 tests (2 safety-net, 10 proof-1, 1 logic); one binding placeholder raised (shared link module) |
| [doc-executive](./phase-04-specification/doc-executive.md) | Doc (executive) | COMPLETE | Intent — people can read the behaviour ontology and move between its four layers |
| [doc-business](./phase-04-specification/doc-business.md) | Doc (business) | COMPLETE | Intent — read an operation's behaviour in plain terms and follow it to the parts of the system it uses |
| [specification.html](./phase-04-specification/specification.html) | Specification (HTML) | COMPLETE | Intent and acceptance scenarios for behaviour-ontology-navigation |
| [specification.md](./phase-04-specification/specification.md) | Specification | COMPLETE | Intent and acceptance scenarios for behaviour-ontology-navigation — reduced projection of specification.html |

### Phase 05 — Implementation

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-05-implementation/phase.md) | Phase | COMPLETE | All six plan phases done; 13 planned tests green (2 safety-net, 10 proof-1, 1 logic); 2 deviations decided under delegation; samples regenerated |
| [summary](./phase-05-implementation/summary.md) | Summary | COMPLETE | Implementation accepted under delegation — 13 planned tests green, register shows 0 divergences, 2 deviations decided |

### Phase 06 — Close-out

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-06-close-out/phase.md) | Phase | COMPLETE | Outcome seeds written; feature node, specification and test register graduated; graduation proposal G-1…G-9 pending |
| [summary](./phase-06-close-out/summary.md) | Summary | COMPLETE | The behaviour ontology is navigable and readable; core workflow complete; review round pending |
| [doc-executive](./phase-06-close-out/doc-executive.md) | Doc (executive) | COMPLETE | People can read the behaviour ontology and move between its four layers |
| [doc-business](./phase-06-close-out/doc-business.md) | Doc (business) | COMPLETE | A person reads an operation's behaviour in plain terms and follows it to the parts of the system it uses |
| [doc-technical](./phase-06-close-out/doc-technical.md) | Doc (technical) | COMPLETE | Shared link helpers, state changes on behaviour steps, rewritten behaviour view and pages, domain anchors and back-links |

### Phase 08 — Reference

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-08-reference/phase.md) | Phase | COMPLETE | Working notes for the technical reference of behaviour-ontology-navigation |
| [summary](./phase-08-reference/summary.md) | Summary | COMPLETE | Depth-layered technical reference of the navigable behaviour ontology, copied into the durable store |
| [reference.html](./phase-08-reference/reference.html) | Reference (HTML) | COMPLETE | Technical reference of the navigable behaviour ontology |
| [reference.md](./phase-08-reference/reference.md) | Reference | COMPLETE | Technical reference of the navigable behaviour ontology — reduced projection of reference.html |

## Files

| File |
|---|
| [analysis-report.md](./files/analysis-report.md) |
