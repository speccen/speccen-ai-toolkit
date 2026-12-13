---
type: Phase
phase: "06 — Close-out"
status: COMPLETE
description: Review round done (nine ADRs decided, DD-1 – DD-30 adopted), O-12 fixed, three audience seeds written; graduation decided: 9 decisions, 2 lessons promoted
---

<a id="phase-top"></a>
# code layer of the system ontology — Close-out

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| none | — | `.speccen/extensions/` does not exist |

<a id="interview"></a>
## Interview — the review round

The Architect answered the whole round with "accept" (13:17), which also answers the closing question
"Record these decisions into their ADRs?" put in the same message. DD-11 (the Architect renamed the
skill) and DD-24 ("Exchanged + reachable") were already the Architect's and were not asked again.
No graduation candidate was pending.

**Binding placeholder ADRs**

| # | question | depends on | proposed | answer |
|---|---|---|---|---|
| 06/1 | [ADR taxonomy_pluggable \| Is the component taxonomy an input, with IDesign as the default and never hard-wired?] | DD-2 | binding (B-1) — record as ADR: yes; the taxonomy is an input file, and IDesign is the default example | Architect: "accept" — ADR DECIDED |
| 06/2 | [ADR provenance_on_every_link \| Does every role and link carry file:line and declared / inferred / certified?] | DD-6 | binding (B-1) — record as ADR: yes, as built | Architect: "accept" — ADR DECIDED |
| 06/3 | [ADR code_layer_stdlib_scanner \| Does a standard-library text scanner read the C#, with the agent classifying only what no rule matches?] | DD-7 | binding (B-4) — record as ADR: yes; stdlib scanner, no build; agent proposals go in `classification.json` as `inferred`; Roslyn stays an option for later | Architect: "accept" — ADR DECIDED |
| 06/4 | [ADR layer_aware_ontology_index \| Does a shared skills/arch/ontology_index.py build the index from every layer?] | DD-8 | binding (B-1, B-6) — record as ADR: yes, as built; sections Data stores and Components; every layer is loaded by path | Architect: "accept" — ADR DECIDED |
| 06/5 | [ADR store_line_counts_every_layer \| Does the store's System ontology line count every layer?] | DD-9 | binding (B-6) — record as ADR: yes; `— N data stores, M codebases`, with a zero part left out | Architect: "accept" — ADR DECIDED |
| 06/6 | [ADR configuration_values_never_recorded \| Are configuration values never recorded, only key names, with a leak check that writes nothing on a hit?] | DD-10 | binding (B-3) — record as ADR: yes, as built, including the `Database` / `Initial Catalog` exception | Architect: "accept" — ADR DECIDED |
| 06/7 | [ADR taxonomy_file_format \| Is the taxonomy a JSON file with ordered roles, rules and may_call, plus optional model_roles?] | DD-12 | binding (B-1) — record as ADR: yes, as built, including `model_roles` | Architect: "accept" — ADR DECIDED |
| 06/8 | [ADR certification_file \| Does the person certify link ids in certified.json, which the skill never writes and re-applies on every run?] | DD-15 | binding (B-4) — record as ADR: yes; ids `call:`, `data:`, `api:`, `model:`, `role:`; stale ids are reported | Architect: "accept" — ADR DECIDED |
| 06/9 | [ADR code_layer_layout \| Is the layer written to ontology/components/<codebase>/?] | DD-16 | binding (B-1) — record as ADR: yes, as built; `components.json` (format `speccen.ontology.components/1`), `summary.md`, `components/`, `models/`, `view.html`, `certified.json`, `classification.json` | Architect: "accept" — ADR DECIDED |

**Decisions recorded as local that are binding**

| # | question | depends on | proposed | answer |
|---|---|---|---|---|
| 06/10 | [DD-23 \| Does the agent record its role proposals in classification.json, which the next run applies as inferred?] | 06/8 | adopt as ADR (into `certification_file`, as the files that survive regeneration) | Architect: "accept" — recorded into ADR certification_file |
| 06/11 | [DD-25 \| Are models classified by an optional model_roles list in the taxonomy file?] | 06/7 | adopt as ADR (into `taxonomy_file_format`, covered by 06/7) | Architect: "accept" — recorded into ADR taxonomy_file_format |
| 06/12 | [DD-29 \| Is each model written to models/<Name>.md, counted in components.json, the summary and the index?] | 06/9 | adopt as ADR (into `code_layer_layout`, covered by 06/9) | Architect: "accept" — recorded into ADR code_layer_layout |

**Other delegated decisions**

| # | question | depends on | proposed | answer |
|---|---|---|---|---|
| 06/13 | [DD-1 \| Was the request handled as a feature?] | — | adopt | Architect: "accept" — ADOPTED |
| 06/14 | [DD-3 \| Is this bundle limited to .NET and EF Core?] | — | adopt | Architect: "accept" — ADOPTED |
| 06/15 | [DD-4 \| Is the business layer a later bundle?] | — | adopt | Architect: "accept" — ADOPTED |
| 06/16 | [DD-5 \| Is the skill read-only and static?] | — | adopt | Architect: "accept" — ADOPTED |
| 06/17 | [DD-13 \| Does an entity's table come from EF Core's own mapping, with the convention marked inferred?] | — | adopt | Architect: "accept" — ADOPTED |
| 06/18 | [DD-14 \| Do external APIs come from HttpClient registrations and use?] | — | adopt | Architect: "accept" — ADOPTED |
| 06/19 | [DD-17 \| Is the sample an invented codebase joined to harbour_events?] | — | adopt | Architect: "accept" — ADOPTED |
| 06/20 | [DD-18 \| Do call chains follow injected dependencies?] | — | adopt | Architect: "accept" — ADOPTED |
| 06/21 | [DD-19 \| Is the view a self-contained view.html, like the data-store view?] | — | adopt | Architect: "accept" — ADOPTED |
| 06/22 | [DD-20 \| Does the shared index module live at skills/arch/ontology_index.py, loaded by path?] | — | adopt | Architect: "accept" — ADOPTED |
| 06/23 | [DD-21 \| Is the code split into scanner, model, CLI and view scripts?] | — | adopt | Architect: "accept" — ADOPTED |
| 06/24 | [DD-22 \| Do the tests use a small fixture for edge cases and the sample end to end?] | — | adopt | Architect: "accept" — ADOPTED |
| 06/25 | [DD-26 \| Does a model record properties, attributes with their arguments as written, defaults, enum members and XML summaries?] | — | adopt | Architect: "accept" — ADOPTED |
| 06/26 | [DD-27 \| Is a model linked to an entity by AutoMapper (declared) or by name plus overlap (inferred), and a property to a column by [Column] (declared) or by name (inferred)?] | — | adopt | Architect: "accept" — ADOPTED |
| 06/27 | [DD-28 \| Do operations and calls list the models they take and return?] | — | adopt | Architect: "accept" — ADOPTED |
| 06/28 | [DD-30 \| Does the view show models in the sidebar and a details panel, not as a column?] | — | adopt | Architect: "accept" — ADOPTED |

<a id="documentation"></a>
## Documentation

- Checklist: all 56 items of the Implementation Plan (incl. amendment 1) ticked; none skipped.
- Audience seeds: [technical](./doc-technical.md), [business](./doc-business.md), [executive](./doc-executive.md).
- Binding decisions: 12 · ADRs: 9 (decided 9, pending 0) — DD-23, DD-25 and DD-29 are recorded inside three of the nine ADRs.
- Test register: `test_register.py sync --write --final` → ok; copied to the feature node.
- Specification: copied to the feature node.

<a id="graduation-proposal"></a>
## Graduation Proposal

Decided — the Architect, 13:25: "accept" (every candidate promoted as proposed). No
bundle ADR overrides a project-level decision, so nothing graduates by necessity.

| # | Candidate | Evidence | Proposed |
|---|---|---|---|
| 06/29 | [ADR taxonomy_pluggable \| promote to `.speccen/decisions/`?] | decided ADR, binding (B-1): it binds later layers and skills | promote |
| 06/30 | [ADR provenance_on_every_link \| promote to `.speccen/decisions/`?] | decided ADR, binding (B-1): it binds later layers and skills | promote |
| 06/31 | [ADR code_layer_stdlib_scanner \| promote to `.speccen/decisions/`?] | decided ADR, binding (B-4): it binds later layers and skills | promote |
| 06/32 | [ADR layer_aware_ontology_index \| promote to `.speccen/decisions/`?] | decided ADR, binding (B-1, B-6): it binds later layers and skills | promote |
| 06/33 | [ADR store_line_counts_every_layer \| promote to `.speccen/decisions/`?] | decided ADR, binding (B-6): it binds later layers and skills | promote |
| 06/34 | [ADR configuration_values_never_recorded \| promote to `.speccen/decisions/`?] | decided ADR, binding (B-3): it binds later layers and skills | promote |
| 06/35 | [ADR taxonomy_file_format \| promote to `.speccen/decisions/`?] | decided ADR, binding (B-1): it binds later layers and skills | promote |
| 06/36 | [ADR certification_file \| promote to `.speccen/decisions/`?] | decided ADR, binding (B-4): it binds later layers and skills | promote |
| 06/37 | [ADR code_layer_layout \| promote to `.speccen/decisions/`?] | decided ADR, binding (B-1): it binds later layers and skills | promote |
| 06/38 | [lesson \| A realistic sample built with the skill's own code finds defects a fixture misses — build it early?] | Deviation 3: the sample found four defects with all fixture tests green | promote as lesson |
| 06/39 | [lesson \| Compare a decision's text with the build before you scribe it?] | Deviation 5: DD-29 said "namespace-qualified"; the code dropped the second model; found while recording the review | promote as lesson |

<a id="outcome"></a>
## Outcome

The components layer is in `main` (PR #49, version 26.1213.3); the review fix O-12 and this
close-out are on `chore/code-layer-review`.

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| O-12 | `[O-12 \| Models that share a short name]` — the decided layout (DD-29, in ADR `code_layer_layout`) says a model page is namespace-qualified when two models share a name; the build keys models by short name, so the second of two same-named types is dropped. Found while recording the review. | closed — fixed in Phase 05 ([Deviation 5](../phase-05-implementation/phase.md#deviations)), T-22 green at `851c50e` |
