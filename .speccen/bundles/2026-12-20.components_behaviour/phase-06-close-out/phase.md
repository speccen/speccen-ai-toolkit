---
type: Phase
phase: "06 — Close-out"
status: COMPLETE
description: Three outcome seeds written; feature node, specification and test register graduated; eight binding ADRs and the graduation proposal wait for the review round
---

<a id="phase-top"></a>
# arch-ontology-components-behaviour — Close-out

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| — | — | No extensions for this phase |

<a id="documentation"></a>
## Documentation

- Checklist: all 72 items of the Implementation Plan ticked; none skipped.
- Outcome seeds: [doc-executive.md](./doc-executive.md), [doc-business.md](./doc-business.md), [doc-technical.md](./doc-technical.md), each linked to its Phase 04 intent seed.

## Binding decisions

Binding decisions: 8 · ADRs: 8 (decided 0, pending 8)

| DD | ADR |
|---|---|
| [DD-1](../decisions.md#dd-1) | `2026-12-20.rules_anchored_on_operations_and_call_edges` — PENDING |
| [DD-2](../decisions.md#dd-2) | `2026-12-20.integration_rules_link_domain_rules_by_id` — PENDING |
| [DD-3](../decisions.md#dd-3) | `2026-12-20.request_validation_is_reject` — PENDING |
| [DD-6](../decisions.md#dd-6) | `2026-12-20.operation_page_explains_behaviour` — PENDING |
| [DD-8](../decisions.md#dd-8) | `2026-12-20.call_element_type` — PENDING |
| [DD-9](../decisions.md#dd-9) | `2026-12-20.behaviour_layer_layout` — PENDING |
| [DD-12](../decisions.md#dd-12) | `2026-12-20.integration_rule_ids` — PENDING |
| [DD-13](../decisions.md#dd-13) | `2026-12-20.rules_in_play` — PENDING |

No deviation is binding.

## Graduation — mechanical

- Overrides (path 1): none — no bundle ADR overrides a standing ADR (Phase 03 compliance table).
- Feature node: `.speccen/features/2026-12-20.components_behaviour/node.md` (spine; `produced` empty until the review round).
- Specification: copied to the feature folder; `specification` edge set.
- Test register: regenerated with `--final` (exit 0), copied; `tests` edge set.
- Store `index.md` (Features) and `timeline.md` updated.

<a id="graduation-proposal"></a>
## Graduation Proposal

Pending — the Architect decides each in the review round. Nothing discretionary is written to `.speccen/`.

| # | Candidate | Kind | Proposed | Evidence |
|---|---|---|---|---|
| G-1 | [G-1 \| ADR `rules_anchored_on_operations_and_call_edges`: every integration rule is anchored on its operations and call edges] | decision | promote, if the review decides the ADR | binding (B-1): readers and the business capability layer find rules through these anchors |
| G-2 | [G-2 \| ADR `integration_rules_link_domain_rules_by_id`: an integration rule that reads a state links to the domain rule by id] | decision | promote, if the review decides the ADR | binding (B-1): the cross-layer reference form |
| G-3 | [G-3 \| ADR `request_validation_is_reject`: request validation is `reject`, entity conditions stay `invariant`] | decision | promote, if the review decides the ADR | binding (B-1, B-6): the boundary between the two rule skills |
| G-4 | [G-4 \| ADR `operation_page_explains_behaviour`: one page per operation explains its behaviour] | decision | promote, if the review decides the ADR | binding (B-1): log.md 08:17 |
| G-5 | [G-5 \| ADR `call_element_type`: the rule model gets a `call` element type] | decision | promote, if the review decides the ADR | binding (B-1): every rule reader must accept it |
| G-6 | [G-6 \| ADR `behaviour_layer_layout`: `ontology/behaviour/<codebase>/`, a page per operation] | decision | promote, if the review decides the ADR | binding (B-1): readers read these paths |
| G-7 | [G-7 \| ADR `integration_rule_ids`: integration rule ids per kind] | decision | promote, if the review decides the ADR | binding (B-1): certifications refer to these ids |
| G-8 | [G-8 \| ADR `rules_in_play`: which rules are in play for an operation] | decision | promote, if the review decides the ADR | binding (B-1): readers rely on the set and its provenance |
| G-9 | [G-9 \| Lesson: a validation attribute is a request rule only on a model an operation takes] | lesson | promote | Deviation 4: the first sample run turned attributes on internal DTOs into rejects |
| G-10 | [G-10 \| Lesson: `check_guardrails.py --update` can add sentences that `main` already missed; compare the lock diff with `main`] | lesson | promote | Deviation 3: four lines `main` had missed |
| G-11 | [G-11 \| Lesson: a fixture that must give domain links uses typed locals or parameters] | lesson | keep local | Phase 04 fixture repair; a property of the domain scanner already listed in its "What it cannot see" |

<a id="outcome"></a>
## Outcome

The core workflow is complete. The skill, its readers and its sample are in the working tree for the final
commit; the review round is pending.

<a id="open-items"></a>
## Open Items

| # | Item | Phase |
|---|---|---|
| — | The review round: 8 binding ADRs, 23 delegated decisions, 11 graduation candidates | review |
