---
type: Decisions
description: Decisions taken under delegation — review, adopt or override
---

# behaviour-ontology-navigation — Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — A provisional refactoring: rule records unchanged, rendering changes, keys only added

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-20 09:08 |
| **Question** | Is this a refactoring in which the rule records stay the same (ids, kinds, conditions, enforcement points, provenance, links, in-play sets, existing `.json` keys), and only rendering changes and keys are added? |
| **Interview question** | `01/1` |
| **Decision** | Decided under delegation (autonomous). Yes, provisional. Phase 03 confirms the kind, because part 3 adds facts to steps (O-7). |
| **Basis** | session start answer "refactoring" (log.md 09:04); [files/analysis-report.md](./files/analysis-report.md) parts 1–4 |
| **Alternatives** | (a) A feature: the request adds links, anchors, state changes and a search box that do not exist. (b) A fix of the view. |
| **Materiality** | not material — the Architect chose the kind; this records what must stay the same |
| **Reach** | local — sets this feature's safety-net scope only |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-2"></a>
## DD-2 — The behaviour view links to the components view's `#o=` trace

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-20 09:08 |
| **Question** | Does the behaviour view link to the components view's `#o=` trace instead of drawing a chain diagram of its own? |
| **Interview question** | `01/2` |
| **Decision** | Decided under delegation (autonomous). Yes, link; one source per fact. |
| **Basis** | [files/analysis-report.md](./files/analysis-report.md) ("Linking keeps one source and is my recommendation"); the request text given to `/speccen:start` (log.md 09:03). The Architect did not answer the report's question in their own words. |
| **Alternatives** | (a) Embed a small chain diagram in each operation card. (b) Both. |
| **Materiality** | MATERIAL — unconfirmed (sets the shape of the human view) |
| **Reach** | binding (B-1) — sets that a layer's view links to the layer that owns a fact instead of drawing it again; later views follow it |
| **ADR** | written at the start of Phase 03 |
| **Status** | DELEGATED |

<a id="dd-3"></a>
## DD-3 — Views link by relative path and deep-link hash; every view opens its hash on load

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-20 09:08 |
| **Question** | Do the views link to each other by relative path in the ontology tree plus a deep-link hash, and does every view open the element named in its hash on load? |
| **Interview question** | `01/3` |
| **Decision** | Decided under delegation (autonomous). Yes. |
| **Basis** | the Architect: "a human should be able to navigate around"; the deep links the components view already accepts (`#c=`, `#o=`, `#m=`; [files/analysis-report.md](./files/analysis-report.md) § 1) |
| **Alternatives** | (a) One combined view for all layers. (b) Absolute links from a configured base URL. |
| **Materiality** | MATERIAL — unconfirmed (a contract between the views) |
| **Reach** | binding (B-1) — every later layer view must accept and emit these links |
| **ADR** | written at the start of Phase 03 |
| **Status** | DELEGATED |

<a id="dd-4"></a>
## DD-4 — State changes on a step come from the domain layer, joined by method

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-20 09:08 |
| **Question** | Do the state changes on a step come from the domain layer's transition and reaction rules, joined to the step by method, with no new scanning? |
| **Interview question** | `01/4` |
| **Decision** | Decided under delegation (autonomous). Yes. Without a domain layer, steps show no state change and the summary says so. |
| **Basis** | the Architect: "cause a behaviour is triggered by domain state changes anyway"; standing decision `2026-12-20.integration_rules_link_domain_rules_by_id`; [files/analysis-report.md](./files/analysis-report.md) § 2 |
| **Alternatives** | (a) The behaviour scanner finds state writes itself. (b) Show state changes only in the domain view. |
| **Materiality** | MATERIAL — unconfirmed (adds facts to the behaviour model) |
| **Reach** | binding (B-1, B-6) — sets how the behaviour layer reads domain facts (B-1); extends `2026-12-20.integration_rules_link_domain_rules_by_id` (B-6) |
| **ADR** | written at the start of Phase 03 |
| **Status** | DELEGATED |

<a id="dd-5"></a>
## DD-5 — The Markdown pages are in scope too

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-20 09:08 |
| **Question** | Are the Markdown operation pages and summary in scope too, not only `view.html`? |
| **Interview question** | `01/5` |
| **Decision** | Decided under delegation (autonomous). Yes. |
| **Basis** | the Architect: "links to the other ontology parts"; [files/analysis-report.md](./files/analysis-report.md) § 1, last paragraph |
| **Alternatives** | (a) `view.html` only. |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | DELEGATED |
