---
id: 2026-12-20.components_behaviour
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-20T07:51:30Z
updated: 2026-12-20T19:29:49Z
date: 2026-12-20T07:51:30Z
touches: [system-ontology, arch-ontology-components-behaviour, arch-ontology-components-domain, arch-ontology-components, code-review, governing-workflow, readme]
produced: [2026-12-20.rules_anchored_on_operations_and_call_edges, 2026-12-20.integration_rules_link_domain_rules_by_id, 2026-12-20.request_validation_is_reject, 2026-12-20.operation_page_explains_behaviour, 2026-12-20.call_element_type, 2026-12-20.behaviour_layer_layout, 2026-12-20.integration_rule_ids, 2026-12-20.rules_in_play, 2026-12-20.attribute_reject_only_on_operation_request, 2026-12-20.compare_guardrail_lock_with_main]
builds-on: [2026-12-19.components_domain, 2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view]
specification: ./specification.html
tests: ./test-register.md
reference: ./reference.html
---

# arch-ontology-components-behaviour

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | The skill `arch-ontology-components-behaviour`: an inventory of the integration rules of a .NET / EF Core codebase — gates, routes, rejects (guard clauses, FluentValidation validators, validation attributes), sequences (compensating `catch`/`finally`, event handler chains) and derived arguments — anchored on the components layer, linked to the domain layer, with one page per operation that explains its steps, the rules that trigger them, the conditions and constraints, and the invariants in play; written to `ontology/behaviour/<codebase>/`, wired into the index, the readers and a four-layer worked example |
| **Outcome** | 16 proof-1 tests green at level light; 138 arch tests, the code-review and sdd-implementation suites and the guardrail check pass; 5 local deviations decided under delegation |
| **Decided** | review round 2026-12-20 ("yes", log.md 08:53): 8 ADRs decided as proposed, 23 delegated decisions adopted; 8 decisions and 2 lessons graduated, 1 lesson kept local |
| **Touches** | system-ontology, arch-ontology-components-behaviour, arch-ontology-components-domain, arch-ontology-components, code-review, governing-workflow, readme |
| **Origin bundle** | bundles/2026-12-20.components_behaviour (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Specification** | [specification.html](./specification.html) — intent |
| **Reference** | [reference.html](./reference.html) — outcome |
| **Tests** | [test-register.md](./test-register.md) — 16 proof-1 tests, 1 none |
| **Builds on** | [2026-12-19.components_domain](../2026-12-19.components_domain/node.md) — the shared rule model and the domain layer this layer links to |
| **Builds on** | [2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view](../2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view/node.md) — `method_chains`, which give each operation's reach |
| **Produced** | [2026-12-20.rules_anchored_on_operations_and_call_edges](../../decisions/2026-12-20.rules_anchored_on_operations_and_call_edges.md) — Every integration rule is anchored on its operations and the call edges it governs |
| **Produced** | [2026-12-20.integration_rules_link_domain_rules_by_id](../../decisions/2026-12-20.integration_rules_link_domain_rules_by_id.md) — An integration rule that reads a state links to the domain rule by its id |
| **Produced** | [2026-12-20.request_validation_is_reject](../../decisions/2026-12-20.request_validation_is_reject.md) — Request validation at an operation's entry is `reject`; conditions on an entity stay domain `invariant` |
| **Produced** | [2026-12-20.operation_page_explains_behaviour](../../decisions/2026-12-20.operation_page_explains_behaviour.md) — Each operation page explains its behaviour: paths, triggering rules, conditions and constraints, invariants in play |
| **Produced** | [2026-12-20.call_element_type](../../decisions/2026-12-20.call_element_type.md) — The rule model gets a `call` element type, additively |
| **Produced** | [2026-12-20.behaviour_layer_layout](../../decisions/2026-12-20.behaviour_layer_layout.md) — The behaviour layer is written to `ontology/behaviour/<codebase>/`, one page per operation |
| **Produced** | [2026-12-20.integration_rule_ids](../../decisions/2026-12-20.integration_rule_ids.md) — Integration rule ids per kind |
| **Produced** | [2026-12-20.rules_in_play](../../decisions/2026-12-20.rules_in_play.md) — Which rules are in play for an operation, and with which provenance |
| **Produced** | [2026-12-20.attribute_reject_only_on_operation_request](../../lessons/2026-12-20.attribute_reject_only_on_operation_request.md) — A validation attribute is a request rule only on a model an operation takes |
| **Produced** | [2026-12-20.compare_guardrail_lock_with_main](../../lessons/2026-12-20.compare_guardrail_lock_with_main.md) — Compare the guardrail lock diff with main, not only with the planned text |
