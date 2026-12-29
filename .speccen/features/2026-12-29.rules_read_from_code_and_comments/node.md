---
id: 2026-12-29.rules_read_from_code_and_comments
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-29T10:49:05Z
updated: 2026-12-29T12:20:06Z
date: 2026-12-29T10:49:05Z
touches: [system-ontology, arch-ontology-rules-reading, arch-ontology-components-domain, arch-ontology-components-behaviour, governing-workflow, readme]
produced: [2026-12-29.how_a_proof_finds_its_line, 2026-12-29.format_of_read_rules, 2026-12-29.configuration_value_of_an_agent_is_refused, 2026-12-29.anchors_of_read_rules]
builds-on: [2026-12-20.behaviour_ontology_navigation, 2026-12-20.components_behaviour, 2026-12-19.components_domain]
specification: ./specification.html
tests: ./test-register.md
reference: ./reference.html
---

# Rules read from code and comments

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | An agent reads a codebase and its comments, and writes the business rules in plain English, each with a proof: a file and a text in it. A script finds the line of each proof at every build. The places where a comment and the code disagree have one conclusion each, and are a list on the start page |
| **Outcome** | 8 planned tests pass. One review: no HIGH or CRITICAL finding, 2 medium and 4 low findings stay as known limits. Used on an invented application only |
| **Decided** | review round 2026-12-29 ("accept"): 4 ADRs decided as proposed, 10 delegated decisions adopted; 4 decisions graduated. Two of them are exceptions to older decisions |
| **Touches** | system-ontology, arch-ontology-rules-reading, arch-ontology-components-domain, arch-ontology-components-behaviour, governing-workflow, readme |
| **Origin bundle** | bundles/2026-12-29.rules_read_from_code_and_comments (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Specification** | [specification.html](./specification.html) — intent |
| **Reference** | [reference.html](./reference.html) — outcome |
| **Tests** | [test-register.md](./test-register.md) — every test, its class and its runs |
| **Builds on** | [2026-12-20.behaviour_ontology_navigation](../2026-12-20.behaviour_ontology_navigation/node.md) — the anchors and links between the views |
| **Builds on** | [2026-12-20.components_behaviour](../2026-12-20.components_behaviour/node.md) — the behaviour layer whose rules a read rule can name |
| **Builds on** | [2026-12-19.components_domain](../2026-12-19.components_domain/node.md) — the domain layer whose rules a read rule can name |
| **Produced** | [2026-12-29.how_a_proof_finds_its_line](../../decisions/2026-12-29.how_a_proof_finds_its_line.md) — A proof finds its line from the nearest hit to its anchor |
| **Produced** | [2026-12-29.format_of_read_rules](../../decisions/2026-12-29.format_of_read_rules.md) — Rules that an agent reads have a format of their own, `speccen.ontology.rules-reading/1` |
| **Produced** | [2026-12-29.configuration_value_of_an_agent_is_refused](../../decisions/2026-12-29.configuration_value_of_an_agent_is_refused.md) — A configuration value in the text of an agent is refused, and not replaced |
| **Produced** | [2026-12-29.anchors_of_read_rules](../../decisions/2026-12-29.anchors_of_read_rules.md) — A read rule has the anchor `r=read:<hash>`, and a difference has `d=<key>` |
