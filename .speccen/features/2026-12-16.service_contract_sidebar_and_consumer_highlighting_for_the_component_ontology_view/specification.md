---
type: Specification
phase: "04 — Specification"
status: COMPLETE
description: Intent specification (reduced Markdown projection of specification.html)
---

# Service contract sidebar and consumer highlighting for the component ontology view — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md) · [HTML view](./specification.html) · [Reference — what was built](./reference.html)

---

Kind: feature · Mode: autonomous · Base: `8296ad7` · Requirements: 5 · Tests: 5 rows (level light) · Delegated decisions: 16 · Binding ADRs pending: 2

## What the change builds

- `components.json` gets the key `method_chains`. It holds a trace chain for every contract method and every operation. The key `chains` stays the same.
- The sidebar of the component view lists the service contract of every component, by role. Each component is a group that the reader can close. The sidebar has no separate Operations list.
- The reader can trace any method from the sidebar or with `#o=<Component>.<Method>`.
- A click on a component box marks the components that call it, and the edges from them.

## What already exists

- The skill writes `components.json`, Markdown pages and `view.html`. The view inlines six JavaScript modules. `Model` and `Layout` have no DOM access and a node test runs them. `app.js` wires the page, and no test runs it.
- Only a role that owns operations has operations. In the default taxonomy, that role is Manager. `chains` holds one entry per operation.
- Calls, data links and API links are recorded per method. A call gives its caller component and its target component.

## Decisions

| Id | Decision | Status |
|---|---|---|
| ADR `2026-12-16.chain_for_every_contract_method` | Every contract method has a trace chain in `components.json` (option B), as an additive change | binding placeholder — PENDING |
| ADR `2026-12-16.method_chains_key` | The chains go under the new key `method_chains`; `chains` keeps its meaning | binding placeholder — PENDING |
| DD-6, DD-7 | A click marks the direct callers only | MATERIAL — unconfirmed |
| DD-10 | The logic is pure functions in `layout.js` (standing decision `view_logic_tested_with_node`) | delegated |
| DD-11 | The Markdown pages do not change | delegated |
| DD-12 | The groups start open; the reader can close each one | MATERIAL — unconfirmed |
| DD-13 – DD-16 | Search rule, consumers rule, empty contracts, `#o=` for any method | delegated |

## How it is built

1. Seams and failing tests.
2. `method_chains` in the model: one walk helper for operations and all methods.
3. Pure viewer functions: `Model.chainOf` (with a fallback to `chains`), `Layout.contractList`, `Layout.paneHtml`, `Layout.consumers`.
4. Wiring in `app.js`, CSS and the page text.
5. `SKILL.md` and the regenerated sample.

## Requirements & acceptance scenarios

### Requirement R-1: A chain for every contract method
The skill SHALL write `method_chains` in `components.json`: one entry, keyed `Component.Method`, for every contract method and every operation of every component, with the fields `reaches`, `cycle`, `tables` and `apis`. The key `chains` SHALL keep only the operation entries, and every earlier key SHALL stay.

#### Scenario: Every method of the fixture has a chain
- WHEN the skill builds the fixture
- THEN `method_chains` has 17 keys, `ShowcaseEngine.Run` once for its two overloads, `Odd.Touch` included, and no key for `MarkerEngine`
- AND `method_chains["PricingEngine.Price"]` reaches `VenueAccess.Get` and the tables `venues.room` and `venues.venue`

#### Scenario: Edges of the walk
- WHEN a method has no outgoing call, or its chain has a cycle
- THEN `method_chains["VenueAccess.Get"].reaches` is empty, and `method_chains["AuditEngine.Record"].cycle` is true

#### Scenario: chains does not change
- WHEN the skill builds the fixture
- THEN `chains` has the keys `BookingManager.Book` and `BookingManager.Cancel` only, `method_chains["BookingManager.Book"]` equals `chains["BookingManager.Book"]`, and the format id is `speccen.ontology.components/1`

### Requirement R-2: The sidebar lists every component's service contract
The view SHALL list, per role in taxonomy order, every component of that role with each of its contract methods, as a group that starts open and that the reader can close. A search SHALL keep a component when its name or one of its method names contains the search text, and SHALL mark the matching methods. The sidebar SHALL have no Operations section.

#### Scenario: The full list
- WHEN the sidebar shows the fixture with an empty search
- THEN `ShowcaseEngine` has 7 method rows, two of them for `Run` with the same key, `MarkerEngine` shows "no contract methods", `unclassified` is the last section, and no section is called "Operations"

#### Scenario: A search
- WHEN the search text is `price`
- THEN only `PricingEngine` is listed and its `Price` row is marked
- WHEN the search text is `run`
- THEN `ShowcaseEngine` is listed and both `Run` rows are marked

#### Scenario: Names are text, not markup
- WHEN a component name contains `<`
- THEN the sidebar shows it escaped

### Requirement R-3: Any method can be traced
The view SHALL trace any key of `method_chains`, and SHALL fall back to `chains` when `components.json` has no `method_chains`.

#### Scenario: A trace from an Engine method
- WHEN the reader traces `PricingEngine.Price`
- THEN the marks hold the components `PricingEngine` and `VenueAccess`, the tables `venues.room` and `venues.venue`, and the methods `PricingEngine.Price` and `VenueAccess.Get`

#### Scenario: An empty chain
- WHEN the reader traces `VenueAccess.Get`
- THEN the marks hold the component `VenueAccess` and the method `VenueAccess.Get`

#### Scenario: An older file
- WHEN `components.json` has no `method_chains`
- THEN `BookingManager.Book` still traces, and `PricingEngine.Price` gives no marks

#### Scenario: An unknown key
- WHEN the key is not in the chains
- THEN the marks are empty

### Requirement R-4: A click on a component marks its consumers
The view SHALL, on a click on a component box, mark the distinct other components that call it, and the edges from them to the clicked component.

#### Scenario: The consumers of an Engine
- WHEN the reader clicks `PricingEngine`
- THEN `BookingManager` and the edge `BookingManager → PricingEngine` are marked

#### Scenario: More than one consumer, and a cycle
- WHEN the reader clicks `VenueAccess`
- THEN `BookingManager` and `PricingEngine` are marked
- WHEN the reader clicks `BookingManager`
- THEN `AuditEngine` is marked

#### Scenario: No consumer
- WHEN the reader clicks `MarkerEngine`, or the name is unknown
- THEN no component and no edge is marked

### Requirement R-5: Documents and sample
`SKILL.md` SHALL document `method_chains` and the new sidebar, the page legend SHALL say "Click a method to trace it", and the committed sample SHALL equal a fresh build.

#### Scenario: The sample
- WHEN the sample is built
- THEN `method_chains` has 37 keys, `method_chains["SeatingEngine.Assign"]` reaches `BookingAccess.AssignSeats` and `EventAccess.FreeSeats`, and the committed files equal the fresh files

## Tests

| ID | Requirement | Class | What it proves |
|---|---|---|---|
| T-1 | R-1 | proof-1 | `method_chains` on the fixture; `chains` and every earlier key unchanged |
| T-2 | R-2 | proof-1 | `contractList` and `paneHtml`: order, overloads, empty contracts, search, escaping, no Operations |
| T-3 | R-3 | proof-1 | `marks` for any method, an empty chain, the fallback, an unknown key |
| T-4 | R-4 | proof-1 | `consumers`: one, many, a cycle, none, unknown; edges match the drawn edges |
| T-5 | R-5 | proof-1 | `SKILL.md`, the legend text, the sample `method_chains`, the sample is current |

## Not covered

- The `app.js` wiring: event handlers, `remark`, the detail panel text. A manual browser check covers it.
- The visual look of the sidebar and the dimming.
- Performance with hundreds of components.
