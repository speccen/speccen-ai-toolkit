---
type: DelegatedDecisions
description: Decisions taken under delegation in autonomous mode — review, adopt or override
---

# Service contract sidebar and consumer highlighting for the component ontology view — Delegated Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — Kind is feature

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-16 06:24 UTC |
| **Question** | Is the kind of this request a feature? |
| **Interview question** | [01/1](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Feature: the view gains a method-level pane, tracing from any method and consumer highlighting. Decided under delegation (autonomous). |
| **Basis** | log.md 07:19 — session-start answer Work kind "feature" |
| **Alternatives** | refactoring (the Architect's words say "should be reftactored", but the behaviour of the pane and of a click changes) |
| **Materiality** | not material |
| **Reach** | local — sets no rule beyond this bundle |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-2"></a>
## DD-2 — Area is the view of the components layer

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-16 06:24 UTC |
| **Question** | Which system area does the request concern? |
| **Interview question** | [01/2](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | The `view.html` page of the `arch-ontology-components` skill (its left pane and its diagram), plus the trace data in `components.json` that option B adds. Decided under delegation (autonomous). |
| **Basis** | log.md 07:18 — "look at the component ontology example", "the left navigation pane", "this left pane", "clicking a component on the diagram", "option B" |
| **Alternatives** | the data-store view as well |
| **Materiality** | not material |
| **Reach** | local — sets no rule beyond this bundle |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-3"></a>
## DD-3 — The pane lists the service contract of every component

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-16 06:24 UTC |
| **Question** | Does the left pane list the service contract methods of every component, in every role? |
| **Interview question** | [01/3](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Yes: every component of every role, with each of its contract methods. Decided under delegation (autonomous). |
| **Basis** | log.md 07:18 — "this left pane should be reftactored to list the service contracts of every component" |
| **Alternatives** | Managers and Engines only |
| **Materiality** | not material — the Architect's words decide it |
| **Reach** | local — a UI listing |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-4"></a>
## DD-4 — Every contract method can be traced, from trace data in components.json

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-16 06:24 UTC |
| **Question** | Can every contract method in the pane be traced, with its chain recorded in `components.json` (option B)? |
| **Interview question** | [01/4](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Yes: `components.json` records a chain for every contract method, as an additive change; how it is keyed is settled in Phase 03 ([O-3](./phase-01-feature-analysis/phase.md#o-3)). Decided under delegation (autonomous). |
| **Basis** | log.md 07:18 — "option B"; standing decisions `2026-12-13.additive_components_format` and `2026-12-14.format_changes_stay_additive` |
| **Alternatives** | option A — the view computes the chain itself, no format change; only Manager operations stay traceable |
| **Materiality** | not material — the Architect's words decide it |
| **Reach** | binding (B-1, B-6) — B-1: every later reader of `components.json` (scripts, the business-capability layer) can rely on a chain per contract method; B-6: extends the format that `2026-12-13.additive_components_format` governs |
| **ADR** | carried to Phase 03 — [Binding decisions for Phase 03](./phase-01-feature-analysis/phase.md#binding-decisions) |
| **Status** | DELEGATED |

<a id="dd-5"></a>
## DD-5 — The Operations section leaves the pane only

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-16 06:24 UTC |
| **Question** | Does "drop the Operations section" apply to the view's left pane only, so that operations stay in `components.json`, `summary.md` and the component pages? |
| **Interview question** | [01/5](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Yes: the pane's Operations section goes; operations stay everywhere else. Decided under delegation (autonomous). |
| **Basis** | log.md 07:18 — "drop the Operations section", said of the pane; standing decision `2026-12-13.additive_components_format` (no key removed) |
| **Alternatives** | also remove the Operations table from `summary.md` |
| **Materiality** | not material |
| **Reach** | local — follows a standing decision |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-6"></a>
## DD-6 — A click highlights the components that consume the clicked one

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-16 06:24 UTC |
| **Question** | When a component box is clicked, are the components that consume it (call it) highlighted, with the connecting edges? |
| **Interview question** | [01/6](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Yes: the consumers and the edges from them to the clicked component are highlighted. Whether the components it calls are also shown (in a second style) is a hypothesis ([H-4](./phase-01-feature-analysis/phase.md#h-4)). Taken under `stops: proceed`. Decided under delegation (autonomous). |
| **Basis** | log.md 07:18 — "highlights the components relating to it, consuming it" |
| **Alternatives** | highlight every related component, consumers and the components it calls, in one style |
| **Materiality** | MATERIAL — unconfirmed — it sets an acceptance scenario, and "relating to it, consuming it" can be read as "consumers" or as "all related, consumers first" |
| **Reach** | local — a UI interaction |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-7"></a>
## DD-7 — Consumers are the direct callers

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-16 06:24 UTC |
| **Question** | Are the consumers the direct callers (one call away), not every component upstream? |
| **Interview question** | [01/7](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Direct callers. Taken under `stops: proceed`, as the most reversible answer. Decided under delegation (autonomous). |
| **Basis** | log.md 07:18 — "consuming it" (a direct relation); none of the sources says more |
| **Alternatives** | every component upstream, transitively |
| **Materiality** | MATERIAL — unconfirmed — it sets an acceptance scenario |
| **Reach** | local — a UI interaction |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-8"></a>
## DD-8 — Highlighting applies to every role

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-16 06:24 UTC |
| **Question** | Does the highlighting apply to a component of every role, not only to an Engine, and name no role in the view? |
| **Interview question** | [01/8](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Yes: every component, whatever its role; the view hard-wires no role name. Decided under delegation (autonomous). |
| **Basis** | log.md 07:18 — "let's say an ENGINE" (an example); standing decision `2026-12-13.taxonomy_pluggable` |
| **Alternatives** | Engines only |
| **Materiality** | not material |
| **Reach** | local — follows a standing decision |
| **ADR** | none — local |
| **Status** | DELEGATED |
