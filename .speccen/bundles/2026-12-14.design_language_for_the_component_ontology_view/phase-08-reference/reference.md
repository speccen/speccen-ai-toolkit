---
type: Reference
phase: "08 — Reference"
status: COMPLETE
description: Reduced Markdown view of the technical reference for the role design language in the components ontology view — taxonomy role styles, role_styles, ClientApi and Generic, coloured boxes, blue table rectangles, Roles legend and coloured minimap
---

# Design language for the component ontology view — Reference

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md) · [Full reference (reference.html)](./reference.html) · [Intent specification](../phase-04-specification/specification.html)

---

> This file is the **reduced view**. [`reference.html`](./reference.html) is the full, authoritative reference. It holds the seven diagrams (L1 context, L2 containers, L3 components, L4 runtime, and three argument diagrams). This file lists each diagram with a one-line description and carries the headings, prose, tables and links.

Each component box in `view.html` now has the colour of its role. A role gets its colour from an optional `style` in the taxonomy file. The script checks the colour and copies it into `components.json` as `role_styles`. The view reads the colour from that key. Tables are blue rectangles. A Roles legend and the minimap show the same colours.

**Facts.** 93 of 93 tests in `tests/arch-ontology` pass (83 before, 10 new: T-1 – T-10). 7 default roles have a fill, plus the table colour. The format id stays `speccen.ontology.components/1`. 0 keys are removed or changed in `components.json` or the taxonomy file. 22 delegated decisions are ADOPTED and 1 is OVERRIDDEN (DD-12). 7 binding ADRs are DECIDED.

Test level: light. T-2 – T-10 failed first (`b02f4ba`) and passed after the feature (`f2c902b`). Iteration 2 (`17b1877`) changed tables from cylinders to rectangles. No mutant checks ran at this level. Base of the change: `03790dc`. Every fact was read in the code at `b266e07` (branch `feat/component-design-language`), and the 93 tests were run at that commit.

## 1 · Context (L1)

The skill `skills/arch/arch-ontology-components/` maps a .NET and EF Core codebase into the components layer of the system ontology. It reads the C# source as text. It never builds or runs the code.

A person opens `view.html`. An agent or a script reads `components.json` and the Markdown pages. The person also owns the taxonomy file. The taxonomy file decides which roles exist and, since this change, which colour each role has.

Before this change, every component box had the same neutral fill. The view showed the role only in the column title. `components.json` carried the role names and nothing else about a role, so the view had no data to colour a box with.

The Architect sent a legend of eight coloured shapes: Client, Client API, Manager, Engine, Access, Schema, Utility and Generic. This change builds that legend as a design language for the view. Seven items are roles with a colour. Schema is not built yet (section 7, open item O-7).

**Service contract.** This skill has no business service contract. It is a script and a static page, with no controller and no DI registration. Its callable surface is a component API (section 3).

*Diagram (HTML): L1 Context.* The person, the C# source and the taxonomy file feed the skill. The skill writes `components.json` and `view.html`, and joins the data links to the data store's `schema.json`. Changed: the taxonomy file format, the skill and its output.

## 2 · Containers (L2)

The skill is a pipeline of standard-library Python scripts and a browser view with no build step. The CLI runs three stages.

- **scan** — `scan_csharp.py` turns C# source into facts. Not changed.
- **build** — `component_model.py` turns facts and a taxonomy into the model and the Markdown pages. Changed: it checks a role style and writes `role_styles`.
- **render** — `render_view.py` inlines the six viewer modules, the CSS and the data into one `view.html`. Not changed. The six modules are the same, so the new viewer code travels with no change to the renderer.

The default taxonomy `taxonomies/idesign.json` changed: two new roles and a fill on all seven roles. Five viewer files changed: `layout.js`, `draw.js`, `minimap.js`, `app.js`, with `index.html` and `viewer.css`. `core.js` and `model.js` did not change.

*Diagram (HTML): L2 Containers.* Changed: `component_model.py`, `idesign.json`, `viewer/`, `components.json`, `view.html`. Unchanged: `inspect_components.py`, `scan_csharp.py`, `render_view.py`, the page files of the output folder (except the two controller pages, which now show role ClientApi).

## 3 · Components (L3)

The colour travels along one path. The taxonomy file holds it. `load_taxonomy` checks it. `build` copies it. The viewer reads it from the model and decides the fill and the text colour in one pure function, `Layout.look`.

Pure decisions live in `layout.js`, which has no DOM access. This follows the standing decision `view_logic_tested_with_node`. `node` runs those functions in the tests.

*Diagram (HTML): L3 Components.* `load_taxonomy` to `build` to `render_view.render` in Python. In the viewer, `app.js` calls `Draw.render(…, data)`, `Layout.look`, `Layout.legend` and `Minimap.draw(…, looks)`. `Draw.render` calls `Layout.look` for each box. `model.js` is unchanged.

### Service contracts and component APIs

The skill has **no service contract**. A service contract exposes a business capability through a registered service. This skill is a script and a static page. It registers no service. This section does not invent one.

The skill has a **component API**: functions that other modules and the tests call. Each entry point is hosted by one module.

| Entry point | Hosted in | Purpose | Result |
|---|---|---|---|
| `load_taxonomy(path)` | `component_model.py` | Reads and checks a taxonomy file. Checks a role `style` when present. | The taxonomy as a dict. Raises `ValueError` on a bad file or style. |
| `build(facts, taxonomy, codebase, schema=None, certified=None, classification=None, data_store=None)` | `component_model.py` | Builds the model. Copies each role style into `role_styles`. | The model that becomes `components.json`. |
| `render(model)` | `render_view.py` | Inlines CSS, JavaScript, title and data into the page template. | The HTML text of `view.html`. |
| `Layout.ink(fill)` | `layout.js` | Picks black or white text by WCAG contrast. | `"#000000"`, `"#FFFFFF"` or `null` for a value that is not `#RRGGBB`. |
| `Layout.look(node, data)` | `layout.js` | Decides the look of one node. | `{fill, ink, shape}`. A table gets `#4472C4`. A component gets its role fill, or `null`. |
| `Layout.legend(data)` | `layout.js` | Lists the legend entries. | One entry per styled role in taxonomy order, then `Tables`. Each entry has `label`, `fill` and `shape`. |
| `Draw.render(svg, graph, sizes, placed, onNode, data)` | `draw.js` | Draws the boxes and edges. The sixth argument `data` is new. | The node, edge and row elements. |
| `Minimap.create(host, onCenter).draw(pos, sizes, bounds, sel, looks)` | `minimap.js` | Draws the overview. The fifth argument `looks` is new. | One rectangle per node, filled with its look. |

The command line is `inspect_components.py`. Its exit codes are 0 (written), 2 (usage or input error, including a bad taxonomy or style) and 4 (an output would contain a configuration value). It did not change.

## 4 · One run (L4)

One run goes through three stages. At the first stage, the CLI loads the taxonomy. A bad style stops the run here with exit code 2, and nothing is written. At the second stage, `build` writes the model, and `render` writes the page. At the third stage, the person opens the page, and the viewer draws each node.

*Diagram (HTML): L4 Runtime sequence.* Calls in order: `load_taxonomy(path)` (returns the taxonomy or `ValueError`); `build(facts, taxonomy, …)` (returns the model with `role_styles`); `render(model)` (returns the `view.html` text); the person opens the page; `Draw.render(…, data)` calls `Layout.look(node, data)` for each box and gets `{fill, ink, shape}`; `app.js` calls `Layout.look` and `Layout.legend(data)`; `app.js` calls `Minimap.draw(pos, sizes, bounds, sel, looks)`. `Layout.look` is a pure function of the node and the model, so both calls give the same result.

## 5 · Data model and formats

Two files carry the colour. Both changes are additive: no key is removed, and no key changes meaning (ADR `format_changes_stay_additive`).

### Taxonomy file: the optional style

A role in the taxonomy file may have a `style`. The style is an object with one key, `fill`. The value is a colour in the form `#RRGGBB`. A role without a style keeps the neutral box. A taxonomy without any style still works.

```json
{
  "name": "Manager",
  "recognise": { "suffixes": ["Manager"], "folders": ["Managers"] },
  "owns_operations": true, "accesses_data": false, "accesses_external": false,
  "may_call": ["Engine", "ResourceAccess", "Utility", "Generic"],
  "style": { "fill": "#FFC000" }
}
```

### components.json: role_styles

`build` writes `role_styles`: role name to `{"fill": "#RRGGBB"}`, for every role that has a style, in taxonomy order. The value is `{}` when no role has a style. The role `unclassified` never has an entry. The format id stays `speccen.ontology.components/1`.

```json
"role_styles": {
  "ClientApi": {"fill": "#ED7D31"}, "Client": {"fill": "#70AD47"},
  "Manager": {"fill": "#FFC000"},   "Engine": {"fill": "#FFC000"},
  "ResourceAccess": {"fill": "#ADB9CA"}, "Utility": {"fill": "#7030A0"},
  "Generic": {"fill": "#7F6000"}
}
```

### The default taxonomy: seven roles

The order of the roles is the order of classification and also the order of the columns. The first rule that matches wins. `ClientApi` must come before `Client`, because a controller in a `Clients/` folder would otherwise match `Client` first.

| # | Role | Fill | Text | Recognised by | May call |
|---|---|---|---|---|---|
| 1 | `ClientApi` (new) | `#ED7D31` | black | suffix `Controller`, `Endpoint` | Manager, Utility, Generic |
| 2 | `Client` | `#70AD47` | black | suffix `Function`; folder `Clients` | ClientApi, Manager, Utility, Generic |
| 3 | `Manager` | `#FFC000` | black | suffix `Manager`; folder `Managers` | Engine, ResourceAccess, Utility, Generic |
| 4 | `Engine` | `#FFC000` | black | suffix `Engine`; folder `Engines` | ResourceAccess, Utility, Generic |
| 5 | `ResourceAccess` | `#ADB9CA` | black | base type `DbContext`; suffix `Access`, `ResourceAccess`, `Repository`; folder `Access`, `ResourceAccess` | Utility, Generic |
| 6 | `Utility` | `#7030A0` | white | suffix `Utility`; folder `Utilities` | Generic |
| 7 | `Generic` (new) | `#7F6000` | white | no rule: only `classification.json` assigns it | Utility |
| — | Tables (not a role) | `#4472C4` | white | every table node, in every taxonomy | — |

Every role may call `Generic`, and `Generic` may call `Utility`. The text colour in the table is the result of `Layout.ink`, not a stored value. Manager and Engine share one fill, as the legend shows.

The committed sample `examples/components-ontology/` has 17 components: 7 ResourceAccess, 4 Manager, 3 Engine, 2 ClientApi and 1 Utility. It has no `Client` and no `Generic` component. The two controllers moved from `Client` to `ClientApi`. The sample has 15 tables.

## 6 · The view

`Layout.look(node, data)` returns the look of one node. Three cases exist.

- **Table node.** Fill `#4472C4`, text by contrast (white), shape `box`. This holds for every taxonomy, also a taxonomy with no style.
- **Component with a styled role.** The fill is the role fill. The text is black or white, whichever has the higher contrast with the fill.
- **Any other node.** No fill. This covers an unclassified component, a role with no style, and an external API node. The box keeps the neutral look of before: the unclassified box keeps its dashed border, and an API box keeps its green tint.

`Draw.render` puts the fill and the text colour on the node group as two CSS custom properties, `--role-fill` and `--role-ink`. A component group with a fill also gets the class `styled`. The stylesheet reads the properties: `.node.styled rect` and `.node.table rect` take `--role-fill`, and the matching text takes `--role-ink`. The view sets the colour only through style properties, never through HTML.

The same fill applies in the light, the dark and the system theme. Selection and trace change the stroke and the opacity. They do not change the fill, so a role colour and a trace mark do not compete. The layout is unchanged: safety-net test T-1 compares the sizes and positions of the fixture layout at three detail levels with a snapshot taken from the unchanged code.

### Roles legend and minimap

The sidebar has a **Roles** block, `#role-legend`, above the line legend. `app.js` builds it from `Layout.legend(data)`: one swatch and name for each styled role, in taxonomy order, then `Tables` as a box. The legend lists every styled role, also a role with no component in this codebase. A taxonomy with no style gives only `Tables`.

The minimap fills each rectangle with the fill from `Layout.look`. A node without a fill stays grey. The selected node keeps the accent colour, so the selection stays visible.

## 7 · What changed, and why

The bundle ran in autonomous mode. The delegate took 23 decisions. The Architect reviewed them all in one round and answered "yes to all, record them into their ADRs" (log, 14:42). The status below is the status recorded in `delegated-decisions.md`. No decision is still `DELEGATED`. Seven of them are binding and have a decided ADR.

### Where the colour lives: alternatives not taken

Decision DD-9, ADR [role_style_in_taxonomy](../adrs/2026-12-14.role_style_in_taxonomy.md). The delegate marked it MATERIAL, and the Architect adopted it in the review.

| Option | Verdict | Why |
|---|---|---|
| **Optional `style.fill` on each taxonomy role, copied to `role_styles`** | taken | The colour travels with the role it belongs to. Any taxonomy brings its own colours. The viewer holds no role name. The taxonomy loader already accepted extra role keys, so no new input and no new CLI option is needed. |
| A separate palette file next to the taxonomy | not taken | It adds a second input and a second CLI option. A role and its colour then live in two files that can drift apart. |
| Colours in the viewer CSS, keyed by role name | not taken | It hard-wires the IDesign role names into the viewer. This breaks the standing decision `taxonomy_pluggable`: another taxonomy would get no colours, or wrong ones. |

### Argument 1 · The text colour is computed from the fill

Decision DD-16. A style has only `fill`. The text is black or white, whichever has the higher WCAG contrast ratio with the fill. `Layout.ink` computes the ratio for both candidates and takes the larger.

| Fill | Black text | White text | Chosen |
|---|---|---|---|
| Manager, Engine `#FFC000` | 12.79 | 1.64 | black |
| Generic `#7F6000` | 3.58 | 5.87 | white |
| Tables `#4472C4` | 4.45 | 4.72 | white |

The tables row is a close case. The rule decides it with no stored value. *Diagram (HTML): argument diagram with the three fills, each in black and white text, the chosen one ringed.*

### Argument 2 · fullmatch, not ^…$

Decisions DD-13 and DD-23, ADR [style_values_validated](../adrs/2026-12-14.style_values_validated.md). The first plan for the check was `^#[0-9A-Fa-f]{6}$`. In Python, `$` also matches before a final newline. So the value `"#FFC000\n"` passed the planned pattern. The implementation uses `HEX.fullmatch` with `#[0-9A-Fa-f]{6}`. `fullmatch` accepts exactly seven characters. This is Deviation 3. It was approved under delegation and became a lesson in the store.

The JavaScript check in `layout.js` uses `^…$` with no multiline flag. In JavaScript, `$` matches only at the end of the text, so a trailing newline fails there too.

*Diagram (HTML): argument diagram. The value `#FFC000` plus a newline has eight characters. The planned pattern accepts it. `fullmatch` rejects it with `ValueError` and exit code 2.* T-2 checks `red`, `{}`, `{"fill": "red"}`, `#FFF`, `#12345G`, an extra key, `</style>` and, since `dca9e7d`, the newline value `"#FFC000\n"`. That case fails against the first plan's pattern and passes with `fullmatch`.

### Argument 3 · The legend as sent, and what was built

The Architect sent a legend of eight coloured shapes: seven boxes and one cylinder (Schema, blue). Decision DD-4, ADR [legend_items_in_the_design_language](../adrs/2026-12-14.legend_items_in_the_design_language.md): all eight items are covered. The delegate first drew Schema as a cylinder, as the Tables column (DD-12). The Architect overrode this in review (log, 14:35): "a single should not be rendered as a database resource, but rather as a rectangle like outher component/resources;". The delegate read this as: a table is a rectangle, in the data colour. Iteration 2 (`17b1877`) made that change.

Then the Architect added (log, 14:40): "A schema abstraction should be drawn as a cylinder, we don't have this yet;". A schema is the grouping of tables, for example `billing` or `booking` in the sample. The view has no schema node. This is open item O-7, for a later feature.

| Legend item as sent | What the view draws now | Delta |
|---|---|---|
| Client (green box) | role `Client`, `#70AD47` | kept |
| Client API (orange box) | role `ClientApi`, `#ED7D31` | **new** |
| Manager (amber box) | role `Manager`, `#FFC000` | kept |
| Engine (amber box) | role `Engine`, `#FFC000`, the same colour as Manager | kept |
| Access (grey-blue box) | role `ResourceAccess`, `#ADB9CA` | kept |
| Schema (blue cylinder) | Tables column, rectangle, `#4472C4`; not a role | **changed** (cylinder overridden) |
| Utility (purple box) | role `Utility`, `#7030A0` | kept |
| Generic (brown box) | role `Generic`, `#7F6000`, no rule | **new** |
| — | a schema abstraction as a cylinder | **not built** (O-7) |

*Diagram (HTML): argument diagram with the legend on the left and the result on the right.*

### Other alternatives not taken

| Decision | Taken | Not taken, and why |
|---|---|---|
| Client API (DD-10, ADR [client_api_role](../adrs/2026-12-14.client_api_role.md)) | A new role `ClientApi`, before `Client`, with suffixes `Controller` and `Endpoint`. `Client` keeps `Function` and `Clients/`. | Leave controllers as Client and give ClientApi no default rule (only `classification.json` assigns it): a default run would never colour a box as Client API. Recognise ClientApi by the folders `Api` or `Controllers` only: the controllers of the sample are in `Clients/`, so they would not match. |
| Generic (DD-11, ADR [generic_role](../adrs/2026-12-14.generic_role.md)) | A role with no default rule. Only `classification.json` assigns it. Every role may call it. | A folder rule such as `Common` or `Shared`: no evidence in any codebase read. Leave Generic out until it has a meaning: the legend would lose an item (breaks DD-4). |
| Schema (DD-12, OVERRIDDEN) | Tables are rectangles in a fixed data colour, not a role. | A Schema role that classifies `DbContext` classes: it moves them out of ResourceAccess. A table style key in the taxonomy: not needed, because tables exist in every taxonomy. Cylinders for tables: the Architect overrode this. |
| Style keys and themes (DD-16) | Only `fill`, the same in every theme. Text by contrast. | A fill pair per theme, or a taxonomy `ink` key: more data for the person to keep right. |
| Style values (DD-13) | Exactly `#RRGGBB`. | Escape any string when drawing: the person's value would still reach the page. Accept CSS colour names: DD-13 decides one exact form, `#RRGGBB`, which one pattern checks. |
| Format (DD-8, ADR [format_changes_stay_additive](../adrs/2026-12-14.format_changes_stay_additive.md)) | An additive key `role_styles` in format `/1`. | A new format version with breaking changes: every reader of `components.json` would have to change. |
| Optional style (DD-7, ADR [style_is_optional](../adrs/2026-12-14.style_is_optional.md)) | A taxonomy without styles still works. | A required style in every taxonomy: every existing taxonomy file would break. |
| Reach of the language (DD-4) | All eight legend items. | Only the five roles the default taxonomy had. |
| Data to `Draw.render` (DD-22) | The model as a sixth argument. | Precomputed looks passed in. |

No prototype ran. The project configuration sets prototypes to 0, and no choice needed a spike.

### Verdicts

**required** means the request or a standing decision demands it. **correctness** means the code would be wrong without it. **choice** means a placement that could have lived elsewhere.

| Change | Verdict | Reason |
|---|---|---|
| Colour as a taxonomy `style` | required | The standing decision `taxonomy_pluggable` forbids role names in the viewer. The colour has to come with the taxonomy. |
| The key name `role_styles` and its shape | choice | Another key name or a list would carry the same data. |
| `HEX.fullmatch` | correctness | The planned pattern accepted a trailing newline. |
| The JavaScript hex check in `Layout.ink` | choice | A second check, in the viewer. A hand-edited `components.json` with a bad fill gives a neutral box instead of a bad colour. The Python check alone already protects the normal path. |
| Role `ClientApi` | required | The legend separates Client and Client API. The rule (suffixes) is a choice. |
| Role `Generic` with no rule | required | The legend has Generic. Having no rule is a choice: no codebase read shows a candidate. |
| Text colour by contrast | choice | Needed some rule so that text stays readable on seven fills. A taxonomy key could do it as well. |
| Tables as rectangles in `#4472C4` | required | The Architect decided it (log, 14:35). The colour is from the legend. |
| Roles legend and coloured minimap | choice | The request asked for a design language. A legend and a minimap show it in two more places (DD-17, DD-18). Neither was named in the request. |
| `Layout.look` in `layout.js` | choice | The decision lives in a pure module so that `node` can test it (standing decision `view_logic_tested_with_node`). |

### Delegated decisions

Status as recorded. `MATERIAL` means the delegate took the decision under `stops: proceed` and it changed a format or a visible result. Nobody had confirmed it at that time.

| ID | Decision | Basis | Status |
|---|---|---|---|
| [DD-1](../delegated-decisions.md#dd-1) | Kind is refactoring, provisional. | Session answer, log 14:06 | ADOPTED |
| [DD-2](../delegated-decisions.md#dd-2) | Area is the components skill: its taxonomy and its view. | log 14:02 | ADOPTED |
| [DD-3](../delegated-decisions.md#dd-3) | Scope is the component view only. Data-store and system views are out. | log 14:02 | ADOPTED |
| [DD-4](../delegated-decisions.md#dd-4) | All eight legend items are in the language. | The legend image, log 14:03 | ADOPTED · ADR decided |
| [DD-5](../delegated-decisions.md#dd-5) | Manager and Engine share one colour. | The legend image | ADOPTED |
| [DD-6](../delegated-decisions.md#dd-6) | Shape is part of the language: Schema a cylinder, every other item a box. In the code, `shape` stays in the look and the legend entry and today always holds `box`. | The legend image | ADOPTED · its Schema part is superseded by DD-12 and O-7 |
| [DD-7](../delegated-decisions.md#dd-7) | A taxonomy without styles still works. | `taxonomy_pluggable` | ADOPTED · ADR decided |
| [DD-8](../delegated-decisions.md#dd-8) | Format changes stay additive. | `additive_components_format` | ADOPTED · ADR decided |
| [DD-9](../delegated-decisions.md#dd-9) | The encoding is an optional `style` per taxonomy role. `MATERIAL` | Three standing decisions, DD-7, DD-8 | ADOPTED · ADR decided |
| [DD-10](../delegated-decisions.md#dd-10) | ClientApi is a new role that takes the controllers. `MATERIAL` | The legend, Phase 02 fact | ADOPTED · ADR decided |
| [DD-11](../delegated-decisions.md#dd-11) | Generic is a role with no default rule. `MATERIAL` | The legend, `SKILL.md` step 3 | ADOPTED · ADR decided |
| [DD-12](../delegated-decisions.md#dd-12) | Schema is the Tables column, drawn as cylinders. `MATERIAL` | The legend, Phase 02 fact K-8 | **OVERRIDDEN** by the Architect (log 14:35): tables are rectangles |
| [DD-13](../delegated-decisions.md#dd-13) | Style values are validated: only `fill`, `#RRGGBB`. | `.github/SECURITY.md`, data-safety conventions | ADOPTED · ADR decided |
| [DD-14](../delegated-decisions.md#dd-14) | The kind stays refactoring. | log 14:06 | ADOPTED |
| [DD-15](../delegated-decisions.md#dd-15) | Default fills are the legend's Office theme colours. | The legend image | ADOPTED |
| [DD-16](../delegated-decisions.md#dd-16) | Only `fill`. The same in every theme. Text by contrast. | DD-13; Phase 02 | ADOPTED |
| [DD-17](../delegated-decisions.md#dd-17) | The sidebar shows a Roles legend. (The record names a cylinder swatch for Tables; it is a box after DD-12.) | Phase 01 H-4 | ADOPTED |
| [DD-18](../delegated-decisions.md#dd-18) | The minimap uses the fills. | Phase 02 P02-6 | ADOPTED |
| [DD-19](../delegated-decisions.md#dd-19) | Two earlier assertions take the new role list (test lines 92 and 260). | DD-10, DD-11 | ADOPTED |
| [DD-20](../delegated-decisions.md#dd-20) | Test profile: refactoring, one Safety-net test, level light. | DD-14; bundle config | ADOPTED |
| [DD-21](../delegated-decisions.md#dd-21) | Deviation 1: the stale sample resolves at plan step 5.2. | Plan 5.2 | ADOPTED |
| [DD-22](../delegated-decisions.md#dd-22) | Deviation 2: `Draw.render` takes the model. The selected minimap box keeps the accent. | Plan 4.2, 4.3 | ADOPTED |
| [DD-23](../delegated-decisions.md#dd-23) | Deviation 3: `HEX.fullmatch`. | DD-13 | ADOPTED |

The Architect decided the seven binding ADRs in the review round: [role_style_in_taxonomy](../adrs/2026-12-14.role_style_in_taxonomy.md), [style_values_validated](../adrs/2026-12-14.style_values_validated.md), [style_is_optional](../adrs/2026-12-14.style_is_optional.md), [format_changes_stay_additive](../adrs/2026-12-14.format_changes_stay_additive.md), [client_api_role](../adrs/2026-12-14.client_api_role.md), [generic_role](../adrs/2026-12-14.generic_role.md) and [legend_items_in_the_design_language](../adrs/2026-12-14.legend_items_in_the_design_language.md). Each ADR records no stated consequences. Each compliance response says the work already followed the decision.

### Deviations and iteration 2

| Item | Planned | Actual | Resolution |
|---|---|---|---|
| Deviation 1 | T-1 and the 83 old tests pass after the seams. | Two sample tests failed until plan step 5.2. | Approved (DD-21). The committed sample inlines the viewer, so it is stale until `make_sample.py` runs. |
| Deviation 2 | The plan did not say how `data` reaches `Draw.render`. The minimap fills each rectangle. | A sixth argument `data`. The selected minimap box keeps the accent colour. | Approved (DD-22). No impact. |
| Deviation 3 | `^#[0-9A-Fa-f]{6}$` with match. | `#[0-9A-Fa-f]{6}` with `fullmatch`. | Approved (DD-23). Stricter, as DD-13 decides. |
| Iteration 2 | Tables drawn as cylinders (DD-12). | Tables drawn as rectangles in `#4472C4`. The `cylinder` shape, the `path` branch in `draw.js` and the `.shape` and `.swatch.cylinder` CSS rules were removed. R-5, T-6, T-7 and T-10 follow the amended requirement. | The Architect's decision. DD-12 is OVERRIDDEN. T-6 and T-7 went red on the iteration-1 code first (`0ec2f50`), then green (`17b1877`). |

## 8 · Limits, security and tests

### Known limits

- **No schema node.** A schema abstraction as a cylinder is not built (open item O-7). It waits for a later feature that the Architect starts.
- **Dark theme.** A role has one fill for every theme. Only the text contrast is proven. How the fills look on the dark page background is not proven (not covered in the specification).
- **Pixels.** No test checks the pixels of the page. A headless render was checked by hand during implementation and iteration 2.
- **Colour values.** The default fills were read from the legend image (DD-15). The match with the original legend colours is not proven. The person changes a colour in `idesign.json` with no code change.
- **One key, one format.** A style has only `fill`, and only as `#RRGGBB`. A short form `#FFF`, a colour name, a stroke or an alpha value is an error.
- **Table colour is fixed.** It is the same for every taxonomy and cannot change in the taxonomy file. The external API boxes keep their old tint and are not in the Roles legend.
- **Two roles, one colour.** Manager and Engine have the same fill, so the colour alone does not tell them apart. The column title names the role.
- **Controllers change role on rerun.** The format is additive, but the role value of a controller changes from `Client` to `ClientApi` in the default taxonomy. The delegate marked this decision MATERIAL (DD-10).
- **Role order matters.** `ClientApi` must stay before `Client` in any taxonomy that uses a `Clients/` folder for controllers.
- **The data-store view is out of scope.** Its own colour per schema is not shared with this encoding (DD-3).
- **Guardrail check.** `scripts/check_guardrails.py` reports four problems in the governing skill's ontology guardrails (open item O-6). The report is the same on the unchanged code. It is outside this change.

### Security

A colour in a taxonomy file is data from a person, and it becomes content of a page. The repository security policy puts prompt-injection and unsafe content in skills in scope. Four measures apply.

- **Strict check before use.** `load_taxonomy` accepts a style only as an object with the key `fill` and a value that `HEX.fullmatch` accepts. Anything else raises `ValueError`. The CLI exits with code 2 and writes nothing. T-2 proves this, also for the value `</style>`.
- **Second check in the viewer.** `Layout.ink` returns `null` for any value that is not `#RRGGBB`. `look` and `legend` then skip the fill.
- **No HTML path.** The viewer sets a colour only with `style.setProperty`, `style.fill` and `style.background`. It builds the legend with DOM nodes and a text node.
- **Safe page.** `render_view.embed_json` escapes `<`, `>`, `&`, U+2028 and U+2029 in the embedded data. The renderer refuses a viewer source that contains `</script` or `</style`. T-9 checks that the data holds no `</`, that the page has no external URL and that `role_styles` is in the data.

### Error handling and performance

A bad taxonomy gives exit code 2 with the file path in the message. A role with no style, an unclassified component and a bad stored fill give a neutral box, not an error. The look of a node costs constant time. The sample has 17 components. `Model.build` filters the components once per role, and the cost stays low for the sizes seen so far.

### Tests

Test level light, kind refactoring. One Safety-net test (T-1) and one Proof test for each requirement. The test marker in the code is `2026-12-14.design_language_for_the_component_ontology_view/T-<n>`. The register at `test-register.md` was regenerated with `--final`: 10 planned tests, 0 open divergences. Mutant checks were not required at this level. Five of the tests (T-1, T-5, T-6, T-7, T-8) run the viewer code in `node` and are skipped when `node` is not on the path. T-1 passed on the unchanged code. T-2 – T-10 were red for the right reason, then green.

| Test | Class | Proves | Requirement |
|---|---|---|---|
| T-1 `test_layout_is_unchanged` | safety-net | Sizes, positions and bounds of the fixture layout at three detail levels equal a snapshot taken from the unchanged code. | plan phase 4 |
| T-2 `test_role_styles_are_validated` | proof-1 | A valid style loads. Seven bad styles raise `ValueError`. A bad style gives exit code 2 and writes nothing. | R-1 |
| T-3 `test_model_carries_role_styles` | proof-1 | `role_styles` has seven entries in taxonomy order. It is `{}` for a taxonomy with no style. The format id and every earlier key stay. | R-2 |
| T-4 `test_default_taxonomy_covers_the_legend` | proof-1 | The seven roles and fills in order. Controllers and endpoints are ClientApi, functions are Client. Generic is assigned by classification and every role may call it. | R-3 |
| T-5 `test_boxes_show_their_role_colour` | proof-1 | A Manager box has fill `#FFC000` and black text. Utility text is white. An unclassified box has no role fill. A taxonomy with no style gives no styled group. | R-4 |
| T-6 `test_tables_are_rectangles` | proof-1 | Every table look is `#4472C4` with shape `box`, with and without styles. The table group draws a `rect` and no `path`. | R-5 |
| T-7 `test_role_legend` | proof-1 | The legend has seven roles then Tables as a box. A taxonomy with no style gives only Tables. | R-6 |
| T-8 `test_minimap_shows_the_colours` | proof-1 | The BookingManager rectangle is `#FFC000`. A table rectangle is `#4472C4`. The unclassified rectangle has no fill. | R-7 |
| T-9 `test_view_page_is_safe_and_has_the_legend` | proof-1 | `id="role-legend"` is in the page. The data holds `role_styles` and no `</`. No external URL. | R-6, R-8 |
| T-10 `test_documents_and_sample_are_current` | proof-1 | `SKILL.md` names style, `role_styles`, `ClientApi`, `Generic` and `#4472C4`. The sample has two ClientApi controllers and seven role styles. A fresh build equals the committed `components.json`. | R-9 |

Two earlier assertions in the same test file (lines 92 and 260 at the time) now expect the seven-role list. This follows a planned requirement change (DD-19). No assertion was weakened.

### Lessons for later work

- [Validate a value with fullmatch, not with ^…$.](../../../lessons/2026-12-14.validate_a_value_with_fullmatch.md)
- [A viewer or taxonomy change makes the committed components sample stale.](../../../lessons/2026-12-14.viewer_or_taxonomy_change_makes_the_sample_stale.md) Plan the rebuild of the sample as the last step.
- A fake DOM of plain objects with `setAttribute`, `appendChild` and `style` lets `node` test `draw.js` and `minimap.js` with no browser. This lesson stays local to the bundle. The tests keep the fake DOM.

## 9 · References

| Subject | Where |
|---|---|
| Style check, `STYLE_KEYS`, `HEX` | `skills/arch/arch-ontology-components/scripts/component_model.py` lines 27–28, 56–59 |
| `role_styles` in the model | `component_model.py` line 585 |
| Default taxonomy | `skills/arch/arch-ontology-components/taxonomies/idesign.json` |
| `ink`, `look`, `legend`, `DATA_FILL` | `skills/arch/arch-ontology-components/viewer/layout.js` lines 53–75 |
| Fill and ink as custom properties; the table rectangle | `viewer/draw.js` lines 29–31; `viewer/viewer.css` lines 42–47 |
| Minimap fills | `viewer/minimap.js` lines 8, 16; `viewer/app.js` lines 90–91, 118 |
| Roles legend | `viewer/app.js` lines 288–293; `viewer/index.html` line 33 |
| Renderer (unchanged) | `scripts/render_view.py` |
| Tests | `tests/arch-ontology/test_components_ontology.py` lines 682–935; `tests/arch-ontology/fixtures/components/layout_snapshot.json` |
| Committed sample | `examples/components-ontology/` (`make_sample.py` rebuilds it) |
| Skill description | `skills/arch/arch-ontology-components/SKILL.md` |

### Bundle basis

- Intent: [specification.html](../phase-04-specification/specification.html) (R-1 – R-9; iteration 2 amended R-5).
- Analysis and plan: [Phase 01](../phase-01-feature-analysis/phase.md), [Phase 02](../phase-02-code-analysis/phase.md), [Phase 03](../phase-03-compliance-review/phase.md), [Phase 04](../phase-04-specification/phase.md).
- Build: [Phase 05](../phase-05-implementation/phase.md) (deviations 1 – 3, iteration 2), [Phase 06 technical seed](../phase-06-close-out/doc-technical.md), [test register](../test-register.md).
- Decisions: [delegated-decisions.md](../delegated-decisions.md) and the seven ADRs in `../adrs/`.
- Architect's words: [log.md](../log.md) at 14:02, 14:03, 14:35 and 14:40.

### Durable store

- Standing decisions used: `2026-12-13.taxonomy_pluggable`, `2026-12-13.taxonomy_file_format`, `2026-12-13.additive_components_format`, `2026-12-13.view_logic_tested_with_node`.
- Graduated by this bundle: the seven decisions with the ADR names above, and two lessons (`validate_a_value_with_fullmatch`, `viewer_or_taxonomy_change_makes_the_sample_stale`).

### Open items

- **O-7** — a schema abstraction drawn as a cylinder. Waits for a later feature.
- **O-6** — four guardrail problems in the governing skill. Outside this change. Waits for the Architect.
