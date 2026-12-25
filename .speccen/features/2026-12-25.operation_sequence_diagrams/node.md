---
id: 2026-12-25.operation_sequence_diagrams
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-25T19:17:00Z
updated: 2026-12-25T21:22:59Z
date: 2026-12-25T19:17:00Z
touches: [system-ontology, arch-ontology-components, arch-ontology-components-domain, arch-ontology-components-behaviour, arch-ontology-data-store, governing-workflow, readme]
produced: [2026-12-25.behaviour_view_draws_the_sequence, 2026-12-25.operation_flow_facts, 2026-12-25.flow_shows_calls_without_a_record, 2026-12-25.configuration_values_left_out, 2026-12-25.layer_files_have_lf, 2026-12-25.show_what_is_not_certain]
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
| **Decided** | review round 2026-12-25 ("accept"): 4 ADRs decided as proposed, 18 delegated decisions adopted; 4 decisions and 1 lesson graduated. Before it, the Architect confirmed the exception that lets the behaviour view draw the sequence of an operation |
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
| **Produced** | [2026-12-25.operation_flow_facts](../../decisions/2026-12-25.operation_flow_facts.md) — The steps of an operation are in one new key, `flows`, of `behaviour.json` |
| **Produced** | [2026-12-25.flow_shows_calls_without_a_record](../../decisions/2026-12-25.flow_shows_calls_without_a_record.md) — The diagram shows a call that the components layer does not record, as a step without a rule |
| **Produced** | [2026-12-25.configuration_values_left_out](../../decisions/2026-12-25.configuration_values_left_out.md) — A configuration value in a fact is replaced by a fixed word, and the check of the outputs stays |
| **Produced** | [2026-12-25.layer_files_have_lf](../../decisions/2026-12-25.layer_files_have_lf.md) — The commands write each file of a layer with LF, on each computer |
| **Produced** | [2026-12-25.show_what_is_not_certain](../../lessons/2026-12-25.show_what_is_not_certain.md) — A generated diagram shows a call without a certain target, with the reason |
