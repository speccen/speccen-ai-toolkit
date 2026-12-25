---
id: 2026-12-25.behaviour_failure_and_permission_rules
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-25T17:16:00Z
updated: 2026-12-25T17:16:52Z
date: 2026-12-25T17:16:00Z
touches: [system-ontology, arch-ontology-components-behaviour, governing-workflow, readme]
produced: []
builds-on: [2026-12-24.rule_dsl_column, 2026-12-20.components_behaviour, 2026-12-20.behaviour_ontology_navigation]
specification: ./specification.html
tests: ./test-register.md
reference: ./reference.html
---

# Behaviour failure and permission rules

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | The behaviour layer finds two more kinds of rule in C# code. `failure`: what a caller does when a call fails. `permission`: who can call an operation. It also lists faults that nobody looks at, and operations without an authorization attribute |
| **Outcome** | 11 planned tests pass; the sample shows 6 failure rules and 3 permission rules, and its 17 earlier rules did not change. Two reviews: the overload and the second-implementation defects are corrected; the limits are in the skill |
| **Decided** | nothing yet: 3 ADRs are pending, and the graduation proposal waits for the review round |
| **Touches** | system-ontology, arch-ontology-components-behaviour, governing-workflow, readme |
| **Origin bundle** | bundles/2026-12-25.behaviour_failure_and_permission_rules (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Specification** | [specification.html](./specification.html) — intent |
| **Reference** | [reference.html](./reference.html) — outcome |
| **Tests** | [test-register.md](./test-register.md) — every test, its class and its runs |
| **Builds on** | [2026-12-24.rule_dsl_column](../2026-12-24.rule_dsl_column/node.md) — the two rule kinds, their ids and their DSL text |
| **Builds on** | [2026-12-20.components_behaviour](../2026-12-20.components_behaviour/node.md) — the behaviour layer that finds the rules |
| **Builds on** | [2026-12-20.behaviour_ontology_navigation](../2026-12-20.behaviour_ontology_navigation/node.md) — the pages and the view that show them |
