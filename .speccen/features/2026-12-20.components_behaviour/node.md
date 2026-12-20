---
id: 2026-12-20.components_behaviour
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-20T07:51:30Z
updated: 2026-12-20T07:51:30Z
date: 2026-12-20T07:51:30Z
touches: [system-ontology, arch-ontology-components-behaviour, arch-ontology-components-domain, arch-ontology-components, code-review, governing-workflow, readme]
produced: []
builds-on: [2026-12-19.components_domain, 2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view]
specification: ./specification.html
tests: ./test-register.md
---

# arch-ontology-components-behaviour

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | The skill `arch-ontology-components-behaviour`: an inventory of the integration rules of a .NET / EF Core codebase — gates, routes, rejects (guard clauses, FluentValidation validators, validation attributes), sequences (compensating `catch`/`finally`, event handler chains) and derived arguments — anchored on the components layer, linked to the domain layer, with one page per operation that explains its steps, the rules that trigger them, the conditions and constraints, and the invariants in play; written to `ontology/behaviour/<codebase>/`, wired into the index, the readers and a four-layer worked example |
| **Outcome** | 16 proof-1 tests green at level light; 138 arch tests, the code-review and sdd-implementation suites and the guardrail check pass; 5 local deviations decided under delegation |
| **Decided** | pending — the review round decides 8 binding ADRs, 23 delegated decisions and the graduation proposal |
| **Touches** | system-ontology, arch-ontology-components-behaviour, arch-ontology-components-domain, arch-ontology-components, code-review, governing-workflow, readme |
| **Origin bundle** | bundles/2026-12-20.components_behaviour (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Specification** | [specification.html](./specification.html) — intent |
| **Tests** | [test-register.md](./test-register.md) — 16 proof-1 tests, 1 none |
| **Builds on** | [2026-12-19.components_domain](../2026-12-19.components_domain/node.md) — the shared rule model and the domain layer this layer links to |
| **Builds on** | [2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view](../2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view/node.md) — `method_chains`, which give each operation's reach |
