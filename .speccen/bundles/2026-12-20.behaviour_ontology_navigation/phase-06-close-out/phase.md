---
type: Phase
phase: "06 — Close-out"
status: COMPLETE
description: Outcome seeds written; feature node, specification and test register graduated; graduation proposal G-1…G-9 pending
---

<a id="phase-top"></a>
# behaviour-ontology-navigation — Close-out

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| — | — | No extensions for this phase |

<a id="documentation"></a>
## Documentation

- Checklist: all 44 plan items ticked; the render item notes "dark only" ([plan](../phase-04-specification/phase.md#implementation-plan)).
- Outcome seeds: [doc-executive.md](./doc-executive.md), [doc-business.md](./doc-business.md), [doc-technical.md](./doc-technical.md).
- Binding decisions: 6 · ADRs: 6 (decided 0, pending 6) — DD-2, DD-3, DD-4, DD-7, DD-11, DD-14, each with its binding placeholder.
- Overrides of Tier-2 ADRs: none, so nothing graduates by necessity.
- Feature node: `.speccen/features/2026-12-20.behaviour_ontology_navigation/node.md`, with the specification and the test register (regenerated with `--final`, exit 0).
- Store `index.md` and `timeline.md` regenerated with the new feature.

<a id="graduation-proposal"></a>
## Graduation Proposal

Pending — the Architect decides each candidate in the review round.

| # | Candidate | Kind | Proposed | Evidence |
|---|---|---|---|---|
| G-1 | [G-1 \| `2026-12-20.view_links_to_the_owning_layer` — a layer's view links to the owning layer's view] | decision | promote, if the review decides the ADR | binding (B-1); T-6, T-11 |
| G-2 | [G-2 \| `2026-12-20.views_link_by_relative_path_and_hash` — views link by relative path and hash] | decision | promote, if the review decides the ADR | binding (B-1); T-6, T-9, T-11 |
| G-3 | [G-3 \| `2026-12-20.state_changes_joined_from_the_domain_layer` — state changes joined by method] | decision | promote, if the review decides the ADR | binding (B-1, B-6); T-3, T-4 |
| G-4 | [G-4 \| `2026-12-20.anchor_keys_for_ontology_elements` — anchors `<key>=<element id>`] | decision | promote, if the review decides the ADR | binding (B-1); T-8, T-9, T-13 |
| G-5 | [G-5 \| `2026-12-20.state_changes_stored_on_steps` — `state_changes` in `behaviour.json`] | decision | promote, if the review decides the ADR | binding (B-1); T-3 |
| G-6 | [G-6 \| `2026-12-20.shared_ontology_links_module` — one shared link module] | decision | promote, if the review decides the ADR | binding (B-1); T-13 |
| G-7 | [G-7 \| A view links a name only when its target holds it; a link checker over the sample finds the rest] | lesson | promote | Deviation 1: `core.Speakers` found by T-11, not by the card tests |
| G-8 | [G-8 \| A test that checks only an absence passes before the behaviour exists: pair it with the presence case] | lesson | promote | Deviation 2: T-4 and T-7 passed red-first |
| G-9 | [G-9 \| The domain view's back-links need the domain skill to run after the behaviour skill] | note | keep local | documented in both `SKILL.md`; DD-15 |

<a id="outcome"></a>
## Outcome

The core workflow is complete. The graduation proposal and the six binding placeholders wait for the
review round.

<a id="open-items"></a>
## Open Items

| # | Item | Phase |
|---|---|---|
| — | Review round: 6 binding ADRs, 18 delegated decisions, G-1…G-9 | review |
