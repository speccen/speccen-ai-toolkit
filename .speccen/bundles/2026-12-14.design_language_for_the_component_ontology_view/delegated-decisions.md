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
| **Status** | DELEGATED |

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
| **Status** | DELEGATED |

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
| **Status** | DELEGATED |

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
| **ADR** | none — Phase 01 records the reach only; Phase 03 writes the binding placeholder ADR (phase.md#binding-decisions) |
| **Status** | DELEGATED |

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
| **Status** | DELEGATED |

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
| **Status** | DELEGATED |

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
| **ADR** | none — Phase 01 records the reach only; Phase 03 writes the binding placeholder ADR (phase.md#binding-decisions) |
| **Status** | DELEGATED |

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
| **ADR** | none — Phase 01 records the reach only; Phase 03 writes the binding placeholder ADR (phase.md#binding-decisions) |
| **Status** | DELEGATED |
