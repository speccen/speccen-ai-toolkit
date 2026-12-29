---
type: Phase
phase: "03 — Compliance & Review"
status: COMPLETE
description: Seven decisions, three binding placeholders; two standing decisions get a recorded exception that the brief of the Architect asks for
---

<a id="phase-top"></a>
# Rules read from code and comments — Compliance & Review

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="adrs"></a>
## ADRs in scope

| ADR | Tier | Status | Decision | Compliance |
|---|---|---|---|---|
| [2026-12-29.anchors_of_read_rules](../adrs/2026-12-29.anchors_of_read_rules.md#decision) | bundle | PENDING | A read rule has the anchor r= with a hash of its text, a difference has d= with its key | pending decision |
| [2026-12-29.format_of_read_rules](../adrs/2026-12-29.format_of_read_rules.md#decision) | bundle | PENDING | Rules that an agent reads have a format of their own, speccen.ontology.rules-reading/1 | pending decision |
| [2026-12-29.how_a_proof_finds_its_line](../adrs/2026-12-29.how_a_proof_finds_its_line.md#decision) | bundle | PENDING | How a proof finds its line: the nearest hit from an anchor, exact paths, one space for white space | pending decision |
| `.speccen/decisions/2026-12-19.rule_id_and_record_format.md` | standing | DECIDED | see the entry | override recorded, chosen by the Architect — [FR-1](../decisions.md#fr-1) |
| `.speccen/decisions/2026-12-25.configuration_values_left_out.md` | standing | DECIDED | see the entry | override recorded, chosen by the Architect — [FR-2](../decisions.md#fr-2) |
| `.speccen/decisions/2026-12-20.anchor_keys_for_ontology_elements.md` | standing | DECIDED | see the entry | compliant |
| `.speccen/decisions/2026-12-13.provenance_on_every_link.md` | standing | DECIDED | see the entry | compliant |
| `.speccen/decisions/2026-12-13.layer_aware_ontology_index.md` | standing | DECIDED | see the entry | compliant |
| `.speccen/decisions/2026-12-20.shared_ontology_links_module.md` | standing | DECIDED | see the entry | compliant |
| `.speccen/decisions/2026-12-20.views_link_by_relative_path_and_hash.md` | standing | DECIDED | see the entry | compliant |
| `.speccen/decisions/2026-12-28.names_of_the_code_are_no_configuration_value.md` | standing | DECIDED | see the entry | compliant |
| `.speccen/decisions/2026-12-25.layer_files_have_lf.md` | standing | DECIDED | see the entry | compliant |

<a id="compliance"></a>
## Compliance Iterations

**Iteration 1.** Two decisions of the brief cross a standing decision: the format of its own ([FR-1](../decisions.md#fr-1)), and the refusal of a
configuration value in the place of its replacement ([FR-2](../decisions.md#fr-2)). The Architect chose both answers, but the questions did not
name the older decisions. Both are recorded as exceptions for this layer only, and the pull request names them first. All other decisions
comply ([FR-3 to FR-5](../decisions.md#fr-3)). The kind of request stays: feature.

<a id="interview"></a>
## Interview

**Round 1**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 03/1 | What is the anchor of a rule without a key, and of a difference? | — | binding — record as ADR: a hash of the text; `d=<key>` | delegate: as proposed — basis: see the decision — [DD-3](../decisions.md#dd-3) — ADR 2026-12-29.anchors_of_read_rules |
| 03/2 | How does a proof find its line? | — | binding — record as ADR: the nearest hit from the anchor | delegate: as proposed — basis: see the decision — [DD-4](../decisions.md#dd-4) — ADR 2026-12-29.how_a_proof_finds_its_line |
| 03/3 | How does the start page show rules and differences? | — | an anchor in the search item; a table with a filter | delegate: as proposed — basis: see the decision — [DD-5](../decisions.md#dd-5) |
| 03/4 | Which format do the read rules have? | — | binding — record as ADR: a format of its own | delegate: as proposed — basis: see the decision — [DD-6](../decisions.md#dd-6) — ADR 2026-12-29.format_of_read_rules |
| 03/5 | Where does the sample live? | — | in the sample with all layers | delegate: as proposed — basis: see the decision — [DD-7](../decisions.md#dd-7) |
| 03/6 | Do the other views link back? | — | one link under "Other layers" (corrected in Phase 04, see the decision) | delegate: as proposed — basis: see the decision — [DD-8](../decisions.md#dd-8) |
| 03/7 | What happens with a configuration value in `rules.txt`? | — | refuse, exit code 4, name the line | delegate: as proposed — basis: see the decision — [DD-9](../decisions.md#dd-9) |

<a id="open-items"></a>
## Open Items

| # | Item | Status |
|---|---|---|
| DD-4 | [DD-4 \| `<<` takes the nearest line above the anchor] | MATERIAL — unconfirmed; decided in the review round |
| P02-1 | [P02-1 \| Values in `web.config`, `.env` and script files are not known to the check] | known limit of all layers; goes into the pull request |

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Status | Evidence |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="outcome"></a>
## Outcome

`proof.py` finds the nearest line from an anchor. The layer has its own format, links to the other layers and back, and is found through the index and the
start page. Definition of Ready satisfied. All criteria met.
