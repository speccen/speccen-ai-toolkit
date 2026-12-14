---
type: Phase
phase: "03 — Compliance & Review"
status: COMPLETE
description: Six open questions answered under delegation (four MATERIAL — unconfirmed); seven binding placeholder ADRs written; standing ADRs complied with; Definition of Ready met
---

<a id="phase-top"></a>
# Design language for the component ontology view — Compliance & Review

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="adrs"></a>
## ADRs in scope

| ADR | Tier | Status | Decision | Compliance |
|---|---|---|---|---|
| [2026-12-14.client_api_role](../adrs/2026-12-14.client_api_role.md#decision) | bundle | PENDING | How is Client API recognised apart from Client? | pending decision |
| [2026-12-14.format_changes_stay_additive](../adrs/2026-12-14.format_changes_stay_additive.md#decision) | bundle | PENDING | Must changes to components.json and the taxonomy file stay additive? | pending decision |
| [2026-12-14.generic_role](../adrs/2026-12-14.generic_role.md#decision) | bundle | PENDING | What does Generic mean, and how is it recognised? | pending decision |
| [2026-12-14.legend_items_in_the_design_language](../adrs/2026-12-14.legend_items_in_the_design_language.md#decision) | bundle | PENDING | Does the design language cover all eight legend items, including Client API, Generic and Schema? | pending decision |
| [2026-12-14.role_style_in_taxonomy](../adrs/2026-12-14.role_style_in_taxonomy.md#decision) | bundle | PENDING | Where is the visual encoding defined, and how does it reach the view? | pending decision |
| [2026-12-14.style_is_optional](../adrs/2026-12-14.style_is_optional.md#decision) | bundle | PENDING | Must a taxonomy without the visual encoding still work? | pending decision |
| [2026-12-14.style_values_validated](../adrs/2026-12-14.style_values_validated.md#decision) | bundle | PENDING | How are style values from a taxonomy file kept safe? | pending decision |
| `.speccen/decisions/2026-12-13.additive_components_format.md` | standing | DECIDED | `contract`, `signature` and `counts.contract_methods` are additions to format `speccen.ontology.components/1`; no existing key is removed or changes meaning. | compliant |
| `.speccen/decisions/2026-12-13.taxonomy_file_format.md` | standing | DECIDED | A taxonomy file has `name` and `roles[]` … no match is `unclassified`. An optional `model_roles` list classifies models. | compliant |
| `.speccen/decisions/2026-12-13.taxonomy_pluggable.md` | standing | DECIDED | A taxonomy file classifies components; `taxonomies/idesign.json` is the default example. No skill, layer or report hard-wires IDesign's role names. | compliant |
| `.speccen/decisions/2026-12-13.view_logic_tested_with_node.md` | standing | DECIDED | The viewer's pure functions live in `layout.js` with no DOM access; a Python unit test runs them with `node`. | compliant |

All seven bundle ADRs are **binding placeholders** (`reach: binding`). They hold the delegate's proposed answer, never a decision, and do not block the gate. The Architect decides them in the review round.

<a id="extensions"></a>
## Extensions

| Extension | Status | Requirements | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="compliance"></a>
## Compliance Iterations

### Iteration 1 — 2026-12-14

**ADRs added by the Architect:** none. **Binding decisions carried from Phases 01–02:** DD-4, DD-7, DD-8 → binding placeholders written at the start of this phase (governing skill → Binding decisions).

**Standing (Tier-2) ADRs checked:**

| Standing ADR | How the analysis complies |
|---|---|
| `2026-12-13.taxonomy_pluggable` | The style travels with each taxonomy ([DD-9](../delegated-decisions.md#dd-9)). The view reads colours from data and keeps no role name in code (Phase 02 K-1). The table style is the same for every taxonomy ([DD-12](../delegated-decisions.md#dd-12)). |
| `2026-12-13.taxonomy_file_format` | `style` is an optional new key on a role ([DD-7](../delegated-decisions.md#dd-7)). It changes no existing field or rule order. New roles (`ClientApi`, `Generic`) use the existing fields. |
| `2026-12-13.additive_components_format` | `role_styles` is a new top-level key; the format id stays `/1` ([DD-8](../delegated-decisions.md#dd-8)). |
| `2026-12-13.view_logic_tested_with_node` | Pure decisions (which fill and ink a box gets, the legend entries) belong in `layout.js` or `model.js` and are tested in `node` — carried to Phase 04 as a constraint. |

No divergence from a standing ADR; no scoped override is needed.

**Open questions resolved in this iteration:**

| From | Question | Resolution |
|---|---|---|
| Phase 01 [O-3](../phase-01-feature-analysis/phase.md#o-3), Phase 02 P02-4 | [P02-4 \| Where the encoding is defined and how it reaches the view] | [DD-9](../delegated-decisions.md#dd-9) — taxonomy `style` per role → `components.json` `role_styles` → view |
| Phase 02 P02-1 | [P02-1 \| Recognising Client API apart from Client] | [DD-10](../delegated-decisions.md#dd-10) — new role `ClientApi` before `Client`, suffixes `Controller`, `Endpoint` |
| Phase 02 P02-2 | [P02-2 \| What Generic means and how it is recognised] | [DD-11](../delegated-decisions.md#dd-11) — role `Generic`, no default rule; `classification.json` assigns it |
| Phase 01 [O-4](../phase-01-feature-analysis/phase.md#o-4), Phase 02 P02-3 | [P02-3 \| Schema as the Tables column] | [DD-12](../delegated-decisions.md#dd-12) — tables drawn as cylinders in a fixed data colour; not a role. Sharing with the data-store view stays out of scope ([DD-3](../delegated-decisions.md#dd-3)) |
| Phase 02 P02-5 | [P02-5 \| Safe colour values from a taxonomy file] | [DD-13](../delegated-decisions.md#dd-13) — `fill` must match `^#[0-9A-Fa-f]{6}$`; unknown style keys are errors |
| Phase 01 kind (provisional) | Kind of request | [DD-14](../delegated-decisions.md#dd-14) — refactoring, as the Architect labelled it |
| Phase 01 [H-1](../phase-01-feature-analysis/phase.md#h-1) | encoding travels with the taxonomy | confirmed by DD-9 |
| Phase 01 [H-3](../phase-01-feature-analysis/phase.md#h-3) | meaning of Client API, Generic, Schema | settled by DD-10, DD-11, DD-12 |

**Phase files updated:** none. No Architect ADR changes the Phase 01 or Phase 02 analysis; the resolutions above are recorded here and in the delegated decisions.

### Domain understanding deepened

- **Text contrast.** The legend mixes light fills (Client API orange, Manager/Engine gold, Access grey-blue) with dark ones (Utility purple, Generic brown, Schema blue). Box text must stay readable on each. A text colour derived from the fill's luminance needs no extra taxonomy key. This is a Phase 04 design detail.
- **Themes.** The view has system, light and dark themes (Phase 02 K-10). A taxonomy gives one `fill`. The dark theme needs a rule for using it, for example the same fill with a lighter border. This is a Phase 04 detail with acceptance (Phase 01 [O-5](../phase-01-feature-analysis/phase.md#o-5)).
- **Trace and selection** change the stroke and the opacity, not the fill (Phase 02 Behavioural Analysis), so a role fill and the trace marks do not compete.
- **Legend.** The sidebar legend is static HTML today (`index.html:31-40`). A role legend must be built from `role_styles` at run time (Phase 01 [H-4](../phase-01-feature-analysis/phase.md#h-4) → Phase 04).
- **Sample and fixture.** DD-10 reclassifies the sample's two controllers. The committed sample must be rebuilt, and two tests run `make_sample` (Phase 02 noticed-2). The fixture has no Client or Utility component (P02-7 → Phase 04).

<a id="prototypes"></a>

No prototypes: `phases.compliance-review.prototypes` is `0`, and no choice needed a spike.

<a id="interview"></a>
## Interview

**Round 1** — the frontier: these questions depend only on Phases 01 and 02.

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 03/1 | Is the visual encoding an optional `style` per taxonomy role, carried to the view through an additive `components.json` key? | — | binding (B-1, B-4, B-6) — record as ADR: yes | delegate: yes — basis: `taxonomy_pluggable`, `taxonomy_file_format`, `additive_components_format`, DD-7, DD-8 — [DD-9](../delegated-decisions.md#dd-9) — ADR `2026-12-14.role_style_in_taxonomy` — MATERIAL — unconfirmed |
| 03/2 | Is Client API a new role `ClientApi`, before `Client`, that takes the `Controller` and `Endpoint` suffixes? | — | binding (B-1, B-6) — record as ADR: yes | delegate: yes — basis: log.md 14:03 (legend), Phase 02 K-6 — [DD-10](../delegated-decisions.md#dd-10) — ADR `2026-12-14.client_api_role` — MATERIAL — unconfirmed |
| 03/3 | Is Generic a role with no default rule, assigned only through `classification.json`, that every role may call? | — | binding (B-1, B-6) — record as ADR: yes | delegate: yes — basis: log.md 14:03 (legend), Phase 02 (no candidate), `SKILL.md` Step 3 — [DD-11](../delegated-decisions.md#dd-11) — ADR `2026-12-14.generic_role` — MATERIAL — unconfirmed |
| 03/4 | Is Schema the style of the Tables column (cylinders in a fixed data colour), not a taxonomy role? | — | yes | delegate: yes — basis: Phase 02 K-8, log.md 14:03, `taxonomy_pluggable` — [DD-12](../delegated-decisions.md#dd-12) — MATERIAL — unconfirmed |
| 03/6 | Does the kind stay refactoring? | — | yes | delegate: yes — basis: log.md 14:06 — [DD-14](../delegated-decisions.md#dd-14) |

**Round 2** — freed by 03/1.

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 03/5 | Does `load_taxonomy` accept a `style` only when `fill` matches `^#[0-9A-Fa-f]{6}$` and no unknown key is present? | 03/1 | binding (B-1) — record as ADR: yes | delegate: yes — basis: `.github/SECURITY.md`, Phase 02 data-safety conventions — [DD-13](../delegated-decisions.md#dd-13) — ADR `2026-12-14.style_values_validated` |

No stop round: the effective `stops` is `proceed` (project config), so each material question the basis leaves open was answered with the delegate's proposal and marked `MATERIAL — unconfirmed`. No hard stop condition (2–8) occurred.

<a id="definition-of-ready"></a>
## Definition of Ready

| Criterion | Met | Evidence |
|---|---|---|
| Every ADR has a compliance response (binding placeholders: when decided) | yes | all seven bundle ADRs are binding placeholders; no Architect ADR exists |
| Open questions of Phases 01 and 02 resolved or escalated | yes | Open questions resolved in this iteration (table above); O-5, P02-6, P02-7 carried to Phase 04 |
| Project Conventions Confirmation complete | yes | [Phase 02 conventions](../phase-02-code-analysis/phase.md#conventions) |
| Domain understanding sufficient for a phase-structured plan | yes | Compliance Iterations; Domain understanding deepened |
| No unresolved ambiguity that could mislead the plan | yes | every material choice has a recorded answer (DD-9 – DD-12); unconfirmed ones are visible for the review round |
| Phase 01 items for Phases 02/03 resolved, kind confirmed | yes | O-1, O-2 (Phase 02), O-3, O-4 (this phase); kind [DD-14](../delegated-decisions.md#dd-14) |
| Prototypes: choice recorded | n/a | no prototypes run |
| Readiness signalled by the Architect or its delegate | yes | delegate's readiness decision, this gate check (autonomous, bundle config) |

Definition of Ready satisfied. All criteria met. Ready for Phase 04 upon approval by the Architect or its delegate.

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| O-5 | [O-5 \| Exact colour values, theme variants and the done-when] | Phase 04 |
| P02-6 | [P02-6 \| Dark-theme values and the minimap] | Phase 04 |
| P02-7 | [P02-7 \| Sample and fixture updates] | Phase 04 |
| — | [DD-9 \| Encoding as a taxonomy style], [DD-10 \| ClientApi takes the controllers], [DD-11 \| Generic has no default rule], [DD-12 \| Schema is the Tables column] are `MATERIAL — unconfirmed` | review round |

<a id="outcome"></a>
## Outcome

The analysis is compliant with the four standing ADRs and ready for Specification. The design language reaches the view as an optional, validated `style` per taxonomy role, carried by an additive `components.json` key. The default taxonomy gains `ClientApi` and `Generic`, and Schema is the Tables column drawn as cylinders. Four of these answers are `MATERIAL — unconfirmed` and wait for the Architect's review round, with seven binding placeholder ADRs.
