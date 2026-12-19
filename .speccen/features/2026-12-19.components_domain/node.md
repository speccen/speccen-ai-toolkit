---
id: 2026-12-19.components_domain
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-19T21:15:41Z
updated: 2026-12-19T21:15:41Z
date: 2026-12-19T21:15:41Z
touches: [system-ontology, arch-ontology-components-domain, arch-ontology-components, code-review, governing-workflow, readme]
produced: []
builds-on: [2026-12-13.code_layer_of_the_system_ontology, 2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view]
specification: ./specification.html
tests: ./test-register.md
---

# Components domain

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | A shared rule model for the system ontology (`skills/arch/rule_model.py`, `speccen.ontology.rules/1`) and the skill `arch-ontology-components-domain`: an inventory of the internal state rules of a .NET / EF Core codebase — lifecycles and transitions with guards and operations (values traced one call level), cross-field invariants, implicit side effects, hidden visibility, state-dependent behaviour and reactions — anchored on the components layer, written to `ontology/domain/<codebase>/`, wired into the index, the readers (system-ontology reference, code-review recon, data probe) and a worked example |
| **Outcome** | 15 planned tests green at level light; 113 tests and the guardrail check pass; 3 local deviations decided under delegation |
| **Decided** | pending: 11 binding placeholder ADRs and 21 delegated decisions wait for the review round; the graduation proposal is pending |
| **Touches** | system-ontology, arch-ontology-components-domain, arch-ontology-components, code-review, governing-workflow, readme |
| **Origin bundle** | bundles/2026-12-19.components_domain (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Specification** | [specification.html](./specification.html) — intent |
| **Tests** | [test-register.md](./test-register.md) — 15 proof-1 tests, 1 none |
| **Builds on** | [2026-12-13.code_layer_of_the_system_ontology](../2026-12-13.code_layer_of_the_system_ontology/node.md) — the components layer this layer is anchored on |
| **Builds on** | [2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view](../2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view/node.md) — `method_chains`, which links transitions to operations |
