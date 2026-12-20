---
id: 2026-12-20.behaviour_ontology_navigation
kind: feature
work-kind: refactoring
status: active
evidence: confirmed
created: 2026-12-20T12:07:22Z
updated: 2026-12-20T19:14:36Z
date: 2026-12-20T12:07:22Z
touches: [system-ontology, arch-ontology-components-behaviour, arch-ontology-components-domain]
produced: [2026-12-20.view_links_to_the_owning_layer, 2026-12-20.views_link_by_relative_path_and_hash, 2026-12-20.state_changes_joined_from_the_domain_layer, 2026-12-20.anchor_keys_for_ontology_elements, 2026-12-20.state_changes_stored_on_steps, 2026-12-20.shared_ontology_links_module, 2026-12-20.link_only_to_what_exists, 2026-12-20.pair_absence_test_with_presence]
builds-on: [2026-12-20.components_behaviour, 2026-12-19.components_domain]
specification: ./specification.html
tests: ./test-register.md
reference: ./reference.html
---

# behaviour-ontology-navigation

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | The behaviour ontology made readable and navigable for a person: a shared link module (`skills/arch/ontology_links.py`), `state_changes` on behaviour steps joined from the domain layer, a rewritten behaviour view and operation pages that link every name to its own layer's view, and anchors and back-links in the domain view and entity pages |
| **Outcome** | 2 safety-net and 10 proof-1 tests plus 1 logic test green at level light; the sample's 318 links all resolve; rule records unchanged; 2 local deviations decided under delegation |
| **Decided** | review round 2026-12-20 ("approve", log.md 20:01): 6 ADRs decided as proposed, 18 delegated decisions adopted; 6 decisions and 2 lessons graduated, 1 note kept local |
| **Touches** | system-ontology, arch-ontology-components-behaviour, arch-ontology-components-domain |
| **Origin bundle** | bundles/2026-12-20.behaviour_ontology_navigation (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Specification** | [specification.html](./specification.html) — intent |
| **Reference** | [reference.html](./reference.html) — outcome |
| **Tests** | [test-register.md](./test-register.md) — 2 safety-net (retire on merge), 10 proof-1, 1 logic |
| **Builds on** | [2026-12-20.components_behaviour](../2026-12-20.components_behaviour/node.md) — the behaviour layer this change makes navigable |
| **Builds on** | [2026-12-19.components_domain](../2026-12-19.components_domain/node.md) — the domain layer that gets anchors and back-links |
| **Produced** | [2026-12-20.view_links_to_the_owning_layer](../../decisions/2026-12-20.view_links_to_the_owning_layer.md) — A layer's view links to the view of the layer that owns a fact and does not draw it again |
| **Produced** | [2026-12-20.views_link_by_relative_path_and_hash](../../decisions/2026-12-20.views_link_by_relative_path_and_hash.md) — The ontology views link to each other by relative path plus a deep-link hash; every view opens the element named in its hash |
| **Produced** | [2026-12-20.state_changes_joined_from_the_domain_layer](../../decisions/2026-12-20.state_changes_joined_from_the_domain_layer.md) — State changes on a behaviour step come from the domain layer's transition and reaction rules, joined by method |
| **Produced** | [2026-12-20.anchor_keys_for_ontology_elements](../../decisions/2026-12-20.anchor_keys_for_ontology_elements.md) — Every ontology element is addressed as `<key>=<element id>`, with the keys of the JavaScript viewers plus `e=` and `r=` |
| **Produced** | [2026-12-20.state_changes_stored_on_steps](../../decisions/2026-12-20.state_changes_stored_on_steps.md) — A step's state changes are stored additively in `behaviour.json` as `state_changes` |
| **Produced** | [2026-12-20.shared_ontology_links_module](../../decisions/2026-12-20.shared_ontology_links_module.md) — Link helpers for every ontology layer live in one shared module, `skills/arch/ontology_links.py` |
| **Produced** | [2026-12-20.link_only_to_what_exists](../../lessons/2026-12-20.link_only_to_what_exists.md) — A view links a name only when its target holds it; a link checker over the sample finds the rest |
| **Produced** | [2026-12-20.pair_absence_test_with_presence](../../lessons/2026-12-20.pair_absence_test_with_presence.md) — A test that checks only an absence passes before the behaviour exists: pair it with the presence case |
