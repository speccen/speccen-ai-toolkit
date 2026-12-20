---
type: Index
---

# arch-ontology-components-behaviour — Analysis Bundle

## Architecture Decision Records

| ADR | Date | Status | Description |
|---|---|---|---|
| [2026-12-20.behaviour_layer_layout](./adrs/2026-12-20.behaviour_layer_layout.md) | 2026-12-20 | PENDING | The behaviour layer is written to `ontology/behaviour/<codebase>/`, one page per operation |
| [2026-12-20.call_element_type](./adrs/2026-12-20.call_element_type.md) | 2026-12-20 | PENDING | The rule model gets a `call` element type, additively |
| [2026-12-20.integration_rule_ids](./adrs/2026-12-20.integration_rule_ids.md) | 2026-12-20 | PENDING | Integration rule ids per kind |
| [2026-12-20.integration_rules_link_domain_rules_by_id](./adrs/2026-12-20.integration_rules_link_domain_rules_by_id.md) | 2026-12-20 | PENDING | An integration rule that reads a state links to the domain rule by its id |
| [2026-12-20.operation_page_explains_behaviour](./adrs/2026-12-20.operation_page_explains_behaviour.md) | 2026-12-20 | PENDING | Each operation page explains its behaviour: paths, triggering rules, conditions and constraints, invariants in play |
| [2026-12-20.request_validation_is_reject](./adrs/2026-12-20.request_validation_is_reject.md) | 2026-12-20 | PENDING | Request validation at an operation's entry is `reject`; conditions on an entity stay domain `invariant` |
| [2026-12-20.rules_anchored_on_operations_and_call_edges](./adrs/2026-12-20.rules_anchored_on_operations_and_call_edges.md) | 2026-12-20 | PENDING | Every integration rule is anchored on its operations and the call edges it governs |
| [2026-12-20.rules_in_play](./adrs/2026-12-20.rules_in_play.md) | 2026-12-20 | PENDING | Which rules are in play for an operation, and with which provenance |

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

### Phase 03 — Compliance & Review

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-03-compliance-review/phase.md) | Phase | COMPLETE | Eight binding placeholders (anchors, domain links, reject boundary, operation page, call type, layout, ids, rules in play); every standing ADR complied with; open items answered under delegation; Definition of Ready met |
| [summary](./phase-03-compliance-review/summary.md) | Summary | COMPLETE | Definition of Ready met; 8 binding placeholders for the review round; 17 standing ADRs complied with; fixture and acceptance carried to Phase 04 |
