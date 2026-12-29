---
id: 2026-12-29.rules_read_from_code_and_comments
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-29T10:49:05Z
updated: 2026-12-29T10:49:05Z
date: 2026-12-29T10:49:05Z
touches: [system-ontology, arch-ontology-rules-reading, arch-ontology-components-domain, arch-ontology-components-behaviour, governing-workflow, readme]
produced: []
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
| **Decided** | nothing yet: 4 pending ADRs and 10 delegated decisions wait for the review round |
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
