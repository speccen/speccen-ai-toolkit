---
type: Specification
phase: "04 — Specification"
status: COMPLETE
description: Reduced Markdown projection of specification.html
---

# Service contract and navigation for the component ontology view — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md) · [HTML view](./specification.html) · [Reference — what was built](../phase-08-reference/reference.html)

---

Intent specification. The components layer records the service contract of every component: each
method with its parameters and its return type. The component view gets three detail levels, a
minimap and the navigation of the data-store view.

## What the change builds

- The scanner reads the methods of interfaces. Today it skips them, so all 14 interfaces of the sample have no methods.
- The model records a service contract for every classified component. Each method has a signature with its parameters and its return type.
- Operations and calls carry the same signature. The lists `takes` and `returns` stay.
- The component pages show the contract. The summary shows a contract count.
- The view shows Names, Contract or Signatures. It has a minimap, a zoom percentage and the keys of the data-store view.

## How it is built

| Phase | Title | What it does |
|---|---|---|
| 1 | Fixture, seams and failing tests | Edge-case fixture; seams; T-1 – T-11 red. |
| 2 | Scanner | Interface members; full parameter parsing. |
| 3 | Contract and signatures | Contract rule, signature object, operations, calls, counts. |
| 4 | Pages | Service contract section; contract count. |
| 5 | The viewer | Six modules, levels, minimap, navigation, panels, trace marks. |
| 6 | Documents and sample | SKILL.md, README, system-ontology.md; regenerated sample. |
| 7 | Validation | Full suite, node --check, headless render. |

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

## Tests

Level light: each Proof test fails first and then passes. No mutant checks.

| ID | Type | Class | Traces to | What must be true |
|---|---|---|---|---|
| T-1 | unit | proof-1 | R-1 | `IBookingManager` has methods `Book` and `Cancel`; `Cancel` has params `[{type: "int", name: "bookingId"}]` and returns `Task`; `IShowcaseEngine` has 6 methods, two named `Run`; `IMarkerEngine` has none |
| T-2 | unit | proof-1 | R-2 | `params string[] tags` → type `string[]`, modifier `params`; `out Fixture.Contracts.BookingDto found` → modifier `out`; `ref int start` → modifier `ref`; `int step = 1` → default `1`; `string? note = null` → nullable, default `null`; `(int Low, int High) range` stays one parameter of type `(int Low, int High)`; `[FromBody] Req r` → type `Req` |
| T-3 | unit | proof-1 | R-3 | `BookingManager` contract = `Book`, `Cancel` from `IBookingManager`, `declared`; `PricingEngine` contract = `Price` only (not `Surcharge`); `ShowcaseEngine` contract = the 6 methods of `IShowcaseEngine` plus `Count` of `IShowcaseBase`, nothing from `IDisposable`, not `Helper`; `LooseEngine` contract = `Round`, `inferred`, reason "no codebase interface: public methods"; `MarkerEngine` contract = `[]` |
| T-4 | unit | proof-1 | R-4 | `Cancel` → text `Task Cancel(int bookingId)`, returns `{type: "Task", unwrapped: null, async: true}`; `Book` → returns `unwrapped` `Fixture.Contracts.BookingDto`, `models` `[BookingDto]`; `TryFind` → parameter `found` modifier `out`, models `[BookingDto]`; `First` → generics `["T"]`; `Range` → parameter `step` default `1` |
| T-5 | unit | proof-1 | R-5 | `BookingManager.Cancel` operation has `signature.text` `Task Cancel(int bookingId)`, `contract` `IBookingManager.Cancel`, `takes` `[]`, `returns` `[]`; the call `BookingManager.Book → PricingEngine.Price` has `signature.text` `decimal Price(int eventId)` |
| T-6 | unit | proof-1 | R-6 | `format` is `speccen.ontology.components/1`; `counts.contract_methods` equals the sum of contract lengths; every key the model had before this change is still present with the same value on the fixture (`takes`, `returns`, `operations` names, `calls` ids) |
| T-7 | unit | proof-1 | R-7 | `components/BookingManager.md` has `## Service contract` with `` `Task Cancel(int bookingId)` `` and the operation line `- Signature:`; `components/LooseEngine.md` says the contract is inferred; `MarkerEngine.md` says "None."; `summary.md` components table has a `Contract` column with `2` for `BookingManager` |
| T-8 | unit | proof-1 | R-8, R-9, R-10 | `view.html` holds the six modules, the `Names`/`Contract`/`Signatures` buttons, `#minimap`, `#pct`, `#side-toggle`; the embedded data has `contract` on every component and no unescaped `</`; no external URL |
| T-9 | unit | proof-1 | R-8 | run in `node`: at Names every component box is 210 × 46; at Contract `BookingManager` is taller than at Names by 2 rows; at Signatures the `ShowcaseEngine` box is wider than 210 and at most 460; a line longer than the cap ends in "…"; table boxes are the same at all levels |
| T-10 | unit | proof-1 | R-9, R-10 | run in `node`: `marks(data, "BookingManager.Book")` holds the method rows `PricingEngine.Price` and `VenueAccess.Get`; the layout bounds contain every placed box (the minimap draws from them) |
| T-11 | unit | proof-1 | R-11 | `SKILL.md` names "service contract", "Signatures" and the minimap; the sample `components.json` has `BookingManager.Cancel` with `signature.text` `Task Cancel(long bookingId)` 14 components have a `declared` contract, `BookingsController` has `Post`, `Delete`, `CheckIn` as `inferred`, `HarbourDbContext` has an empty contract; the committed sample equals a fresh `make_sample.py` build |

## Not covered

- Pointer interaction (drag on the minimap, double-click zoom, keys) is not driven by a test; the headless render at accept shows it draws, and the pure functions behind it are proved (T-9, T-10).
- The level stored in `localStorage` is not tested across page loads.
- Explicit interface implementations (`Task IFoo.Bar()`), default interface methods and C# 11 static abstract members are not in the fixture.
- Real codebases with source generators or partial interfaces across files beyond the fixture.
