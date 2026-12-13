---
type: Phase
phase: "03 — Compliance & Review"
status: COMPLETE
description: Thirteen open questions settled under delegation (DD-7 – DD-19), incl. the viewer; nine binding placeholder ADRs wait for the review round; Definition of Ready met
---

<a id="phase-top"></a>
# code layer of the system ontology — Compliance & Review

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="adrs"></a>
## ADRs in scope

| ADR | Tier | Status | Decision | Compliance |
|---|---|---|---|---|
| [2026-12-13.certification_file](../adrs/2026-12-13.certification_file.md#decision) | bundle | PENDING | How does the Architect certify a link, and how does it survive a regeneration? | pending decision |
| [2026-12-13.code_layer_layout](../adrs/2026-12-13.code_layer_layout.md#decision) | bundle | PENDING | Where and in which files is the code layer written? | pending decision |
| [2026-12-13.code_layer_stdlib_scanner](../adrs/2026-12-13.code_layer_stdlib_scanner.md#decision) | bundle | PENDING | How are C# facts extracted? | pending decision |
| [2026-12-13.configuration_values_never_recorded](../adrs/2026-12-13.configuration_values_never_recorded.md#decision) | bundle | PENDING | What may the code layer record from configuration (`appsettings*.json`, user secrets, environment)? | pending decision |
| [2026-12-13.layer_aware_ontology_index](../adrs/2026-12-13.layer_aware_ontology_index.md#decision) | bundle | PENDING | How does the ontology index list more than one layer, and who builds it? | pending decision |
| [2026-12-13.provenance_on_every_link](../adrs/2026-12-13.provenance_on_every_link.md#decision) | bundle | PENDING | Does every link carry file:line evidence and a declared / inferred / certified label? | pending decision |
| [2026-12-13.store_line_counts_every_layer](../adrs/2026-12-13.store_line_counts_every_layer.md#decision) | bundle | PENDING | What does the durable store's System ontology line count? | pending decision |
| [2026-12-13.taxonomy_file_format](../adrs/2026-12-13.taxonomy_file_format.md#decision) | bundle | PENDING | What is the taxonomy file's format, and how is a component recognised? | pending decision |
| [2026-12-13.taxonomy_pluggable](../adrs/2026-12-13.taxonomy_pluggable.md#decision) | bundle | PENDING | Is the component taxonomy pluggable, with IDesign as the default example? | pending decision |

All nine are binding placeholders (`reach: binding`): they hold the delegate's proposed answer,
do not block the gate, and go to the Architect in the review round. Standing (Tier-2) decisions
checked: `2026-12-13.schema_json_stays_source` — compliant (the code layer joins to `schema.json`,
DD-12); `2026-12-13.ossie_names` — compliant (not used by this layer; the business layer will map
to Ossie names). The other standing decisions concern the workflow, not the ontology.

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| none | — | `.speccen/extensions/` does not exist |

<a id="compliance"></a>
## Compliance Iterations

### Iteration 1 — 2026-12-13

- **Architect ADRs:** none at entry.
- **Binding decisions from Phases 01–02:** DD-2 → `2026-12-13.taxonomy_pluggable`; DD-6 → `2026-12-13.provenance_on_every_link`.
- **Open questions:** O-1 – O-7, O-9 – O-11 put through the interview below; all answered under
  delegation (DD-7 – DD-19). Seven answers are binding and got placeholders in the same step.
- **Architect input in this phase:** "this ontology should also be vieuwable, just like the data
  store ontology view is" — answered by DD-19.
- **Kind confirmed:** feature (DD-1).

<a id="domain"></a>
## Deepened understanding

The chain the layer records, in the IDesign default taxonomy (role names come from the taxonomy file):

```
operation (Manager public method)
   │ calls (declared: call on an injected field; DI resolves interface → class)
   ▼
Engine method ── calls ──► ResourceAccess method
                               │ uses DbSet<T> (declared)          │ uses HttpClient (declared)
                               ▼                                   ▼
                         entity T ── ToTable (declared) ─►   external API (client name, host)
                               │   or DbSet name (inferred)
                               ▼
                         schema.json table (exact join: declared; case-only: inferred)
```

Edge cases the plan must cover: a class no taxonomy rule matches (`unclassified`); an interface
with no registration and one implementation (`inferred`); a call `may_call` does not allow
(kept, flagged); a convention-only entity (`inferred`); a table missing from `schema.json`
(unmatched); a certified id that no longer exists (stale); a configuration value that appears in
an output (nothing written); a codebase with no `DbContext` (no data links, not an error).

The extraction is text-based, not a compiler: partial classes, generic wrappers, reflection and
dynamic DI registrations can hide a link. Those links are missing or `inferred`, never invented;
the summary lists what the scanner could not resolve.

<a id="interview"></a>
## Interview

**Round 1**

| # | question | depends on | proposed | answer |
|---|---|---|---|---|
| 03/1 | How are C# facts extracted? | — | binding (B-4) — record as ADR: stdlib scanner, agent classifies the rest | delegate: stdlib scanner, agent classifies the rest — basis: no new dependency (stop condition 3 — [DD-7](../delegated-decisions.md#dd-7) — ADR 2026-12-13.code_layer_stdlib_scanner |
| 03/2 | How does the ontology index list more than one layer, and who builds it? | — | binding (B-1, B-6) — record as ADR: shared `skills/arch/ontology_index.py`, layer sections | delegate: shared `skills/arch/ontology_index.py`, layer sections — basis: Phase 02 evolution gap (indicator 2: `build_index` rebuilds the index with data stores only — [DD-8](../delegated-decisions.md#dd-8) — ADR 2026-12-13.layer_aware_ontology_index |
| 03/4 | What may the code layer record from configuration (`appsettings*.json`, user secrets, environment)? | — | binding (B-3) — record as ADR: key names only, never values; leak check | delegate: key names only, never values; leak check — basis: `.github/SECURITY.md` (secrets in scope) — [DD-10](../delegated-decisions.md#dd-10) — ADR 2026-12-13.configuration_values_never_recorded |
| 03/11 | What is the new skill called? | — | `arch-ontology-code` | delegate: `arch-ontology-code` — basis: the `arch-ontology-*` family (Invariant 15 names it) — [DD-11](../delegated-decisions.md#dd-11) |

**Round 2**

| # | question | depends on | proposed | answer |
|---|---|---|---|---|
| 03/3 | What does the durable store's System ontology line count? | 03/2 | binding (B-6) — record as ADR: `<N> data store(s), <M> codebase(s)` | delegate: `<N> data store(s), <M> codebase(s)` — basis: Phase 02 (`durable-store.md:149–150` counts data stores only) — [DD-9](../delegated-decisions.md#dd-9) — ADR 2026-12-13.store_line_counts_every_layer |
| 03/5 | What is the taxonomy file's format, and how is a component recognised? | 03/1 | binding (B-1) — record as ADR: JSON taxonomy, IDesign default | delegate: JSON taxonomy, IDesign default — basis: DD-2 (pluggable) — [DD-12](../delegated-decisions.md#dd-12) — ADR 2026-12-13.taxonomy_file_format |
| 03/6 | How are entities mapped to tables and joined to `schema.json`? | 03/1 | EF Core mapping; convention inferred | delegate: EF Core mapping; convention inferred — basis: EF Core mapping precedence — [DD-13](../delegated-decisions.md#dd-13) |
| 03/7 | How are external API calls recognised? | 03/1, 03/4 | `AddHttpClient`/`HttpClient` | delegate: `AddHttpClient`/`HttpClient` — basis: DD-7, DD-10 — [DD-14](../delegated-decisions.md#dd-14) |
| 03/8 | How does the Architect certify a link, and how does it survive a regeneration? | 03/1 | binding (B-4) — record as ADR: `certified.json`, kept across runs | delegate: `certified.json`, kept across runs — basis: DD-6 — [DD-15](../delegated-decisions.md#dd-15) — ADR 2026-12-13.certification_file |
| 03/9 | Where and in which files is the code layer written? | 03/2, 03/11 | binding (B-1) — record as ADR: `ontology/code/<codebase>/` | delegate: `ontology/code/<codebase>/` — basis: the data-store layout (Phase 02) — [DD-16](../delegated-decisions.md#dd-16) — ADR 2026-12-13.code_layer_layout |

**Round 3**

| # | question | depends on | proposed | answer |
|---|---|---|---|---|
| 03/10 | What sample codebase do the tests use? | 03/5, 03/9 | invented sample joined to `harbour_events` | delegate: invented sample joined to `harbour_events` — basis: Phase 02 test conventions (the `harbour_events` sample and its test) — [DD-17](../delegated-decisions.md#dd-17) |
| 03/12 | How is an operation's call chain built? | 03/5 | follow injected calls via DI | delegate: follow injected calls via DI — basis: DD-7, DD-12 — [DD-18](../delegated-decisions.md#dd-18) |
| 03/13 | What does the browsable view of the code layer show, and how is it built? | 03/9 | self-contained `view.html` | delegate: self-contained `view.html` — basis: log.md: "this ontology should also be vieuwable, just like the data store ontology view is" — [DD-19](../delegated-decisions.md#dd-19) |

Each round held only the frontier: Round 2 opened once 03/1, 03/2, 03/4 and 03/11 were answered, Round 3 once 03/5 and 03/9 were.

Materiality: DD-7, DD-8, DD-10, DD-12, DD-16 are `MATERIAL — unconfirmed` (taken under `stops: proceed`); the others are not material. No hard stop: no new dependency (DD-7 keeps the standard library), no conflicting ADRs.

<a id="readiness"></a>
## Definition of Ready

| Criterion | Result | Evidence |
|---|---|---|
| Every ADR has a compliance response | met — all nine are binding placeholders | [ADRs in scope](#adrs) |
| Open questions resolved or escalated | met | O-1 → DD-7; O-2 → DD-12; O-3 → DD-16; O-4 → DD-13; O-5 → DD-15; O-6 → DD-17; O-7 → DD-14; O-9 → DD-8, DD-9; O-10 → DD-10; O-11 → DD-19; O-8 → Phase 04 |
| Conventions complete | met | [Phase 02 conventions](../phase-02-code-analysis/phase.md#conventions) |
| Understanding sufficient for a plan | met | [Deepened understanding](#domain) |
| No unresolved ambiguity | met | text-extraction limits stated above |
| Phase 01 items resolved; kind confirmed | met | H-1 → DD-7; H-2 → DD-12; H-3 → DD-16; H-4 → DD-13; H-5 → DD-12 (`owns_operations`); H-6 → DD-15; H-7 → DD-17; feature |
| Prototypes | not applicable — none run (`prototypes: 0`) | — |
| Readiness signalled | met — decided under delegation (autonomous) | this table |

Definition of Ready satisfied. All criteria met. Ready for Phase 04 upon approval by the Architect or its delegate.

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| O-8 | `[O-8 \| What is "done"?]` | Phase 04 |
| ADRs | nine binding placeholders | review round |

<a id="outcome"></a>
## Outcome

The code layer's shape is settled under delegation: a stdlib scanner plus agent classification,
a JSON taxonomy with IDesign as default, a shared layer-aware ontology index, EF Core mapping to
`schema.json`, `HttpClient` external access, configuration key names only, `certified.json`,
`ontology/code/<codebase>/` with component pages and a self-contained `view.html`, and an invented
sample joined to `harbour_events`. Nine binding decisions wait for the Architect.
