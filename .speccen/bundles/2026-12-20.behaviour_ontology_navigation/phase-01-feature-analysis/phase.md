---
type: Phase
phase: "01 — Feature Analysis"
status: COMPLETE
description: Make the behaviour ontology readable and navigable for a person — cross-layer links, domain anchors, state changes on steps, a readable view — with the rule records unchanged
---

<a id="phase-top"></a>
# behaviour-ontology-navigation — Feature Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| — | — | No extensions for this phase |

<a id="feature-description"></a>
## Request Description

### Request Summary

**Kind:** refactoring — provisional. The Architect chose it at session start (log.md 09:04).
Phase 03 confirms it ([DD-1](../decisions.md#dd-1)).

The Architect, before this bundle: "the generated HTML for the behaviour ontology is lacking
human readability, links to the other ontology parts, eg. from the biz operations mentioned to
components ontology, and even to the components domain, cause a behaviour is triggered by domain
state changes anyway; analyze and report to me;" and "a human should be able to navigate around".
The analysis report ([files/analysis-report.md](../files/analysis-report.md)) found three
problems and recommended one bundle with four parts. On "continue the work" (log.md 09:03), this
bundle carries out that recommendation.

The request has four parts:

| Part | What changes |
|---|---|
| 1 — domain anchors | The domain view gets one anchor per entity, lifecycle and rule, so other views can link to them. Domain rules link back to the operations they name. |
| 2 — link scheme | The behaviour view and the operation pages link out: operations to the components view (`#o=`), components (`#c=`), models (`#m=`), tables to the data-store view (`#t=`), domain rules to the new domain anchors. Rule badges link to rule rows, and rule rows link back to operations. |
| 3 — state changes on steps | Each step that performs a domain transition or raises a reaction shows the state change (for example "sets `Booking.StatusCode` → `cancelled`"). The facts come from the domain layer's transition and reaction rules, joined to the step by method. |
| 4 — readability | The business sentence first, then one short line per rule; human labels with the id in a tooltip; a colour and a legend per kind; `file:line` folded; rejects shown at the operation's entry; database defaults grouped; invariants and constraints in play shown in the view; a search box. |

Design choice from the report: the behaviour view links to the components view's `#o=` trace and
does not draw its own chain diagram ([DD-2](../decisions.md#dd-2)).

What must stay the same ([DD-1](../decisions.md#dd-1)): the integration rules themselves — ids,
kinds, conditions, enforcement points, provenance, links, in-play sets — and the existing keys of
`behaviour.json` and `domain.json`. What the scanners extract does not change.

**Done when:** open, settled in Phase 04. Proposed: from the behaviour view of the
`harbour_events` sample, a person reaches every operation, component, model, table and domain
rule it names in one click, in the view of its own layer, and comes back the same way. Every
step that changes a state says so. The operations that only change a state
(`BookingManager.Cancel`, `EventManager.Publish`) get an explanation that says what changes. The
rule records are byte-identical before and after, apart from additive keys.

### Domain Context

The domain is speccen's system ontology (`.speccen/architecture/ontology/`): four layers — data
stores, components, domain, behaviour — each written by its `arch-ontology-*` skill as pages for
agents, a source `.json` for scripts and a `view.html` for people. The layers were built one at a
time, so each view stands alone. The agent-facing pages already link across layers in part; the
human views do not.

The problem: a person who opens the behaviour view cannot follow an operation to its components,
its tables or the domain rules that drive it. State changes, which trigger much of the behaviour
("a behaviour is triggered by domain state changes anyway"), are hardly visible. The text is
written for agents: machine ids as labels, `file:line` on every step, one long explanation
paragraph.

The improvement: the four views work as one navigable whole for a person, and the behaviour view
reads as an explanation of the business behaviour.

### Scope

**In scope:**

- the behaviour view (`render_behaviour_view.py`) and the operation pages and summary
  (`behaviour_model.py` page functions);
- the domain view (`arch-ontology-components-domain` view renderer) — anchors and back-links;
- the join of domain transition and reaction rules onto behaviour steps, additive in
  `behaviour.json` ([DD-4](../decisions.md#dd-4));
- the components and data-store views only as far as needed to accept a deep link from another
  page, and for back-links from the components view to behaviour, if Phase 03 decides it (O-6);
- the regenerated samples and their tests.

**Out of scope:**

- any change to what a scanner extracts, to a rule id, or to the shared rule model
  (`2026-12-19.fixed_rule_kinds_additive`);
- an own chain diagram in the behaviour view ([DD-2](../decisions.md#dd-2));
- the business capability layer;
- configuration values (`2026-12-13.configuration_values_never_recorded`).

**Unclear:** see [Open Questions](#open-items).

### Key Concepts & Terminology

| Term | Meaning, as used here |
|---|---|
| view | The single-page `view.html` of a layer, for people. |
| page | A Markdown page of a layer (`operations/<op>.md`, `entities/<e>.md`, …), for agents first. |
| deep link | A URL with a hash that opens a view on one element: `#o=<Component.Operation>`, `#c=<Component>`, `#m=<Model>` (components), `#t=<schema.table>` (data store). |
| anchor | A stable id inside a view or page that a deep link points at. |
| navigate around | The Architect's goal: a person moves from any element to the related elements of other layers, and back. |
| state change | A domain transition (a method sets a state property to a value) or a reaction (a state change raises an event that a handler takes). Recorded by the domain layer. |
| step | One entry of an operation's call chain in `behaviour.json`: a component call, an own method, an exit or an event. |
| in play | The domain rules, checks and keys an operation's chain reaches (`2026-12-20.rules_in_play`). |
| database default | A domain side-effect rule whose value the database sets (a default or a generated column). |

<a id="hypotheses"></a>
## Working Hypotheses

| # | Hypothesis | Confirms or refutes it | Phase |
|---|---|---|---|
| H-1 | All views sit in one fixed tree (`ontology/<layer>/<name>/view.html`), so relative links between them work without configuration. | Phase 02 reads the layer layouts and `ontology_index.py`. | 02 |
| H-2 | The components view and the data-store view read their hash on load, so a link from another page opens the element. | Phase 02 reads `viewer/app.js` and the data-store view script. | 02 |
| H-3 | Domain transition and reaction rules name the method they are enforced in, in a form that matches a behaviour step's `to` or own `method`. | Phase 02 reads `domain.json` of the sample and `behaviour_model.py`. | 02 |
| H-4 | The behaviour model knows the data store and the codebase names it needs to build the link targets. | Phase 02 reads the `behaviour.json` keys (`data_store`, `codebase`). | 02 |
| H-5 | The domain view can emit anchors per entity, lifecycle and rule from `domain.json` alone, with no change to the domain model. | Phase 02 reads the domain view renderer. | 02 |
| H-6 | A database default can be told apart from other side effects by a field of the rule record. | Phase 02 reads the side-effect records in `domain.json`. | 02 |
| H-7 | Parts 1–4 change only rendering and add keys; no existing key of `behaviour.json` or `domain.json` changes. | Phase 02 checks each part against the model code; Phase 04 plans a safety net over the rule records. | 02 / 04 |

<a id="open-items"></a>
## Open Questions

| # | Question | Phase |
|---|---|---|
| O-1 | [O-1 \| Which data store and codebase view does each link target, and where does the model hold their names?] (H-1, H-4) | 02 |
| O-2 | [O-2 \| What does a link show when the target layer is not generated?] For example, a behaviour layer without a domain layer. | 03 |
| O-3 | [O-3 \| What is the anchor form for a domain element whose id holds `:`, `#`, `>` or `@`?] | 03 |
| O-4 | [O-4 \| What does the search box search: operations only, or also components, rules and tables?] | 04 |
| O-5 | [O-5 \| What exactly does done mean?] The acceptance scenarios and the sample checks. | 04 |
| O-6 | [O-6 \| Do the components and data-store views get back-links to the behaviour view?] | 03 |
| O-7 | [O-7 \| Does the kind stay refactoring, given that part 3 adds facts to the steps?] ([DD-1](../decisions.md#dd-1)) | 03 |

None of them blocks Phase 02: the area (the four ontology views and the behaviour pages) is
settled.

<a id="binding-decisions-for-phase-03"></a>
## Binding decisions for Phase 03

| DD | Subject | Tests that hold |
|---|---|---|
| [DD-2](../decisions.md#dd-2) | [DD-2 \| The behaviour view links to the components view's `#o=` trace and draws no chain diagram of its own] | B-1 — sets that a layer's view links to the layer that owns a fact instead of drawing it again; later views follow it |
| [DD-3](../decisions.md#dd-3) | [DD-3 \| The ontology views link to each other by relative path and deep-link hash, and every view accepts a deep link on load] | B-1 — every later layer view must accept and emit these links |
| [DD-4](../decisions.md#dd-4) | [DD-4 \| State changes on a step come from the domain layer's transition and reaction rules, joined by method, with no new scanning] | B-1 — sets how the behaviour layer reads domain facts; B-6 — extends `2026-12-20.integration_rules_link_domain_rules_by_id` |

<a id="interview"></a>
## Interview

The Architect's two prompts and the analysis report settle the problem, the intended outcome and
most of the scope. The Architect chose the kind at session start. Done when stays open for
Phase 04. Facts in the code are recorded as hypotheses for Phase 02 and are not asked. The
delegate answered these questions under delegation (autonomous).

**Round 1**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 01/1 | Is this a refactoring in which the rule records stay the same (ids, kinds, conditions, enforcement points, provenance, links, in-play sets, existing `.json` keys), and only rendering changes and keys are added? | — | yes, provisional; Phase 03 confirms the kind, because part 3 adds facts to steps (O-7) | delegate: as proposed — basis: session start answer "refactoring" (log.md 09:04); the report's parts 1–4 change views and pages — [DD-1](../decisions.md#dd-1) |
| 01/2 | Does the behaviour view link to the components view's `#o=` trace instead of drawing a chain diagram of its own? | — | binding (B-1) — record as ADR: yes, link; one source per fact | delegate: as proposed — basis: the report's recommendation ("Linking keeps one source and is my recommendation"); the request text given to `/speccen:start` (log.md 09:03); not confirmed in the Architect's own words — [DD-2](../decisions.md#dd-2) |
| 01/3 | Do the views link to each other by relative path in the ontology tree plus a deep-link hash, and does every view open the element named in its hash on load? | — | binding (B-1) — record as ADR: yes | delegate: as proposed — basis: "a human should be able to navigate around"; the deep links the components view already accepts (`#c=`, `#o=`, `#m=`) — [DD-3](../decisions.md#dd-3) |
| 01/4 | Do the state changes on a step come from the domain layer's transition and reaction rules, joined to the step by method, with no new scanning? | — | binding (B-1, B-6) — record as ADR: yes; without a domain layer, steps show no state change and the summary says so | delegate: as proposed — basis: "cause a behaviour is triggered by domain state changes anyway"; standing decision `2026-12-20.integration_rules_link_domain_rules_by_id`; report § 2 — [DD-4](../decisions.md#dd-4) |
| 01/5 | Are the Markdown operation pages and summary in scope too, not only `view.html`? | — | yes: the report found link gaps in both; agents and people read the same facts | delegate: as proposed — basis: the Architect's "links to the other ontology parts"; report § 1 last paragraph — [DD-5](../decisions.md#dd-5) |

<a id="outcome"></a>
## Outcome

The request is a provisional refactoring of how the behaviour ontology is shown: cross-layer links,
anchors in the domain view, state changes on steps, and a readable view, with the rule records
unchanged. Phase 02 starts from seven hypotheses about the view tree, deep links on load, the
method join, the model's names, domain anchors, database defaults and the unchanged keys. Three
binding decisions (DD-2, DD-3, DD-4) are carried to Phase 03.
