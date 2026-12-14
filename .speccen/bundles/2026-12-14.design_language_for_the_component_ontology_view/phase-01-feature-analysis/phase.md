---
type: Phase
phase: "01 — Feature Analysis"
status: COMPLETE
description: The component ontology view adopts the Architect's role colour legend (IDesign-style, eight items) as its design language
---

<a id="phase-top"></a>
# Design language for the component ontology view — Feature Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Requirements | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="feature-description"></a>
## Request Description

### Request Summary

**Kind:** refactoring — the Architect's session-start answer; `provisional` until Phase 03 ([DD-1](../delegated-decisions.md#dd-1)).

The system ontology has three layers in progress: system, components and data stores. For the
components layer, the Architect uses a fixed **colour coding** per component role, which they
call "some kind of design language". The Architect supplied the legend as an image (log.md,
14:03). It has eight items:

| Legend item | Colour | Shape |
|---|---|---|
| Client | green | box |
| Client API | orange | box |
| Manager | yellow / amber | box |
| Engine | yellow / amber — the same as Manager | box |
| Access | grey-blue | box |
| Schema | blue | cylinder |
| Utility | purple | box |
| Generic | brown / olive | box |

The request is that the component ontology view uses this design language: a component shows
its role through the legend's colour and shape.

**Done when:** open — Phase 04 (see [H-4](#h-4), [O-5](#o-5)).

### Domain Context

The domain is speccen's **system ontology** (`.speccen/architecture/ontology/`): declared facts
about a system, made by the `arch-ontology-*` skills. The components layer classifies the code's
components into roles through a **pluggable taxonomy**. IDesign is the default example, and no
skill may hard-wire IDesign role names (standing decision `2026-12-13.taxonomy_pluggable`).
The legend is the visual language in which the Architect reads an IDesign-style architecture.
A view that uses the same language can be compared directly with the Architect's own diagrams.

### Scope

**In scope**
- The component ontology view: role colours and shapes per the legend ([DD-2](../delegated-decisions.md#dd-2), [DD-3](../delegated-decisions.md#dd-3)).
- All eight legend items, including the three that the default taxonomy does not have yet: Client API, Generic and Schema ([DD-4](../delegated-decisions.md#dd-4)).
- Shape as part of the language: Schema is a cylinder ([DD-6](../delegated-decisions.md#dd-6)).

**Out of scope**
- The data-store view and the system view, in this bundle ([DD-3](../delegated-decisions.md#dd-3)). Whether the definition is made shareable with them is [O-4](#o-4).
- Any change to the meaning of existing keys in `components.json` or the taxonomy file ([DD-8](../delegated-decisions.md#dd-8)); a taxonomy without the encoding keeps working ([DD-7](../delegated-decisions.md#dd-7)).

**Unclear** — see [Open Questions](#open-items): where the encoding is defined (Phase 03), how the
three new roles are recognised in code (Phases 02/03), the exact colour values (Phase 04).

### Key Concepts & Terminology

| Term | Meaning, as the Architect uses it |
|---|---|
| design language | The fixed colour (and shape) coding per component role, applied the same way wherever components are drawn. |
| colour coding | The mapping legend item → colour, as in the Architect's image. |
| Client / Client API | Two distinct legend items: a client (green) and the API that a client exposes or calls (orange). |
| Manager, Engine | IDesign business-logic roles; one shared colour in the legend. |
| Access | The IDesign ResourceAccess role (the default taxonomy names it `ResourceAccess`). |
| Schema | The stored data behind Access, drawn as a database cylinder. |
| Utility | Cross-cutting components. |
| Generic | A legend item without an IDesign role in the default taxonomy; its meaning is a hypothesis ([H-3](#h-3)). |
| ontology view | The browsable page that the `arch-ontology-components` skill renders for people. |
| taxonomy | The JSON file of ordered roles and recognition rules (standing decision `2026-12-13.taxonomy_file_format`). |

<a id="hypotheses"></a>
## Working Hypotheses

| # | Hypothesis | Confirms / refutes | Settles in |
|---|---|---|---|
| <a id="h-1"></a>H-1 | The visual encoding travels with the taxonomy: each taxonomy brings the colours of its own roles, so the view hard-wires no IDesign role name (standing decision `2026-12-13.taxonomy_pluggable`). | A placement that keeps the view free of role names, and a non-IDesign taxonomy that still renders. | Phase 03 |
| <a id="h-2"></a>H-2 | The legend uses the Office default theme colours (green, orange, gold, blue-grey, blue, purple, dark gold). | The Architect supplies the source of the legend or the exact values. | Phase 04 |
| <a id="h-3"></a>H-3 | Client API = the HTTP surface (controllers, endpoints) that the taxonomy today folds into Client; Generic = shared, role-free code (for example contracts or common types); Schema = the data store that an Access component uses. | What the scanner finds in code for each candidate. | Phase 02 (facts), Phase 03 (decision) |
| <a id="h-4"></a>H-4 | The view shows a legend of the role colours, so a reader can decode the language without the image. | Acceptance scenarios. | Phase 04 |
| <a id="h-5"></a>H-5 | The colours must stay readable in every theme the view offers (for example a dark theme). | Which themes the view has. | Phase 02 (facts), Phase 04 (values) |
| <a id="h-6"></a>H-6 | The problem today: the view does not show a component's role visually, so the Architect's design language is lost when they read the ontology. | How the view draws a component today. | Phase 02 |

<a id="open-items"></a>
## Open Questions

| # | Question | Settles in |
|---|---|---|
| <a id="o-1"></a>O-1 | How does the view draw a component today, and is the component's role available to it? ([H-6](#h-6)) | Phase 02 |
| <a id="o-2"></a>O-2 | Which code constructs could carry the roles Client API, Generic and Schema? ([H-3](#h-3)) | Phase 02 |
| <a id="o-3"></a>O-3 | Where is the visual encoding defined: in the taxonomy, in a separate file, or elsewhere? ([H-1](#h-1)) — expected `binding` | Phase 03 |
| <a id="o-4"></a>O-4 | Is Schema drawn in the component view as a link to the data-store ontology, and is the encoding made shareable with the data-store view? | Phase 03 |
| <a id="o-5"></a>O-5 | The exact colour values, their theme variants, and the observable done-when. ([H-2](#h-2), [H-4](#h-4), [H-5](#h-5)) | Phase 04 |

None of these blocks Phase 02: the area is settled ([DD-2](../delegated-decisions.md#dd-2)).

<a id="interview"></a>
## Interview

**Round 1** — the frontier: every question below depends only on the brief.

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 01/1 | Is the kind of this request refactoring, as stated at session start? | — | refactoring, provisional until Phase 03 | delegate: refactoring, provisional — basis: log.md 14:06 (Work kind "refactoring") — [DD-1](../delegated-decisions.md#dd-1) |
| 01/2 | Does the request concern the components layer, that is the `arch-ontology-components` skill (its taxonomy and its view)? | — | yes | delegate: yes — basis: log.md 14:02 ("specifically for the components") — [DD-2](../delegated-decisions.md#dd-2) |
| 01/3 | Is the scope the component view only, with the data-store and system views out of this bundle? | — | yes | delegate: yes — basis: log.md 14:02 ("specifically for the components") — [DD-3](../delegated-decisions.md#dd-3) |
| 01/4 | Does the design language cover all eight legend items, including Client API, Generic and Schema? | — | binding (B-6) — record as ADR: yes, all eight | delegate: yes, all eight — basis: log.md 14:03 (the legend image) — [DD-4](../delegated-decisions.md#dd-4) — binding, carried to Phase 03 |
| 01/5 | Do Manager and Engine share one colour, as the legend shows? | — | yes, as the legend shows | delegate: yes — basis: log.md 14:03 (the legend image) — [DD-5](../delegated-decisions.md#dd-5) |
| 01/6 | Is shape part of the language, with Schema drawn as a cylinder and the others as boxes? | — | yes | delegate: yes — basis: log.md 14:03 (the legend image) — [DD-6](../delegated-decisions.md#dd-6) |
| 01/7 | Must a taxonomy that has no visual encoding still work? | — | binding (B-1, B-6) — record as ADR: yes | delegate: yes — basis: decision `2026-12-13.taxonomy_pluggable` — [DD-7](../delegated-decisions.md#dd-7) — binding, carried to Phase 03 |
| 01/8 | Must every change to `components.json` and the taxonomy file be additive (no key removed, no meaning changed)? | — | binding (B-1, B-6) — record as ADR: yes | delegate: yes — basis: decision `2026-12-13.additive_components_format` — [DD-8](../delegated-decisions.md#dd-8) — binding, carried to Phase 03 |

Questions about the code (how the view draws today, what the scanner can recognise) are marked
for Phase 02 and left out: [O-1](#o-1), [O-2](#o-2).

<a id="binding-decisions"></a>
## Binding decisions for Phase 03

| DD | Subject | Tests that hold |
|---|---|---|
| [DD-4](../delegated-decisions.md#dd-4) | [DD-4 \| The design language covers all eight legend items, including Client API, Generic and Schema] | B-6 — extends the default role list of standing decision `2026-12-13.taxonomy_pluggable` (Client, Manager, Engine, ResourceAccess, Utility) |
| [DD-7](../delegated-decisions.md#dd-7) | [DD-7 \| A taxonomy that has no visual encoding still works] | B-1 — a rule every later taxonomy must follow; B-6 — extends `2026-12-13.taxonomy_file_format` |
| [DD-8](../delegated-decisions.md#dd-8) | [DD-8 \| Changes to components.json and the taxonomy file stay additive] | B-1 — a rule every later change to both formats must follow; B-6 — applies `2026-12-13.additive_components_format` to the taxonomy file as well |

<a id="outcome"></a>
## Outcome

The request is understood as a provisional refactoring of the `arch-ontology-components` skill:
its view adopts the Architect's eight-item role legend (colour, plus a cylinder for Schema) as a
design language, without hard-wiring IDesign and without breaking existing taxonomies or
`components.json` readers. Where the encoding lives, how the three new roles are recognised, and
the exact colour values are open for Phases 02–04.
