---
id: 2026-12-19.components_domain
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-19T21:15:41Z
updated: 2026-12-19T21:39:52Z
date: 2026-12-19T21:15:41Z
touches: [system-ontology, arch-ontology-components-domain, arch-ontology-components, code-review, governing-workflow, readme]
produced: [2026-12-20.generated_ste_explanation, 2026-12-20.read_every_generated_sentence, 2026-12-19.state_and_component_side_of_a_rule, 2026-12-19.fixed_rule_kinds_additive, 2026-12-19.transition_links_to_operations, 2026-12-19.shared_rule_model_module, 2026-12-19.state_set_held_as_data, 2026-12-19.domain_scanner_reuses_text_helpers, 2026-12-19.transition_value_one_call_level, 2026-12-19.triggers_out_of_scope, 2026-12-19.domain_layer_layout, 2026-12-19.rule_id_and_record_format, 2026-12-19.domain_view_rendered_in_python, 2026-12-19.filtered_index_is_no_visibility_rule, 2026-12-19.realistic_state_is_data_decided_upstream]
builds-on: [2026-12-13.code_layer_of_the_system_ontology, 2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view]
specification: ./specification.html
reference: ./reference.html
tests: ./test-register.md
---

# Components domain

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | A shared rule model for the system ontology (`skills/arch/rule_model.py`, `speccen.ontology.rules/1`) and the skill `arch-ontology-components-domain`: an inventory of the internal state rules of a .NET / EF Core codebase — lifecycles and transitions with guards and operations (values traced one call level), cross-field invariants, implicit side effects, hidden visibility, state-dependent behaviour and reactions — anchored on the components layer, written to `ontology/domain/<codebase>/`, wired into the index, the readers (system-ontology reference, code-review recon, data probe) and a worked example |
| **Outcome** | 19 planned tests green at level light (15; 2 from Repair 1: view code spans and grouped defaults; 2 from Repair 2: every rule explained in STE); 117 tests and the guardrail check pass; 3 local deviations decided under delegation |
| **Decided** | review round 2026-12-19 ("yes"): 11 ADRs decided as proposed, 21 delegated decisions adopted; 11 decisions and 2 lessons graduated. After Repair 2 (log.md 00:45): 1 more ADR decided, DD-22 and DD-23 adopted; 1 more decision and 1 more lesson graduated |
| **Touches** | system-ontology, arch-ontology-components-domain, arch-ontology-components, code-review, governing-workflow, readme |
| **Origin bundle** | bundles/2026-12-19.components_domain (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Specification** | [specification.html](./specification.html) — intent |
| **Reference** | [reference.html](./reference.html) — outcome |
| **Tests** | [test-register.md](./test-register.md) — 19 proof-1 tests, 1 none |
| **Builds on** | [2026-12-13.code_layer_of_the_system_ontology](../2026-12-13.code_layer_of_the_system_ontology/node.md) — the components layer this layer is anchored on |
| **Builds on** | [2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view](../2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view/node.md) — `method_chains`, which links transitions to operations |
| **Produced** | [2026-12-19.state_and_component_side_of_a_rule](../../decisions/2026-12-19.state_and_component_side_of_a_rule.md) — State side to the domain skill, component side to the behaviour skill |
| **Produced** | [2026-12-19.fixed_rule_kinds_additive](../../decisions/2026-12-19.fixed_rule_kinds_additive.md) — Fixed rule kinds, changed only additively |
| **Produced** | [2026-12-19.transition_links_to_operations](../../decisions/2026-12-19.transition_links_to_operations.md) — Each transition links to the operations that perform it |
| **Produced** | [2026-12-19.shared_rule_model_module](../../decisions/2026-12-19.shared_rule_model_module.md) — The shared rule model is `skills/arch/rule_model.py` plus `skills/arch/rule-model.md` |
| **Produced** | [2026-12-19.state_set_held_as_data](../../decisions/2026-12-19.state_set_held_as_data.md) — A state set held as data is recorded as such, never read |
| **Produced** | [2026-12-19.domain_scanner_reuses_text_helpers](../../decisions/2026-12-19.domain_scanner_reuses_text_helpers.md) — The domain scanner reuses `scan_csharp.py`'s text helpers by path and leaves it unchanged |
| **Produced** | [2026-12-19.transition_value_one_call_level](../../decisions/2026-12-19.transition_value_one_call_level.md) — A transition value is traced one call level; its provenance is the weaker link |
| **Produced** | [2026-12-19.triggers_out_of_scope](../../decisions/2026-12-19.triggers_out_of_scope.md) — Database triggers are out of scope and named as a gap |
| **Produced** | [2026-12-19.domain_layer_layout](../../decisions/2026-12-19.domain_layer_layout.md) — The domain layer is written to `ontology/domain/<codebase>/` |
| **Produced** | [2026-12-19.rule_id_and_record_format](../../decisions/2026-12-19.rule_id_and_record_format.md) — Rule ids come from what a rule governs; every rule is one record in `speccen.ontology.rules/1` |
| **Produced** | [2026-12-19.domain_view_rendered_in_python](../../decisions/2026-12-19.domain_view_rendered_in_python.md) — The domain view is a static page rendered in Python, with no JavaScript viewer |
| **Produced** | [2026-12-19.filtered_index_is_no_visibility_rule](../../lessons/2026-12-19.filtered_index_is_no_visibility_rule.md) — A filtered index is no visibility rule: record it inferred |
| **Produced** | [2026-12-19.realistic_state_is_data_decided_upstream](../../lessons/2026-12-19.realistic_state_is_data_decided_upstream.md) — Realistic state is a string code whose value set is data, decided one component up |
| **Produced** | [2026-12-20.generated_ste_explanation](../../decisions/2026-12-20.generated_ste_explanation.md) — Every rule gets a generated STE explanation from its facts; agent statements are STE too |
| **Produced** | [2026-12-20.read_every_generated_sentence](../../lessons/2026-12-20.read_every_generated_sentence.md) — Read every generated sentence before committing |
