---
type: Phase
phase: "04 — Specification"
status: COMPLETE
description: Seven-phase plan — fixture, seams and failing tests; scanner; contract and signatures in the model; pages; the restructured viewer with detail levels, minimap and navigation; documents and sample; validation — eleven requirements, eleven tests at level light
---

<a id="phase-top"></a>
# service contract and navigation for the component ontology view — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| none | — | `.speccen/extensions/` does not exist |

<a id="interview"></a>
## Interview

**Round 1**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 04/1 | Does the components viewer take the benchmark's structure — `core.js`, `model.js`, a pure `layout.js`, `draw.js`, `minimap.js`, `app.js` with one state object? | — | yes | delegate: yes — basis: Phase 02 Relationship to Similar Components; DD-9 — [DD-18](../delegated-decisions.md#dd-18) |
| 04/2 | Is the zoom threshold for name-only boxes the benchmark's `0.45`? | — | yes | delegate: yes — basis: DD-11; `render.js:4` — [DD-19](../delegated-decisions.md#dd-19) |
| 04/3 | Is `signature.text` written as `<return> <Name><generics>(<modifier> <type> <name> = <default>, …)`, without attributes? | — | yes | delegate: yes — basis: ADR placeholder `contract_method_record` — [DD-20](../delegated-decisions.md#dd-20) |
| 04/4 | Does a Python unit test run the viewer's pure layout functions in `node`, skipped when `node` is absent? | 04/1 | binding (B-4) — record as ADR: yes | delegate: yes — basis: Phase 02 test conventions; DD-17 — [DD-21](../delegated-decisions.md#dd-21) — ADR `view_logic_tested_with_node` |

<a id="adrs-raised"></a>
## ADRs raised in this phase

| ADR | Status | Reach | Decision |
|---|---|---|---|
| [2026-12-13.view_logic_tested_with_node](../adrs/2026-12-13.view_logic_tested_with_node.md#decision) | PENDING | B-4 | Do the Python unit tests run the viewer's pure layout logic in Node to prove the detail levels? |

<a id="implementation-plan"></a>
## Implementation Plan

### Proposed Changes Summary

**Modified**
- `skills/arch/arch-ontology-components/scripts/scan_csharp.py` — bodyless members of interfaces
  (and `abstract` members) are recorded; `params()` keeps array brackets, tuple types, the modifier
  and the default; method generic parameters.
- `skills/arch/arch-ontology-components/scripts/component_model.py` — `contract` per component,
  the `signature` object, `signature`/`contract` on operations and calls, `counts.contract_methods`;
  `component_page` gets a "Service contract" section; `summary_page` a contract count.
- `skills/arch/arch-ontology-components/scripts/render_view.py` — `MODULES` becomes `core.js`,
  `model.js`, `layout.js`, `draw.js`, `minimap.js`, `app.js`.
- `skills/arch/arch-ontology-components/viewer/index.html`, `viewer.css`, `model.js`, `draw.js`,
  `app.js` — level toggle, stage minimap, zoom percentage, sidebar toggle, contract panels.
- `skills/arch/arch-ontology-components/SKILL.md`, `README.md` (the components row),
  `skills/sdd/sdd-governing-workflow/references/system-ontology.md` (what a component page holds).
- `tests/arch-ontology/test_components_ontology.py` — new tests T-1 – T-11.
- `examples/components-ontology/ontology/**` — regenerated.

**Created**
- `skills/arch/arch-ontology-components/viewer/core.js`, `layout.js`, `minimap.js`.
- `tests/arch-ontology/fixtures/components/src/Engines/ShowcaseEngine.cs`, `LooseEngine.cs`,
  `MarkerEngine.cs`.

**Deleted:** none. **Data stores whose structure changes:** none.

**Patterns introduced:** a pure, DOM-free layout module tested from Python through `node`
(ADR placeholder `view_logic_tested_with_node`).

<a id="target-flow"></a>
### Target-State Execution Flow

```
   ┌──────────────────────────────┐
   │ _members(): each MEMBER head │
   └──────────────┬───────────────┘
                  ▼
        ┌──────────────────────────┐
        │ after ')' comes '=>', '{'│──yes──▶ method with span (as today)
        │ or 'where'/':' + '{' ?   │
        └─────────┬────────────────┘
                no│
                  ▼
        ┌──────────────────────────┐
        │ ';' next, and the type is│──no──▶ skip
        │ an interface, or the     │
        │ member is abstract?      │
        └─────────┬────────────────┘
               yes▼
        ┌──────────────────────────┐
        │ method, no span, no calls│  NEW
        └─────────┬────────────────┘
                  ▼
   ┌──────────────────────────────────────────────┐
   │ build(): for each classified component        │
   └──────────────────┬───────────────────────────┘
                      ▼
        ┌──────────────────────────────┐
        │ bases declared in the source │──none──▶ contract = public methods,
        │ as interfaces (with their    │          provenance inferred        NEW
        │ base interfaces)?            │
        └─────────┬────────────────────┘
               yes▼
        ┌──────────────────────────────┐
        │ contract = their methods,    │  NEW
        │ provenance declared          │
        └─────────┬────────────────────┘
                  ▼
   ┌──────────────────────────────────────────────┐
   │ each method → signature {text, generics,     │  NEW
   │   parameters[], returns{type, unwrapped,     │
   │   async, models}}                            │
   └──────────────────┬───────────────────────────┘
                      ▼
   ┌──────────────────────────────────────────────┐
   │ operations (owning roles, public) + signature│  CHANGED (takes/returns kept)
   │ + contract link; calls + target signature    │
   └──────────────────┬───────────────────────────┘
                      ▼
      components.json · components/<Name>.md · summary.md · view.html
                                                              │
                      ┌───────────────────────────────────────┘
                      ▼
   ┌──────────────────────────────────────────────┐
   │ view: level = store or "contract"            │  NEW
   │ sizes(level) → layout → draw → minimap       │
   └──────────────────┬───────────────────────────┘
                      ▼
        ┌──────────────────────────────┐
        │ level toggle / zoom / select │──▶ rebuild or applyView,
        └──────────────────────────────┘    minimap view rectangle
```

Changed relative to the current state: interface members are no longer skipped; a contract and a
full signature are recorded; the view lays out content-sized boxes per level and adds a minimap.
Compare: [current-state flow](../phase-02-code-analysis/phase.md#code-analysis).

### Strategy Evaluation

Phase 03 decided the approach; no alternative strategy is open. The choices are recorded in DD-7 –
DD-21 and the four binding placeholders.

### Implementation Phases

#### Phase 1: Fixture, seams and failing tests

**Why:** the Proof tests must exist and fail before the behaviour exists; the fixture holds every
edge case Phase 03 named — source: [Phase 03 domain deepening](../phase-03-compliance-review/phase.md#compliance), DD-17.

##### 1.1 Fixture
- [x] `Engines/ShowcaseEngine.cs`: `IShowcaseBase { int Count(); }`; `IShowcaseEngine : IShowcaseBase` with
  `void Tag(params string[] tags);`, `bool TryFind(int id, out Fixture.Contracts.BookingDto found);`,
  `(int Low, int High) Range(ref int start, int step = 1, string? note = null);`,
  `T First<T>(IReadOnlyList<T> items);`, `Task Run(int id);`, `Task Run(int id, CancellationToken token);`;
  `class ShowcaseEngine : IShowcaseEngine, IDisposable` with bodies, a public `Helper()` and `Dispose()`.
- [x] `Engines/LooseEngine.cs`: `class LooseEngine` with no interface and `public decimal Round(decimal value, int digits = 2)`.
- [x] `Engines/MarkerEngine.cs`: `interface IMarkerEngine { }` and `class MarkerEngine : IMarkerEngine` with a public `Ping()`.

##### 1.2 Seams
- [x] [seam] `component_model.build` writes `"contract": []` on every component, `"signature": None` on operations and calls, and `counts["contract_methods"] = 0`.
- [x] [seam] `viewer/layout.js` exports `Layout.sizes(graph, level)`, `Layout.cut(text, px)`, `Layout.marks(data, op)` returning empty results; `render_view.MODULES` lists the six modules; `index.html` has the `[data-level]` buttons, `#minimap`, `#pct`, `#side-toggle` elements with no behaviour.

##### 1.3 Failing tests
- [x] T-1 – T-11 in `tests/arch-ontology/test_components_ontology.py`, each with the marker `2026-12-13.service_contract_and_navigation_for_the_component_ontology_view/T-<n>`; run them and see each red on an assertion.

##### 1.4 Build and Validate
- [x] `python -I -m unittest discover -s tests/arch-ontology`: the earlier tests pass, T-1 – T-10 fail on assertions, T-11 fails or is skipped only for a missing `node`.
- [x] `node --check` on every viewer module.

#### Phase 2: Scanner

**Why:** every later step reads the scanner's facts; the contract is lost first at `scan_csharp.py:267-268` — source: [Phase 02 Behavioural Analysis](../phase-02-code-analysis/phase.md#code-analysis).

##### 2.1 Bodyless members
- [x] In `_members()`, when `;` follows the closing parenthesis and the type kind is `interface` (passed in) or `abstract` is in the modifiers, record the method with `span: None`, `public: True` for interface members, `calls: []`.
- [x] The call pass skips methods without a span.

##### 2.2 Parameters and generics
- [x] `params()`: strip attribute blocks only where they open a parameter (`^\s*\[...\]`), so `string[]` keeps its brackets; split on top-level commas tracking `<>`, `()` and `[]`; take `ref`/`out`/`in`/`params`/`this` as `modifier`; keep the text after `=` as `default`; `nullable` when the type ends in `?`.
- [x] Record a method's generic parameter list as `generics`.
- [x] Constructor dependencies keep their current shape (`type`, `name`).

##### 2.3 Build and Validate
- [x] T-1, T-2 green; the earlier scanner tests pass.

#### Phase 3: Contract and signatures in the model

**Why:** the Architect asked for the contract "registered in the models"; the rule and the record are the placeholders `service_contract_for_every_component`, `contract_method_record` and `additive_components_format` — source: log.md, DD-7, DD-8, DD-12, DD-13.

##### 3.1 Signature
- [x] `_signature(method, ns)` → `{text, generics, parameters: [{name, type, modifier, nullable, default, models}], returns: {type, unwrapped, async, models}}`; `unwrapped` removes `Task<>`/`ValueTask<>` (null for bare `Task`/`ValueTask`/`void`); `text` per DD-20.

##### 3.2 Contract
- [x] For each classified component, collect the interfaces in its `bases` that are scanned types of kind `interface`, then their own base interfaces (transitively, each once, in declaration order); contract = their methods in declaration order, each `{name, interface, file, line, provenance: "declared", signature}`.
- [x] No such interface → the class's public methods, `interface: null`, `provenance: "inferred"`, `reason: "no codebase interface: public methods"`.
- [x] Interfaces outside the source (`IDisposable`) are ignored; overloads stay separate entries.

##### 3.3 Operations, calls, counts
- [x] Each operation: `signature` of its method; `contract: "<Interface>.<Name>"` when a contract method has the same name and the same parameter types; `takes`/`returns` unchanged.
- [x] Each call: the target method's `signature` (null when the target method is not found).
- [x] `counts.contract_methods` = the sum of contract lengths; `format` unchanged.

##### 3.4 Build and Validate
- [x] T-3 – T-6 green; the earlier model tests pass.

#### Phase 4: Pages

**Why:** agents read the component pages, not `components.json` (`references/system-ontology.md`) — source: DD-2, DD-10.

##### 4.1 Component page
- [x] `component_page`: a `## Service contract` section after the header — one line per method, `` `signature.text` `` linked models, interface, `file:line`, provenance; "None." for an empty contract; an inferred contract says why.
- [x] Each operation shows `- Signature: ` with the text.

##### 4.2 Summary
- [x] `summary_page`: the components table gets a `Contract` column with the count.

##### 4.3 Build and Validate
- [x] T-7 green.

#### Phase 5: The viewer

**Why:** the Architect asked for detail levels "so should the component ontology view be able to do" and "the mini-navigation-canvas", with the data-store view as the benchmark — source: log.md, DD-9, DD-11, DD-14 – DD-16, DD-18, DD-19.

##### 5.1 Structure
- [x] `core.js`: `esc`, `h`, `svg`, `clamp`, `store(scope)` (per codebase, no-op when storage is blocked).
- [x] `layout.js` (no DOM): `sizes(graph, level)` — Names: 210 × 46; Contract: header + one 18 px row per method name; Signatures: one row per `signature.text`, width = longest line at 7 px per character + padding, at most 460, at least 210; tables/APIs unchanged; `cut(text, px)` with "…"; `place(graph, sizes)` columns with variable heights; `marks(data, op)` → `{nodes, edges, methods}`.
- [x] `draw.js`: draws boxes from sizes, method rows with `<title>` full text, `.lod-low` below `k = 0.45`; `setView(view)`.
- [x] `minimap.js`: adapted from the data-store viewer — rects from `st.pos`/`st.sizes`, view rectangle, click/drag to centre.
- [x] `app.js`: one `st = {level, view, pos, sizes, sel}`; `rebuild()` on level change; `applyView()` updates zoom percentage and minimap; double-click on a box zooms to it, on the background zooms in; keys `/`, `Esc`, `+`/`=`, `-`, `0`; sidebar toggle; theme stored; deep links `#c=`, `#o=`, `#m=` kept.

##### 5.2 Panels and trace
- [x] Component panel: "Service contract" list with signatures and model links; operation panel: the signature and the contract link.
- [x] Trace at Contract/Signatures marks the reached methods' rows.
- [x] Search also matches contract method names.

##### 5.3 Build and Validate
- [x] T-8 – T-10 green (T-10 skipped only without `node`); `node --check` on every module.

#### Phase 6: Documents and sample

**Why:** the skill's documents and the committed sample must say what the layer now records — source: lesson `realistic_sample_finds_what_fixtures_miss`, DD-17.

##### 6.1 Documents
- [x] `SKILL.md`: the contract, the signature object, the view's levels and minimap.
- [x] `README.md` components row and `references/system-ontology.md`: a component page holds its service contract.

##### 6.2 Sample
- [x] `python -I examples/components-ontology/make_sample.py`; commit the regenerated output.

##### 6.3 Build and Validate
- [x] T-11 green.

#### Phase 7: Validation

**Why:** the accept needs the whole suite and a rendered view — source: DD-17.

##### 7.1 Checks
- [x] `python -I -m unittest discover -s tests/arch-ontology` — all green.
- [x] `node --check` on both viewers' modules.
- [x] Headless browser render of the sample `view.html` at each level, with the minimap drawn and `#o=BookingManager.Book` traced.

### Risk Mitigation

| Risk | Impact | Mitigation |
|---|---|---|
| New fixture types change results the earlier tests assert | Medium | Fixture types are new names only; run the full suite in Phase 1 before any code change |
| `params()` change alters constructor dependencies and model selection | Medium | Dependencies keep `{type, name}`; the earlier T-5 and model tests guard them |
| Variable box heights break the column layout or edges | Medium | Layout is pure and proved in `node` (T-10); headless render at accept |
| Long signatures make boxes unreadable | Low | Width cap 460 px, cut with tooltip (DD-14); name-only below zoom 0.45 |
| Text from a scanned codebase reaches the DOM as HTML | High | Every name and signature is set as text or escaped, as today; T-8 checks the page holds no unescaped `</` in data |

<a id="test-plan"></a>
### Test Plan

Test Plan — kind feature, profile default, level light.

| ID | Target | Type | Class | Traces to | When | Retire when | What must be true |
|---|---|---|---|---|---|---|---|
| T-1 | `scan_csharp.scan` on interfaces | unit | proof-1 | R-1 | first | — | `IBookingManager` has methods `Book` and `Cancel`; `Cancel` has params `[{type: "int", name: "bookingId"}]` and returns `Task`; `IShowcaseEngine` has 6 methods, two named `Run`; `IMarkerEngine` has none |
| T-2 | `scan_csharp.params` | unit | proof-1 | R-2 | first | — | `params string[] tags` → type `string[]`, modifier `params`; `out Fixture.Contracts.BookingDto found` → modifier `out`; `ref int start` → modifier `ref`; `int step = 1` → default `1`; `string? note = null` → nullable, default `null`; `(int Low, int High) range` stays one parameter of type `(int Low, int High)`; `[FromBody] Req r` → type `Req` |
| T-3 | contract rule | unit | proof-1 | R-3 | first | — | `BookingManager` contract = `Book`, `Cancel` from `IBookingManager`, `declared`; `PricingEngine` contract = `Price` only (not `Surcharge`); `ShowcaseEngine` contract = the 6 methods of `IShowcaseEngine` plus `Count` of `IShowcaseBase`, nothing from `IDisposable`, not `Helper`; `LooseEngine` contract = `Round`, `inferred`, reason "no codebase interface: public methods"; `MarkerEngine` contract = `[]` |
| T-4 | signature record | unit | proof-1 | R-4 | first | — | `Cancel` → text `Task Cancel(int bookingId)`, returns `{type: "Task", unwrapped: null, async: true}`; `Book` → returns `unwrapped` `Fixture.Contracts.BookingDto`, `models` `[BookingDto]`; `TryFind` → parameter `found` modifier `out`, models `[BookingDto]`; `First` → generics `["T"]`; `Range` → parameter `step` default `1` |
| T-5 | operations and calls | unit | proof-1 | R-5 | first | — | `BookingManager.Cancel` operation has `signature.text` `Task Cancel(int bookingId)`, `contract` `IBookingManager.Cancel`, `takes` `[]`, `returns` `[]`; the call `BookingManager.Book → PricingEngine.Price` has `signature.text` `decimal Price(int eventId)` |
| T-6 | additive format | unit | proof-1 | R-6 | first | — | `format` is `speccen.ontology.components/1`; `counts.contract_methods` equals the sum of contract lengths; every key the model had before this change is still present with the same value on the fixture (`takes`, `returns`, `operations` names, `calls` ids) |
| T-7 | pages | unit | proof-1 | R-7 | first | — | `components/BookingManager.md` has `## Service contract` with `` `Task Cancel(int bookingId)` `` and the operation line `- Signature:`; `components/LooseEngine.md` says the contract is inferred; `MarkerEngine.md` says "None."; `summary.md` components table has a `Contract` column with `2` for `BookingManager` |
| T-8 | view page | unit | proof-1 | R-8, R-9, R-10 | first | — | `view.html` holds the six modules, the `Names`/`Contract`/`Signatures` buttons, `#minimap`, `#pct`, `#side-toggle`; the embedded data has `contract` on every component and no unescaped `</`; no external URL |
| T-9 | layout sizes per level | unit | proof-1 | R-8 | first | — | run in `node`: at Names every component box is 210 × 46; at Contract `BookingManager` is taller than at Names by 2 rows; at Signatures the `ShowcaseEngine` box is wider than 210 and at most 460; a line longer than the cap ends in "…"; table boxes are the same at all levels |
| T-10 | trace marks and minimap bounds | unit | proof-1 | R-9, R-10 | first | — | run in `node`: `marks(data, "BookingManager.Book")` holds the method rows `PricingEngine.Price` and `VenueAccess.Get`; the layout bounds contain every placed box (the minimap draws from them) |
| T-11 | documents and sample | unit | proof-1 | R-11 | first | — | `SKILL.md` names "service contract", "Signatures" and the minimap; the sample `components.json` has `BookingManager.Cancel` with `signature.text` `Task Cancel(long bookingId)` 14 components have a `declared` contract, `BookingsController` has `Post`, `Delete`, `CheckIn` as `inferred`, `HarbourDbContext` has an empty contract; the committed sample equals a fresh `make_sample.py` build |

Mutant checks: required none (level light); not required T-1 – T-11.

**Behaviours to cover:** edges — overloads, `params`/`ref`/`out`, tuple, default, generic method,
framework interface, interface inheritance, a class with no interface, an empty interface, a public
method outside the contract (T-1 – T-4); unchanged behaviour — `takes`, `returns`, format id,
existing keys (T-5, T-6); failure — a call whose target method is unknown gets `signature: null`
(T-5); limits — the 460 px cap and cut text (T-9); side effects — none (the layer writes the same
files). Security: data stays text, no `</` in the embedded JSON (T-8).

<a id="not-covered"></a>
**Not covered:**
- Pointer interaction (drag on the minimap, double-click zoom, keys) is not driven by a test; the
  headless render at accept shows it draws, and the pure functions behind it are proved (T-9, T-10).
- The level stored in `localStorage` is not tested across page loads.
- Explicit interface implementations (`Task IFoo.Bar()`), default interface methods and C# 11
  static abstract members are not in the fixture.
- Real codebases with source generators or partial interfaces across files beyond the fixture.

**Coverage intent:** qualitative — every requirement has a Proof row; the existing suite guards the
unchanged behaviour.

### Deviations Protocol

> "Any deviation from this Implementation Plan during Phase 05 must be:
> 1. Stopped immediately
> 2. Documented in `phase-05-implementation/phase.md` under the `deviations` anchor
> 3. Reviewed by the Architect before implementation continues"

In `autonomous` mode the delegate decides a deviation within implementation detail; a larger one
is a stop.

<a id="requirements"></a>
## Requirements & acceptance scenarios

### Requirement R-1: Interface members are scanned
The scanner SHALL record every method declared without a body in an interface (and every `abstract` method), with its parameters, return type and `file:line`.

#### Scenario: fixture interfaces
- WHEN the fixture is scanned
- THEN `IBookingManager` has `Book` and `Cancel`, `IShowcaseEngine` has six methods with two overloads of `Run`, and `IMarkerEngine` has none

### Requirement R-2: Parameters are parsed in full
The scanner SHALL record each parameter's name, type, modifier (`ref`, `out`, `in`, `params`, `this`), nullability and default, and SHALL keep array brackets and tuple types.

#### Scenario: edge parameters
- WHEN `IShowcaseEngine` is scanned
- THEN `tags` is `params string[]`, `found` is `out`, `start` is `ref int`, `step` has default `1`, `note` is nullable with default `null`, and a tuple type stays one parameter

### Requirement R-3: Every classified component has a service contract
The layer SHALL record for every classified component the methods of the interfaces declared in the scanned source that its class implements (with their base interfaces) as `declared`, and the public methods of a class without such an interface as `inferred`.

#### Scenario: contract rule
- WHEN the fixture is built
- THEN `BookingManager` has `Book` and `Cancel`; `PricingEngine` has `Price` but not `Surcharge`; `ShowcaseEngine` has the seven interface methods and nothing from `IDisposable`; `LooseEngine` has `Round` as `inferred`; `MarkerEngine` has none

### Requirement R-4: A contract method records its full signature
The layer SHALL record per contract method a `signature` with its text, generics, ordered parameters (name, type, modifier, nullable, default, models) and return type (as written, unwrapped, async, models).

#### Scenario: signatures
- WHEN the fixture is built
- THEN `Cancel` reads `Task Cancel(int bookingId)` with an async return and no unwrapped type, and `Book` returns `BookingDto` unwrapped

### Requirement R-5: Operations and calls carry the signature
The layer SHALL add the `signature` to every operation and call, and the `contract` link to an operation in the contract, and SHALL keep `takes` and `returns` as they are.

#### Scenario: operation and call
- WHEN the fixture is built
- THEN `BookingManager.Cancel` has the signature, `contract` `IBookingManager.Cancel` and empty `takes`/`returns`, and the call to `PricingEngine.Price` carries `decimal Price(int eventId)`

### Requirement R-6: The format change is additive
The layer SHALL keep the format id `speccen.ontology.components/1` and every existing key with its meaning, and SHALL count contract methods in `counts`.

#### Scenario: compatibility
- WHEN the fixture is built
- THEN the format id is unchanged, every earlier key is present with the same value, and `counts.contract_methods` is the sum of the contracts

### Requirement R-7: Pages show the contract
Each component page SHALL show a "Service contract" section with one signature per method, and the summary SHALL show each component's contract count.

#### Scenario: pages
- WHEN the pages are written
- THEN `BookingManager.md` lists `Task Cancel(int bookingId)`, `LooseEngine.md` says the contract is inferred, `MarkerEngine.md` says none, and the summary shows `2` for `BookingManager`

### Requirement R-8: The view has three detail levels
The view SHALL offer Names, Contract and Signatures, size each component box to its content (at most 460 px wide, longer lines cut with the full text on hover), remember the level per codebase, and start at Contract.

#### Scenario: levels
- WHEN the layout runs at each level
- THEN boxes are 210 × 46 at Names, grow by one row per method at Contract, widen up to 460 px at Signatures, and table boxes do not change

### Requirement R-9: The view has a minimap and the benchmark's navigation
The view SHALL show a minimap of the whole diagram with the visible area, centre the view where the minimap is clicked or dragged, and show the zoom percentage, zoom to a box on double-click, use the `+`, `-` and `0` keys, collapse the sidebar, remember the theme and show only names below zoom 0.45.

#### Scenario: minimap bounds
- WHEN the layout has placed the boxes
- THEN the bounds the minimap draws contain every box, and the page holds the minimap, zoom percentage and sidebar toggle elements

### Requirement R-10: Panels and trace show signatures
The component panel SHALL list the service contract with signatures and model links, the operation panel SHALL show the signature, and a trace at Contract or Signatures SHALL mark the reached methods.

#### Scenario: trace marks
- WHEN `BookingManager.Book` is traced
- THEN the marks hold the methods `PricingEngine.Price` and `VenueAccess.Get`

### Requirement R-11: Documents and a current sample
The skill documents SHALL describe the contract and the view's levels and minimap, and the committed sample SHALL be current.

#### Scenario: sample
- WHEN `make_sample.py` runs
- THEN `BookingManager.Cancel` reads `Task Cancel(long bookingId)`, 14 components have a `declared` contract, the controllers' public actions are an `inferred` contract, `HarbourDbContext` has none, and the output equals the committed sample

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| — | Binding placeholders `service_contract_for_every_component`, `contract_method_record`, `additive_components_format`, `view_logic_tested_with_node` | the review round |

<a id="outcome"></a>
## Outcome

Selected approach: extend the scanner and the model in place, nest the signature in one object
so the format stays `/1`, and restructure the components viewer on the benchmark's
state-and-sizes pattern with a pure, Node-tested layout module. Seven plan phases, eleven
requirements, eleven Proof tests at level light. "Done" (O-7) is R-1 – R-11.
