---
type: Phase
phase: "03 — Compliance & Review"
status: COMPLETE
description: Five binding placeholders written (DD-2, 3, 4, 7, 11); open questions O-2, 3, 6, 7, 8, 9 answered under delegation; compliant with every standing ADR, no override; Definition of Ready met
---

<a id="phase-top"></a>
# behaviour-ontology-navigation — Compliance & Review

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="adrs"></a>
## ADRs in scope

| ADR | Tier | Status | Decision | Compliance |
|---|---|---|---|---|
| [2026-12-20.anchor_keys_for_ontology_elements](../adrs/2026-12-20.anchor_keys_for_ontology_elements.md#decision) | bundle | PENDING | Every ontology element is addressed as `<key>=<element id>`, with the keys of the JavaScript viewers plus `e=` and `r=` | pending decision |
| [2026-12-20.state_changes_joined_from_the_domain_layer](../adrs/2026-12-20.state_changes_joined_from_the_domain_layer.md#decision) | bundle | PENDING | State changes on a behaviour step come from the domain layer's transition and reaction rules, joined by method | pending decision |
| [2026-12-20.state_changes_stored_on_steps](../adrs/2026-12-20.state_changes_stored_on_steps.md#decision) | bundle | PENDING | A step's state changes are stored additively in `behaviour.json` as `state_changes` | pending decision |
| [2026-12-20.view_links_to_the_owning_layer](../adrs/2026-12-20.view_links_to_the_owning_layer.md#decision) | bundle | PENDING | A layer's view links to the view of the layer that owns a fact and does not draw it again | pending decision |
| [2026-12-20.views_link_by_relative_path_and_hash](../adrs/2026-12-20.views_link_by_relative_path_and_hash.md#decision) | bundle | PENDING | The ontology views link to each other by relative path plus a deep-link hash; every view opens the element named in its hash | pending decision |
| `.speccen/decisions/2026-12-13.additive_components_format.md` | standing | DECIDED | Contract and signature keys are added under speccen.ontology.components/1 | compliant |
| `.speccen/decisions/2026-12-13.view_logic_tested_with_node.md` | standing | DECIDED | The components viewer's pure layout logic is tested in Node from unittest | compliant |
| `.speccen/decisions/2026-12-14.format_changes_stay_additive.md` | standing | DECIDED | Changes to `components.json` and the taxonomy file stay additive | compliant |
| `.speccen/decisions/2026-12-19.domain_view_rendered_in_python.md` | standing | DECIDED | The domain view is a static page rendered in Python, with no JavaScript viewer | compliant |
| `.speccen/decisions/2026-12-20.behaviour_layer_layout.md` | standing | DECIDED | The behaviour layer is written to `ontology/behaviour/<codebase>/`, one page per operation | compliant |
| `.speccen/decisions/2026-12-20.generated_ste_explanation.md` | standing | DECIDED | Every rule gets a generated STE explanation from its facts; agent statements are STE too | compliant |
| `.speccen/decisions/2026-12-20.integration_rules_link_domain_rules_by_id.md` | standing | DECIDED | An integration rule that reads a state links to the domain rule by its id | compliant |
| `.speccen/decisions/2026-12-20.operation_page_explains_behaviour.md` | standing | DECIDED | Each operation page explains its behaviour: paths, triggering rules, conditions and constraints, invariants in play | compliant |
| `.speccen/decisions/2026-12-20.rules_in_play.md` | standing | DECIDED | Which rules are in play for an operation, and with which provenance | compliant |

All five bundle ADRs are binding placeholders (`reach: binding`). They do not block the gate; the
review round puts them to the Architect.

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| — | — | No extensions for this phase |

<a id="compliance"></a>
## Compliance Iterations

### Iteration 1 — 2026-12-20

**Binding decisions from Phases 01 and 02.** DD-2, DD-3 and DD-4 (Phase 01 → Binding decisions
for Phase 03) got their binding placeholders at the start of this phase. Phase 02 recorded none.

**Standing ADRs, checked against the analysis and the proposals:**

| Standing ADR | Check | Result |
|---|---|---|
| `2026-12-19.domain_view_rendered_in_python` | the static views stay Python-rendered with no script; the search box becomes a JavaScript-free operation index ([DD-10](../decisions.md#dd-10)); deep links into static views use plain `id` anchors ([DD-3](../decisions.md#dd-3)) | compliant — no override |
| `2026-12-13.view_logic_tested_with_node` | the JavaScript viewers do not change ([DD-8](../decisions.md#dd-8)) | compliant |
| `2026-12-13.additive_components_format`, `2026-12-14.format_changes_stay_additive` | `components.json` does not change; `behaviour.json` gets one additive key `state_changes` ([DD-11](../decisions.md#dd-11)); `domain.json` does not change | compliant (the additive rule is followed for `behaviour.json` too) |
| `2026-12-20.behaviour_layer_layout` | the same files in the same folder; only their content changes | compliant |
| `2026-12-20.generated_ste_explanation` | state-change sentences are generated from the facts, STE, at most 20 words per sentence | compliant |
| `2026-12-20.integration_rules_link_domain_rules_by_id` | links to domain rules use the rule id, now as an anchor (`r=<id>`) | compliant; extended by [DD-4](../decisions.md#dd-4) (B-6, recorded in its placeholder) |
| `2026-12-20.operation_page_explains_behaviour` | the four sections stay; the explanation leads with the business sentence and names state changes | compliant |
| `2026-12-20.rules_in_play` | the in-play set and its provenance do not change; only how it is shown (grouped defaults, links) | compliant |

No unsanctioned divergence. No scoped override.

**Analysis updates.** None to Phases 01 and 02: the answers below settle open items, they change
no finding.

**Constraints the answers place on Phase 04:**

- A link is written only when its target view exists ([DD-6](../decisions.md#dd-6)); the view and
  page renderers need to know which layers exist — `inspect_behaviour.py` and `inspect_domain.py`
  know the ontology root.
- Anchors are `<key>=<element id>`; the behaviour view's `op-<Op>` ids become `o=<Op>`
  ([DD-7](../decisions.md#dd-7)). T-14 counts `class="op"`, not the id, so it stays valid.
- `state_changes` on steps, additive ([DD-11](../decisions.md#dd-11)).
- No `<script>` in the static views ([DD-10](../decisions.md#dd-10)); T-14 stays as it is.
- Domain view: anchors per entity (`e=`) and rule (`r=`), lifecycle figures carry `r=lifecycle:<E.P>`;
  each rule's operations link to the behaviour view and the components view.
- Domain entity pages: an explicit `<a id="r=<id>">` before each rule heading.
- The components and data-store viewers do not change ([DD-8](../decisions.md#dd-8)).

<a id="interview"></a>
## Interview

The delegate answered these questions under delegation (autonomous). No question depends on
another: one round.

**Round 1**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 03/1 | [O-2 \| What does a link show when the target layer is not generated?] | — | a link only when the target view exists; otherwise the name as code | delegate: as proposed — basis: "a human should be able to navigate around" — [DD-6](../decisions.md#dd-6) |
| 03/2 | [O-3 \| What is the anchor form for an element whose id holds `:`, `#`, `>` or `@`?] | — | binding (B-1) — record as ADR: `<key>=<element id>`, keys `o=`, `c=`, `m=`, `t=`, `e=`, `r=`; `href` percent-encoded | delegate: as proposed — basis: the JavaScript viewers' keys (Phase 02 K-2, K-3) — [DD-7](../decisions.md#dd-7) |
| 03/3 | [O-6 \| Do the components and data-store views get back-links to the behaviour view?] | — | no, not in this bundle; the domain view gets back-links; the gap is named | delegate: as proposed — basis: `2026-12-13.view_logic_tested_with_node`; DD-1 — [DD-8](../decisions.md#dd-8) |
| 03/4 | [O-7 \| Does the kind stay refactoring?] | — | yes; safety-net over the rule records, Proof for what changes | delegate: as proposed — basis: log.md 09:04 — [DD-9](../decisions.md#dd-9) |
| 03/5 | [O-8 \| Search box: inline script or a JavaScript-free operation index?] | — | a JavaScript-free operation index plus the browser's find | delegate: as proposed — basis: `2026-12-19.domain_view_rendered_in_python`; T-14 — [DD-10](../decisions.md#dd-10) |
| 03/6 | [O-9 \| Is the state change stored on the step in `behaviour.json`?] | — | binding (B-1) — record as ADR: stored, additive `state_changes` | delegate: as proposed — basis: `2026-12-14.format_changes_stay_additive`; DD-1 — [DD-11](../decisions.md#dd-11) |

<a id="ready"></a>
## Definition of Ready

| Criterion | Met | Evidence |
|---|---|---|
| Every ADR has a compliance response (binding placeholders when decided) | yes | the five bundle ADRs are binding placeholders; standing ADRs checked in [Compliance Iterations](#compliance) |
| Open questions resolved or escalated | yes | O-2, O-3, O-6, O-7, O-8, O-9 answered (03/1–03/6); O-4, O-5 carried to Phase 04 |
| Project Conventions Confirmation exists | yes | [Phase 02 conventions](../phase-02-code-analysis/phase.md#conventions) |
| Domain understanding sufficient for a plan | yes | Phase 02 Executive Summary; the constraints above |
| No ambiguity that would mislead the plan | yes | each part has its data source (Phase 02 Data Model) and its rule (DD-6…DD-11) |
| Phase 01/02 open items resolved or carried | yes | O-1 resolved in Phase 02; O-4, O-5 carried to Phase 04; kind confirmed (DD-9) |
| Prototypes | n/a | none run (`prototypes` 0) |
| Readiness signalled | yes | the delegate's readiness decision on this basis (autonomous) |

Definition of Ready satisfied. All criteria met. Ready for Phase 04 upon approval by the Architect
or its delegate.

<a id="outcome"></a>
## Outcome

The analysis complies with every standing ADR with no override: the static views stay
script-free, the formats stay additive, the in-play set and the rule records do not change. Five
binding decisions wait for the review round as placeholders. Phase 04 plans the four parts under
the constraints listed above.

<a id="open-items"></a>
## Open Items

| # | Item | Phase |
|---|---|---|
| O-4 | [O-4 \| What does the operation index list and how is it grouped?] | 04 |
| O-5 | [O-5 \| What exactly does done mean?] | 04 |
| DD-7 | [DD-7 \| Anchors are `<key>=<element id>`] — MATERIAL — unconfirmed, binding | review |
| DD-8 | [DD-8 \| No back-links from the components and data-store viewers in this bundle] — MATERIAL — unconfirmed | review |
| DD-10 | [DD-10 \| No search box: a JavaScript-free operation index instead] — MATERIAL — unconfirmed | review |
| DD-11 | [DD-11 \| State changes stored on steps in `behaviour.json`] — MATERIAL — unconfirmed, binding | review |
