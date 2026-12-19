---
type: Index
---

# Components domain — Analysis Bundle

## Architecture Decision Records

| ADR | Date | Status | Description |
|---|---|---|---|
| [2026-12-19.domain_layer_layout](./adrs/2026-12-19.domain_layer_layout.md) | 2026-12-19 | DECIDED | The domain layer is written to `ontology/domain/<codebase>/` |
| [2026-12-19.domain_scanner_reuses_text_helpers](./adrs/2026-12-19.domain_scanner_reuses_text_helpers.md) | 2026-12-19 | DECIDED | The domain scanner reuses `scan_csharp.py`'s text helpers by path and leaves it unchanged |
| [2026-12-19.domain_view_rendered_in_python](./adrs/2026-12-19.domain_view_rendered_in_python.md) | 2026-12-19 | DECIDED | The domain view is a static page rendered in Python, with no JavaScript viewer |
| [2026-12-19.fixed_rule_kinds_additive](./adrs/2026-12-19.fixed_rule_kinds_additive.md) | 2026-12-19 | DECIDED | Fixed rule kinds, changed only additively |
| [2026-12-19.rule_id_and_record_format](./adrs/2026-12-19.rule_id_and_record_format.md) | 2026-12-19 | DECIDED | Rule ids come from what a rule governs; every rule is one record in `speccen.ontology.rules/1` |
| [2026-12-19.shared_rule_model_module](./adrs/2026-12-19.shared_rule_model_module.md) | 2026-12-19 | DECIDED | The shared rule model is `skills/arch/rule_model.py` plus `skills/arch/rule-model.md` |
| [2026-12-19.state_and_component_side_of_a_rule](./adrs/2026-12-19.state_and_component_side_of_a_rule.md) | 2026-12-19 | DECIDED | State side to the domain skill, component side to the behaviour skill |
| [2026-12-19.state_set_held_as_data](./adrs/2026-12-19.state_set_held_as_data.md) | 2026-12-19 | DECIDED | A state set held as data is recorded as such, never read |
| [2026-12-19.transition_links_to_operations](./adrs/2026-12-19.transition_links_to_operations.md) | 2026-12-19 | DECIDED | Each transition links to the operations that perform it |
| [2026-12-19.transition_value_one_call_level](./adrs/2026-12-19.transition_value_one_call_level.md) | 2026-12-19 | DECIDED | A transition value is traced one call level; its provenance is the weaker link |
| [2026-12-19.triggers_out_of_scope](./adrs/2026-12-19.triggers_out_of_scope.md) | 2026-12-19 | DECIDED | Database triggers are out of scope and named as a gap |
| [2026-12-20.generated_ste_explanation](./adrs/2026-12-20.generated_ste_explanation.md) | 2026-12-20 | DECIDED | Every rule gets a generated STE explanation from its facts; agent statements are STE too |

## Bundle Control

| File | Type | Description |
|---|---|---|
| [STATE](./STATE.md) | State | Live workflow state |
| [log](./log.md) | Log | Prompt log & transition history |
| [decisions](./decisions.md) | Decisions | Delegated decisions and fence records — review, adopt or override |
| [test-register](./test-register.md) | TestRegister | Every planned test, its class and its runs |
| [speccen-config](./speccen-config.yaml) | Config | Bundle overrides of the project configuration |

## Phases

### Phase 01 — Feature Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase.md](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | A shared business-rule model for the system ontology and the arch-ontology-components-domain skill that inventories the internal state rules of a .NET / EF Core codebase for agents |
| [summary.md](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Feature scoped — a shared rule model plus arch-ontology-components-domain for six kinds of internal state rule; 6 hypotheses for Phase 02, 3 binding decisions for Phase 03 |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase.md](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | How the ontology skills read C#, what they record about state today, where a domain skill and a shared rule model would attach, and which readers must learn about them |
| [summary.md](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | Nothing in the ontology sees state today; state in a realistic codebase is a string code whose value set is data and whose value is decided one component up — 7 open items for Phase 03 |

### Phase 03 — Compliance & Review

| File | Type | Status | Description |
|---|---|---|---|
| [phase.md](./phase-03-compliance-review/phase.md) | Phase | COMPLETE | Open items O-3, O-4 and O-6 to O-9 decided under delegation; 9 binding placeholder ADRs; 9 fence records, all compliant; Definition of Ready met |
| [summary.md](./phase-03-compliance-review/summary.md) | Summary | COMPLETE | Definition of Ready met in one iteration; 9 binding placeholder ADRs wait for the review round; 9 fence records, all compliant |

### Phase 04 — Specification

| File | Type | Status | Description |
|---|---|---|---|
| [phase.md](./phase-04-specification/phase.md) | Phase | COMPLETE | Seven-phase plan for the shared rule model and arch-ontology-components-domain — fixture and seams, rule model, domain scanner, domain model, outputs and index, skill and readers, validation; 15 requirements, 16 test rows at level light |
| [summary.md](./phase-04-specification/summary.md) | Summary | COMPLETE | Seven-phase plan for the shared rule model and arch-ontology-components-domain; 15 requirements; 15 proof-1 rows and 1 none row at level light; 2 binding placeholder ADRs raised |
| [doc-executive.md](./phase-04-specification/doc-executive.md) | Doc (executive) | COMPLETE | speccen records the state rules of a .NET system — how its data may change — so agents and people can answer questions about them |
| [doc-business.md](./phase-04-specification/doc-business.md) | Doc (business) | COMPLETE | An inventory of how a system's data may change state, for agents, reviews and data questions |
| [specification.html](./phase-04-specification/specification.html) | Specification (HTML) | COMPLETE | Components domain — the shared rule model and arch-ontology-components-domain, assembled from Phases 01–04 (intent and acceptance scenarios) |
| [specification.md](./phase-04-specification/specification.md) | Specification | COMPLETE | Components domain — the shared rule model and arch-ontology-components-domain, assembled from Phases 01–04 (intent and acceptance scenarios) |

### Phase 05 — Implementation

| File | Type | Status | Description |
|---|---|---|---|
| [phase.md](./phase-05-implementation/phase.md) | Phase | COMPLETE | Plan phases 1–7 implemented; 15 planned tests red first and green; 3 local deviations decided under delegation; 113 tests pass |
| [summary.md](./phase-05-implementation/summary.md) | Summary | COMPLETE | Implemented as planned — shared rule model, arch-ontology-components-domain, index, readers, docs and sample; 15/15 planned tests red first and green; 113 tests pass; 3 local deviations |

### Phase 06 — Close-out

| File | Type | Status | Description |
|---|---|---|---|
| [phase.md](./phase-06-close-out/phase.md) | Phase | COMPLETE | Close-out working notes — checklist verified, audience seeds written, binding check, mechanical graduation done, graduation proposal pending |
| [summary.md](./phase-06-close-out/summary.md) | Summary | COMPLETE | Components domain closed out — the domain layer ships; review round done: 11 ADRs decided, 21 delegated decisions adopted, 11 decisions and 2 lessons graduated |
| [doc-executive.md](./phase-06-close-out/doc-executive.md) | Doc (executive) | COMPLETE | speccen records the state rules of a .NET system, so agents and people can answer questions about how its data changes |
| [doc-business.md](./phase-06-close-out/doc-business.md) | Doc (business) | COMPLETE | speccen now lists how a system's data may change state — including rules that never show from outside — for agents, reviews and data questions |
| [doc-technical.md](./phase-06-close-out/doc-technical.md) | Doc (technical) | COMPLETE | A shared rule model and arch-ontology-components-domain — the state rules of a .NET / EF Core codebase as the domain layer of the system ontology |

### Phase 08 — Reference

| File | Type | Status | Description |
|---|---|---|---|
| [phase.md](./phase-08-reference/phase.md) | Phase | COMPLETE | Working notes for the technical reference of the shared rule model and arch-ontology-components-domain |
| [summary.md](./phase-08-reference/summary.md) | Summary | COMPLETE | Depth-layered reference of the shared rule model and arch-ontology-components-domain, approved by the Architect and graduated to the feature node |
| [reference.html](./phase-08-reference/reference.html) | Reference (HTML) | COMPLETE | Technical reference of the shared rule model and arch-ontology-components-domain — the domain layer of the system ontology |
| [reference.md](./phase-08-reference/reference.md) | Reference | COMPLETE | Technical reference of the shared rule model and arch-ontology-components-domain — the domain layer of the system ontology |
