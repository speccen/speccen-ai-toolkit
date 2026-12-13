---
type: Phase
phase: "03 — Compliance & Review"
status: COMPLETE
description: Three binding placeholder ADRs (contract rule, method record, additive format) and eleven delegated answers settle every open item; standing ADRs are met; Definition of Ready met in iteration 1
---

<a id="phase-top"></a>
# service contract and navigation for the component ontology view — Compliance & Review

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="adrs"></a>
## ADRs in scope

| ADR | Tier | Status | Decision | Compliance |
|---|---|---|---|---|
| [2026-12-13.additive_components_format](../adrs/2026-12-13.additive_components_format.md#decision) | bundle | PENDING | Does the components.json format change, or are the contract keys added under speccen.ontology.components/1? | pending decision |
| [2026-12-13.contract_method_record](../adrs/2026-12-13.contract_method_record.md#decision) | bundle | PENDING | What does the layer record for a contract method, an operation and a call? | pending decision |
| [2026-12-13.service_contract_for_every_component](../adrs/2026-12-13.service_contract_for_every_component.md#decision) | bundle | PENDING | What is a component's service contract, and which components have one? | pending decision |
| `.speccen/decisions/2026-12-13.code_layer_layout.md` | standing | DECIDED | Where and in which files is the code layer written? | compliant — extended by the pending `additive_components_format` (no file or folder changes) |
| `.speccen/decisions/2026-12-13.code_layer_stdlib_scanner.md` | standing | DECIDED | How are C# facts extracted? | compliant — the scanner stays text-only and standard library; no new dependency |
| `.speccen/decisions/2026-12-13.provenance_on_every_link.md` | standing | DECIDED | Does every link carry file:line evidence and a declared / inferred / certified label? | compliant — every contract method has `file:line` and a provenance |
| `.speccen/decisions/2026-12-13.taxonomy_file_format.md` | standing | DECIDED | What is the taxonomy file's format, and how is a component recognised? | compliant — the taxonomy file is unchanged; `owns_operations` keeps its meaning |
| `.speccen/decisions/2026-12-13.taxonomy_pluggable.md` | standing | DECIDED | Is the component taxonomy pluggable, with IDesign as the default example? | compliant — the contract rule names no role |

The three bundle ADRs are **binding placeholders** written under delegation (`reach: binding`):
they hold the delegate's proposed answer, block no gate, and wait for the Architect in the review
round.

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| none | — | `.speccen/extensions/` does not exist |

<a id="compliance"></a>
## Compliance Iterations

### Iteration 1

**Binding decisions from Phases 01 and 02.** DD-3 and DD-4 (Phase 01) got their binding
placeholders: `service_contract_for_every_component` and `contract_method_record`. Phase 02 had no
delegated decisions.

**Standing ADRs.** Checked against the five standing decisions of the components layer (table
above). No unsanctioned divergence: the change adds keys to the format that `code_layer_layout`
fixes, which is recorded as the binding placeholder `additive_components_format` (B-6) rather than
silently.

**Open items resolved** (interview below):

| Item | Resolution |
|---|---|
| `[O-1 \| Which interfaces form the service contract?]` | 03/1 → DD-7 → ADR `service_contract_for_every_component` |
| `[O-2 \| How are overloads, generics, modifiers recorded?]` | 03/6 → DD-12 → ADR `contract_method_record` |
| `[O-3 \| Additive or new format id?]` | 03/2 → DD-8 → ADR `additive_components_format` |
| `[O-4 \| Minimap copied or shared?]` | 03/3 → DD-9 |
| `[O-5 \| Long signatures in a box?]` | 03/8 → DD-14 |
| `[O-6 \| Contracts in summary.md?]` | 03/4 → DD-10 |
| `[O-7 \| What is "done"?]` | carried to Phase 04 (acceptance scenarios) |
| `[O-8 \| Remembered theme and zoom-based simplification?]` | 03/5 → DD-11 |
| `[O-9 \| 14 interfaces, not 15]` | recorded in Phase 02 |
| `[H-1 – H-4, H-6]` | settled by 03/1, 03/2, 03/3, 03/10, 03/11 |
| `[H-5 \| Done when]` | carried to Phase 04 |

**Kind confirmed:** feature (DD-1) — the work adds recorded facts and view behaviour.

### Domain deepening

**The resulting model shape** (proposed in the placeholders; the sample's `BookingManager`):

```
component BookingManager
  contract: [
    { name: "Cancel", interface: "IBookingManager", file, line, provenance: "declared",
      signature: { text: "Task Cancel(long bookingId)", generics: [],
                   parameters: [ { name: "bookingId", type: "long", modifier: null,
                                   nullable: false, default: null, models: [] } ],
                   returns: { type: "Task", unwrapped: null, async: true, models: [] } } },
    { name: "Book", ... text: "Task<BookingDto> Book(BookRequest request)" ... } ]
  operations: [ { name: "Cancel", takes: [], returns: [],          <- unchanged
                  signature: { ...as above... }, contract: "IBookingManager.Cancel" } ]
```

**The view** — header toggle `Names | Contract | Signatures` (stored per codebase, default
Contract); boxes sized per level, columns laid out again; at Contract a box lists its method names,
at Signatures one line per method in full (width up to 460 px, longer lines cut with a tooltip);
below the zoom threshold only names; a minimap in the corner of the stage; zoom percentage,
double-click to zoom to a box, `+`/`-`/`0` keys, sidebar toggle, remembered theme. The component
panel gains a "Service contract" section; the operation panel shows the signature. Tables and
External APIs columns keep their boxes at every level.

**Edge cases named for Phase 04 scenarios:** a component with no codebase interface (controllers,
`DbContext`); a class implementing `IDisposable` and its own interface; overloads; a parameter with
`params T[]`, `ref`/`out`, a tuple type, a default; a non-async return; an empty interface.

<a id="interview"></a>
## Interview

**Round 1**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 03/1 | Is a component's service contract the methods of every interface declared in the scanned source that its class lists as a base (with the interfaces they extend), framework interfaces left out, and the public methods where there is none? | — | binding (B-1) — record as ADR: yes | delegate: yes — basis: H-1, Phase 02 Data Model, log.md — [DD-7](../delegated-decisions.md#dd-7) — MATERIAL — unconfirmed — ADR `service_contract_for_every_component` |
| 03/2 | Are the contract keys added under `speccen.ontology.components/1`, with no key removed or changed? | — | binding (B-6) — record as ADR: yes | delegate: yes — basis: Phase 02 (`ontology_index.py:67`, `:92-99`), standing ADR `code_layer_layout` — [DD-8](../delegated-decisions.md#dd-8) — MATERIAL — unconfirmed — ADR `additive_components_format` |
| 03/3 | Is the minimap an adapted copy in the components viewer? | — | yes | delegate: yes — basis: Phase 02 (each skill inlines its own viewer) — [DD-9](../delegated-decisions.md#dd-9) |
| 03/4 | Does `summary.md` show only a contract-method count, with full contracts on the component pages? | — | yes | delegate: yes — basis: `references/system-ontology.md` — [DD-10](../delegated-decisions.md#dd-10) |
| 03/5 | Does the components view also remember the theme and simplify boxes below a zoom threshold? | — | yes | delegate: yes — basis: log.md "benchmark"; Phase 02 — [DD-11](../delegated-decisions.md#dd-11) |

**Round 2**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 03/6 | Does each parameter record name, type, modifier, nullable, default and models, and the return type, unwrapped type, async and models, with overloads as separate entries? | 03/1, 03/2 | binding (B-1) — record as ADR: yes | delegate: yes — basis: log.md "with their parameters and also the return type" — [DD-12](../delegated-decisions.md#dd-12) — ADR `contract_method_record` |
| 03/7 | Do operations and calls carry the same `signature` object, and operations a `contract` link? | 03/1, 03/2 | binding (B-1) — record as ADR: yes | delegate: yes — basis: confirmed scope (log.md) — [DD-13](../delegated-decisions.md#dd-13) — ADR `contract_method_record` |
| 03/8 | Does a box grow to its longest line up to 460 px and cut longer lines with a tooltip? | 03/6 | yes | delegate: yes — basis: Phase 02 (sizes) — [DD-14](../delegated-decisions.md#dd-14) |
| 03/9 | Is the level stored per codebase, with Contract as the default? | 03/1 | yes | delegate: yes — basis: benchmark `app.js:11`; log.md — [DD-15](../delegated-decisions.md#dd-15) |
| 03/10 | At Contract and Signatures, does a trace mark the reached methods inside their boxes? | 03/1 | yes | delegate: yes — basis: H-4; confirmed scope — [DD-16](../delegated-decisions.md#dd-16) |

**Round 3**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 03/11 | Do the tests extend the C# fixture with the edge cases and check the view page by unit test plus one headless render before the accept? | 03/1, 03/6 | yes | delegate: yes — basis: Phase 02 test conventions; lessons — [DD-17](../delegated-decisions.md#dd-17) |

<a id="dor"></a>
## Definition of Ready

| Criterion | Result | Evidence |
|---|---|---|
| Every ADR file has a compliance response | met — the three are binding placeholders, which get theirs when decided | ADR table |
| All open questions resolved or escalated | met | Iteration 1 table; O-7 / H-5 carried to Phase 04 |
| Project Conventions Confirmation complete | met | [Phase 02](../phase-02-code-analysis/phase.md#conventions) |
| Domain understanding sufficient for a plan | met | Domain deepening: model shape, view behaviour, edge cases |
| No unresolved ambiguity | met | 03/1 – 03/11 answered |
| Phase 01 open items resolved; kind confirmed | met | O-1 – O-6, O-8 resolved; O-7 to Phase 04; kind feature |
| Prototypes | not applicable — none run (`prototypes: 0`; no choice needs a spike) | — |
| Readiness signalled | met — delegate readiness decision, basis above | this table |

Definition of Ready satisfied. All criteria met. Ready for Phase 04 upon approval by the Architect or its delegate.

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| O-7 | `[O-7 \| What is "done"?]` | Phase 04 |
| — | Binding placeholders `service_contract_for_every_component`, `contract_method_record`, `additive_components_format` | the review round |

<a id="outcome"></a>
## Outcome

Every open item of Phases 01 and 02 is settled except "done" (Phase 04). Three binding
placeholders hold the contract rule, the method record and the additive format; the standing ADRs
are met. Definition of Ready met in iteration 1.
