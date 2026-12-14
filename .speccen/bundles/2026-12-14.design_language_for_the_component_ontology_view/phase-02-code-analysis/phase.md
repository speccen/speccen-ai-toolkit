---
type: Phase
phase: "02 — Code Analysis"
status: COMPLETE
description: The view gives every component box one neutral fill and gets only role names from components.json; the taxonomy already accepts an extra key per role, so no structural blocker
---

<a id="phase-top"></a>
# Design language for the component ontology view — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Requirements | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="code-analysis"></a>
## Code Analysis

### Orientation

| Item | Location |
|---|---|
| Skill | `skills/arch/arch-ontology-components/` (`SKILL.md`, 250 lines) |
| Taxonomy (default) | `taxonomies/idesign.json`: 5 roles (Client, Manager, Engine, ResourceAccess, Utility) and 5 model roles |
| Scanner + model | `scripts/scan_csharp.py` (659), `scripts/component_model.py` (855), `scripts/inspect_components.py` (185) |
| View renderer | `scripts/render_view.py` (69): inlines `viewer/` and `components.json` into one `view.html` |
| View source | `viewer/` — `index.html`, `viewer.css`, `core.js`, `model.js`, `layout.js`, `draw.js`, `minimap.js`, `app.js` |
| Tests | `tests/arch-ontology/test_components_ontology.py` (667 lines); the whole folder runs 83 tests, all pass (run at the start of this phase) |
| Sample | `examples/components-ontology/` — `make_sample.py` builds a committed sample (`harbour_events`), which a test compares byte for byte |
| CI | `.github/workflows/arch-ontology.yml`: `python -I -m unittest discover -s tests/arch-ontology`, then `node --check` on every viewer `.js` |

**Durable store read** (prior art, fence-awareness):
- `2026-12-13.taxonomy_pluggable` — no skill, layer or report hard-wires IDesign role names.
- `2026-12-13.taxonomy_file_format` — the taxonomy is a JSON file: `name`, `roles[]` with `name`, `recognise`, `owns_operations`, `accesses_data`, `accesses_external`, `may_call`; an optional `model_roles`.
- `2026-12-13.additive_components_format` — additions to `speccen.ontology.components/1` only; no key removed or changed in meaning.
- `2026-12-13.view_logic_tested_with_node` — the view's pure functions live in `layout.js` with no DOM access and are unit-tested in `node`, skipped when `node` is absent.
- `2026-12-13.schema_json_stays_source` and `2026-12-13.layer_aware_ontology_index` — context only; not touched by this request.
- No lesson records a prior attempt at colour coding.

**System ontology:** `.speccen/architecture/ontology/index.md` does not exist in this repository, so no ontology was read. That is not a gap: the work is on the skill's own code.

### Architecture Overview

The skill is a pipeline of standard-library Python scripts and a browser view with no build step:

- **Position.** It is the middle layer of the system ontology, between `arch-ontology-data-store` (tables) and a later business-capability layer (`SKILL.md:8-14`).
- **Taxonomy → model.** `load_taxonomy` (`component_model.py:36-71`) checks the required role fields (`ROLE_FIELDS`, `component_model.py:23`), the recognise rule names (`RECOGNISE`, `component_model.py:24`) and `may_call` targets. It does **not** reject other keys on a role. A role with an extra `style` key loads unchanged (checked in this phase with a throwaway copy of `idesign.json`).
- **Model → `components.json`.** `build` (`component_model.py:570-591`) writes only the role **names** (`"roles": role_names`, plus `unclassified` when used), `may_call`, `taxonomy` (the name) and `taxonomy_description`. No other role property reaches `components.json`, so the view cannot see anything about a role except its name and its place in the order.
- **`components.json` → `view.html`.** `render_view.render` (`render_view.py:32-45`) replaces `{{CSS}}`, `{{JS}}`, `{{TITLE}}` and `{{DATA}}` in `viewer/index.html`. It reads the six modules listed in `MODULES` (`render_view.py:22`).
- **Dependents.** `examples/components-ontology/make_sample.py` and the tests call the same functions. `skills/arch/ontology_index.py` reads `components.json` (format, `codebase`, `taxonomy`, `data_store`, `counts` only — decision `2026-12-13.additive_components_format`).

### Behavioural Analysis

How a component box gets its look today:

```
 ┌───────────────────────────────┐
 │ inspect_components.py         │
 │ load_taxonomy(idesign.json)   │──── bad field / unknown rule ──▶ exit 2
 └───────────────┬───────────────┘
                 ▼
 ┌───────────────────────────────┐
 │ component_model.build         │  roles → names only
 │ → components.json             │  ("roles": [...], may_call)
 └───────────────┬───────────────┘
                 ▼
 ┌───────────────────────────────┐
 │ render_view.render            │  inline CSS + JS + DATA
 │ → view.html                   │
 └───────────────┬───────────────┘
                 ▼  (browser)
 ┌───────────────────────────────┐
 │ Model.build(data)             │  one column per data.roles entry
 └───────────────┬───────────────┘  that has components; then
                 │                  "Tables", "External APIs"
                 ▼
        ┌────────────────────┐
        │ node kind?         │
        └─┬───────┬───────┬──┘
 component│  table│    api│
          ▼       ▼       ▼
 ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
 │ class "node  │ │ class "node  │ │ class "node  │
 │ component"   │ │ table"       │ │ api"         │
 │ (+"unclass-  │ │              │ │              │
 │  ified")     │ │              │ │              │
 └──────┬───────┘ └──────┬───────┘ └──────┬───────┘
        ▼                ▼                ▼
 ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
 │ rect fill    │ │ rect fill    │ │ rect fill    │
 │ var(--box);  │ │ accent 8 %   │ │ ok 8 %       │
 │ unclassified:│ │ over --box   │ │ over --box   │
 │ dashed stroke│ │              │ │              │
 └──────────────┘ └──────────────┘ └──────────────┘
```

- `Model.build` (`model.js:5-31`) makes one column per entry of `data.roles` that has components (`model.js:7-11`), then a **Tables** column (`model.js:12-13`) and an **External APIs** column (`model.js:14-17`). A component node carries `kind: "component"` and `unclassified`; **its role is not on the node**, only on the column title and on `ref.role`.
- `Draw.render` (`draw.js:28-29`) gives the group the class `node <kind>` (+ ` unclassified`) and draws a plain `rect`. Every shape is a rectangle; there is no other shape in the view.
- `viewer.css` styles by kind only: `.node rect { fill:var(--box) … }` (CSS line 37), `.node.unclassified rect { stroke-dasharray:4 3; }` (41), `.node.table rect` accent tint (42), `.node.api rect` green tint (43). Selection (`.sel`) and trace (`.hi`) change the **stroke** (44-45); a trace fades other nodes by **opacity** (51).
- The minimap (`minimap.js:12-15`) draws every node as one grey rectangle (`.mm-t`, CSS 64), the selected one in accent.
- The sidebar legend (`index.html:31-40`) explains line styles only (declared, inferred, certified, not allowed). There is no role legend.
- Themes: `system`, `light`, `dark` (`app.js:262-269`); the palette is CSS custom properties on `:root`, `:root[data-theme="dark"]` and `prefers-color-scheme: dark` (CSS lines 1-6). Every colour in the view has a light and a dark value.
- At zoom below 45 % (`app.js:32`) a box shows only a big label (CSS 69-71); the box fill stays visible.
- **No role name is hard-wired in the view**: a search of `viewer/` for Client, Manager, Engine, ResourceAccess and Utility finds only `getBoundingClientRect` (`app.js:62`, `app.js:82`).

### Data Model

| Structure | Where | Fields relevant to this request |
|---|---|---|
| Taxonomy role | `idesign.json` `roles[]` | `name`, `recognise{suffixes, folders, namespaces, base_types}`, `owns_operations`, `accesses_data`, `accesses_external`, `may_call`; extra keys pass `load_taxonomy` and are dropped by `build` |
| Model role | `idesign.json` `model_roles[]` | `name`, `recognise` (+ `ef_entity`, `kinds`); an unknown **recognise** rule is rejected (`test_model_roles`, test line 348 uses `{"colour": ["red"]}` as the bad example) |
| `components.json` top level | `component_model.py:574-591` | `roles`: ordered list of names (+ `unclassified`); `taxonomy`: name; no style data |
| Component | `components.json` `components[]` | `role`, `role_provenance`, `role_reason` |
| View node | `model.js:9-17` | `id` (`c:`/`t:`/`a:` prefix), `kind` (`component`, `table`, `api`), `label`, `sub`, `ref`, `unclassified` |

Cardinalities (committed sample `harbour_events`): 17 components in 5 roles — ResourceAccess 7 (including the `DbContext`), Manager 4, Engine 3, Client 2, Utility 1 — plus the Tables and External APIs columns. The test fixture has no Client and no Utility component (`tests/arch-ontology/fixtures/components/src/`).

**Legend item → what the code has today** (facts for [O-2](../phase-01-feature-analysis/phase.md#o-2)):

| Legend item | Today in code |
|---|---|
| Client | role `Client`; recognised by suffixes `Controller`, `Function`, `Endpoint` and folder `Clients` (`idesign.json:6-23`) |
| Client API | **no role**. The HTTP surface that the legend separates (controllers, endpoints) is classified as `Client` today: in the sample, `BookingsController` and `EventsController` are `Client` with reason "name ends in Controller" |
| Manager / Engine | roles `Manager`, `Engine` |
| Access | role `ResourceAccess`; a `DbContext` is `declared` ResourceAccess by base type |
| Schema | **no role** — the stored data is the **Tables** column: nodes of kind `table`, derived from `data_links` (`model.js:12-13`), linked to the data store's own view (`app.js:23-24`) |
| Utility | role `Utility` |
| Generic | **no role, and no candidate** in the sample or the fixture |

### Coding Patterns & Style

- **Viewer modules** are IIFEs that return a small API (`const Draw = (() => { … return { render }; })();`), joined in a fixed order by `render_view.py`. Pure logic stays in `layout.js` (no DOM) so `node` can unit-test it (decision `2026-12-13.view_logic_tested_with_node`).
- **Styling** is by CSS class on the SVG group (`node component`, `table`, `api`, `unclassified`, `sel`, `hi`) and custom properties for colours; JavaScript never sets a colour inline today.
- **Data safety:** data strings go in as text or through `Core.esc` (`core.js:2-5`); `render_view.embed_json` escapes `<`, `>`, `&`, U+2028, U+2029 (`render_view.py:25-29`); the renderer refuses a viewer source that contains `</script` or `</style` (`render_view.py:36-38`). A colour value that comes from a taxonomy file is data from the person, and would pass through this boundary.
- **Error handling:** `load_taxonomy` raises `ValueError` with the file path; `inspect_components.py` turns it into exit code 2 (`inspect_components.py:150-152`).
- **Determinism:** no timestamps; the same input gives byte-identical files (`SKILL.md:40-41`); the sample test enforces it.
- **Naming:** role and kind names in CSS class names are lower-case kinds; role names are never used as CSS classes today.

**Test conventions**
- Framework: Python `unittest`, standard library only; run with `python -I -m unittest discover -s tests/arch-ontology` (CI, same command).
- Layout: one file per skill area; scripts are loaded by path with `importlib` (`test_components_ontology.py:20-33`); fixtures under `tests/arch-ontology/fixtures/`.
- Test markers: each test carries a comment `# <bundle id>/T-<n>` (for example `test_components_ontology.py:90`, `:252`).
- View logic: the pure modules (`core.js`, `model.js`, `layout.js`) are concatenated and run in `node` with a small harness (`test_components_ontology.py:430-438`); those tests are skipped when `node` is not on PATH.
- Page tests: `render_view.render` output is checked with regular expressions for ids, levels, no external URL, and that every module is inlined (`test_view`, `test_view_page`).
- The sample test (`test_documents_and_sample`, `DocumentTests`) fails when the committed sample is not rebuilt after a viewer change.
- No mocks of project types; fixture source files are real C#.

<a id="conventions"></a>
## Project Conventions Confirmation

#### `.claude/`
**Read:** — the folder does not exist. There is no `CLAUDE.md` at the repository root either.

#### `.github/SECURITY.md`
**Read:** ✓  
**CRITICAL/MANDATORY Rules:** "Please do not report security vulnerabilities through public GitHub issues, discussions, or pull requests."  
**Architecture Boundaries:** N/A  
**Technology Constraints:** N/A  
**Naming Conventions:** versions are calendar-based (`YY.MDD.N`)  
**Critical Workflows:** private vulnerability reporting through the Security tab  
**Hard Constraints:** in scope are, among others, "Prompt-injection weaknesses in the skills and workflows" — relevant because taxonomy values become part of a rendered page  

#### `.github/workflows/arch-ontology.yml` (not markdown; read because it defines the test gate)
**Read:** ✓  
**CRITICAL/MANDATORY Rules:** N/A  
**Architecture Boundaries:** N/A  
**Technology Constraints:** Python 3 with `-I`; `node --check` on every viewer `.js`  
**Naming Conventions:** N/A  
**Critical Workflows:** runs on changes to `skills/arch/**`, `tests/arch-ontology/**`, `examples/components-ontology/**`  
**Hard Constraints:** offline tests, no database  

No other `.md` file exists in `.claude/` or `.github/`. The binding project conventions for this request are the skill's own rules (`SKILL.md:20-43`, notably rule 6: "never hard-wire IDesign's role names in a report or a decision") and the durable-store decisions listed under Orientation.

### Performance Characteristics

- Styling by role is O(1) per node; the view draws O(components + tables + APIs) groups once per level change (`app.js:86-94`). The sample has 17 components; the largest codebases seen in the earlier bundles stay in the low hundreds. A per-role style lookup adds no measurable cost.
- `render_view` is O(size of the viewer files + `components.json`); a few added CSS rules or role-style entries do not change that.
- `Model.build` filters `data.components` once per role (`model.js:7-8`): O(roles × components), at most 7 × a few hundred here.

### Relationship to Similar Components

- **`arch-ontology-data-store` viewer** (`skills/arch/arch-ontology-data-store/viewer/`) already colour-codes: one colour per **schema**, `--s0` … `--s7` with light and dark values (its `viewer.css` lines 4-7 and 14+). Its palette is a fixed cycle, not taken from an input file. The two viewers share no CSS or JavaScript today.
- Both viewers use the same pattern: CSS custom properties per theme, classes on SVG groups, a sidebar legend.
- In the component view, **tables** are already a separate column with their own tint. That column is the natural carrier of the legend's **Schema** item (fact; the decision is [O-4](../phase-01-feature-analysis/phase.md#o-4)).

### Template Structure

`viewer/index.html` is the page template, with four markers: `{{CSS}}`, `{{JS}}`, `{{TITLE}}`, `{{DATA}}` (`render_view.py:41`). The sidebar legend block is static HTML (`index.html:31-40`). A role legend would have to be built from data, because the roles come from the taxonomy.

### Known Issues & Code Commentary

A search for `TODO`, `FIXME`, `HACK`, `XXX` and `NOTE` in `skills/arch/arch-ontology-components/` finds none. `SKILL.md:224-227` lists what the scanner cannot see. None of it concerns styling.

<a id="outcome"></a>
## Executive Summary

**Dominant finding:** the view shows a component's role only through its column, never through the box itself. Every component box has the same neutral fill (`viewer.css:37`), and `components.json` carries only the role **names** (`component_model.py:577`), so the view has no data with which to colour a role.

**Root cause:** the taxonomy format has no visual properties, and `build` passes no role property except the name.

**Key insight:** nothing resists the change. `load_taxonomy` already accepts an extra key per role, the view already hard-wires no role name, and its colours already come from themed CSS custom properties. The design language can travel from the taxonomy through an additive `components.json` key to the view, which keeps decisions `taxonomy_pluggable` and `additive_components_format` intact. Two legend items have no role today: **Client API** is folded into `Client` (controllers), and **Generic** has no candidate in any code we have. **Schema** corresponds to the existing Tables column rather than to a component role.

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| P02-1 | [P02-1 \| Recognising Client API apart from Client] Today the `Controller`/`Endpoint`/`Function` suffixes make `Client`. Separating Client API changes how the sample's controllers are classified. Which rule recognises Client API, and what stays Client? | Phase 03 |
| P02-2 | [P02-2 \| What Generic means and how it is recognised] There is no candidate in the sample or the fixture. | Phase 03 |
| P02-3 | [P02-3 \| Schema as the Tables column] Is Schema the style of the existing Tables column (a cylinder), or a taxonomy role? | Phase 03 |
| P02-4 | [P02-4 \| Where the encoding is defined and how it reaches the view] Phase 01's [O-3](../phase-01-feature-analysis/phase.md#o-3): taxonomy key → additive `components.json` key → view. | Phase 03 |
| P02-5 | [P02-5 \| Safe colour values from a taxonomy file] A colour from a person's file becomes part of a page; it must be checked (for example a hex pattern) before it reaches CSS or an attribute. | Phase 03 / 04 |
| P02-6 | [P02-6 \| Dark-theme values and the minimap] Every colour has a light and a dark value today; the role colours need the same, and the minimap draws all boxes grey. | Phase 04 |
| P02-7 | [P02-7 \| Sample and fixture updates] The committed sample must be rebuilt (`test_documents_and_sample`); the fixture has no Client or Utility component. | Phase 04 |

Carried from Phase 01 and now answered by facts: [O-1](../phase-01-feature-analysis/phase.md#o-1) (answered above — Behavioural Analysis), [O-2](../phase-01-feature-analysis/phase.md#o-2) (answered — the table "Legend item → what the code has today"); [H-6](../phase-01-feature-analysis/phase.md#h-6) confirmed; [H-5](../phase-01-feature-analysis/phase.md#h-5) confirmed (system, light and dark themes).

<a id="binding-decisions"></a>
## Binding decisions for Phase 03

None taken in this phase. Phase 01's binding decisions (DD-4, DD-7, DD-8) are still carried to Phase 03.
