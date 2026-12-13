---
type: Phase
phase: "02 — Code Analysis"
status: COMPLETE
description: The scanner already reads full signatures of class methods but skips every bodyless interface method; the model builder reduces signatures to model names; the components viewer is a fixed-size column layout without modes, minimap or a shared view state — all additive gaps, no structural blocker
---

<a id="phase-top"></a>
# service contract and navigation for the component ontology view — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| none | — | `.speccen/extensions/` does not exist |

Durable store read: decisions `2026-12-13.code_layer_layout`, `2026-12-13.code_layer_stdlib_scanner`,
`2026-12-13.provenance_on_every_link`, `2026-12-13.taxonomy_file_format`; lessons
`2026-12-13.realistic_sample_finds_what_fixtures_miss`,
`2026-12-13.scenario_example_values_come_from_the_fixture`,
`2026-12-13.compare_decision_text_with_the_build`. System ontology: this repository has no
`.speccen/architecture/ontology/`; the committed sample `examples/components-ontology/ontology/`
is the reference output.

<a id="code-analysis"></a>
## Code Analysis

### Architecture Overview

The skill `skills/arch/arch-ontology-components/` is a three-stage pipeline, standard library only
(standing ADR `code_layer_stdlib_scanner`):

| Stage | File | Role |
|---|---|---|
| scan | `scripts/scan_csharp.py` | C# source as text → facts: types, members, dependencies, calls, EF Core, registrations |
| build | `scripts/component_model.py` | facts + taxonomy (+ schema.json, certified.json, classification.json) → the model (`components.json`, format `speccen.ontology.components/1`, `component_model.py:22`) and the Markdown pages (`summary_page` :559, `component_page` :653, `model_page` :712) |
| render | `scripts/render_view.py` | model → one self-contained `view.html`: `viewer/index.html` template with `{{CSS}}`, `{{JS}}`, `{{TITLE}}`, `{{DATA}}`; modules `model.js`, `draw.js`, `app.js` inlined in that order (`render_view.py:21`) |

`scripts/inspect_components.py` is the entry point that runs the three and writes the layer.
`examples/components-ontology/make_sample.py` rebuilds the committed `harbour_events` sample, and the
tests check that the committed output is current.

Readers of `components.json` outside the skill: `skills/arch/ontology_index.py` reads only
`format`, `codebase`, `taxonomy`, `data_store` and `counts` (`ontology_index.py:67` for `format`, `:92-99` for the rest; its reads at `:78-83` are of the data-store `schema.json`);
`references/system-ontology.md` and `durable-store.md` point agents at the pages and name the format
id. Nothing outside the skill reads `operations`, `takes` or `returns`.

The benchmark, `skills/arch/arch-ontology-data-store/viewer/`, has eight modules — `core.js` (namespace
`ERD`, `h()`/`svg()` builders that set text, never HTML; `ERD.store` for `localStorage` per
database), `model.js`, `layout.js` (deterministic placement), `render.js` (geometry, `sizes()` per
mode), `minimap.js`, `panel.js`, `app.js` (state, interaction, deep links) — and one shared state
object `st = { mode, fold, hidden, sel, query, matches, view: {x, y, k}, pos, sizes }`
(`data-store/viewer/app.js:10-15`).

### Behavioural Analysis

**Where the service contract is lost.** For a class, the scanner records each method with
`params: [{type, name}]` and `returns` as written (`scan_csharp.py:273-274`). For an interface, the
member loop finds the method head, then looks for `=>`, `{` or `where`/`:` after the closing
parenthesis; a bodyless member ends in `;` and takes the `else: continue` branch
(`scan_csharp.py:257-268`). So every interface has zero methods. Observed on the sample: all 14
interfaces (`IBookingManager`, `IPricingEngine`, `IBookingAccess`, …) scan with `methods == []`.
The model builder then keeps, per operation, only `takes` / `returns` = the *model* types that
`refs()` finds in the parameter types and the return type (`component_model.py:232-233`, `:253`):
parameter names, primitive types, order, defaults and the `Task<>` wrapper are dropped. Operations
exist only for roles with `owns_operations` and only for `public` class methods (`:248-254`).

```
   ┌──────────────────────────────┐
   │ scan(): each TYPE_DECL match │
   └──────────────┬───────────────┘
                  ▼
   ┌──────────────────────────────┐
   │ _members(): each MEMBER head │
   └──────────────┬───────────────┘
                  ▼
        ┌───────────────────┐
        │ depth 1, not a    │──no──▶ skip
        │ keyword?          │
        └─────────┬─────────┘
               yes▼
        ┌───────────────────┐
        │ return type, or   │──no──▶ skip
        │ the constructor?  │
        └─────────┬─────────┘
               yes▼
        ┌──────────────────────────────┐
        │ after ')' comes '=>', '{' or │──none (';' — interface,
        │ 'where'/':' then '{' ?       │   abstract, extern) ──▶ skip  ◀── contract lost here
        └─────────┬────────────────────┘
               yes▼
        ┌───────────────────┐
        │ constructor?      │──yes──▶ dependencies += params
        └─────────┬─────────┘
                no▼
   ┌────────────────────────────────────────────┐
   │ methods += {name, line, public, params,    │
   │             returns, span}                 │
   └──────────────────┬─────────────────────────┘
                      ▼
   ┌────────────────────────────────────────────┐
   │ build(): role owns_operations AND public?  │──no──▶ no operation
   └──────────────────┬─────────────────────────┘
                   yes▼
   ┌────────────────────────────────────────────┐
   │ operation {name, file, line,               │
   │   takes = refs(param types) ∩ models,      │  ◀── names, primitives,
   │   returns = refs(return type) ∩ models}    │      order, Task<> lost here
   └──────────────────┬─────────────────────────┘
                      ▼
      components.json · components/<Name>.md · view.html
```

**Parameter parsing** (`params()`, `scan_csharp.py:190-199`) — probed directly:

| Input | Recorded | Correct? |
|---|---|---|
| `Dictionary<string, List<int>> map` | type `Dictionary<string, List<int>>` | yes |
| `long? id = null` | type `long?`, default dropped | default lost |
| `[FromBody] Req r` | type `Req` (attribute stripped) | yes |
| `ref int n`, `out bool ok` | type `ref int`, `out bool` | modifier folded into type |
| `params string[] xs` | type `params string` | **wrong** — the attribute-stripping regex `\[[^\]]*\]` also removes `[]` |
| `(int x, int y) t` (tuple) | split into two broken parts by `split_bases` | **wrong** — `split_bases` tracks `<>` only, and drops text after `(` |

**The components viewer** (`viewer/app.js`, `draw.js`, `model.js`): `Model.build` makes one column per
taxonomy role, then Tables, then External APIs (`model.js:4-20`). `Draw.layout` places every node in
a fixed box `W = 210, H = 46` (`draw.js:5`) at column `i`, row `j`; a box shows the name (cut at 28
characters) and a sub line ("3 operations", a match kind or a host). `Draw.panZoom` keeps its own
`s, tx, ty` in a closure (`draw.js:46-63`) — no shared view state, no zoom percentage, no
`+`/`-` keys (only `0`, `app.js:164`), no double-click handling, no sidebar toggle, no
`localStorage` (the theme is not remembered, unlike `data-store/viewer/app.js:241`). The panels
show operations with `takes … · returns …` built from model names (`app.js:47`, `:96`).
Deep links: `#c=`, `#o=`, `#m=` (`app.js:171-173`).

**The benchmark's detail levels** — two mechanisms: (1) the header toggle `All columns / Keys / Names`
(`data-store/viewer/index.html`, `[data-mode]`) sets `st.mode`, stored in `localStorage`; `rebuild()`
recomputes `sizes()` for the mode, the layout, the moved positions saved per mode, the drawing and
the minimap (`data-store/viewer/app.js:235-237`, `:272-285`); (2) a zoom-based simplification — below
`k = 0.45` boxes become shapes with readable labels (`render.js:4`, `:201`).

**The benchmark's minimap** (`minimap.js`, 47 lines): draws one rect per placed box from `st.pos` and
`st.sizes`, sets its `viewBox` to the diagram bounds, and a view rectangle from `st.view` and the
stage size; pointer down / move on it calls `onCenter(x, y)` (`minimap.js:8-45`). It depends on
`ERD.svg` and on the `st` shape — not on the ERD model.

### Data Model

`components.json` today (sample `harbour_events`): 17 components (2 Client, 4 Manager, 3 Engine,
7 ResourceAccess, 1 Utility), 9 operations — all on Managers; 14 of the 17 components implement
exactly one interface of their own (`I<Name>`), the two controllers and `HarbourDbContext` implement
none (`ControllerBase`, `DbContext`). Per component: `name, full_name, kind, role, role_provenance,
role_reason, file, line, dependencies, operations[]`; per operation `name, file, line, takes[],
returns[]`; per call `id, from, to, from_component, to_component, provenance, reason, allowed,
takes[], returns[], file, line`. No component records its implemented interfaces, although the
scanner has them as `bases` (`scan_csharp.py:496`) and the builder uses them to resolve calls
(`interfaces_impl`, `component_model.py:257-261`).

Sample interface sizes: 1 – 5 methods (`IPricingEngine` 1, `IBookingAccess` 5); signatures up to
about 70 characters (`Task<IReadOnlyList<BookingLineDto>> Lines(long bookingId)`).

### Coding Patterns & Style

- Python: standard library only, module docstrings that state usage and exit codes, small pure
  functions, deterministic output (sorted keys and lists; "the same components.json gives a
  byte-identical view.html", `render_view.py:12`).
- JavaScript: plain browser JS, no build step, no dependency; every module is inlined into one HTML
  file; `"use strict"`; data strings set as text or escaped (`esc()`, `app.js:6`; `ERD.h`,
  `core.js:16`). Viewer sources must not contain `</script` or `</style` (`render_view.py:36-38`).
- The data-store viewer uses a namespace object (`ERD.*`) and one module per concern; the components
  viewer uses three IIFE modules (`Model`, `Draw`, app).
- Every fact carries `file:line` and a provenance (standing ADR `provenance_on_every_link`).

**Test conventions.** `unittest`, run by `python -I -m unittest discover -s tests/arch-ontology`
(`.github/workflows/arch-ontology.yml`); CI also runs `node --check` on every viewer `.js`.
`tests/arch-ontology/test_components_ontology.py` (415 lines) loads the scripts by path, builds from
the C# fixture `tests/arch-ontology/fixtures/components/src/` and asserts facts; each test names its
bundle and test id in a comment (`# 2026-12-13.code_layer_of_the_system_ontology/T-13`). The view
test (`:251-263`) checks only the page: no external URL, the embedded JSON parses, no `</` inside
it, no `</script` in the modules. Viewer behaviour is not unit-tested; the earlier bundle checked it
by a headless Chrome render (its log: "headless render of `#m=BookingDto` checked"). The fixture's
`IBookingManager` has `Task Cancel(int bookingId)` (`fixtures/components/src/Managers/BookingManager.cs:9`)
— a primitive-only method is already there.

<a id="conventions"></a>
## Project Conventions Confirmation

No `.claude/` folder and no `CLAUDE.md` exist in this repository.

#### `.github/SECURITY.md`
**Read:** ✓  
**CRITICAL/MANDATORY Rules:** "Please do not report security vulnerabilities through public GitHub issues, discussions, or pull requests."  
**Architecture Boundaries:** N/A  
**Technology Constraints:** N/A  
**Naming Conventions:** calendar-based versions (`YY.MDD.N`)  
**Critical Workflows:** private vulnerability reporting through the Security tab  
**Hard Constraints:** in scope: "Instructions or commands that could cause an assistant to run unintended or destructive actions", "Prompt-injection weaknesses in the skills and workflows" — the view renders names from a scanned codebase, so they stay text, never HTML

`.github/` holds no other `.md` file (`CODEOWNERS` and four workflows). The workflow
`.github/workflows/arch-ontology.yml` binds this change: unit tests offline, no database, and
`node --check` for every viewer module.

Standing decisions that bind the change: `code_layer_stdlib_scanner` ("No new dependency … CI has no
.NET SDK; the tests are deterministic and standard-library only"), `code_layer_layout` (files and
format id `speccen.ontology.components/1`), `provenance_on_every_link`.

### Performance Characteristics

- Scanner: one regex pass per type body; reading interface members adds at most the number of
  interface members — linear in source size.
- View: today O(nodes + edges) SVG elements. At Signatures level a box grows to one line per
  method: for the sample, 17 components with up to 5 methods → about 60 extra text lines; for a large
  codebase (hundreds of components, ~10 methods each) thousands of text nodes — the benchmark handles
  this with its zoom-based simplification below `k = 0.45` (`render.js:201`).
- Minimap: one rect per box, redrawn on rebuild and selection; view rectangle updated per zoom/pan.

### Relationship to Similar Components

The data-store viewer is the pattern to follow: state object with `view` and per-node `sizes`,
`sizes()` per mode, a layout that takes sizes, the minimap reading `st.pos` / `st.sizes`,
`localStorage` per scope. The components viewer predates none of that and shares no code with it:
each skill inlines only its own `viewer/` folder (`render_view.py:19`, data-store
`render_view.py`). The lesson `realistic_sample_finds_what_fixtures_miss` applies: rebuild the
`harbour_events` sample early.

### Template Structure

`viewer/index.html` markers `{{TITLE}}`, `{{CSS}}`, `{{DATA}}` (in
`<script type="application/json" id="components-data">`), `{{JS}}`; header holds title, meta, "Not
allowed only", "Clear trace", "Theme"; the stage holds `svg#map`, the zoom buttons and the hint; no
minimap container and no mode buttons.

### Known Issues & Code Commentary

No `TODO`, `FIXME` or `HACK` in `skills/arch/arch-ontology-components/` or the data-store viewer.
The code states the current limit itself: `owns = role in roles and roles[role]["owns_operations"]`
(`component_model.py:248`) and `"takes": sig(m, …)[0], "returns": sig(m, …)[1]` (`:253`).

<a id="outcome"></a>
## Executive Summary

The service contract is lost in two places: the scanner skips every bodyless member, so all 14
interfaces of the sample have no methods (`scan_csharp.py:268`), and the model builder reduces the
full signatures it does have to model names (`component_model.py:233`). The parameter parser also
loses array brackets, defaults and tuples. The components viewer is a fixed-size column layout with
its pan/zoom state hidden in a closure, so detail levels and a minimap need a shared view state and
content-sized boxes — the pattern the data-store viewer already has. Every gap is additive: only
the skill itself reads operations and calls; the index reads `format`, `codebase`, `taxonomy`,
`data_store` and `counts`.

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| O-1 | `[O-1 \| Which interfaces form the service contract when a class implements several?]` — fact: in the sample each component implements one `I<Name>`; three implement none. The rule (own `I<Name>` only, every codebase interface, or all non-framework interfaces) is a decision | Phase 03 |
| O-2 | `[O-2 \| How are overloads, generic methods, explicit implementations and ref / out / in / params parameters recorded?]` — fact: `params()` folds `ref`/`out` into the type, drops `[]` and defaults, breaks tuples | Phase 03 |
| O-3 | `[O-3 \| Is the change additive, or does the components.json format id change?]` — fact: no reader outside the skill reads operations, calls or components' members | Phase 03 |
| O-4 | `[O-4 \| Is the minimap code copied into the components viewer or shared?]` — fact: each skill inlines only its own `viewer/` folder | Phase 03 |
| O-5 | `[O-5 \| How does a box show a long signature at the Signatures level?]` — fact: sample signatures reach ~70 characters; boxes are 210 px wide | Phase 03 |
| O-6 | `[O-6 \| Does summary.md list the contracts too?]` | Phase 03 |
| O-7 | `[O-7 \| What is "done"?]` | Phase 04 |
| O-8 | `[O-8 \| Does the components view also get the zoom-based simplification and a remembered theme?]` — the benchmark has both (`render.js:201`, `data-store/viewer/app.js:241`) | Phase 03 |
| O-9 | `[O-9 \| Correction to Phase 01: the sample has 14 interfaces, not 15]` | recorded here |

No open item blocks Phase 03.
