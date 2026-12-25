---
id: 2026-12-25.behaviour_failure_and_permission_rules
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-25T17:16:00Z
updated: 2026-12-25T18:54:37Z
date: 2026-12-25T17:16:00Z
touches: [system-ontology, arch-ontology-components-behaviour, governing-workflow, readme]
produced: [2026-12-25.fault_result_types, 2026-12-25.failure_rules_from_certain_forms, 2026-12-25.authorization_attributes_as_permission, 2026-12-25.a_method_name_is_not_one_method, 2026-12-25.a_missed_writing_style_must_not_be_silent]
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
| **Decided** | review round 2026-12-25 ("all: yes"): 3 ADRs decided as proposed, 11 delegated decisions adopted; 3 decisions and 2 lessons graduated |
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
| **Produced** | [2026-12-25.fault_result_types](../../decisions/2026-12-25.fault_result_types.md) — A return type holds a fault when its declaration has a known member, or when the code tests one on it |
| **Produced** | [2026-12-25.failure_rules_from_certain_forms](../../decisions/2026-12-25.failure_rules_from_certain_forms.md) — A failure rule comes only from a closed list of code forms; a second way to handle the same call gets a hash of the handling |
| **Produced** | [2026-12-25.authorization_attributes_as_permission](../../decisions/2026-12-25.authorization_attributes_as_permission.md) — Authorize states user.IsAuthenticated or a role test with the outcome NotAuthorized; AllowAnonymous is allow Anyone; a policy has a gap |
| **Produced** | [2026-12-25.a_method_name_is_not_one_method](../../lessons/2026-12-25.a_method_name_is_not_one_method.md) — A name of a method is not one method: examine overloads and second implementations for each new fact |
| **Produced** | [2026-12-25.a_missed_writing_style_must_not_be_silent](../../lessons/2026-12-25.a_missed_writing_style_must_not_be_silent.md) — A scan that misses a writing style must not be silent |
