---
type: Phase
phase: "03 — Compliance & Review"
status: COMPLETE
description: Open questions settled under delegation (DD-6 – DD-17); five binding placeholder ADRs wait for the review round; Definition of Ready met
---

<a id="phase-top"></a>
# ossie export for data store ontology — Compliance & Review

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="adrs"></a>
## ADRs in scope

| ADR | Tier | Status | Decision | Compliance |
|---|---|---|---|---|
| [2026-12-13.ossie_file_json_next_to_schema](../adrs/2026-12-13.ossie_file_json_next_to_schema.md#decision) | bundle | PENDING | Where is the Ossie export written, and in which document format? | pending decision |
| [2026-12-13.ossie_names](../adrs/2026-12-13.ossie_names.md#decision) | bundle | PENDING | How are Ossie dataset, field and relationship names formed? | pending decision |
| [2026-12-13.ossie_validation_without_dependency](../adrs/2026-12-13.ossie_validation_without_dependency.md#decision) | bundle | PENDING | How is the export proved valid Ossie without a new dependency? | pending decision |
| [2026-12-13.ossie_version_0_3_0_dev0](../adrs/2026-12-13.ossie_version_0_3_0_dev0.md#decision) | bundle | PENDING | Which Apache Ossie version does the export write? | pending decision |
| [2026-12-13.schema_json_stays_source](../adrs/2026-12-13.schema_json_stays_source.md#decision) | bundle | PENDING | Does schema.json stay the source of truth, with the Ossie export derived from it and never read back? | pending decision |

All five are binding placeholders (`reach: binding`): they hold the delegate's proposed answer,
do not block the gate, and go to the Architect in the review round. No standing (Tier-2) ADR in
`.speccen/decisions/` concerns the system ontology, the data-store skill or output formats (the
nine standing ADRs cover search units, the self-check, fix budgets and subjects).

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| none | — | `.speccen/extensions/` does not exist |

<a id="compliance"></a>
## Compliance Iterations

### Iteration 1 — 2026-12-13

- **Architect ADRs:** none in `adrs/` at entry; nothing to comply with.
- **Binding decisions from Phases 01–02:** DD-2 → binding placeholder
  [2026-12-13.schema_json_stays_source](../adrs/2026-12-13.schema_json_stays_source.md).
- **Open questions:** O-1, O-2, O-6 – O-10 and hypotheses H-1 – H-6 put through the interview
  below; all answered under delegation (DD-6 – DD-17). Four answers are binding and got
  placeholders in the same step.
- **Analysis updates:** none to Phases 01–02 — every answer is consistent with their findings.
- **Kind confirmed:** feature (DD-1).

<a id="domain"></a>
## Deepened understanding

The mapping, as the decisions settle it, for the fixture `ontology_fixture` (SQL Server):

| `schema.json` | Ossie |
|---|---|
| `dbo.Venue` (PK `VenueId`, unique `Code`) | dataset `dbo_Venue`, `source: ontology_fixture.dbo.Venue`, `primary_key: [VenueId]`, `unique_keys: [[Code]]` |
| `Venue.Name` of type `dbo.ShortName` (user-defined) | field `Name`, no `datatype` (DD-10) |
| `Venue.Price decimal(10,2)` | field `Price`, `datatype: Decimal` |
| `Booking.StartsAt datetimeoffset(0)` | field `StartsAt`, `datatype: DateTimeTz` |
| FK `Booking(VenueId, RoomNo)` → `Room(VenueId, RoomNo)` | relationship `sales_Booking_<fk name>`, `from: sales_Booking`, `to: dbo_Room`, `ManyToOne` (Booking's PK is `BookingId`) |
| view `sales.OpenBookings` | dataset `sales_OpenBookings`, fields only (DD-11) |
| check constraints, indexes, FK actions, row estimates | not exported (DD-16); still in `schema.json` |

Edge cases the plan must cover: a table name in two schemas; two columns differing only in case
(PostgreSQL); a foreign key to an undocumented table (DD-14); a foreign key on the primary key
(`OneToOne`, DD-12); a filtered unique index (not a key, DD-13); a name that is not a regular
identifier (quoted, DD-9); an empty document (no tables or views — Ossie requires at least one
dataset).

The empty-document case is a gap the decisions do not yet cover: `datasets` has `minItems: 1`.
It is non-material (an empty database has nothing to exchange) and is decided in Phase 04's plan
as an implementation detail: no `ossie.json` is written when there is no dataset, and a stale one
is removed. Recorded here so the plan carries it.

<a id="interview"></a>
## Interview

**Round 1**

| # | question | depends on | proposed | answer |
|---|---|---|---|---|
| 03/1 | Does the export write Ossie `0.3.0.dev0`? | — | binding (B-4, B-5) — record as ADR: `0.3.0.dev0`, pinned to `fe77cfa` | delegate: yes — basis: Phase 02 target format; no version in the Architect's words — [DD-6](../delegated-decisions.md#dd-6) — ADR 2026-12-13.ossie_version_0_3_0_dev0 |
| 03/2 | Is it written as `data-stores/<db>/ossie.json`, in JSON? | — | binding (B-1) — record as ADR: `ossie.json`, JSON | delegate: yes — basis: K-5, K-6 (standard library only); DD-2 — [DD-7](../delegated-decisions.md#dd-7) — ADR 2026-12-13.ossie_file_json_next_to_schema |

**Round 2**

| # | question | depends on | proposed | answer |
|---|---|---|---|---|
| 03/3 | Are names `<schema>_<table>`, the column name, and `<dataset>_<fk name>`, with `_2` for case-insensitive repeats? | 03/1 | binding (B-1) — record as ADR: as stated | delegate: yes — basis: Ossie naming rules; Phase 02 facts 2, 3 — [DD-8](../delegated-decisions.md#dd-8) — ADR 2026-12-13.ossie_names |
| 03/5 | Are types mapped by a fixed per-engine table, with `Opaque` for other built-ins and no `datatype` for user-defined types? | 03/1 | yes | delegate: yes — basis: Ossie Data types; DD-3 — [DD-10](../delegated-decisions.md#dd-10) |
| 03/10 | Is validity proved by stdlib tests against a vendored, pinned `ossie-schema.json`, plus one recorded run of the official validator outside the repository? | 03/1, 03/2 | binding (B-4) — record as ADR: as stated | delegate: yes — basis: stop condition 3; K-5, K-6 — [DD-15](../delegated-decisions.md#dd-15) — ADR 2026-12-13.ossie_validation_without_dependency |
| 03/11 | Are physical facts left out rather than carried in `nonportable_extensions`? | 03/1 | yes | delegate: yes — basis: H-6; Ossie Non-portable Extensions; DD-2 — [DD-16](../delegated-decisions.md#dd-16) |
| 03/12 | Is the export a peer module `ossie_export.py`, written by `write_outputs` and by `regenerate`? | 03/2 | yes | delegate: yes — basis: Phase 02 `render_view.py` pattern; K-1 – K-3 — [DD-17](../delegated-decisions.md#dd-17) |

**Round 3**

| # | question | depends on | proposed | answer |
|---|---|---|---|---|
| 03/4 | Are names bare when regular and ANSI-quoted otherwise, in `source` and expressions? | 03/3 | quote only when needed | delegate: yes — basis: interop fixture `source-three-part`; `expression_language.md:94` — [DD-9](../delegated-decisions.md#dd-9) |
| 03/6 | Are views exported as datasets with fields only? | 03/3 | yes | delegate: yes — basis: H-3; DD-3 — [DD-11](../delegated-decisions.md#dd-11) |
| 03/7 | Is cardinality `OneToOne` only when the FK columns equal a declared key? | 03/3 | yes | delegate: yes — basis: H-4; Ossie Cardinality; DD-3 — [DD-12](../delegated-decisions.md#dd-12) |
| 03/8 | Do unique constraints and unfiltered plain-column unique indexes become `unique_keys`? | 03/3 | yes | delegate: yes — basis: Phase 02 fact 5 — [DD-13](../delegated-decisions.md#dd-13) |
| 03/9 | Is a foreign key to an undocumented table left out, with a count in the description? | 03/3 | yes | delegate: yes — basis: Phase 02 fact 4, K-8 — [DD-14](../delegated-decisions.md#dd-14) |

Each round held only the frontier: Round 2 opened once 03/1 and 03/2 were answered, Round 3 once 03/3 was. The recording was split into these rounds by the gate self-check; no answer changed.

Materiality: DD-6, DD-7, DD-8 and DD-15 are `MATERIAL — unconfirmed` (taken under
`stops: proceed`); the others are not material.

<a id="readiness"></a>
## Definition of Ready

| Criterion | Result | Evidence |
|---|---|---|
| Every ADR has a compliance response | met — all five are binding placeholders, which get theirs when decided | [ADRs in scope](#adrs) |
| Open questions from Phases 01–02 resolved or escalated | met | O-1 → DD-6, DD-7; O-2 → DD-15; O-6 → DD-10; O-7 → DD-8, DD-9; O-8 → DD-14; O-9 → DD-13; O-10 → DD-17; O-4, O-5 carried to Phase 04 |
| Project Conventions Confirmation complete | met | [Phase 02 conventions](../phase-02-code-analysis/phase.md#conventions) |
| Understanding sufficient for a phase-structured plan | met | [Deepened understanding](#domain) |
| No unresolved ambiguity | met | the empty-document case is recorded for Phase 04 above |
| Phase 01 items for Phases 02–03 resolved; kind confirmed | met | H-1 – H-6 settled by DD-6, DD-7, DD-11, DD-12, DD-17, DD-16; kind feature (DD-1) |
| Prototypes | not applicable — none run (`prototypes: 0`) | — |
| Readiness signalled | met — decided under delegation (autonomous) | this table |

Definition of Ready satisfied. All criteria met. Ready for Phase 04 upon approval by the Architect or its delegate.

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| O-4 | `[O-4 \| The sample is regenerated with ossie.json]` — a fact once DD-17 is built | Phase 04 (plan) |
| O-5 | `[O-5 \| What is "done"?]` | Phase 04 |
| O-11 | `[O-11 \| No ossie.json for a document with no dataset]` | Phase 04 (plan) |
| ADRs | five binding placeholders — `[ADR 2026-12-13.schema_json_stays_source \| schema.json stays the source]`, `[ADR 2026-12-13.ossie_version_0_3_0_dev0 \| Ossie 0.3.0.dev0]`, `[ADR 2026-12-13.ossie_file_json_next_to_schema \| ossie.json in JSON]`, `[ADR 2026-12-13.ossie_names \| naming rules]`, `[ADR 2026-12-13.ossie_validation_without_dependency \| validation without a dependency]` | review round |

<a id="outcome"></a>
## Outcome

The export's shape is settled under delegation: Ossie `0.3.0.dev0`, `ossie.json` next to
`schema.json`, unique case-insensitive names, declared keys and relationships only, a fixed type
map, and stdlib validation against a vendored, pinned schema. Five binding decisions wait for the
Architect as placeholders; none blocks Phase 04.
