---
id: 2026-12-20.behaviour_ontology_navigation
kind: feature
work-kind: refactoring
status: active
evidence: confirmed
created: 2026-12-20T12:07:22Z
updated: 2026-12-20T12:07:22Z
date: 2026-12-20T12:07:22Z
touches: [system-ontology, arch-ontology-components-behaviour, arch-ontology-components-domain]
produced: []
builds-on: [2026-12-20.components_behaviour, 2026-12-19.components_domain]
specification: ./specification.html
tests: ./test-register.md
---

# behaviour-ontology-navigation

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | The behaviour ontology made readable and navigable for a person: a shared link module (`skills/arch/ontology_links.py`), `state_changes` on behaviour steps joined from the domain layer, a rewritten behaviour view and operation pages that link every name to its own layer's view, and anchors and back-links in the domain view and entity pages |
| **Outcome** | 2 safety-net and 10 proof-1 tests plus 1 logic test green at level light; the sample's 318 links all resolve; rule records unchanged; 2 local deviations decided under delegation |
| **Decided** | pending — review round of 6 binding ADRs, 18 delegated decisions and graduation proposal G-1…G-9 |
| **Touches** | system-ontology, arch-ontology-components-behaviour, arch-ontology-components-domain |
| **Origin bundle** | bundles/2026-12-20.behaviour_ontology_navigation (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Specification** | [specification.html](./specification.html) — intent |
| **Tests** | [test-register.md](./test-register.md) — 2 safety-net (retire on merge), 10 proof-1, 1 logic |
| **Builds on** | [2026-12-20.components_behaviour](../2026-12-20.components_behaviour/node.md) — the behaviour layer this change makes navigable |
| **Builds on** | [2026-12-19.components_domain](../2026-12-19.components_domain/node.md) — the domain layer that gets anchors and back-links |
