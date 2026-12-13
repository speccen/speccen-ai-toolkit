---
type: Phase
phase: "01 — Feature Analysis"
status: COMPLETE
description: A new arch-ontology skill maps a .NET / EF Core codebase by a pluggable component taxonomy — operations, call chains and links to tables and external APIs — as the middle layer between data store and business ontology
---

<a id="phase-top"></a>
# code layer of the system ontology — Feature Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| none | — | `.speccen/extensions/` does not exist |

<a id="feature-description"></a>
## Request Description

### Request Summary

**Kind:** feature ([01/1](#interview)).

A new skill in the `arch-ontology-*` family writes the **code layer** of the system ontology for a
.NET codebase that uses EF Core. It classifies the code's components by a **component taxonomy**,
records each business **operation** and the call chain it runs, and links the data-access end of
that chain to the **tables** of the data-store ontology (`schema.json`) and to the **external APIs**
it calls. Every link carries its evidence (`file:line`) and a **provenance** label: `declared`,
`inferred` or `certified`.

The taxonomy is pluggable. The Architect's line of thinking is Löwy's IDesign layering — Managers
for business capabilities and operations, Engines that execute the work, ResourceAccess components
that find and retrieve stored data and call external APIs — but it is "not the only taxonomy
supported".

The layer is the middle ground between the data-store ontology (done) and a later business
capability/operations ontology, which "will be inferred from code and docs and then certified".

**Done when:** open — Phase 04.

### Domain Context

The system ontology (`.speccen/architecture/ontology/`) holds declared facts about a system, layer
by layer. Today it has one layer: the data stores. The Architect's goal is "a consolidated view on
business flows and insights to answer business questions". A business capability cannot be tied
to data without knowing which code realises it and which data that code touches; this layer
supplies that link, so the business layer can be built on facts rather than name guesses.

### Scope

**In scope**
- .NET (C#) codebases with EF Core as the data-access technology ("start with .NET and EF Core").
- A component taxonomy given as data, with the IDesign roles as the first example.
- Components classified by role; their operations (the public entry points of the
  operation-owning role); the calls between components; data access through EF Core down to
  entity and table; calls to external APIs.
- A join to the data-store ontology where it exists for the same database.
- Provenance on every link (`declared` / `inferred` / `certified`) and a way for the Architect
  to certify.
- Plain, self-describing files under `.speccen/architecture/ontology/`, like the data-store layer.

**Out of scope**
- The business capability/operations layer — its own bundle ([01/4](#interview)).
- Other stacks and data-access technologies (Java, Node, Dapper, raw ADO.NET SQL) — later.
- Running, building or tracing the target code; reading table data.
- Changing the data-store layer, `arch-data-probe` or the Ossie export.

**Unclear** — see [Open Questions](#open-items).

### Key Concepts & Terminology

| Term | As used here |
|---|---|
| code layer | The ontology layer between the data stores and the business layer: components, operations, calls and data links |
| component taxonomy | The set of roles code components play and the calls allowed between them; pluggable |
| IDesign (Löwy) | The example taxonomy: Manager (business capabilities and operations), Engine (executes the work), ResourceAccess (stored data and external APIs), Resource (the store or API itself) |
| operation | A business operation: a public entry point of a component whose role owns operations (a Manager's public method in IDesign) |
| call chain | The calls an operation runs through components, down to data access |
| data link | ResourceAccess → EF Core entity (`DbSet<T>`) → table, joined to `schema.json` |
| external API | A remote service a component calls (for example through `HttpClient`) |
| provenance | `declared` (read from code, with `file:line`), `inferred` (derived by rule or name), `certified` (confirmed by the Architect) |
| inferred and certified | The Architect's chosen way to build the business layer: inferred from code and docs, then certified |

<a id="hypotheses"></a>
## Working Hypotheses

| # | Hypothesis | Confirms / refutes | Settles in |
|---|---|---|---|
| H-1 | Facts are extracted by a standard-library script from the C# source (no build), and the agent classifies and fills gaps — as `arch-data-probe` reads code today. | What the existing arch skills do with code; whether a Roslyn-based tool would need the .NET SDK (a new dependency) | Phase 02 (facts), Phase 03 (choice) |
| H-2 | A taxonomy is a data file: roles, how a class is recognised (name suffix, namespace, folder, base type or interface), which role owns operations, which calls are allowed; IDesign ships as the default example. | The Architect's "not the only taxonomy supported" | Phase 03 |
| H-3 | Output goes to `.speccen/architecture/ontology/code/<solution_snake_case>/`: a summary, one page per component, a JSON document for scripts, listed in the ontology `index.md`. | The data-store layer's layout | Phase 02 / 03 |
| H-4 | Entity → table follows EF Core's mapping: `ToTable`, `[Table]`, then the `DbSet` / type-name convention; a convention-only mapping is `inferred`, an explicit one `declared`. | EF Core mapping rules; what `schema.json` holds to join on | Phase 03 |
| H-5 | An operation is a public method of a component whose role owns operations (an interface method where one exists). | The taxonomy file (H-2) | Phase 03 |
| H-6 | `certified` is recorded in a separate file the Architect edits, which a regeneration keeps and re-applies. | The "regenerated, never edited" rule of the ontology | Phase 03 |
| H-7 | The tests use an invented sample .NET solution in the repository, like the `harbour_events` sample, and no .NET SDK. | Phase 02 test conventions | Phase 03 / 04 |

<a id="open-items"></a>
## Open Questions

| # | Question | Settles in |
|---|---|---|
| O-1 | `[O-1 \| How are the C# facts extracted — a stdlib script, the agent, Roslyn — without a new dependency?]` | Phase 02 (facts), Phase 03 |
| O-2 | `[O-2 \| What is the taxonomy file's format, and how is a component recognised?]` | Phase 03 |
| O-3 | `[O-3 \| Where and in which files is the layer written?]` | Phase 03 |
| O-4 | `[O-4 \| How are entities mapped to tables and joined to schema.json?]` | Phase 03 |
| O-5 | `[O-5 \| How does the Architect certify a link, and how does certification survive a regeneration?]` | Phase 03 |
| O-6 | `[O-6 \| What sample codebase do the tests use?]` | Phase 03 / 04 |
| O-7 | `[O-7 \| How are external API calls recognised (HttpClient, typed clients, SDKs)?]` | Phase 03 |
| O-8 | `[O-8 \| What is "done"?]` | Phase 04 |

None blocks Phase 02.

<a id="interview"></a>
## Interview

**Round 1**

| # | question | depends on | proposed | answer |
|---|---|---|---|---|
| 01/1 | Is this a feature — a new skill? | — | feature | delegate: feature — basis: session-start answer "feature"; a new skill is a new capability — [DD-1](../delegated-decisions.md#dd-1) |
| 01/2 | Is the taxonomy pluggable, with IDesign as the default example and never hard-wired? | — | binding (B-1) — record as ADR: yes | delegate: yes — basis: log.md "inspired by Löwy, but not the only taxonomy supported ofcourse" — [DD-2](../delegated-decisions.md#dd-2) |
| 01/3 | Is .NET with EF Core the only stack in this bundle? | — | yes | delegate: yes — basis: log.md "start with .NET and EF Core" — [DD-3](../delegated-decisions.md#dd-3) |
| 01/4 | Is the business capability layer out of this bundle? | — | yes | delegate: yes — basis: carried proposal ("the business layer follows as its own bundle"), answered "inferred and certified; start with .NET and EF Core" — [DD-4](../delegated-decisions.md#dd-4) |
| 01/5 | Is the skill read-only and static — it never builds or runs the target code? | — | yes | delegate: yes — basis: the arch-ontology convention (data-store rule 4 "Read-only"; governing Invariant 15) — [DD-5](../delegated-decisions.md#dd-5) |
| 01/6 | Does every link carry `file:line` evidence and a provenance label `declared` / `inferred` / `certified`? | — | binding (B-1) — record as ADR: yes | delegate: yes — basis: carried proposal, answered "inferred and certified" — [DD-6](../delegated-decisions.md#dd-6) |

**Round 2**

| # | question | depends on | proposed | answer |
|---|---|---|---|---|
| 01/7 | How are C# facts extracted? | 01/5 | stdlib script + agent | hypothesis: H-1 — settles in Phase 03 (facts in Phase 02) |
| 01/8 | Taxonomy format? | 01/2 | data file | hypothesis: H-2 — settles in Phase 03 |
| 01/9 | Certification? | 01/6 | separate certification file | hypothesis: H-6 — settles in Phase 03 |

<a id="binding-decisions"></a>
## Binding decisions for Phase 03

| DD | Subject | Tests that hold |
|---|---|---|
| DD-2 | `[DD-2 \| The component taxonomy is pluggable; IDesign is the default example, never hard-wired]` | B-1 — later layers and skills must not assume one taxonomy |
| DD-6 | `[DD-6 \| Every link carries file:line evidence and a declared / inferred / certified label]` | B-1 — the business layer and later layers must keep the same provenance model |

<a id="outcome"></a>
## Outcome

The request is a feature: a new read-only arch-ontology skill that maps a .NET / EF Core
codebase by a pluggable component taxonomy into operations, call chains and links to tables and
external APIs, each with evidence and provenance. Extraction method, taxonomy format, layout,
entity mapping, certification and the test sample are hypotheses for Phases 02 and 03.
