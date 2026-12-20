---
type: Index
---

# arch-ontology-components-behaviour — Analysis Bundle

## Architecture Decision Records

| ADR | Date | Status | Description |
|---|---|---|---|
| [2026-12-20.behaviour_layer_layout](./adrs/2026-12-20.behaviour_layer_layout.md) | 2026-12-20 | DECIDED | The behaviour layer is written to `ontology/behaviour/<codebase>/`, one page per operation |
| [2026-12-20.call_element_type](./adrs/2026-12-20.call_element_type.md) | 2026-12-20 | DECIDED | The rule model gets a `call` element type, additively |
| [2026-12-20.integration_rule_ids](./adrs/2026-12-20.integration_rule_ids.md) | 2026-12-20 | DECIDED | Integration rule ids per kind |
| [2026-12-20.integration_rules_link_domain_rules_by_id](./adrs/2026-12-20.integration_rules_link_domain_rules_by_id.md) | 2026-12-20 | DECIDED | An integration rule that reads a state links to the domain rule by its id |
| [2026-12-20.operation_page_explains_behaviour](./adrs/2026-12-20.operation_page_explains_behaviour.md) | 2026-12-20 | DECIDED | Each operation page explains its behaviour: paths, triggering rules, conditions and constraints, invariants in play |
| [2026-12-20.request_validation_is_reject](./adrs/2026-12-20.request_validation_is_reject.md) | 2026-12-20 | DECIDED | Request validation at an operation's entry is `reject`; conditions on an entity stay domain `invariant` |
| [2026-12-20.rules_anchored_on_operations_and_call_edges](./adrs/2026-12-20.rules_anchored_on_operations_and_call_edges.md) | 2026-12-20 | DECIDED | Every integration rule is anchored on its operations and the call edges it governs |
| [2026-12-20.rules_in_play](./adrs/2026-12-20.rules_in_play.md) | 2026-12-20 | DECIDED | Which rules are in play for an operation, and with which provenance |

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
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | The arch-ontology-components-behaviour skill that inventories the integration rules (gate, route, reject, sequence, derive) along the operations' call chains of a .NET / EF Core codebase, in the shared rule model, for agents |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Feature — the behaviour skill inventories gate/route/reject/sequence/derive rules on call chains, anchored on components, linked to domain; 3 binding decisions to Phase 03 |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | The domain scanner's text helpers already see conditions and guard clauses around any statement; components.json keeps one call per caller–callee pair, so the behaviour scanner must find call sites itself; no sample has integration rules |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | Conditions are visible with existing helpers, call sites are not (one call record per pair); three new readers, one additive element type, a new fixture; DD-6 per-operation explanation |

### Phase 03 — Compliance & Review

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-03-compliance-review/phase.md) | Phase | COMPLETE | Eight binding placeholders (anchors, domain links, reject boundary, operation page, call type, layout, ids, rules in play); every standing ADR complied with; open items answered under delegation; Definition of Ready met |
| [summary](./phase-03-compliance-review/summary.md) | Summary | COMPLETE | Definition of Ready met; 8 binding placeholders for the review round; 17 standing ADRs complied with; fixture and acceptance carried to Phase 04 |

### Phase 04 — Specification

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-04-specification/phase.md) | Phase | COMPLETE | Seven plan phases build the arch-ontology-components-behaviour skill (scanner, model, operation pages, view, index, readers, sample); Test Plan of 16 proof-1 rows and 1 none row at level light |
| [summary](./phase-04-specification/summary.md) | Summary | COMPLETE | Seven plan phases; 16 requirements, each with a proof-1 test at level light; specification and intent seeds assembled; go for Phase 05 by the delegate's gate test |
| [doc-executive](./phase-04-specification/doc-executive.md) | Doc (executive) | COMPLETE | AI agents and people can see how each operation behaves and which business rules control it, without reading the code |
| [doc-business](./phase-04-specification/doc-business.md) | Doc (business) | COMPLETE | One page per operation explains its steps, the business rules that trigger or stop each step, and the invariants in play |
| [specification.html](./phase-04-specification/specification.html) | Specification (HTML) | COMPLETE | The arch-ontology-components-behaviour skill — integration rules on call chains and one explanatory page per operation, assembled from Phases 01–04 |
| [specification.md](./phase-04-specification/specification.md) | Specification | COMPLETE | The arch-ontology-components-behaviour skill — integration rules on call chains and one explanatory page per operation, assembled from Phases 01–04 |

### Phase 05 — Implementation

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-05-implementation/phase.md) | Phase | COMPLETE | The arch-ontology-components-behaviour skill built in seven plan phases; T-1 to T-16 seen red, then green; 138 arch tests, code-review and sdd-implementation suites and the guardrail check pass |
| [summary](./phase-05-implementation/summary.md) | Summary | COMPLETE | The behaviour skill is built; 16 proof-1 tests red first, then green; register clean at level light; five local deviations decided under delegation |

### Phase 06 — Close-out

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-06-close-out/phase.md) | Phase | COMPLETE | Three outcome seeds written; feature node, specification and test register graduated; eight binding ADRs and the graduation proposal wait for the review round |
| [summary](./phase-06-close-out/summary.md) | Summary | COMPLETE | arch-ontology-components-behaviour delivered — integration rules and an explained page per operation; review round done, 10 entries graduated |
| [doc-executive](./phase-06-close-out/doc-executive.md) | Doc (executive) | COMPLETE | The system inventory now explains how each operation behaves and which business rules control it |
| [doc-business](./phase-06-close-out/doc-business.md) | Doc (business) | COMPLETE | One page per operation now explains how it behaves, which business rules control each step, and which rules and constraints are in play |
| [doc-technical](./phase-06-close-out/doc-technical.md) | Doc (technical) | COMPLETE | New skill arch-ontology-components-behaviour (scanner, model, view, entry script) on the existing scanners; rule model, index and readers extended; fixture, tests and a four-layer sample |

### Phase 08 — Reference

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-08-reference/phase.md) | Phase | COMPLETE | Working notes for the technical reference of arch-ontology-components-behaviour |
| [summary](./phase-08-reference/summary.md) | Summary | COMPLETE | Depth-layered technical reference of the behaviour layer skill, copied into the durable store |
| [reference.html](./phase-08-reference/reference.html) | Reference (HTML) | COMPLETE | Technical reference of the behaviour layer skill |
| [reference.md](./phase-08-reference/reference.md) | Reference | COMPLETE | Technical reference of the behaviour layer skill — reduced projection of reference.html |
