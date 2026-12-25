---
id: 2026-12-24.rule_dsl_column
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-25T06:28:16Z
updated: 2026-12-25T06:37:21Z
date: 2026-12-25T06:28:16Z
touches: [system-ontology, arch-ontology-components-domain, arch-ontology-components-behaviour, arch-ontology-components, governing-workflow, readme]
produced: []
builds-on: [2026-12-19.components_domain, 2026-12-20.components_behaviour, 2026-12-20.behaviour_ontology_navigation]
specification: ./specification.html
tests: ./test-register.md
reference: ./reference.html
---

# Rule DSL column

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | Each rule of the domain layer and the behaviour layer has a second text next to its STE sentence: a text in the rule DSL with conditions in a part of CEL, or a sentence that says why there is none. The rule model has five new kinds: `failure`, `transaction`, `permission`, `limit` and `correction`; the scanners do not find them yet |
| **Outcome** | 46 tests green, 184 mutants killed; 38 of the 40 example rules have a text. The seventh review approved the change with 3 medium and 4 low findings: six less usual forms of C# still give a text that is not exact |
| **Decided** | pending: 9 binding ADRs and the graduation proposal wait for the review of the draft pull request; nothing is promoted yet |
| **Touches** | system-ontology, arch-ontology-components-domain, arch-ontology-components-behaviour, arch-ontology-components, governing-workflow, readme |
| **Origin bundle** | bundles/2026-12-24.rule_dsl_column (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Specification** | [specification.html](./specification.html) — intent |
| **Reference** | [reference.html](./reference.html) — outcome |
| **Tests** | [test-register.md](./test-register.md) — every test, its class and its runs |
| **Builds on** | [2026-12-19.components_domain](../2026-12-19.components_domain/node.md) — the shared rule model and the domain layer |
| **Builds on** | [2026-12-20.components_behaviour](../2026-12-20.components_behaviour/node.md) — the behaviour layer and its operation pages |
| **Builds on** | [2026-12-20.behaviour_ontology_navigation](../2026-12-20.behaviour_ontology_navigation/node.md) — the views that show the two columns |
