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
| **When** | 2026-12-16, by 06:20 UTC (Phase 01 commit `24a09ff`) |
| **Question** | Is the kind of this request a feature? |
| **Interview question** | [01/1](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Feature: the view gains a method-level pane, tracing from any method and consumer highlighting. Decided under delegation (autonomous). |
| **Basis** | log.md 07:19 — session-start answer Work kind "feature" |
| **Alternatives** | refactoring (the Architect's words say "should be reftactored", but the behaviour of the pane and of a click changes) |
| **Materiality** | not material |
| **Reach** | local — sets no rule beyond this bundle |
| **ADR** | none — local |
| **Status** | ADOPTED — review round R/6, 2026-12-16 |

<a id="dd-2"></a>
## DD-2 — Area is the view of the components layer

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-16, by 06:20 UTC (Phase 01 commit `24a09ff`) |
| **Question** | Which system area does the request concern? |
| **Interview question** | [01/2](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | The `view.html` page of the `arch-ontology-components` skill (its left pane and its diagram), plus the trace data in `components.json` that option B adds. Decided under delegation (autonomous). |
| **Basis** | log.md 07:18 — "look at the component ontology example", "the left navigation pane", "this left pane", "clicking a component on the diagram", "option B" |
| **Alternatives** | the data-store view as well |
| **Materiality** | not material |
| **Reach** | local — sets no rule beyond this bundle |
| **ADR** | none — local |
| **Status** | ADOPTED — review round R/6, 2026-12-16 |

<a id="dd-3"></a>
## DD-3 — The pane lists the service contract of every component

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-16, by 06:20 UTC (Phase 01 commit `24a09ff`) |
| **Question** | Does the left pane list the service contract methods of every component, in every role? |
| **Interview question** | [01/3](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Yes: every component of every role, with each of its contract methods. Decided under delegation (autonomous). |
| **Basis** | log.md 07:18 — "this left pane should be reftactored to list the service contracts of every component" |
| **Alternatives** | Managers and Engines only |
| **Materiality** | not material — the Architect's words decide it |
| **Reach** | local — a UI listing |
| **ADR** | none — local |
| **Status** | ADOPTED — review round R/6, 2026-12-16 |

<a id="dd-4"></a>
## DD-4 — Every contract method can be traced, from trace data in components.json

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-16, by 06:20 UTC (Phase 01 commit `24a09ff`) |
| **Question** | Can every contract method in the pane be traced, with its chain recorded in `components.json` (option B)? |
| **Interview question** | [01/4](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Yes: `components.json` records a chain for every contract method, as an additive change; how it is keyed is settled in Phase 03 ([O-3](./phase-01-feature-analysis/phase.md#o-3)). Decided under delegation (autonomous). |
| **Basis** | log.md 07:18 — "option B"; standing decisions `2026-12-13.additive_components_format` and `2026-12-14.format_changes_stay_additive` |
| **Alternatives** | option A — the view computes the chain itself, no format change; only Manager operations stay traceable |
| **Materiality** | not material — the Architect's words decide it |
| **Reach** | binding (B-1, B-6) — B-1: every later reader of `components.json` (scripts, the business-capability layer) can rely on a chain per contract method; B-6: extends the format that `2026-12-13.additive_components_format` governs |
| **ADR** | [2026-12-16.chain_for_every_contract_method](./adrs/2026-12-16.chain_for_every_contract_method.md) — written at the start of Phase 03 |
| **Status** | ADOPTED — decided as ADR [2026-12-16.chain_for_every_contract_method](./adrs/2026-12-16.chain_for_every_contract_method.md) (review round R/1) |

<a id="dd-5"></a>
## DD-5 — The Operations section leaves the pane only

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-16, by 06:20 UTC (Phase 01 commit `24a09ff`) |
| **Question** | Does "drop the Operations section" apply to the view's left pane only, so that operations stay in `components.json`, `summary.md` and the component pages? |
| **Interview question** | [01/5](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Yes: the pane's Operations section goes; operations stay everywhere else. Decided under delegation (autonomous). |
| **Basis** | log.md 07:18 — "drop the Operations section", said of the pane; standing decision `2026-12-13.additive_components_format` (no key removed) |
| **Alternatives** | also remove the Operations table from `summary.md` |
| **Materiality** | not material |
| **Reach** | local — follows a standing decision |
| **ADR** | none — local |
| **Status** | ADOPTED — review round R/6, 2026-12-16 |

<a id="dd-6"></a>
## DD-6 — A click highlights the components that consume the clicked one

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-16, by 06:20 UTC (Phase 01 commit `24a09ff`) |
| **Question** | When a component box is clicked, are the components that consume it (call it) highlighted, with the connecting edges? |
| **Interview question** | [01/6](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Yes: the consumers and the edges from them to the clicked component are highlighted. Whether the components it calls are also shown (in a second style) is a hypothesis ([H-4](./phase-01-feature-analysis/phase.md#h-4)). Taken under `stops: proceed`. Decided under delegation (autonomous). |
| **Basis** | log.md 07:18 — "highlights the components relating to it, consuming it" |
| **Alternatives** | highlight every related component, consumers and the components it calls, in one style |
| **Materiality** | MATERIAL — unconfirmed — it sets an acceptance scenario, and "relating to it, consuming it" can be read as "consumers" or as "all related, consumers first" |
| **Reach** | local — a UI interaction |
| **ADR** | none — local |
| **Status** | ADOPTED — review round R/3, 2026-12-16 |

<a id="dd-7"></a>
## DD-7 — Consumers are the direct callers

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-16, by 06:20 UTC (Phase 01 commit `24a09ff`) |
| **Question** | Are the consumers the direct callers (one call away), not every component upstream? |
| **Interview question** | [01/7](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Direct callers. Taken under `stops: proceed`, as the most reversible answer. Decided under delegation (autonomous). |
| **Basis** | log.md 07:18 — "consuming it" (a direct relation); none of the sources says more |
| **Alternatives** | every component upstream, transitively |
| **Materiality** | MATERIAL — unconfirmed — it sets an acceptance scenario |
| **Reach** | local — a UI interaction |
| **ADR** | none — local |
| **Status** | ADOPTED — review round R/4, 2026-12-16 |

<a id="dd-8"></a>
## DD-8 — Highlighting applies to every role

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-16, by 06:20 UTC (Phase 01 commit `24a09ff`) |
| **Question** | Does the highlighting apply to a component of every role, not only to an Engine, and name no role in the view? |
| **Interview question** | [01/8](./phase-01-feature-analysis/phase.md#interview) |
| **Decision** | Yes: every component, whatever its role; the view hard-wires no role name. Decided under delegation (autonomous). |
| **Basis** | log.md 07:18 — "let's say an ENGINE" (an example); standing decision `2026-12-13.taxonomy_pluggable` |
| **Alternatives** | Engines only |
| **Materiality** | not material |
| **Reach** | local — follows a standing decision |
| **ADR** | none — local |
| **Status** | ADOPTED — review round R/6, 2026-12-16 |

<a id="dd-9"></a>
## DD-9 — Method chains go under a new key, method_chains

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-16, 06:25 – 06:27 UTC (between commits `444a164` and `8296ad7`) |
| **Question** | Where in `components.json` do the chains of every contract method go? |
| **Interview question** | [03/1](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | A new key `method_chains`, keyed `Component.Method`, same entry shape as `chains`, for every contract method and every operation; `chains` unchanged. Decided under delegation (autonomous). |
| **Basis** | standing decisions `2026-12-13.additive_components_format`, `2026-12-14.format_changes_stay_additive` ("no key is removed or changes meaning"); `SKILL.md:216` ("chains — per operation"); log.md 07:18 ("option B") |
| **Alternatives** | (a) every method into `chains` — changes its meaning, would need the Architect's override of a standing ADR |
| **Materiality** | not material — the standing decisions leave only (b) |
| **Reach** | binding (B-1, B-6) — B-1: later readers look up a method's chain under this key; B-6: extends the format the standing additive decisions govern |
| **ADR** | [2026-12-16.method_chains_key](./adrs/2026-12-16.method_chains_key.md) |
| **Status** | ADOPTED — decided as ADR [2026-12-16.method_chains_key](./adrs/2026-12-16.method_chains_key.md) (review round R/2) |

<a id="dd-10"></a>
## DD-10 — The pane and consumer logic are pure functions in layout.js

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-16, 06:25 – 06:27 UTC (between commits `444a164` and `8296ad7`) |
| **Question** | Where does the logic of the pane (what it lists for a search) and of the consumers of a component live, so that a node test can run it? |
| **Interview question** | [03/2](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | As DOM-free functions in `viewer/layout.js`, run by the existing `run_view` harness; `app.js` only turns their result into HTML and handlers. No new viewer module. Decided under delegation (autonomous). |
| **Basis** | standing decision `2026-12-13.view_logic_tested_with_node` ("The viewer's pure functions … live in `layout.js` with no DOM access; a Python unit test runs them with `node`") |
| **Alternatives** | a new module `pane.js` (needs `render_view.MODULES` and the test's `VIEW_MODULES` updated); the logic inside `app.js` (untestable) |
| **Materiality** | not material |
| **Reach** | local — follows a standing decision |
| **ADR** | none — local |
| **Status** | ADOPTED — review round R/6, 2026-12-16 |

<a id="dd-11"></a>
## DD-11 — The Markdown pages do not change

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-16, 06:25 – 06:27 UTC (between commits `444a164` and `8296ad7`) |
| **Question** | Does a component's Markdown page get a chain per contract method in this bundle? |
| **Interview question** | [03/3](./phase-03-compliance-review/phase.md#interview) |
| **Decision** | No: the Markdown pages keep their operation chains; `method_chains` is in `components.json` for scripts and the view. Decided under delegation (autonomous). |
| **Basis** | log.md 07:18 — the request names the pane and the diagram only; [DD-5](#dd-5) |
| **Alternatives** | a "Reaches / Tables / External APIs" block per contract method on each component page |
| **Materiality** | not material |
| **Reach** | local — no rule beyond this bundle |
| **ADR** | none — local |
| **Status** | ADOPTED — review round R/6, 2026-12-16 |

<a id="dd-12"></a>
## DD-12 — The pane shows the methods expanded, each component collapsible

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-16, 06:27 – 06:32 UTC (between commits `8296ad7` and `faabcbe`) |
| **Question** | Does the pane show every component's contract methods expanded by default, with each component collapsible? |
| **Interview question** | [04/1](./phase-04-specification/phase.md#interview) |
| **Decision** | Yes: a `<details open>` per component; the reader can collapse it. Taken under `stops: proceed`. Decided under delegation (autonomous). |
| **Basis** | log.md 07:18 — "list the service contracts of every component" |
| **Alternatives** | collapsed by default, opened by a search match or a click |
| **Materiality** | MATERIAL — unconfirmed — it sets an acceptance scenario; the basis says "list", but not whether a list may start collapsed |
| **Reach** | local — a UI choice |
| **ADR** | none — local |
| **Status** | ADOPTED — review round R/5, 2026-12-16 |

<a id="dd-13"></a>
## DD-13 — Search keeps a component on a name or method match and marks the matching methods

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-16, 06:27 – 06:32 UTC (between commits `8296ad7` and `faabcbe`) |
| **Question** | Does a search keep a component when its name or a method name matches, show all its methods, and mark the matching ones? |
| **Interview question** | [04/2](./phase-04-specification/phase.md#interview) |
| **Decision** | Yes. Decided under delegation (autonomous). |
| **Basis** | today's search rule, `viewer/app.js:237` (a component matches by name or by a contract method name) |
| **Alternatives** | show only the matching methods |
| **Materiality** | not material |
| **Reach** | local — a UI choice |
| **ADR** | none — local |
| **Status** | ADOPTED — review round R/6, 2026-12-16 |

<a id="dd-14"></a>
## DD-14 — Consumers are the distinct other components with a call to the clicked one

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-16, 06:27 – 06:32 UTC (between commits `8296ad7` and `faabcbe`) |
| **Question** | Are the consumers the distinct other components with a call to the clicked component, so that a self-call does not count? |
| **Interview question** | [04/3](./phase-04-specification/phase.md#interview) |
| **Decision** | Yes; an unclassified caller counts like any other. Decided under delegation (autonomous). |
| **Basis** | [DD-7](#dd-7) (direct callers); log.md 07:18 ("consuming it") |
| **Alternatives** | count a self-call, which highlights the clicked box as its own consumer |
| **Materiality** | not material |
| **Reach** | local — a UI choice |
| **ADR** | none — local |
| **Status** | ADOPTED — review round R/6, 2026-12-16 |

<a id="dd-15"></a>
## DD-15 — A component with no contract method is still listed

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-16, 06:27 – 06:32 UTC (between commits `8296ad7` and `faabcbe`) |
| **Question** | Is a component with no contract method still listed in the pane, with the text "no contract methods"? |
| **Interview question** | [04/4](./phase-04-specification/phase.md#interview) |
| **Decision** | Yes. Decided under delegation (autonomous). |
| **Basis** | log.md 07:18 — "every component"; lesson `2026-12-13.check_a_generated_sample_for_empty_collections` (an empty result must be visible) |
| **Alternatives** | leave such components out of the pane |
| **Materiality** | not material |
| **Reach** | local — a UI choice |
| **ADR** | none — local |
| **Status** | ADOPTED — review round R/6, 2026-12-16 |

<a id="dd-16"></a>
## DD-16 — #o= accepts any method; overloads trace one shared chain

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-16, 06:27 – 06:32 UTC (between commits `8296ad7` and `faabcbe`) |
| **Question** | Does the deep link `#o=<Component>.<Method>` accept any method that has a chain, and do two overload rows trace the one shared chain? |
| **Interview question** | [04/5](./phase-04-specification/phase.md#interview) |
| **Decision** | Yes to both: `#o=` keeps working for operations and now also takes any other method; both overload rows carry the same key. Decided under delegation (autonomous). |
| **Basis** | [DD-4](#dd-4), [DD-9](#dd-9); standing decision `2026-12-13.contract_method_record` ("Overloads are separate entries") |
| **Alternatives** | a new deep link `#k=` for methods; one pane row per overload group |
| **Materiality** | not material |
| **Reach** | local — extends a deep link without changing what an existing link does |
| **ADR** | none — local |
| **Status** | ADOPTED — review round R/6, 2026-12-16 |

<a id="dd-17"></a>
## DD-17 — Deviation 1: three stale-sample tests failed after the seams, not two

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-16, 06:36 UTC |
| **Question** | Does the run continue, given that plan 1.3 expected two stale-sample failures after the seams and there were three? |
| **Interview question** | — (Phase 05 deviation) |
| **Decision** | Approved: continue; plan 5.2 rebuilds the sample, and all three pass after it. Decided under delegation (autonomous). |
| **Basis** | lesson `2026-12-14.viewer_or_taxonomy_change_makes_the_sample_stale`; [Deviation 1](./phase-05-implementation/phase.md#deviations) |
| **Alternatives** | stop for the Architect |
| **Materiality** | not material — no scenario, contract or scope changes |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — review round R/6, 2026-12-16 |

<a id="dd-18"></a>
## DD-18 — Deviation 2: bring contractList fields and the row font in line with the plan

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-16, 06:36 UTC |
| **Question** | Does the code follow the plan (fields `inferred` and `text`, monospace rows), or does the plan change to follow the first code? |
| **Interview question** | — (Phase 05 deviation) |
| **Decision** | The code follows the plan (`b68754d`). Decided under delegation (autonomous). |
| **Basis** | Phase 04 plan 3.2 and 4.2 (approved and frozen) |
| **Alternatives** | change the plan |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — review round R/6, 2026-12-16 |
