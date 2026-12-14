---
type: Summary
phase: "03 — Compliance & Review"
status: COMPLETE
phase_file: ./phase.md
description: Definition of Ready met; seven binding placeholder ADRs pending; four answers MATERIAL — unconfirmed for the review round
---

# Phase 03 Summary — Compliance & Review

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** iteration 1. Four standing ADRs were checked (all compliant), and binding placeholders were written for the Phase 01 binding decisions. The interview 03/1 – 03/6 was answered under delegation, and the Definition of Ready was evaluated.

**Outcome:** the Definition of Ready is met. The design language travels as an optional, validated `style` per taxonomy role. An additive `role_styles` key carries it to the view. There are new roles `ClientApi` and `Generic`, and Schema is the Tables column drawn as cylinders → [full detail](./phase.md#compliance)

**ADRs in scope:** 11 (7 bundle, 4 standing) → [table](./phase.md#adrs)
**Binding ADRs:** 7 raised (DD-4, DD-7, DD-8 from Phase 01; DD-9, DD-10, DD-11, DD-13 here), 0 decided, 7 pending → [table](./phase.md#adrs)
**Open items carried forward:** [O-5 \| Exact colour values, theme variants, done-when], [P02-6 \| Dark theme and minimap], [P02-7 \| Sample and fixture updates] → Phase 04; [DD-9 \| Encoding as a taxonomy style], [DD-10 \| ClientApi takes the controllers], [DD-11 \| Generic has no default rule], [DD-12 \| Schema is the Tables column] are `MATERIAL — unconfirmed` → review round → [detail](./phase.md#open-items)

**Delegated decisions:** 6 in this phase ([DD-9 – DD-14](../delegated-decisions.md#dd-9)), total 14.

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 0 corrections. Verifier run 1: 6 confirmed, 0 slip, 0 wrong.

| Item | Result | Evidence | Verified |
|---|---|---|---|
| Extensions in the table | pass | no `.speccen/extensions/`; [Extensions](./phase.md#extensions) single row | n/a — bundle-internal |
| Every ADR has a compliance response (binding placeholders when decided) | pass | 7 bundle ADRs, all `reach: binding`, `status: PENDING` | n/a — bundle-internal |
| Open questions resolved or escalated | pass | [Compliance Iterations](./phase.md#compliance) resolution table; O-5, P02-6, P02-7 → Phase 04 | n/a — bundle-internal |
| Affected phase files updated | pass | none needed: no Architect ADR changes Phases 01/02 (Compliance Iterations) | n/a — bundle-internal |
| Domain understanding deepened where needed | pass | "Domain understanding deepened" (contrast, themes, trace, legend, sample) | confirmed (run 1) |
| ADR table first, current | pass | [adrs](./phase.md#adrs): 7 bundle + 4 standing | n/a — bundle-internal |
| Definition of Ready, all eight criteria | pass | [definition-of-ready](./phase.md#definition-of-ready) | n/a — bundle-internal |
| Prototypes | n/a | `prototypes: 0`; none run | n/a — bundle-internal |
| Every binding decision of Phases 01–03 has its ADR, linked both ways | pass | DD-4, DD-7, DD-8, DD-9, DD-10, DD-11, DD-13 ↔ `adrs/` (each placeholder's **Delegated decision** row; each DD's **ADR** row) | n/a — bundle-internal |
| Rationale facts of the DDs hold in code | pass | DD-9 (extra keys load), DD-10 (role order, sample controllers), DD-11 (empty recognise loads), DD-13 (strict recognise check, JSON escaping) | confirmed (run 1) |
| Summary links back | pass | links to `#compliance`, `#adrs`, `#open-items` | n/a — bundle-internal |
| index.md lists every file | pass | regenerated after this file | n/a — bundle-internal |
| No conflicting basis (stop condition 2) | pass | no Architect ADR; standing ADRs compliant | n/a — bundle-internal |
| No parked "later" question | pass | none | n/a — bundle-internal |
| noticed-1 | a role with an empty `recognise` never matches in `classify`; it only gets components another way | not relevant: that is the intended effect of [DD-11](../delegated-decisions.md#dd-11): `classification.json` assigns Generic | verifier run 1 | — |
| noticed-2 | the `base_types` rule matches any base ending in `DbContext` | not relevant: this request does not change base-type rules | verifier run 1 | — |

Claims

- K-1 (row 10) · `load_taxonomy` accepts a role with `recognise: {}` · temp taxonomy loaded · no error → confirmed
- K-2 (row 10) · `classify` tries roles in file order, first match wins · `component_model.py:74-93` → confirmed
- K-3 (row 10) · `load_taxonomy` rejects unknown recognise rules · `component_model.py:48-50` → confirmed
- K-4 (row 10) · sample controllers in `Clients/`, suffix Controller · `ls examples/components-ontology/src/Clients/` → confirmed
- K-5 (row 10) · data embedded as escaped JSON · `render_view.py:25-29` → confirmed
- K-6 (row 5) · selection and trace change stroke and opacity, not fill · `viewer.css:44-45, 51-52` → confirmed
