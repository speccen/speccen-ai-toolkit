---
type: Phase
phase: "01 — Feature Analysis"
status: COMPLETE
description: A derived Apache Ossie semantic-model file per data store, written next to schema.json, which stays the source of truth
---

<a id="phase-top"></a>
# ossie export for data store ontology — Feature Analysis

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

**Kind:** feature (session start guessed `refactoring`; settled in [01/1](#interview)).

The `arch-ontology-data-store` skill writes, for each data store, a `schema.json` (format
`speccen.ontology.data-store/1`) and files derived from it. The request adds one more derived
file: the same data store expressed as an **Apache Ossie semantic model** ("the ossie export").
`schema.json` is not replaced and does not change; the Ossie file is a projection of it, as the
markdown pages and `view.html` are.

The request came out of the Architect's question "should the custom schema.json be replaced with
an apache ossie model?". The answer given in the session, which the Architect then took up with
"add the ossie export via the speccen workflow", was: keep `schema.json` as the source of truth,
and add a deterministic Ossie export derived from it — one dataset per table, fields with their
logical data type, primary and unique keys, relationships only from declared foreign keys,
descriptions from the catalog, no metrics, nothing inferred.

**Done when:** open — Phase 04.

### Domain Context

The system ontology (`.speccen/architecture/ontology/`) is layered. Its first layer, the data
store, records only what the catalog declares. The Architect stated that it "will later be
complemented with a business capability/operations ontology" leading to "a consololidated view
on business flows and insights to answer business questions".

Apache Ossie is an open standard for exchanging semantic models (datasets, fields,
relationships, metrics; a separate ontology layer with mapping documents). An Ossie export makes
the data-store layer readable by Ossie-aware tools (for example NVIDIA Auto Ontology, which the
Architect asked to be analysed) and prepares the later layers, which can map business concepts
onto an Ossie semantic model.

### Scope

**In scope**
- A deterministic Ossie semantic-model document per data store, derived only from `schema.json`.
- Both engines the skill supports (SQL Server, PostgreSQL), since both produce `schema.json`.
- The skill's documentation of its output, and whatever lists the data store's files.

**Out of scope**
- Replacing or changing `schema.json` or its format ([01/2](#interview)).
- Metrics, business meaning, guessed relationships, groupings ([01/3](#interview)).
- `arch-data-probe` and the viewer ([01/4](#interview)).
- An Ossie *ontology* or mapping document — that belongs to the later business layer.
- Importing Ossie documents.

**Unclear** — see [Open Questions](#open-items).

### Key Concepts & Terminology

| Term | As used here |
|---|---|
| ossie export | The derived Apache Ossie semantic-model file written for a data store |
| Apache Ossie | The open semantic-model interchange standard (`apache/ossie`); core spec: `name`, `datasets`, `relationships`, `metrics` at the root |
| dataset / field / relationship | Ossie's names for a table or view, a column, and a join between datasets |
| `schema.json` | The data-store layer's source of truth, format `speccen.ontology.data-store/1` |
| data store ontology | The first layer of the system ontology, written by `arch-ontology-data-store` |
| business capability/operations ontology | The later layer the Architect announced; not part of this request |
| declared | Stated by the database catalog (a constraint, a key, a comment) — the only source of the data-store layer |

<a id="hypotheses"></a>
## Working Hypotheses

| # | Hypothesis | Confirms / refutes | Settles in |
|---|---|---|---|
| H-1 | The export targets the current Ossie core spec, `0.3.0.dev0` (the only shape with a flat root; `0.1.1` used a `semantic_model` wrapper). The spec says it is mutable. | The spec text and its JSON schema; how the export copes with a breaking change | Phase 03 |
| H-2 | The document is YAML, as Ossie examples and Auto Ontology's import use, written without adding a dependency. | The scripts' current dependencies; whether a JSON document is accepted equally | Phase 02 (dependencies), Phase 03 (choice) |
| H-3 | Views become datasets too (no keys, no relationships), as `schema.json` lists them. | What `schema.json` records for a view; the spec's rules for a dataset | Phase 03 |
| H-4 | A relationship is `OneToOne` when its foreign-key columns are also a declared unique key or the primary key, otherwise `ManyToOne`. | The spec's cardinality rules; what `schema.json` records about keys | Phase 03 |
| H-5 | The file is written next to `schema.json`, inside the same leak check, and listed wherever the data store's files are listed. | The current write path and file listings | Phase 02 |
| H-6 | Physical facts with no Ossie place (check constraints, indexes, FK actions, row estimates) are left out rather than carried in `nonportable_extensions`. | The spec's rule that core semantics never depend on extensions | Phase 03 |

<a id="open-items"></a>
## Open Questions

| # | Question | Settles in |
|---|---|---|
| O-1 | `[O-1 \| Which Ossie version and document format does the export write?]` — H-1, H-2 | Phase 03 |
| O-2 | `[O-2 \| How is the output proved valid Ossie — against the spec's JSON schema, and with which tool, without a new dependency?]` | Phase 03 / Phase 04 |
| O-3 | `[O-3 \| Which files list or describe the data store's output and must name the new file?]` — H-5 | Phase 02 |
| O-4 | `[O-4 \| Is the example under examples/data-store-ontology regenerated with the new file?]` | Phase 02 (facts), Phase 04 (plan) |
| O-5 | `[O-5 \| What is "done"?]` | Phase 04 |

None blocks Phase 02.

<a id="interview"></a>
## Interview

**Round 1**

| # | question | depends on | proposed | answer |
|---|---|---|---|---|
| 01/1 | Is this a feature (a new output), not a refactoring? | — | feature | delegate: feature — the request adds a file; nothing existing is restructured — basis: log.md "add the ossie export via the speccen workflow" — [DD-1](../delegated-decisions.md#dd-1) |
| 01/2 | Does `schema.json` stay the source of truth, with the Ossie file derived from it and never read back? | — | yes | delegate: yes — basis: the Architect asked to "add the ossie export" in reply to the recommendation to keep `schema.json` and derive the export; log.md — [DD-2](../delegated-decisions.md#dd-2) |
| 01/3 | Does the export hold only declared facts — no metrics, no inferred relationships or meaning? | — | yes | delegate: yes — basis: `arch-ontology-data-store` rule 5 "Facts only" (project convention) — [DD-3](../delegated-decisions.md#dd-3) |
| 01/4 | Are `arch-data-probe` and the viewer left unchanged? | 01/2 | yes | delegate: yes — basis: 01/2 (nothing reads the export); the Architect's words name only the export — [DD-4](../delegated-decisions.md#dd-4) |
| 01/5 | Are both engines (SQL Server, PostgreSQL) in scope? | 01/2 | yes | delegate: yes — basis: 01/2 — the export is built from `schema.json`, which both engines produce — [DD-5](../delegated-decisions.md#dd-5) |
| 01/6 | Which Ossie version and format? | — | `0.3.0.dev0`, YAML | hypothesis: H-1, H-2 — settles in Phase 03 |
| 01/7 | Are views exported as datasets? | — | yes | hypothesis: H-3 — settles in Phase 03 |
| 01/8 | How is cardinality set? | 01/3 | from declared keys | hypothesis: H-4 — settles in Phase 03 |

<a id="binding-decisions"></a>
## Binding decisions for Phase 03

| DD | Subject | Tests that hold |
|---|---|---|
| DD-2 | `[DD-2 \| schema.json stays the source of truth; the Ossie export is derived and never read back]` | B-1 — later ontology layers and scripts must read `schema.json`, not the export |

<a id="outcome"></a>
## Outcome

The request is a feature: a deterministic, facts-only Apache Ossie semantic-model file per data
store, derived from `schema.json`, which stays the source of truth. Version, format, view
handling, cardinality and validation are working hypotheses for Phases 02 and 03.
