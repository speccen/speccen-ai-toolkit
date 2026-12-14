---
type: DelegatedDecisions
description: Decisions taken under delegation in autonomous mode — review, adopt or override
---

# Design language for the component ontology view — Delegated Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — Kind is refactoring, provisional

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-14 13:10 UTC |
| **Question** | Is the kind of this request refactoring? |
| **Interview question** | [01/1](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Refactoring, provisional until Phase 03. Decided under delegation (autonomous). |
| **Basis** | log.md 14:06 — session-start answer Work kind "refactoring" |
| **Alternatives** | feature (the view gains a visual encoding it does not have) |
| **Materiality** | not material |
| **Reach** | local — sets no rule beyond this bundle |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round ("yes to all, record them into their ADRs") |

<a id="dd-2"></a>
## DD-2 — Area is the components layer

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-14 13:10 UTC |
| **Question** | Which system area does the request concern? |
| **Interview question** | [01/2](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | The `arch-ontology-components` skill: its taxonomy and its view. Decided under delegation (autonomous). |
| **Basis** | log.md 14:02 — "specifically for the components" |
| **Alternatives** | the whole system ontology (all layers) |
| **Materiality** | not material |
| **Reach** | local — names the area of this bundle only |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round ("yes to all, record them into their ADRs") |

<a id="dd-3"></a>
## DD-3 — Scope is the component view only

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-14 13:10 UTC |
| **Question** | Is the scope the component view only? |
| **Interview question** | [01/3](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Yes. The data-store view and the system view are out of this bundle; whether the encoding is made shareable with them is open item O-4 (Phase 03). Decided under delegation (autonomous). |
| **Basis** | log.md 14:02 — "specifically for the components" |
| **Alternatives** | the component view and the data-store view together |
| **Materiality** | not material |
| **Reach** | local — a scope boundary of this bundle |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round ("yes to all, record them into their ADRs") |

<a id="dd-4"></a>
## DD-4 — All eight legend items are in the language

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-14 13:10 UTC |
| **Question** | Does the design language cover all eight legend items, including Client API, Generic and Schema? |
| **Interview question** | [01/4](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Yes, all eight: Client, Client API, Manager, Engine, Access, Schema, Utility, Generic. How the three new ones are recognised is open (H-3, O-2). Decided under delegation (autonomous). |
| **Basis** | log.md 14:03 — the legend image, as the Architect sent it |
| **Alternatives** | only the five roles the default taxonomy has today |
| **Materiality** | not material |
| **Reach** | binding (B-6) — extends the default role list in standing decision `2026-12-13.taxonomy_pluggable` (Client, Manager, Engine, ResourceAccess, Utility) |
| **ADR** | [2026-12-14.legend_items_in_the_design_language](./adrs/2026-12-14.legend_items_in_the_design_language.md) — DECIDED in review question 06/17 |
| **Status** | ADOPTED — the Architect, review round ("yes to all, record them into their ADRs") |

<a id="dd-5"></a>
## DD-5 — Manager and Engine share one colour

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-14 13:10 UTC |
| **Question** | Do Manager and Engine share one colour? |
| **Interview question** | [01/5](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Yes, as the legend shows. Decided under delegation (autonomous). |
| **Basis** | log.md 14:03 — the legend image shows the same yellow/amber for both |
| **Alternatives** | two shades of one hue |
| **Materiality** | not material |
| **Reach** | local — a palette value |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round ("yes to all, record them into their ADRs") |

<a id="dd-6"></a>
## DD-6 — Shape is part of the language

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-14 13:10 UTC |
| **Question** | Is shape part of the language? |
| **Interview question** | [01/6](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Yes: Schema is a cylinder, every other item a box. Decided under delegation (autonomous). |
| **Basis** | log.md 14:03 — the legend image draws Schema as a cylinder |
| **Alternatives** | colour only |
| **Materiality** | not material |
| **Reach** | local — a drawing detail of the view |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round ("yes to all, record them into their ADRs") |

<a id="dd-7"></a>
## DD-7 — A taxonomy without the visual encoding still works

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-14 13:10 UTC |
| **Question** | Must a taxonomy that has no visual encoding still work? |
| **Interview question** | [01/7](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Yes. A taxonomy that has no visual encoding still renders, with a neutral style. Decided under delegation (autonomous). |
| **Basis** | decision `2026-12-13.taxonomy_pluggable` — no skill hard-wires IDesign; any taxonomy is an input |
| **Alternatives** | a required encoding in every taxonomy |
| **Materiality** | not material |
| **Reach** | binding (B-1, B-6) — B-1: a rule every later taxonomy must follow; B-6: extends `2026-12-13.taxonomy_file_format` |
| **ADR** | [2026-12-14.style_is_optional](./adrs/2026-12-14.style_is_optional.md) — DECIDED in review question 06/13 |
| **Status** | ADOPTED — the Architect, review round ("yes to all, record them into their ADRs") |

<a id="dd-8"></a>
## DD-8 — Changes to components.json and the taxonomy file stay additive

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-14 13:10 UTC |
| **Question** | Must every change to `components.json` and the taxonomy file be additive? |
| **Interview question** | [01/8](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Yes. No existing key of `components.json` or of the taxonomy file is removed or changes meaning. Decided under delegation (autonomous). |
| **Basis** | decision `2026-12-13.additive_components_format` — an additive change keeps every reader working |
| **Alternatives** | a new format version with breaking changes |
| **Materiality** | not material |
| **Reach** | binding (B-1, B-6) — B-1: a rule every later change to both formats must follow; B-6: applies `2026-12-13.additive_components_format` to the taxonomy file as well |
| **ADR** | [2026-12-14.format_changes_stay_additive](./adrs/2026-12-14.format_changes_stay_additive.md) — DECIDED in review question 06/14 |
| **Status** | ADOPTED — the Architect, review round ("yes to all, record them into their ADRs") |

<a id="dd-9"></a>
## DD-9 — The visual encoding is an optional style per role in the taxonomy

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-14 13:40 UTC |
| **Question** | Where is the visual encoding defined, and how does it reach the view? |
| **Interview question** | [03/1](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | An optional `style` object on each taxonomy role (at least `fill`, a `#rrggbb` colour). `build` copies the styles into an additive `components.json` key (`role_styles`: role name → style), and the view colours each component box from it. A role without a style keeps today's neutral box. Decided under delegation (autonomous). |
| **Basis** | decisions `2026-12-13.taxonomy_pluggable` (the taxonomy is the input; nothing hard-wires IDesign), `2026-12-13.taxonomy_file_format`, `2026-12-13.additive_components_format`; DD-7, DD-8; Phase 02 facts K-3, K-4 (extra role keys load; components.json has only names) |
| **Alternatives** | a separate palette file next to the taxonomy (a second input and CLI option); colours in viewer CSS keyed by role name (breaks `taxonomy_pluggable`) |
| **Materiality** | MATERIAL — unconfirmed (taken under `stops: proceed`): it changes the taxonomy file format and `components.json` |
| **Reach** | binding (B-1, B-4, B-6) — B-1: every later taxonomy and view must follow it; B-4: the first visual data in the taxonomy; B-6: extends `2026-12-13.taxonomy_file_format` |
| **ADR** | [2026-12-14.role_style_in_taxonomy](./adrs/2026-12-14.role_style_in_taxonomy.md) — DECIDED in review question 06/11 |
| **Status** | ADOPTED — the Architect, review round ("yes to all, record them into their ADRs") |

<a id="dd-10"></a>
## DD-10 — Client API is a new role that takes the controllers

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-14 13:40 UTC |
| **Question** | How is Client API recognised apart from Client, and what stays Client? |
| **Interview question** | [03/2](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | A new role `ClientApi` (legend label "Client API"), placed before `Client`, takes the suffixes `Controller` and `Endpoint`; `Client` keeps the suffix `Function` and the folder `Clients`. `ClientApi` may call Manager and Utility; `Client` may call ClientApi, Manager and Utility. In the sample, the two controllers move from Client to ClientApi. Decided under delegation (autonomous). |
| **Basis** | log.md 14:03 — the legend separates Client (green) and Client API (orange); Phase 02 fact K-6 (controllers are Client today); the role-name style of `ResourceAccess` (legend "Access") |
| **Alternatives** | leave controllers as Client and give ClientApi no default rule (only classification.json); recognise ClientApi by folder `Api`/`Controllers` only |
| **Materiality** | MATERIAL — unconfirmed (taken under `stops: proceed`): it changes how existing components are classified |
| **Reach** | binding (B-1, B-6) — B-1: a classification rule later runs follow; B-6: extends the default role list of `2026-12-13.taxonomy_pluggable` |
| **ADR** | [2026-12-14.client_api_role](./adrs/2026-12-14.client_api_role.md) — DECIDED in review question 06/15 |
| **Status** | ADOPTED — the Architect, review round ("yes to all, record them into their ADRs") |

<a id="dd-11"></a>
## DD-11 — Generic is a role with no default rule

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-14 13:40 UTC |
| **Question** | What does Generic mean, and how is it recognised? |
| **Interview question** | [03/3](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | A new role `Generic` for shared, role-free code. The default taxonomy gives it no recognise rule, so only the agent's or the person's `classification.json` assigns it. It may call Utility; every other role may call Generic. Decided under delegation (autonomous). |
| **Basis** | log.md 14:03 — the legend has Generic; Phase 02 fact: no candidate in the sample or the fixture; `SKILL.md` Step 3 (classification.json for what no rule matches) |
| **Alternatives** | a folder rule such as `Common`/`Shared` (no evidence for it); leave Generic out until it has a meaning (breaks DD-4) |
| **Materiality** | MATERIAL — unconfirmed (taken under `stops: proceed`): it adds a role whose meaning the Architect has not stated |
| **Reach** | binding (B-1, B-6) — B-1: other roles' `may_call` must allow it; B-6: extends the default role list of `2026-12-13.taxonomy_pluggable` |
| **ADR** | [2026-12-14.generic_role](./adrs/2026-12-14.generic_role.md) — DECIDED in review question 06/16 |
| **Status** | ADOPTED — the Architect, review round ("yes to all, record them into their ADRs") |

<a id="dd-12"></a>
## DD-12 — Schema is the Tables column, drawn as cylinders

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-14 13:40 UTC |
| **Question** | Is Schema a taxonomy role, or the style of the existing Tables column? |
| **Interview question** | [03/4](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | The style of the Tables column: every table node is drawn as a cylinder in a fixed data colour (the legend's blue), with a light and a dark value, in every taxonomy. Schema is not a taxonomy role. Decided under delegation (autonomous). |
| **Basis** | Phase 02 facts K-8 (tables are a separate column of kind `table`); log.md 14:03 (Schema = blue cylinder); `2026-12-13.taxonomy_pluggable` (tables exist in every taxonomy, so a fixed data style hard-wires no IDesign role) |
| **Alternatives** | a Schema role that classifies `DbContext` classes (moves them out of ResourceAccess); a table style key in the taxonomy |
| **Materiality** | MATERIAL — unconfirmed (taken under `stops: proceed`): it decides what the view draws |
| **Reach** | local — a drawing choice inside the view; no format or rule outside it |
| **ADR** | none — local |
| **Status** | OVERRIDDEN — the Architect, log.md 14:35: "a single should not be rendered as a database resource, but rather as a rectangle like outher component/resources;" — read as: a table is a rectangle, not a cylinder; it keeps the data colour |

<a id="dd-13"></a>
## DD-13 — Style values from a taxonomy file are validated

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-14 13:40 UTC |
| **Question** | How is a colour from a person's taxonomy file kept safe before it reaches the page? |
| **Interview question** | [03/5](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | `load_taxonomy` accepts a `style` only as an object whose `fill` matches `^#[0-9A-Fa-f]{6}$` and whose other keys are known; anything else is a taxonomy error (exit code 2). The view sets the colour only through an SVG attribute or CSS custom property, never through HTML. Decided under delegation (autonomous). |
| **Basis** | `.github/SECURITY.md` (prompt-injection and unsafe content in skills are in scope); Phase 02 conventions (data set as text or escaped, `render_view.embed_json`); `load_taxonomy` rejects unknown recognise rules today |
| **Alternatives** | escape any string at render time; accept CSS colour names |
| **Materiality** | not material — the basis decides it (security conventions); recorded because it binds later taxonomies |
| **Reach** | binding (B-1) — a rule every later taxonomy file must follow |
| **ADR** | [2026-12-14.style_values_validated](./adrs/2026-12-14.style_values_validated.md) — DECIDED in review question 06/12 |
| **Status** | ADOPTED — the Architect, review round ("yes to all, record them into their ADRs") |

<a id="dd-14"></a>
## DD-14 — The kind stays refactoring

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-14 13:40 UTC |
| **Question** | Does the kind stay refactoring now that Phase 02 shows new visible output? |
| **Interview question** | [03/6](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | Refactoring, as the Architect labelled it. Phase 04 still treats the new visuals and roles as new behaviour (Proof tests), and pins what must not change with Safety-net tests. Decided under delegation (autonomous). |
| **Basis** | log.md 14:06 — Work kind "refactoring" |
| **Alternatives** | feature |
| **Materiality** | not material — the label does not change the plan's tests |
| **Reach** | local — the label of this bundle |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round ("yes to all, record them into their ADRs") |

<a id="dd-15"></a>
## DD-15 — Default fills are the legend's Office theme colours

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-14 13:58 UTC |
| **Question** | Which colour values does the default taxonomy use? |
| **Interview question** | [04/1](./phase-04-specification/phase.md#interview) |
| **Decision** | ClientApi `#ED7D31`, Client `#70AD47`, Manager `#FFC000`, Engine `#FFC000`, ResourceAccess `#ADB9CA`, Utility `#7030A0`, Generic `#7F6000`; tables `#4472C4`. Decided under delegation (autonomous). |
| **Basis** | log.md 14:03 — the legend image; Phase 01 H-2 |
| **Alternatives** | other shades of the same hues; separate shades for Manager and Engine (against DD-5) |
| **Materiality** | not material |
| **Reach** | local — stays inside this skill's view or this bundle's tests |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round ("yes to all, record them into their ADRs") |

<a id="dd-16"></a>
## DD-16 — A style has only fill; the text colour is computed

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-14 13:58 UTC |
| **Question** | Which keys does a style have, and how does text stay readable in every theme? |
| **Interview question** | [04/2](./phase-04-specification/phase.md#interview) |
| **Decision** | Only `fill`. The same fill in every theme. The text colour is black or white, whichever has the higher contrast with the fill. Decided under delegation (autonomous). |
| **Basis** | DD-13 (strict keys); Phase 02 (themes via custom properties); `.github/SECURITY.md` |
| **Alternatives** | a per-theme fill pair; a taxonomy `ink` key |
| **Materiality** | not material |
| **Reach** | local — stays inside this skill's view or this bundle's tests |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round ("yes to all, record them into their ADRs") |

<a id="dd-17"></a>
## DD-17 — The sidebar shows a role legend

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-14 13:58 UTC |
| **Question** | Does the view show a role legend? |
| **Interview question** | [04/3](./phase-04-specification/phase.md#interview) |
| **Decision** | Yes: a Roles block in the sidebar, one swatch and name per styled role in taxonomy order, then Tables as a cylinder swatch. Decided under delegation (autonomous). |
| **Basis** | Phase 01 H-4; Phase 03 Domain understanding (Legend) |
| **Alternatives** | no legend (the column titles only) |
| **Materiality** | not material |
| **Reach** | local — stays inside this skill's view or this bundle's tests |
| **ADR** | none — local |
| **Later note** | 2026-12-14 — after DD-12 was OVERRIDDEN (log.md 14:35), the Tables legend entry is a box swatch, not a cylinder; the Architect asked to fix this record (log.md 14:53). Code: `layout.js` `legend()` gives Tables `shape: "box"`. |
| **Status** | ADOPTED — the Architect, review round ("yes to all, record them into their ADRs") |

<a id="dd-18"></a>
## DD-18 — The minimap uses the fills

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-14 13:58 UTC |
| **Question** | Does the minimap draw boxes in their fill? |
| **Interview question** | [04/4](./phase-04-specification/phase.md#interview) |
| **Decision** | Yes; a box without a fill stays grey. Decided under delegation (autonomous). |
| **Basis** | Phase 02 P02-6 |
| **Alternatives** | a grey minimap as today |
| **Materiality** | not material |
| **Reach** | local — stays inside this skill's view or this bundle's tests |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round ("yes to all, record them into their ADRs") |

<a id="dd-19"></a>
## DD-19 — Two earlier assertions take the new role list

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-14 13:58 UTC |
| **Question** | Do the assertions that pin the old default role list change? |
| **Interview question** | [04/5](./phase-04-specification/phase.md#interview) |
| **Decision** | Yes: `test_components_ontology.py:92` and `:260` expect the seven roles of DD-10 and DD-11. This follows a planned requirement change; no assertion is weakened. Decided under delegation (autonomous). |
| **Basis** | DD-10, DD-11; governing skill → Tests (assertions change only through a Phase 04 plan or a deviation) |
| **Alternatives** | keep the old list (the tests would fail by design) |
| **Materiality** | not material |
| **Reach** | local — stays inside this skill's view or this bundle's tests |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round ("yes to all, record them into their ADRs") |

<a id="dd-20"></a>
## DD-20 — Test profile: refactoring, one Safety-net test, level light

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-14 13:58 UTC |
| **Question** | What test profile and level does the plan use? |
| **Interview question** | [04/6](./phase-04-specification/phase.md#interview) |
| **Decision** | Kind refactoring, default profile: Safety-net T-1 over the layout the view change touches; one `proof-1` per requirement; level light, so no mutant checks. Decided under delegation (autonomous). |
| **Basis** | DD-14; bundle `speccen-config.yaml` (`tests: light`) |
| **Alternatives** | proof-2 property tests for `ink` (not asked for) |
| **Materiality** | not material |
| **Reach** | local — stays inside this skill's view or this bundle's tests |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round ("yes to all, record them into their ADRs") |

<a id="dd-21"></a>
## DD-21 — Stale sample tests resolved by plan 5.2

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-14 14:32 UTC |
| **Question** | Deviation 1 — the committed sample is stale between the seams and plan 5.2 |
| **Interview question** | — (deviation, [phase.md](./phase-05-implementation/phase.md#deviations)) |
| **Decision** | Approved; no early rebuild. Decided under delegation (autonomous). |
| **Basis** | plan 5.2; Phase 02 Test conventions (sample compared byte for byte) |
| **Alternatives** | rebuild the sample right after the seams |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round ("yes to all, record them into their ADRs") |

<a id="dd-22"></a>
## DD-22 — Draw.render takes the model; the selected minimap box keeps the accent

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-14 14:32 UTC |
| **Question** | Deviation 2 — how data reaches Draw.render, and the selected box in the minimap |
| **Interview question** | — (deviation, [phase.md](./phase-05-implementation/phase.md#deviations)) |
| **Decision** | Approved: sixth argument `data`; selected box keeps the accent. Decided under delegation (autonomous). |
| **Basis** | plan 4.2, 4.3; existing minimap selection behaviour (`minimap.js`) |
| **Alternatives** | precomputed looks passed to Draw.render |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round ("yes to all, record them into their ADRs") |

<a id="dd-23"></a>
## DD-23 — HEX uses fullmatch

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-14 14:32 UTC |
| **Question** | Deviation 3 — the planned `^…$` pattern accepts a trailing newline |
| **Interview question** | — (deviation, [phase.md](./phase-05-implementation/phase.md#deviations)) |
| **Decision** | Approved: `HEX.fullmatch` with `#[0-9A-Fa-f]{6}`. Decided under delegation (autonomous). |
| **Basis** | DD-13 (exactly `#RRGGBB`) |
| **Alternatives** | keep the planned pattern |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round ("yes to all, record them into their ADRs") |
