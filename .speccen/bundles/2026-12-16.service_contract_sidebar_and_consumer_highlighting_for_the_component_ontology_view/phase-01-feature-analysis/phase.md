---
type: Phase
phase: "01 — Feature Analysis"
status: COMPLETE
description: The component view's left pane lists every component's service contract, every contract method is traceable (option B), and a clicked component highlights its consumers
---

<a id="phase-top"></a>
# Service contract sidebar and consumer highlighting for the component ontology view — Feature Analysis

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

**Kind:** feature ([DD-1](../delegated-decisions.md#dd-1)).

The Architect looked at the component ontology example (`harbour_events`) and noticed that the
left navigation pane of the component view shows "only the servce contracts of the MANAGER
components". The request has three parts:

1. **The pane lists the service contract of every component** — every role, every contract
   method ([DD-3](../delegated-decisions.md#dd-3)). The separate Operations section of the pane is
   dropped ([DD-5](../delegated-decisions.md#dd-5)).
2. **Every contract method is traceable (option B)** — `components.json` records a chain for
   every contract method, not only for the operations of the role that owns operations, as an
   additive format change ([DD-4](../delegated-decisions.md#dd-4)).
3. **A click on a component box highlights the components that consume it** — for example, a
   click on an Engine highlights the components that call it, with the connecting edges
   ([DD-6](../delegated-decisions.md#dd-6), [DD-7](../delegated-decisions.md#dd-7),
   [DD-8](../delegated-decisions.md#dd-8)).

**Done when:** open — Phase 04 ([O-4](#o-4)). Working target: in the regenerated example, the
pane shows each of the 17 components with its contract methods, a click on any method traces it,
and a click on `SeatingEngine` highlights `BookingManager` and the edge between them.

### Domain Context

The domain is speccen's **system ontology**, components layer (`arch-ontology-components`). Its
`view.html` is the page for people: one column per taxonomy role, then the tables and external
APIs. A component's **service contract** — the methods it offers — has been recorded for every
component since standing decision `2026-12-13.service_contract_for_every_component`, because
readers "need what a component offers, not only Manager operations". The pane, however, still
navigates by operations, which only the role that owns operations has (Manager, in the IDesign
taxonomy). The request brings the pane and the diagram interaction in line with that decision:
the reader navigates by what each component offers, and sees who depends on a component.

### Scope

**In scope**
- The left pane of the component view: a listing of every component's contract methods, by role ([DD-3](../delegated-decisions.md#dd-3)); the Operations section removed from the pane ([DD-5](../delegated-decisions.md#dd-5)).
- Tracing from any contract method, with the chain recorded in `components.json` ([DD-4](../delegated-decisions.md#dd-4)).
- Consumer highlighting on a click on a component box, for every role ([DD-6](../delegated-decisions.md#dd-6) – [DD-8](../delegated-decisions.md#dd-8)).
- The skill's description of the view (`SKILL.md`), its tests, and the regenerated example.

**Out of scope**
- The Markdown pages (`summary.md`, component pages): their Operations content stays ([DD-5](../delegated-decisions.md#dd-5)).
- Removing or changing the meaning of any key in `components.json` (standing decision `2026-12-13.additive_components_format`).
- The data-store view.

**Unclear** — see [Open Questions](#open-items).

### Key Concepts & Terminology

| Term | Meaning, as the Architect uses it |
|---|---|
| left (navigation) pane | The sidebar of `view.html`: search, the navigation list, the Roles legend and the Legend. |
| service contract | The methods a component offers: the methods of its codebase interfaces, or its public methods when it has none (standing decision `2026-12-13.service_contract_for_every_component`). |
| Operations section | The pane's list headed "Operations", which today lists the operations of the role that owns operations. |
| option B | The trace data for every contract method is written by the Python side into `components.json`, not computed in the view (log.md 07:18, context entry). |
| trace | Marking the chain a method reaches: the methods it calls, transitively, and the tables and external APIs they touch. |
| consuming / consumer | A component that calls the clicked component. |
| component ontology example | `examples/components-ontology/` and its regenerated `ontology/` output. |

<a id="hypotheses"></a>
## Working Hypotheses

| # | Hypothesis | Confirms / refutes | Settles in |
|---|---|---|---|
| <a id="h-1"></a>H-1 | The pane lists the methods only of the role that owns operations because it lists operations; the other components appear as one line each, without their methods. | How the pane is built and from which data. | Phase 02 |
| <a id="h-2"></a>H-2 | A click on a component box today marks only the clicked box; no consumer is highlighted. | How a click is handled today. | Phase 02 |
| <a id="h-3"></a>H-3 | Calls, data links and API links are recorded per method, so a chain can be built from any contract method without new scanning. | The data the model already holds. | Phase 02 |
| <a id="h-4"></a>H-4 | Only the consumers are highlighted; the components the clicked one calls are not ([DD-6](../delegated-decisions.md#dd-6)). | The Architect in the review round. | Phase 04 |
| <a id="h-5"></a>H-5 | The pane's search matches method names and opens the component that has the match; a component's method list can be collapsed. | Acceptance scenarios. | Phase 04 |
| <a id="h-6"></a>H-6 | Methods of the same name in one component (overloads) share one chain, as calls do today. | How methods are keyed in the model. | Phase 02 (facts), Phase 04 (acceptance) |

<a id="open-items"></a>
## Open Questions

| # | Question | Settles in |
|---|---|---|
| <a id="o-1"></a>O-1 | How is the pane built today, and which data does it read? ([H-1](#h-1)) | Phase 02 |
| <a id="o-2"></a>O-2 | How does a click on a box work today, and which data says who calls a component? ([H-2](#h-2), [H-3](#h-3)) | Phase 02 |
| <a id="o-3"></a>O-3 | How are the chains of every contract method keyed in `components.json`, so that existing readers keep their meaning? ([DD-4](../delegated-decisions.md#dd-4)) — binding | Phase 03 |
| <a id="o-4"></a>O-4 | The observable done-when: search, collapse, what a click on a method and on a box marks, and overloads ([H-4](#h-4), [H-5](#h-5), [H-6](#h-6)). | Phase 04 |

None of these blocks Phase 02: the area is settled ([DD-2](../delegated-decisions.md#dd-2)).

<a id="interview"></a>
## Interview

**Round 1** — the frontier: every question below depends only on the brief.

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 01/1 | Is the kind of this request a feature, as stated at session start? | — | feature | delegate: feature — basis: log.md 07:19 (Work kind "feature") — [DD-1](../delegated-decisions.md#dd-1) |
| 01/2 | Does the request concern the view of the components layer (`arch-ontology-components`), plus the trace data that option B adds to `components.json`? | — | yes | delegate: yes — basis: log.md 07:18 ("the left navigation pane", "option B") — [DD-2](../delegated-decisions.md#dd-2) |
| 01/3 | Does the pane list the service contract methods of every component, in every role? | — | yes | delegate: yes — basis: log.md 07:18 ("list the service contracts of every component") — [DD-3](../delegated-decisions.md#dd-3) |
| 01/4 | Can every contract method be traced, from a chain recorded in `components.json` (option B)? | — | binding (B-1, B-6) — record as ADR: yes, as an additive change | delegate: yes — basis: log.md 07:18 ("option B"); `2026-12-13.additive_components_format` — [DD-4](../delegated-decisions.md#dd-4) — binding, carried to Phase 03 |
| 01/5 | Does "drop the Operations section" apply to the pane only, so operations stay in `components.json` and the Markdown pages? | — | yes | delegate: yes — basis: log.md 07:18 ("drop the Operations section"); `2026-12-13.additive_components_format` — [DD-5](../delegated-decisions.md#dd-5) |
| 01/6 | Does a click on a component box highlight the components that consume it, with the connecting edges? | — | yes — consumers only | delegate: yes, consumers only — basis: log.md 07:18 ("highlights the components relating to it, consuming it") — [DD-6](../delegated-decisions.md#dd-6) — MATERIAL — unconfirmed |

**Round 2** — freed by the answer to 01/6.

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 01/7 | Are the consumers the direct callers, not every component upstream? | 01/6 | yes — direct callers | delegate: direct callers — basis: log.md 07:18 ("consuming it") — [DD-7](../delegated-decisions.md#dd-7) — MATERIAL — unconfirmed |
| 01/8 | Does the highlighting apply to a component of every role, with no role name in the view? | 01/6 | yes | delegate: yes — basis: log.md 07:18 ("let's say an ENGINE"); `2026-12-13.taxonomy_pluggable` — [DD-8](../delegated-decisions.md#dd-8) |

Questions about the code (how the pane and a click work today, how methods are keyed) are
marked for Phase 02 and left out: [O-1](#o-1), [O-2](#o-2).

<a id="binding-decisions"></a>
## Binding decisions for Phase 03

| DD | Subject | Tests that hold |
|---|---|---|
| [DD-4](../delegated-decisions.md#dd-4) | [DD-4 \| Every contract method can be traced, from a chain recorded in components.json] | B-1 — later readers of `components.json` rely on a chain per contract method; B-6 — extends the format that `2026-12-13.additive_components_format` governs |

<a id="outcome"></a>
## Outcome

The request is a feature of the `arch-ontology-components` view: the left pane lists every
component's service contract by role and drops its Operations section, every contract method is
traceable from a chain that `components.json` records additively (option B), and a click on a
component box highlights its direct consumers. How the chains are keyed is open for Phase 03;
the exact done-when for Phase 04.
