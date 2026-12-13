---
type: Phase
phase: "01 — Feature Analysis"
status: COMPLETE
description: The component ontology records each component's service contract — methods with ordered parameters and return type — and its view gets Names / Contract / Signatures detail levels and a mini-navigation canvas, with the data-store view as the benchmark
---

<a id="phase-top"></a>
# service contract and navigation for the component ontology view — Feature Analysis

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

**Kind:** feature — an extension of the existing `arch-ontology-components` skill ([01/1](#interview), DD-1).

Three changes to the components layer of the system ontology, with the data-store ontology view
as the benchmark ("the data store ontology HTML representation is the benchmark for the
component ontology HTML representation"):

1. **Service contract in the ontology.** Each component's "public service contract methods with
   their parameters and also the return type" are recorded in the layer's machine-readable output
   (`components.json`) and its pages — "at least the service contract public method should be
   registered in the models and visible in the HTML representation". Today the layer keeps only
   the *model* types an operation takes and returns; a method with only primitive parameters
   (the brief's example: `Task Cancel(long bookingId)`) shows "takes none · returns none", and the
   interface methods are not read at all.
2. **Level-of-detail toggle in the view.** "the data ontology view also can toggle level of
   details, so should the component ontology view be able to do". The Architect chose three
   levels: **Names / Contract / Signatures**.
3. **Mini-navigation canvas** in the view: "plus the mini-navigation-canvas".

**Done when:** open — Phase 04 (working hypothesis [H-5](#hypotheses)).

### Domain Context

The system ontology (`.speccen/architecture/ontology/`) holds facts about a system layer by layer:
data stores, then components, later business capabilities. The components layer answers which
component carries which operation, what it calls, and which tables and APIs it reaches. A
component's service contract — what can be asked of it, with which inputs and which result — is
the fact the business-capability layer will build on, and the fact a person needs when reading
the view. The view is how people browse the layer; the data-store view already offers detail
levels and an overview map, so the two views of one ontology behave differently today.

### Scope

**In scope**
- Recording the service contract of every classified component (not only the roles that own
  operations): its methods, each with ordered parameters (name, type as written, nullability,
  default, a link to the model where the type is one) and its return type (as written, unwrapped,
  async or not), with `file:line` and provenance ([01/4](#interview), [01/5](#interview)).
- A full signature on every operation and call; the existing `takes` / `returns` kept.
- The contract on the component pages (`components/<Name>.md`).
- In `view.html`: a "Service contract" section in the component panel, signatures in the
  operation panel, a Names / Contract / Signatures toggle with boxes sized to their content and
  the level remembered, a mini-navigation canvas, and the benchmark's navigation aids (zoom
  percentage, double-click to zoom to a box, `+` / `-` keys, sidebar toggle) ([01/7](#interview)).
- Tests and the regenerated `harbour_events` example.

**Out of scope**
- Dragging boxes and "Reset layout" ([01/7](#interview), DD-6).
- Changes to the taxonomy rule that only roles with `owns_operations` have operations.
- The data-store layer, its view, `arch-data-probe` and the Ossie export.
- Other languages than C#.

**Unclear** — see [Open Questions](#open-items).

### Key Concepts & Terminology

| Term | As used here |
|---|---|
| service contract | What a component offers its callers: its public methods with parameters and return type — in IDesign, the interface a component implements ([H-1](#hypotheses)) |
| signature | One contract method written in full: return type, name, ordered parameters with names and types |
| operation | Unchanged: a public method of a component whose role owns operations (a Manager in IDesign) |
| models | The Architect's "registered in the models": the layer's recorded facts (`components.json` and pages), not only the DTO/entity *models* section |
| level of detail | How much each box in the view shows: Names, Contract (method names) or Signatures (full) |
| mini-navigation canvas | The overview map of the whole diagram with the visible area marked; click or drag to move there (the data-store view's minimap) |
| benchmark | The data-store ontology view, which the component view is measured against |

<a id="hypotheses"></a>
## Working Hypotheses

| # | Hypothesis | Confirms / refutes | Settles in |
|---|---|---|---|
| H-1 | A component's service contract is the methods of the interface(s) it implements; a component without such an interface has its public methods as its contract. | How components declare interfaces in the sample and fixtures; which interfaces a class implements besides its own (`IDisposable`, generic bases) | Phase 02 (facts), Phase 03 (choice) |
| H-2 | The change to `components.json` is additive: new keys, existing keys and their meaning unchanged, so current readers keep working. | Who reads `components.json` today; whether the format id must change | Phase 02 / 03 |
| H-3 | The mini-navigation canvas is the data-store viewer's minimap, adapted into the components viewer, so each view stays one self-contained file. | How the viewers are built and inlined | Phase 02 / 03 |
| H-4 | The detail level changes each box's content and size, and the columns are laid out again; at Contract and Signatures a traced operation also marks the methods it reaches. | The data-store view's mode behaviour | Phase 03 |
| H-5 | Done when, in the regenerated `harbour_events` example, `BookingManager.Cancel` reads `Task Cancel(long bookingId)` in `components.json`, its page and the view; every component with an interface lists that interface's methods; and the view has the three detail levels and the canvas. | The acceptance scenarios | Phase 04 |
| H-6 | The tests extend the existing C# fixture (primitive parameters, a `Task` with no value, a default value) and check the view by a headless render, as the components bundle did. | Phase 02 test conventions | Phase 03 / 04 |

<a id="open-items"></a>
## Open Questions

| # | Question | Settles in |
|---|---|---|
| O-1 | `[O-1 \| Which interfaces form the service contract when a class implements several, for example IDisposable?]` | Phase 02 (facts), Phase 03 |
| O-2 | `[O-2 \| How are overloads, generic methods, explicit implementations and ref / out / in / params parameters recorded?]` | Phase 02 (facts), Phase 03 |
| O-3 | `[O-3 \| Is the change additive, or does the components.json format id change?]` | Phase 03 |
| O-4 | `[O-4 \| Is the minimap code copied into the components viewer or shared between the two viewers?]` | Phase 03 |
| O-5 | `[O-5 \| How does a box show a long signature at the Signatures level — wrap, truncate with a tooltip, or widen?]` | Phase 03 |
| O-6 | `[O-6 \| Does summary.md list the contracts too, or only the component pages?]` | Phase 03 |
| O-7 | `[O-7 \| What is "done"?]` | Phase 04 |

None blocks Phase 02.

<a id="interview"></a>
## Interview

**Round 1**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 01/1 | Is this a feature (an extension of `arch-ontology-components`) rather than a refactoring? | — | feature | delegate: feature — the session-start answer was "refactoring", but the brief asks for new recorded facts and new view behaviour ("should be registered in the models and visible in the HTML representation"), which a refactoring would not change — basis: log.md — [DD-1](../delegated-decisions.md#dd-1) |
| 01/2 | Are both readers served — people through `view.html`, and agents and scripts through `components.json` and the pages? | — | both | delegate: both — basis: log.md "registered in the models and visible in the HTML representation" — [DD-2](../delegated-decisions.md#dd-2) |
| 01/3 | Is a component's service contract the methods of the interface it implements? | — | yes; public methods where no interface exists | hypothesis: [H-1](#hypotheses) — settles in Phase 03 (facts in Phase 02) |
| 01/4 | Does every classified component get a service contract, not only the roles that own operations? | — | yes; operations stay with the owning roles | delegate: yes — basis: log.md "the public service contract methods" (no role named); the scope confirmed with "yes, create it and start Phase 01" — [DD-3](../delegated-decisions.md#dd-3) — binding, carried to Phase 03 |
| 01/5 | Does each contract method record ordered parameters (name, type as written, nullability, default, model link), the return type (as written, unwrapped, async), `file:line` and provenance? | — | yes | delegate: yes — basis: log.md "with their parameters and also the return type" — [DD-4](../delegated-decisions.md#dd-4) — binding, carried to Phase 03 |
| 01/6 | Must the existing behaviour stay: `takes` / `returns`, deep links `#c=` / `#o=` / `#m=`, a self-contained and byte-identical `view.html`, read-only access to the code? | — | yes | delegate: yes — basis: the standing ADRs `code_layer_layout`, `code_layer_stdlib_scanner` — [DD-5](../delegated-decisions.md#dd-5) |
| 01/7 | Does "the benchmark" bring the data-store view's navigation aids too (zoom percentage, double-click zoom-to, `+` / `-` keys, sidebar toggle), but not dragging boxes and "Reset layout"? | — | yes | delegate: yes — basis: log.md "the data store ontology HTML representation is the benchmark"; dragging is left out as it was in the confirmed scope — [DD-6](../delegated-decisions.md#dd-6) |

The detail levels were not asked: the Architect chose them — "Names / Contract / Signatures (Recommended)" (log.md).

**Round 2**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 01/8 | Is the change to `components.json` additive, with the format id unchanged? | 01/5 | additive | hypothesis: [H-2](#hypotheses) — settles in Phase 03 |
| 01/9 | Is the minimap adapted into the components viewer rather than shared? | 01/7 | adapted copy | hypothesis: [H-3](#hypotheses) — settles in Phase 03 |
| 01/10 | Is "done" the example showing `Task Cancel(long bookingId)`, every interface's methods, three detail levels and the canvas? | 01/4, 01/5, 01/7 | yes | hypothesis: [H-5](#hypotheses) — settles in Phase 04 |

<a id="binding-decisions"></a>
## Binding decisions for Phase 03

| DD | Subject | Tests that hold |
|---|---|---|
| DD-3 | `[DD-3 \| Every classified component gets a service contract]` | B-1 — the business-capability layer and other readers of `components.json` will rely on it |
| DD-4 | `[DD-4 \| What a contract method records]` | B-1 — it fixes a part of the `components.json` format that later layers read |

<a id="outcome"></a>
## Outcome

A feature on `arch-ontology-components`: every classified component's service contract — methods
with ordered parameters and return type — is recorded in `components.json` and the pages and shown
in the view, and the view gains Names / Contract / Signatures detail levels, a mini-navigation
canvas and the data-store view's navigation aids. What forms the contract, the format change and
the minimap's placement are carried as hypotheses to Phases 02 and 03.
