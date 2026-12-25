---
id: 2026-12-25.operation_sequence_diagrams
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-25T19:17:00Z
updated: 2026-12-25T21:12:50Z
date: 2026-12-25T19:17:00Z
touches: [system-ontology, arch-ontology-components, arch-ontology-components-domain, arch-ontology-components-behaviour, arch-ontology-data-store, governing-workflow, readme]
produced: [2026-12-25.behaviour_view_draws_the_sequence]
builds-on: [2026-12-25.behaviour_failure_and_permission_rules, 2026-12-20.components_behaviour, 2026-12-20.behaviour_ontology_navigation]
specification: ./specification.html
tests: ./test-register.md
reference: ./reference.html
---

# Operation sequence diagrams

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | The behaviour view shows a generated sequence diagram for each operation: the calls in order, the conditions, the stops, the ignored faults, and a link from each step to its rules. The scans no longer refuse a codebase because a text in the code is also a configuration value |
| **Outcome** | 17 planned tests pass. The generated diagram of a real import has 15 of the 17 steps of the drawing that the Architect approved, in the same order. Five reviews; the last two approve the change |
| **Decided** | the exception that lets the behaviour view draw the sequence of an operation. 4 ADRs are pending, and the graduation proposal waits for the review round |
| **Touches** | system-ontology, arch-ontology-components, arch-ontology-components-domain, arch-ontology-components-behaviour, arch-ontology-data-store, governing-workflow, readme |
| **Origin bundle** | bundles/2026-12-25.operation_sequence_diagrams (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Specification** | [specification.html](./specification.html) — intent |
| **Reference** | [reference.html](./reference.html) — outcome |
| **Tests** | [test-register.md](./test-register.md) — every test, its class and its runs |
| **Builds on** | [2026-12-25.behaviour_failure_and_permission_rules](../2026-12-25.behaviour_failure_and_permission_rules/node.md) — the rules for faults and rights that the diagram links to |
| **Builds on** | [2026-12-20.components_behaviour](../2026-12-20.components_behaviour/node.md) — the behaviour layer that gets the diagram |
| **Builds on** | [2026-12-20.behaviour_ontology_navigation](../2026-12-20.behaviour_ontology_navigation/node.md) — the view that shows it |
| **Produced** | [2026-12-25.behaviour_view_draws_the_sequence](../../decisions/2026-12-25.behaviour_view_draws_the_sequence.md) |
