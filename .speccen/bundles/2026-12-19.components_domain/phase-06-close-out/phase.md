---
type: Phase
phase: "06 — Close-out"
status: COMPLETE
description: Close-out working notes — checklist verified, audience seeds written, binding check, mechanical graduation done, graduation proposal pending
---

<a id="phase-top"></a>
# Components domain — Close-out

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| none — `.speccen/extensions/close-out/` does not exist | — | — |

<a id="documentation"></a>
## Documentation

- Checklist: every item of the Implementation Plan is ticked (86 `[x]`, 0 open, none skipped).
- Audience seeds: [doc-executive](./doc-executive.md), [doc-business](./doc-business.md),
  [doc-technical](./doc-technical.md). Each one compares the outcome with the Phase 04 intent
  seeds: delivered as planned, with three local deviations.

### Binding check

Binding decisions: 11 · ADRs: 11 (decided 11, pending 0)

| DD | Binding ADR (placeholder) |
|---|---|
| DD-1 | `2026-12-19.state_and_component_side_of_a_rule` |
| DD-2 | `2026-12-19.fixed_rule_kinds_additive` |
| DD-5 | `2026-12-19.transition_links_to_operations` |
| DD-7 | `2026-12-19.shared_rule_model_module` |
| DD-9 | `2026-12-19.state_set_held_as_data` |
| DD-10 | `2026-12-19.domain_scanner_reuses_text_helpers` |
| DD-11 | `2026-12-19.transition_value_one_call_level` |
| DD-12 | `2026-12-19.triggers_out_of_scope` |
| DD-15 | `2026-12-19.domain_layer_layout` |
| DD-16 | `2026-12-19.rule_id_and_record_format` |
| DD-17 | `2026-12-19.domain_view_rendered_in_python` |

Every binding decision has its ADR. No deviation is binding.

### Mechanical graduation (done)

- Path 1 (overrides): none. No bundle ADR overrides a standing decision (FR-1 to FR-11 all `complies`).
- Feature node: `.speccen/features/2026-12-19.components_domain/node.md`, with `produced: []` because
  no discretionary entry is approved yet. `touches` reuses the existing tags `system-ontology`,
  `arch-ontology-components`, `code-review`, `governing-workflow` and `readme`, and adds
  `arch-ontology-components-domain`.
- Specification and test register: copied into the feature folder. The register was regenerated
  with `--final` (exit 0). The `specification` and `tests` edges are set.
- Store `index.md` (Features) and `timeline.md`: the new node is added.

<a id="graduation-proposal"></a>
## Graduation Proposal

Decided by the Architect in the review round (log.md 22:55, "yes"): G-1 to G-13 promoted, G-14 kept local. The fence check on every candidate found no
contradiction of an active durable decision: the binding ADRs are covered by FR-1 to FR-11, and
the lessons contradict no decision.

| # | Candidate | Proposed | Evidence |
|---|---|---|---|
| G-1 | [G-1 \| ADR `state_and_component_side_of_a_rule`: state side to the domain skill, component side to the behaviour skill] | promote, if the review decides the ADR | binding (B-1): the behaviour skill must follow it |
| G-2 | [G-2 \| ADR `fixed_rule_kinds_additive`: fixed rule kinds, changed only additively] | promote, if the review decides the ADR | binding (B-1, B-6) |
| G-3 | [G-3 \| ADR `transition_links_to_operations`: each transition links to the operations that perform it] | promote, if the review decides the ADR | binding (B-1) |
| G-4 | [G-4 \| ADR `shared_rule_model_module`: the rule model is `skills/arch/rule_model.py` + `rule-model.md`] | promote, if the review decides the ADR | binding (B-1) |
| G-5 | [G-5 \| ADR `state_set_held_as_data`: a state set held as data is recorded, never read] | promote, if the review decides the ADR | binding (B-5) |
| G-6 | [G-6 \| ADR `domain_scanner_reuses_text_helpers`: the domain scanner reuses `scan_csharp.py`'s helpers by path] | promote, if the review decides the ADR | binding (B-1): the components skill must keep those helpers |
| G-7 | [G-7 \| ADR `transition_value_one_call_level`: values traced one call level, the weaker provenance] | promote, if the review decides the ADR | binding (B-1) |
| G-8 | [G-8 \| ADR `triggers_out_of_scope`: database triggers are out of scope and named as a gap] | promote, if the review decides the ADR | binding (B-5) |
| G-9 | [G-9 \| ADR `domain_layer_layout`: the layer is written to `ontology/domain/<codebase>/`] | promote, if the review decides the ADR | binding (B-1) |
| G-10 | [G-10 \| ADR `rule_id_and_record_format`: rule ids from what a rule governs; `speccen.ontology.rules/1`] | promote, if the review decides the ADR | binding (B-1) |
| G-11 | [G-11 \| ADR `domain_view_rendered_in_python`: a static view rendered in Python] | promote, if the review decides the ADR | binding (B-4) |
| G-12 | [G-12 \| Lesson: a filtered index is no visibility rule; record it `inferred`] | promote | the plan (R-8) made it one; the implementation had to mark it `inferred` (`doc-technical.md` → Learnings). Project-wide for every later rule layer |
| G-13 | [G-13 \| Lesson: realistic state is a string code whose value set is data and whose value comes from one component up] | promote | Phase 02 finding, proven by the sample (`EventManager.Publish` → `published`). The behaviour and capability layers meet the same shape |
| G-14 | [G-14 \| Lesson: save-hook writes are state writes; every "is it written" check must count them] | keep local | found and fixed on the fixture; specific to this skill's model |

<a id="review-round"></a>
## Review round

The Architect answered "yes" to the whole round and to "Record these decisions into their ADRs?"
(log.md 22:55).

| # | Question | Proposed | Answer |
|---|---|---|---|
| ADR 2026-12-19.state_and_component_side_of_a_rule … ADR 2026-12-19.domain_view_rendered_in_python | the 11 binding placeholder ADRs | yes | Architect: "yes" — each scribed as DECIDED, compliance response appended |
| DD-3, DD-4, DD-6, DD-8, DD-13, DD-14, DD-18, DD-19, DD-20, DD-21 | the other delegated decisions | adopt | Architect: "yes" — ADOPTED (the binding DDs are ADOPTED through their ADRs) |
| G-1 … G-13 | graduation candidates | promote | Architect: "yes" — 11 decisions and 2 lessons written to `.speccen/` |
| G-14 | save-hook writes lesson | keep local | Architect: "yes" — stays in the bundle |

<a id="outcome"></a>
## Outcome

The core workflow is complete. The domain layer ships, the readers know it, and the mechanical
graduation is done. The review round decided the 11 binding ADRs, adopted the 21 delegated
decisions and graduated 11 decisions and 2 lessons.

<a id="open-items"></a>
## Open Items

None. The review round is complete.
