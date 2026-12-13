---
type: Reference
phase: "08 — Reference"
status: COMPLETE
description: Reduced Markdown projection of reference.html, the technical reference for the service contract, the signature record and the three detail levels with minimap in the components ontology view
---

# Service contract and navigation in the component ontology view

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md) · [HTML reference](./reference.html) · [Intent specification](../phase-04-specification/specification.html)

---

> This is the reduced view. It carries the headings, prose, tables and links. The diagrams are drawn in HTML only. `reference.html` is the full, authoritative reference.

The components layer now records the service contract of every component. Each method has its ordered parameters and its return type. The view shows the contract at three detail levels, with a minimap and the navigation of the data-store view. This page shows how the skill works, how the data is shaped, and why each choice was made.

- **83/83** — tests in tests/arch-ontology pass (11 new: T-1 – T-11)
- **37** — contract methods in 17 components (sample)
- **/1** — format id unchanged: speccen.ontology.components/1
- **0** — keys removed or changed in components.json
- **3** — detail levels: Names, Contract, Signatures
- **2** — commits: `e7bbd31` tests, `d3311c6` feature

Test level: light. Each test failed first (`e7bbd31`) and passed after the feature (`d3311c6`). No mutant checks ran at this level. All facts on this page come from the code at `d3311c6`.

Read from the top. Each section goes one level deeper. Stop at any level: the picture at that level is complete.

## Where the skill lives

The skill `skills/arch/arch-ontology-components/` maps a .NET and EF Core codebase into the components layer of the system ontology. It reads the C# source as text. It never builds or runs the code.

A person opens `view.html`. An agent or a script reads `components.json` and the Markdown pages. The data-store skill is a separate skill. The components view links to its table pages. Its viewer was the benchmark for this change.

Before this change, the scanner skipped every interface method. All 14 interfaces of the sample had no methods. The view showed only Manager operations, as lists of model names.

> **Diagram** (C4 level 1 context diagram of the components skill) — drawn in `reference.html` only.
>
> **C4 · L1 Context.** The highlighted skill and its output changed. The C# source and the data-store ontology did not change. The skill reads the schema of the data store, and the view links to the data store's own view.

## The parts of the skill

The skill is a pipeline of three stages, run by one CLI. Standard library only (standing ADR `code_layer_stdlib_scanner`).

- **scan** — `scan_csharp.py` turns C# source into facts: types, members, dependencies, calls.
- **build** — `component_model.py` turns facts and a taxonomy into the model and the Markdown pages.
- **render** — `render_view.py` turns the model into one self-contained `view.html`. It inlines the six viewer modules.

This change touched every stage. It did not touch the CLI, the taxonomy or the index script.

> **Diagram** (C4 level 2 container diagram of the skill and its output files) — drawn in `reference.html` only.
>
> **C4 · L2 Containers.** Highlighted parts changed. Muted parts did not. The model stage writes `components.json` and the pages. The render stage writes `view.html`. The index script reads only `format`, `codebase`, `taxonomy`, `data_store` and `counts` (`skills/arch/ontology_index.py:67`).

### Service contracts and component APIs

This skill is a script and a static page. It is not a service. It has no DI registration, no business service contract and no host. This page does not invent one.

The skill has three boundaries and one component API.

| Boundary | Kind | Where | Consumers |
|---|---|---|---|
| CLI `inspect_components.py` | Entry point | `scripts/inspect_components.py` | The developer, an agent. Exit codes: 0 written, 2 usage or input error, 4 a configuration value would have been written. |
| `components.json` | File format `speccen.ontology.components/1` | Written by `component_model.render` | Agents, scripts, `view.html`, the index script. |
| Component pages | Markdown format | `summary.md`, `components/<Name>.md` | Agents and people who read selectively. |
| Module `Layout` | Component API (internal) | `viewer/layout.js`: `sizes`, `cut`, `place`, `marks` | `draw.js`, `app.js`, and the Node tests T-9 and T-10. It reads no DOM. |

The Python functions `scan`, `build`, `render` and `pages` form the internal API between the stages. The tests and `examples/components-ontology/make_sample.py` call them.

The service contracts that this reference describes belong to the scanned C# code. The skill reads them and records them. The sample codebase shows the split: 14 components host a *declared* service contract (an interface in the source). The two controllers host an *inferred* contract (their public methods). `HarbourDbContext` has an empty contract. See section 5.

## Every function and module on the path

The left frame shows the Python path from a C# source line to a contract entry and a page. The right frame shows the viewer modules. A new element is highlighted. A rewritten one is highlighted too. A muted one did not change.

> **Diagram** (C4 level 3 component diagram of the Python functions and the viewer modules) — drawn in `reference.html` only.
>
> **C4 · L3 Components.** The accent arrows show the call path from a source line to a page and to the view. `Layout` is the only viewer module without DOM access. That is why a Python test can run it in Node.

| Element | Where | What it does now |
|---|---|---|
| `_members()` | `scan_csharp.py:277` | Keeps a member without a body when the type is an interface or the member is `abstract` (`:302`, `:312`, `:318`). Records `generics` per method. |
| `params()` | `scan_csharp.py:221` | Splits the list on top-level commas (`_split_params` `:193`), finds a default at the top-level `=` (`_default_at` `:208`). Returns `type`, `name`, `modifier`, `nullable`, `default`. Keeps `[]` and tuples. |
| `signature()` | `component_model.py:235` | Builds the `signature` object from a scanned method: one-line `text`, `generics`, ordered `parameters`, `returns`. Unwraps `Task` and `ValueTask`. |
| `contract()` | `component_model.py:263` | Applies the contract rule (section 5). Returns the entries of one component. |
| `contract_link()` | `component_model.py:284` | Finds the interface method with the same name and the same parameter types. Gives `<Interface>.<Method>` or null. |
| `build()` | `component_model.py:190` | Puts `contract` on each component (`:308`), `signature` and `contract` on each operation (`:310-311`), `signature` on each call (`:393`), and `contract_methods` in `counts` (`:583`). |
| `component_page()`, `summary_page()` | `component_model.py:712`, `:618` | Write the "Service contract" section, the `- Signature:` and `- Contract:` lines, and the "Contract" column. |
| `Layout` | `viewer/layout.js:4-54` | Box content and size per level, column placement, text cut, trace marks. |

## From a source line to a box on the screen

The run below follows one method: `Task Cancel(long bookingId);` in the interface `IBookingManager`, at `examples/components-ontology/src/Managers/BookingManager.cs:10`. Solid arrows are calls. Dashed arrows are returns. Highlighted steps are new behaviour.

> **Diagram** (C4 level 4 runtime sequence from the scan to the contract, the pages and the view) — drawn in `reference.html` only.
>
> **C4 · L4 Runtime.** Steps 3, 6 and 12 are the new behaviour. Step 3 reads the interface method. Step 6 builds the contract entry. Step 12 sizes the box for the chosen level and draws the minimap.

| Step | What happens | Where |
|---|---|---|
| 3 | The scanner sees a member that ends in `;` in an interface. Before this change it skipped the member. Now it keeps the member and parses its parameters. | `scan_csharp.py:302-320` |
| 6 | The class lists `IBookingManager` as a base. The interface is in the scanned source. Its three methods become three `declared` contract entries. | `component_model.py:263-282` |
| 8 – 10 | The CLI writes the three file kinds. Before it writes, it checks every output for a configuration value. It writes nothing if it finds one (exit code 4). | `inspect_components.py:89-105` |
| 12 | The page reads the level from `localStorage` (default `contract`). It sizes each box, places the columns, draws the boxes and the edges, and draws the minimap. | `app.js:13`, `:86-94` |

## The contract entry and the signature object

The format id stays `speccen.ontology.components/1`. The change only adds keys. No key is removed. No key changes its meaning. Test T-6 proves it on the fixture.

### Where the new keys sit

| Place in components.json | New key | Holds |
|---|---|---|
| `components[]` | `contract` | A list of contract entries. Every classified component has the key. The list can be empty. |
| `components[].operations[]` | `signature`, `contract` | The same signature object. `contract` is `"<Interface>.<Method>"` when the method is in the contract, else null. |
| `calls[]` | `signature` | The signature of the called method. Null when the target method is not found. |
| `counts` | `contract_methods` | The sum of the contract lengths. |

### The contract entry

| Key | Type | Meaning |
|---|---|---|
| `name` | string | The method name. Overloads are separate entries. |
| `interface` | string or null | The interface that declares the method. Null for an inferred entry. |
| `file`, `line` | string, number | Where the method is written (the interface line for a declared entry). |
| `provenance` | `declared` or `inferred` | `declared`: read from an interface in the source. `inferred`: public methods of a class without such an interface. |
| `reason` | string | Only on an inferred entry: `no codebase interface: public methods`. |
| `signature` | object | See below. |

### The signature object

| Key | Meaning |
|---|---|
| `text` | The method in one line: `<return type> <Name><generics>(<modifier> <type> <name> = <default>, …)`. Single spaces. No attributes. |
| `generics` | Method type parameters, for example `["T"]`. |
| `parameters[]` | In source order. Each has `name`, `type` (as written, without the modifier), `modifier` (`ref`, `out`, `in`, `params`, `this` or null), `nullable`, `default` (as written, or null) and `models` (the model types in the type). |
| `returns` | `type` as written, `unwrapped` (without `Task<>` or `ValueTask<>`; null for a plain `Task`), `async`, `models`. |

### Worked example: BookingManager and Cancel

The committed sample has the interface `IBookingManager` at `Managers/BookingManager.cs:7-12`. The class `BookingManager` implements it. The method `Cancel` is at line 10 in the interface and at line 43 in the class. This is the contract entry in `examples/components-ontology/ontology/components/harbour_events/components.json`.

```
"contract": [
  { "name": "Cancel", "interface": "IBookingManager",
    "file": "Managers/BookingManager.cs", "line": 10, "provenance": "declared",
    "signature": {
      "text": "Task Cancel(long bookingId)", "generics": [],
      "parameters": [ { "name": "bookingId", "type": "long", "modifier": null,
                        "nullable": false, "default": null, "models": [] } ],
      "returns": { "type": "Task", "unwrapped": null, "async": true, "models": [] } } },
  … Book (line 9), JoinWaitlist (line 11)
]
```

The operation `BookingManager.Cancel` (line 43) carries the same `signature` and the link `"contract": "IBookingManager.Cancel"`. Its `takes` and `returns` stay as they were: both are empty, because `long` and `Task` are not model types. That empty pair is why the old view said "takes none · returns none". The signature now holds the facts that the two lists could not hold.

A call carries the signature of its target. The call `BookingManager.Book → PricingEngine.Price` (`Managers/BookingManager.cs:35`) holds `decimal Price(object ticketType, int quantity)`. The component page `components/BookingManager.md` shows the entry as a line:

```
- `Task Cancel(long bookingId)` — `IBookingManager` · `Managers/BookingManager.cs:10` · declared
```

### The contract rule

Every classified component has a contract. The rule decides which methods the contract holds.

> **Diagram** (Decision diagram of the contract rule with three sample outcomes) — drawn in `reference.html` only.
>
> **Argument diagram · the contract rule.** One test decides the branch: does the class list an interface that the scan found in the source? The three sample outcomes on the right come from the committed sample: 14 components are declared, 2 controllers are inferred, and `HarbourDbContext` has no public methods and no interface of its own. Interface properties and events are not recorded.

### Why the signature nests in one object

Operations already had `takes` and `returns`. Both are lists of model names. A flat new `returns` with the full return type would give one key two meanings. The Phase 03 gate check recorded this correction. The method record therefore nests parameters and return type under one `signature` object.

> **Diagram** (Argument diagram comparing flat new keys with the nested signature object on an operation) — drawn in `reference.html` only.
>
> **Argument diagram · nesting.** The left side is an illustration of the correction in the Phase 03 gate check, not a code path. The right side is the real shape of the operation in the sample.

## Three detail levels, a minimap and the navigation of the benchmark

The component boxes size themselves to their content. `Layout.sizes` computes the width, the height and the method rows of each box per level (`layout.js:17-26`). Table and API boxes never change.

| Level | Component box | Rule |
|---|---|---|
| `names` | 210 × 46 px | Name and a sub line, as before. |
| `contract` (default) | 210 px wide, 46 px + 18 px per method | One row per contract method, with the method name. |
| `signatures` | 210 to 460 px wide, same height as Contract | One row per method with `signature.text`. The width follows the longest line at 7 px per character plus 24 px. A line over the cap ends in "…". The full text is in the row's tooltip and in the panel. |

> **Diagram** (Argument diagram: the BookingManager box at each detail level and the Cancel panel before and after) — drawn in `reference.html` only.
>
> **Argument diagram · what the reader sees for Cancel.** At Names the box looks as before. At Contract and Signatures the box shows the method. The panel shows the full signature and the contract link. The old "takes none · returns none" line stays, because the old lists stay. The sizes in the diagram are the sizes `Layout.sizes` returns for the sample: 210 × 46, 210 × 100 and 346 × 100. T-9 proves the same rules on the fixture.

### Navigation

| Control | Behaviour | Where |
|---|---|---|
| Level buttons | Set `st.level`, store it per codebase in `localStorage`, rebuild and refit the view. | `app.js:255-257` |
| Zoom percentage, `+`, `-`, `0`, Fit | Zoom between 0.08 and 4. `0` fits the diagram. | `app.js:37-47`, `:273-282` |
| Double-click | On a box: zoom to the box. On empty space: zoom in by 1.6. | `app.js:79-83` |
| Minimap | One rectangle per box and the visible area. Click or drag to centre the view there. | `minimap.js`, `app.js:28` |
| Sidebar toggle, theme | The sidebar collapses. The theme (system, light, dark) is stored per codebase. | `app.js:258-269` |
| Zoom below 0.45 | The view shows only the box name (`svg.lod-low`). The text nodes stay in the page; CSS hides them. | `app.js:32`, `viewer.css:70-71` |
| Trace | A click on an operation marks the reached boxes and edges. At Contract and Signatures it also marks the reached method rows. For `BookingManager.Book` the sample marks 13 rows: the operation and its 12 reached methods. | `app.js:102-117`, `layout.js:47-53` |
| Deep links | `#c=<component>`, `#o=<Component.Operation>`, `#m=<model>`. | `app.js:288-291` |

The view does not bring two benchmark features: dragging boxes and "Reset layout". The Architect's scope left them out (DD-6).

### Usage

Run the CLI on a C# source folder. Open the written `view.html` in a browser. The page needs no server and makes no external request.

```
python skills/arch/arch-ontology-components/scripts/inspect_components.py <source-folder> \
    --name <codebase> [--taxonomy <file>] [--data-store <name>] [--root <repo-root>]
python -I examples/components-ontology/make_sample.py     # rebuild the committed sample
```

Configuration: the default taxonomy is `taxonomies/idesign.json`. The skill has no other setting. It uses no dependency outside the Python standard library. The tests that run `layout.js` need `node`; they skip with a stated reason when `node` is not on `PATH`.

## Decisions, alternatives and verdicts

The bundle ran in autonomous mode. The delegate took each decision and the Architect reviewed all of them in one review round. Every decision below is ADOPTED by the Architect. Four became ADRs with status DECIDED. No prototype ran in Phase 03.

The ADRs record each decision and its basis. They do not record a reason per rejected option. The "why not" column below states the effect of each option from the Phase 02 findings and the test scenarios.

### The four ADRs

| ADR | Status | Reach | Decision in one line | Delegated decisions |
|---|---|---|---|---|
| [service_contract_for_every_component](../adrs/2026-12-13.service_contract_for_every_component.md) | DECIDED | binding (B-1) | Every classified component has a `contract`: the methods of the scanned interfaces it implements, else its public methods as `inferred`. | DD-3, DD-7 · ADOPTED |
| [contract_method_record](../adrs/2026-12-13.contract_method_record.md) | DECIDED | binding (B-1) | A method records a `signature` object with text, generics, ordered parameters and return type. Operations and calls carry it. `takes` and `returns` stay. | DD-4, DD-12, DD-13 · ADOPTED |
| [additive_components_format](../adrs/2026-12-13.additive_components_format.md) | DECIDED | binding (B-6) | The new keys go under `speccen.ontology.components/1`. No key is removed or changed. `counts` gains `contract_methods`. | DD-8 · ADOPTED |
| [view_logic_tested_with_node](../adrs/2026-12-13.view_logic_tested_with_node.md) | DECIDED | binding (B-4) | The pure layout functions run in `node` from a Python unit test. No npm package. | DD-21 · ADOPTED |

### Alternatives not taken

| Decision | Taken | Not taken | Why not |
|---|---|---|---|
| Which methods form the contract (DD-3, DD-7) | Methods of every scanned interface the class lists, with the interfaces those extend. Framework interfaces left out. Fallback: public methods, `inferred`. | The class's public methods, always | They show the implementation, not the interface. T-3 expects `ShowcaseEngine` to hold its interface methods but not `Helper`. |
| Which methods form the contract (DD-3, DD-7) | Methods of every scanned interface the class lists, with the interfaces those extend. Framework interfaces left out. Fallback: public methods, `inferred`. | Only the component's own `I<Name>` | It misses methods that come from a base interface, such as `Count` of `IShowcaseBase` (T-3). In the sample every component has at most one own interface, so the sample alone cannot show the gap; the fixture does. |
| Which methods form the contract (DD-3, DD-7) | Methods of every scanned interface the class lists, with the interfaces those extend. Framework interfaces left out. Fallback: public methods, `inferred`. | Managers only (the operations) | The brief asks for "the public service contract methods" and names no role. The confirmed scope is "for all roles". |
| What a method records (DD-4, DD-12, DD-13) | A full `signature` object, also on operations and calls. | Model types only (the situation before) | It drops parameter names, order, primitive types and the `Task` wrapper. `Cancel` then shows "takes none · returns none". |
| What a method records (DD-4, DD-12, DD-13) | A full `signature` object, also on operations and calls. | Parameter types only | The brief asks for the parameters and the return type. |
| What a method records (DD-4, DD-12, DD-13) | A full `signature` object, also on operations and calls. | The type text only | It gives no structure for the next layer to read: no modifier, nullability, default or model link. |
| Format change (DD-8) | Additive under `/1`. | A new format id `/2` | No key changes meaning, and only this skill reads operations, calls and contracts. The index script compares the format id for equality (`ontology_index.py:67`), so a new id would need a change there for no gain. |
| How the logic is tested (DD-21) | `node` runs the pure functions from `unittest`. | A static page check only | It cannot prove sizes, the 460 px cap or the trace marks. The earlier bundle checked the view only by a headless render. |
| How the logic is tested (DD-21) | `node` runs the pure functions from `unittest`. | A JS test runner | It adds a dependency. The standing ADR `code_layer_stdlib_scanner` says no new dependency. |

### Smaller decisions that shaped the result

| Decision | Outcome | Not taken | Status |
|---|---|---|---|
| DD-5 Existing behaviour stays | `takes`, `returns`, deep links, one self-contained file, read-only code access | Replace `takes` and `returns` with the signature | ADOPTED |
| DD-6 Benchmark aids, no dragging | Zoom percentage, double-click, `+` and `-`, sidebar toggle | Full parity with dragging and Reset layout | ADOPTED |
| DD-9 Minimap is an adapted copy | `viewer/minimap.js`, no shared code | A shared module in `skills/arch/` | ADOPTED |
| DD-14 Long signatures | Grow to 460 px, then cut with "…" | Wrap lines; a fixed width | ADOPTED |
| DD-15 Level is remembered | `localStorage` per codebase, default `Contract` | Default `Names` | ADOPTED |
| DD-18 Viewer structure | Six modules and one state object, as the benchmark | Extend the three old modules in place | ADOPTED |
| DD-19 Zoom threshold | 0.45, as the benchmark | Another value | ADOPTED |
| DD-20 Signature text | One line, single spaces, no attributes | The source text verbatim | ADOPTED |
| DD-22 Deviation 1 | The earlier sample check stays red until the sample is regenerated | Regenerate the sample in plan phase 1 | ADOPTED |

### Verdicts

Each row states whether the change was needed, or whether it was a choice that could have gone elsewhere.

| Change | Verdict | Reason |
|---|---|---|
| Scanner keeps bodyless interface and abstract members | Required | Without it every interface has no methods. The sample had 14 empty interfaces (`scan_csharp.py:302`). |
| New `params()` | Required for correctness | The old parser turned `params string[]` into `params string`, broke tuples and dropped defaults (Phase 02 probe). |
| A contract on every component | Required by the brief | The rule that picks the methods is a choice. The ADR records it. |
| One nested `signature` object | Required for correctness | A flat `returns` object would clash with the existing `returns` list. |
| `takes` and `returns` stay | Required for compatibility | DD-5 and the additive format rule. |
| Additive under `/1` | Choice | A `/2` was possible. It would add cost and no benefit. |
| `layout.js` without DOM access | Required for the Node tests | ADR `view_logic_tested_with_node`. |
| Adapted copy of the minimap | Placement choice | Shared code was possible. Each skill inlines only its own `viewer/` folder. |
| Contract as default level, 0.45 threshold, remembered theme | Choice | They follow the benchmark and the Architect's wording. They are settings, not needs. |

### Deviation

**Deviation 1.** The view seam in `index.html` made the committed sample stale. The earlier sample check (`DocumentTests.test_documents_and_sample`) stayed red until plan phase 6 regenerated the sample. The plan text named T-11 where it meant the Node tests T-9 and T-10. No scenario, contract or scope changed. Decision: DD-22, ADOPTED.

**Lessons from this feature.** The first components bundle shipped with 14 empty interfaces, and nobody saw it: check the sample for empty collections. The headless render found that a level change must refit the view; unit tests did not find it. Read parameter text from the comment-free source, but split it on the string-blanked text: otherwise a comma inside a default string splits the parameter.

## What the skill does not do, how it stays safe, and how it is proved

### Known limits

| Limit | Effect |
|---|---|
| The scanner reads text, not syntax trees (it never builds the code). | The Phase 04 specification lists what the fixture does not cover: explicit interface implementations (`Task IFoo.Bar()`), default interface methods and C# 11 static abstract members. Real codebases with source generators, or with partial interfaces across files beyond the fixture, are also untested. |
| Only interfaces declared in the scanned source count. | Framework and package interfaces are left out. A class with only such interfaces gets an `inferred` contract. |
| Interface properties and events are not recorded. | The contract holds methods only (DD-7). |
| An inferred contract is every public method. | It can list helper methods. The entry says `inferred` and gives the reason. |
| A contract link matches by name and parameter types. | `contract_link()` (`component_model.py:284`) compares the parameter type text. A class method with the same types but a different meaning links too. |
| Box width is an estimate at 7 px per character. | The font can differ by system, so a line can be a little wider or narrower than its box (`layout.js:4`). |
| Below zoom 0.45 CSS hides the text, but the nodes stay. | A very large codebase at Signatures level still has many text nodes (Phase 02 estimate: thousands for hundreds of components). |
| Pointer behaviour is not driven by a test. | Minimap drag, double-click zoom and keys have no automated test. The pure functions behind them are tested (T-9, T-10). A headless render at accept showed that the page draws. |
| The stored level is not tested across page loads. | `localStorage` is read once at start (`app.js:13`). A blocked store falls back to `contract`. |
| Parameter defaults are recorded as written. | The secret check compares only values from `appsettings*.json` (`inspect_components.py:57`, `:89`). A literal in a C# default value is not checked. See the open point below. |

### Security

- **Names stay text.** The view shows names from a scanned codebase. `Core.svg` sets text with `textContent` (`core.js:9`). Panels build HTML only through `esc()` (`core.js:5`, `app.js:7`). The repository's security policy puts prompt-injection weaknesses in scope.
- **The data cannot close its script tag.** `embed_json` escapes `<`, `>`, `&`, U+2028 and U+2029 (`render_view.py:25`). `render()` refuses a viewer source that contains `</script` or `</style` (`render_view.py:36`). T-8 checks that the embedded data has no unescaped `</`.
- **No external request.** `view.html` has no external URL. T-8 checks it.
- **Read-only on the code.** The scanner reads files as text. It never builds or runs the code.
- **Configuration values are never recorded.** The CLI checks every output for a value from `appsettings*.json` and writes nothing if it finds one (exit code 4). This follows the standing ADR `configuration_values_never_recorded`.

### Error handling and performance

- The CLI returns a stated error and an exit code for bad input: 2 for usage, a missing folder or a bad file, 4 for a configuration value in an output.
- The scanner makes one regex pass per type body. Reading interface members adds at most the number of interface members. The cost stays linear in the source size.
- The same `components.json` gives a byte-identical `view.html`. The tests compare the committed sample with a fresh build (T-11).

### Tests

All 11 tests are Proof tests of class proof-1, in `ContractTests` in `tests/arch-ontology/test_components_ontology.py`. The test register shows 11 planned tests and no open divergence. Each test failed first on an assertion at `e7bbd31` and passed at `d3311c6`. The fixture gained `ShowcaseEngine.cs`, `LooseEngine.cs` and `MarkerEngine.cs` for the edge cases.

| ID | Requirement | Location | What it proves |
|---|---|---|---|
| T-1 | R-1 | `:460` | `IBookingManager` has `Book` and `Cancel`. `IShowcaseEngine` has 6 methods, two named `Run`. `IMarkerEngine` has none. |
| T-2 | R-2 | `:473` | Parameters: `params string[]`, `out`, `ref`, a default `1`, a nullable with default `null`, a tuple as one parameter, an attribute stripped. |
| T-3 | R-3 | `:487` | The contract rule for `BookingManager`, `PricingEngine` (no `Surcharge`), `ShowcaseEngine` (no `IDisposable`), `LooseEngine` (inferred), `MarkerEngine` (empty). |
| T-4 | R-4 | `:507` | Signature text and fields for `Cancel`, `Book`, `TryFind`, `First` (generics) and `Range`. |
| T-5 | R-5 | `:526` | The operation `Cancel` has the signature, the contract link and empty `takes` and `returns`. A call carries its target's signature. |
| T-6 | R-6 | `:536` | The format id is unchanged. `counts.contract_methods` is the sum of the contracts. Every earlier key keeps its value. |
| T-7 | R-7 | `:560` | The "Service contract" section, the `- Signature:` line, the inferred note, "None." and the summary column. |
| T-8 | R-8, R-9, R-10 | `:575` | The page holds the six modules, the level buttons, the minimap host, the zoom percentage and the sidebar toggle. The data is escaped. No external URL. |
| T-9 | R-8 | `:597` | In Node: sizes per level, the 460 px cap, the "…" cut, and table boxes unchanged. |
| T-10 | R-9, R-10 | `:624` | In Node: `marks(data, "BookingManager.Book")` holds `PricingEngine.Price` and `VenueAccess.Get`. The layout bounds contain every box. |
| T-11 | R-11 | `:643` | `SKILL.md` names the contract, Signatures and the minimap. The sample has the expected contracts. The committed sample equals a fresh build. |

**Open point for the Architect.** The signature records a parameter default as written in the C# source. The configuration-value check does not cover literals in source code. The bundle did not decide whether a default needs the same protection. This page records the point and does not settle it.

## Source map and basis

| Path | Role |
|---|---|
| `skills/arch/arch-ontology-components/scripts/scan_csharp.py` | Scanner. `params` `:221`, `_members` `:277`. |
| `skills/arch/arch-ontology-components/scripts/component_model.py` | Model and pages. `build` `:190`, `signature` `:235`, `contract` `:263`, `component_page` `:712`. |
| `skills/arch/arch-ontology-components/scripts/render_view.py` | Renders and inlines the six modules (`MODULES`, `:22`). |
| `skills/arch/arch-ontology-components/scripts/inspect_components.py` | CLI and file writer. |
| `skills/arch/arch-ontology-components/viewer/` | `core.js`, `model.js`, `layout.js`, `draw.js`, `minimap.js`, `app.js`, `index.html`, `viewer.css`. |
| `examples/components-ontology/` | The invented sample: `src/` and `ontology/components/harbour_events/`. Rebuilt by `make_sample.py`. |
| `tests/arch-ontology/test_components_ontology.py` | `ContractTests`, T-1 – T-11. |
| `skills/arch/arch-ontology-data-store/viewer/` | The benchmark. Not changed. |

- **Intent:** [Specification (Phase 04)](../phase-04-specification/specification.html): what the team set out to build. This page shows what was built.
- **ADRs:** [service_contract_for_every_component](../adrs/2026-12-13.service_contract_for_every_component.md), [contract_method_record](../adrs/2026-12-13.contract_method_record.md), [additive_components_format](../adrs/2026-12-13.additive_components_format.md), [view_logic_tested_with_node](../adrs/2026-12-13.view_logic_tested_with_node.md). All `DECIDED`.
- **Delegated decisions:** [DD-1 – DD-22](../delegated-decisions.md), all `ADOPTED`.
- **Test register:** [test-register.md](../test-register.md).
- **Standing decisions that bind the change:** `code_layer_layout` (files and format id), `code_layer_stdlib_scanner` (no new dependency), `provenance_on_every_link`, `configuration_values_never_recorded`.
- **Bundle basis:** phases 01 – 06 of this bundle, the four ADRs, `delegated-decisions.md`, the audience seeds (`doc-*.md` in phases 02, 04 and 06) and the durable store under `.speccen/decisions/`.
