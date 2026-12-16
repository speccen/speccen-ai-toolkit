---
type: Phase
phase: "02 — Code Analysis"
status: COMPLETE
description: The pane lists operations and one line per component; chains exist only for operations; calls already carry every consumer; app.js has no testable seam
---

<a id="phase-top"></a>
# Service contract sidebar and consumer highlighting for the component ontology view — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Requirements | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="code-analysis"></a>
## Code Analysis

All paths are relative to `skills/arch/arch-ontology-components/` unless they start with
`tests/`, `examples/` or `.speccen/`. The sample numbers are from
`examples/components-ontology/ontology/components/harbour_events/components.json` (the
"sample"); the fixture numbers from `tests/arch-ontology/fixtures/components/` (the "fixture").

### Architecture Overview

The skill has two halves:

| Half | Files | Role |
|---|---|---|
| Python, standard library only | `scripts/scan_csharp.py` (facts from C#), `scripts/component_model.py` (`build()`: the model, and the Markdown pages), `scripts/inspect_components.py` (writes the layer), `scripts/render_view.py` (inlines the viewer into `view.html`) | produces `components.json` (format `speccen.ontology.components/1`), the Markdown pages and `view.html` |
| Viewer, plain JavaScript, no build step | `viewer/core.js`, `model.js`, `layout.js`, `draw.js`, `minimap.js`, `app.js`, `viewer.css`, `index.html` | `render_view.py` concatenates the six modules in the order of `MODULES` (`scripts/render_view.py:23`) into one inline `<script>` and the data into `<script type="application/json" id="components-data">` |

Viewer module roles (from their header comments):

| Module | Header comment | DOM |
|---|---|---|
| `core.js` | "small helpers shared by the viewer modules" | none (helpers) |
| `model.js` | "components.json → columns of nodes and aggregated edges" | none — pure |
| `layout.js` | "box content and sizes per detail level, positions, cut text and trace marks — no DOM" | none — pure |
| `draw.js` | "columns of content-sized boxes and curved edges in one SVG; knows geometry, not interaction" | SVG |
| `minimap.js` | "an overview of the whole diagram" | SVG |
| `app.js` | "state, wiring and interaction — levels, zoom and pan, minimap, sidebar, trace, details, deep link" | the whole page; one IIFE that reads `document.getElementById(...)` at load |

Dependents: `chains` is built and written at `component_model.py:546`, `:572`, `:592`, and read at
`:655` and `:744` (the Markdown pages, both by operation key), `viewer/model.js:34`,
`viewer/layout.js:48` and `viewer/app.js:131/135`.
`ontology_index.py` reads `counts` only (standing decision `2026-12-13.additive_components_format`).

### Behavioural Analysis

#### The pane — `list(q)` (`viewer/app.js:230`)

Called once at load with `""` (`app.js:295`) and on every `input` event of the search box
(`app.js:254`). It rebuilds the whole list as one HTML string:

1. **Operations** — `data.components.flatMap(x => x.operations.map(o => x.name + "." + o.name))`,
   filtered by the search; each a link `data-op` that calls `trace(op)` (`app.js:234–235`).
2. **One heading per role** in `data.roles` order: the components of that role that match the
   search by name **or by a contract method name**; each a single link `data-c` with
   `<span class="sub">N methods</span>` — the method names are not listed (`app.js:236–238`).
3. **Models · <role>** per `data.model_roles` (`app.js:240–242`).
4. **Tables** (`app.js:244–245`).

`operations` is filled only for a role whose taxonomy entry has `"owns_operations": true`
(`scripts/component_model.py:308` and `:318` `if owns and m["public"]`); in `taxonomies/idesign.json`
that is `Manager` only. So the Operations section holds Manager methods only, and every other
component is one line without its methods. This confirms [H-1](../phase-01-feature-analysis/phase.md#h-1).

#### Tracing — `trace(op)` (`app.js:130`)

```
                 ┌───────────────────────┐
                 │ trace(op)  "Comp.Meth" │
                 └───────────┬───────────┘
                             ▼
                  ┌─────────────────────┐
                  │ data.chains[op] ?   │
                  └───┬─────────────┬───┘
                    no│             │yes
                      ▼             ▼
               ┌──────────┐  ┌───────────────────────────────┐
               │ return   │  │ reset(); st.op = op; remark() │
               │ (nothing)│  └───────────────┬───────────────┘
               └──────────┘                  ▼
                              ┌────────────────────────────────┐
                              │ remark(): Layout.marks(data,op)│
                              │  → Model.trace: methods = op + │
                              │    chain.reaches; nodes, edges │
                              │  add "hi" to nodes, edges, rows│
                              │  add "on" to .list a[data-op]  │
                              └───────────────┬────────────────┘
                                              ▼
                              ┌────────────────────────────────┐
                              │ hash = #o=<op>; detail panel:  │
                              │ signature, calls in the chain, │
                              │ tables, external APIs          │
                              └────────────────────────────────┘
```

The guard `if (!data.chains[op]) return;` (`app.js:131`) means a method without a chain cannot be
traced. `Model.trace` (`viewer/model.js:33–45`) itself works for any key: it marks every call
whose `from` and `to` are both in the method set, and every data or API link whose
`component.method` is in it. `remark()` (`app.js:104`) marks the pane link with
`.list a[data-op="<op>"]` (`app.js:112`).

#### A click on a box — `select(id)` → `showComponent(name)` (`app.js:146`, `:167`)

`Draw.render` calls `onNode(n.id)` on a click or Enter (`viewer/draw.js:43–44`), which is
`select` (`app.js:89`).

```
            ┌──────────────────┐
            │ click on a node  │
            └────────┬─────────┘
                     ▼
              ┌──────────────┐
              │ select(id)   │
              └──┬───────┬───┘
     id "c:…"    │       │ id "t:…" or "a:…"
                 ▼       ▼
 ┌──────────────────────┐ ┌──────────────────────────────────────┐
 │ showComponent(name)  │ │ reset(); st.sel = id; remark();      │
 │ reset(); st.sel =    │ │ detail: table or API, "Used by" list │
 │ "c:"+name; remark()  │ └──────────────────────────────────────┘
 │ hash = #c=<name>     │
 │ detail: role, service│
 │ contract, operations,│
 │ models, calls out,   │
 │ calls in, data, APIs │
 └──────────────────────┘
```

`remark()` with `st.sel` set and no `st.op` / `st.hiNodes` only adds the class `sel` to the
clicked node (`app.js:117`): no other node or edge is marked and `svg` does not get `tracing`. The
detail panel already lists **Calls in** (`app.js:173`, `:182`), so the consumers are known, but
not drawn. This confirms [H-2](../phase-01-feature-analysis/phase.md#h-2). The only path that
highlights a set of nodes without a trace is `showModel` (`st.hiNodes`, `app.js:198`, `:113–115`).

#### Chains — `build()` (`scripts/component_model.py:546–573`)

For every component and every **operation** of it, a depth-first walk over `out_calls` (call
`from` → `to`) collects `reaches`, flags `cycle`, and unions `tables` and `apis` from
`method_tables` / `method_apis` (data and API links per `component.method`). The chain is stored
in `chains["<Component>.<Operation>"]`. `SKILL.md:216` documents the key as "**chains** — per
operation". Calls, data links and API links are all keyed per method, so the same walk gives a
chain for any method — this confirms [H-3](../phase-01-feature-analysis/phase.md#h-3).

### Data Model

| Item | Shape | Sample | Fixture |
|---|---|---|---|
| component | `name`, `full_name`, `kind`, `role`, `role_provenance`, `role_reason`, `file`, `line`, `dependencies`, `contract[]`, `operations[]` | 17 (ClientApi 2, Manager 4, Engine 3, ResourceAccess 7, Utility 1) | 10, one `unclassified` (`Odd`) |
| contract method | `name`, `interface`, `file`, `line`, `provenance`, `reason` (inferred only), `signature` (standing decision `2026-12-13.contract_method_record`) | 37 (ClientApi 5, Manager 9, Engine 3, ResourceAccess 18, Utility 2); `HarbourDbContext` has none | 17; `ShowcaseEngine` has two `Run` overloads; `AppDbContext` and `MarkerEngine` have none |
| operation | `name`, `file`, `line`, `takes`, `returns`, `signature`, `contract` | 9 | 2 (`BookingManager.Book`, `.Cancel`) |
| call | `id`, `from`, `to` (`Component.Method`), `from_component`, `to_component`, `provenance`, `reason`, `allowed`, `takes`, `returns`, `signature`, `file`, `line` | 29 | 7, with the cycle `BookingManager.Book` ⇄ `AuditEngine.Record` |
| chain | `chains["Component.Operation"]` → `reaches[]`, `cycle`, `tables[]`, `apis[]` | 9 | 2 |

In the sample, every call `from` and `to` and every data-link method is a contract method name
(set difference empty). Methods are keyed by `Component.Method` only: two overloads share one
key, so they share calls and would share a chain — this confirms
[H-6](../phase-01-feature-analysis/phase.md#h-6). The contract keeps them as separate entries
(`2026-12-13.contract_method_record`: "Overloads are separate entries").

Direct consumers in the sample (calls `to_component` = X, distinct `from_component`):
`SeatingEngine` ← `BookingManager`; `PricingEngine` ← `BookingManager`; `InvoicingEngine` ←
`BillingManager`; `BookingAccess` ← `BookingManager`, `CheckInManager`, `InvoicingEngine`,
`SeatingEngine`; `BookingsController`, `EventsController` and `HarbourDbContext` have none.

### Coding Patterns & Style

- **Pure modules plus one wiring module.** Logic that tests need lives in DOM-free modules
  (`Model`, `Layout`) as revealing-module IIFEs (`const X = (() => { … return { … }; })();`);
  `app.js` holds DOM state and handlers.
- **Escaping.** All data reaches HTML through `Core.esc` or `textContent` (`viewer/core.js:2`, `:5`);
  the pane is built as an escaped HTML string, then handlers are bound with `querySelectorAll`.
- **Deep links.** `#c=`, `#o=`, `#m=` with `history.replaceState` (`app.js:134`, `:172`, `:192`) and
  read once at load (`app.js:298–300`).
- **Persistence.** `Core.store(codebase)` keeps `level` and `theme` in `localStorage`, scoped per
  codebase (`viewer/core.js:15–21`).
- **Python.** Plain functions, dicts, standard library only, deterministic output
  (sorted keys, byte-identical `view.html` — `scripts/render_view.py` docstring).
- **No dependencies, no network**: the page is one self-contained file (`render_view.py`
  docstring; tests assert no `src`/`href` to `http(s)`).

**Test conventions**

- `unittest`, standard library only; run with `python -I -m unittest discover -s tests/arch-ontology`
  (`tests/arch-ontology/test_components_ontology.py:3`, `.github/workflows/arch-ontology.yml`).
- One file per skill area; the components tests in `tests/arch-ontology/test_components_ontology.py`,
  in classes per bundle (for example `DesignLanguageTests`), each test carrying the marker
  comment `# <bundle id>/T-<n>`.
- Fixtures: a small C# tree in `tests/arch-ontology/fixtures/components/src` with planted cases
  (cycle, overloads, unclassified, unregistered), plus `schema.json` and `layout_snapshot.json`.
- Viewer logic is tested by running the **pure** modules in `node`: `run_view` loads `core.js`,
  `model.js`, `layout.js` (`test_components_ontology.py:429–439`); `run_dom` adds `draw.js` and
  `minimap.js` over a small fake DOM (`:719–731`). Both skip when `node` is not on `PATH`.
  **No test runs `app.js`**: the node harnesses (`test_components_ontology.py:431`, `:723`) leave it
  out; tests only read its text — `VIEW_MODULES` (`:418`, inline check `:578–579`) and the
  `</script` check over `viewer/*.js` (`:261`).
  The pane, `trace()` and `showComponent()` have no test seam today. A new viewer module must be
  added to both `render_view.MODULES` (`scripts/render_view.py:23`) and `VIEW_MODULES`, or T-8 fails.
- The committed sample is checked byte for byte against a fresh `make_sample.py` build
  (`test_documents_and_sample`, T-14 and T-11 / T-10 of earlier bundles). Lesson
  `2026-12-14.viewer_or_taxonomy_change_makes_the_sample_stale`: any viewer change makes those
  tests fail until the sample is rebuilt — plan it as the last step.
- CI also runs `node --check` on every viewer file (`.github/workflows/arch-ontology.yml`).

<a id="conventions"></a>
## Project Conventions Confirmation

`.claude/` does not exist. `.github/` holds `CODEOWNERS`, `SECURITY.md` and `workflows/`; the
only `.md` file is `SECURITY.md`.

#### `.github/SECURITY.md`
**Read:** ✓  
**CRITICAL/MANDATORY Rules:** "Please do not report security vulnerabilities through public GitHub issues, discussions, or pull requests."  
**Architecture Boundaries:** N/A  
**Technology Constraints:** N/A — versions are calendar-based (`YY.MDD.N`)  
**Naming Conventions:** N/A  
**Critical Workflows:** private vulnerability reporting through the Security tab  
**Hard Constraints:** in scope: "Prompt-injection weaknesses in the skills and workflows" — relevant here as: data from the scanned code is shown in the pane and must stay escaped (`Core.esc`)

#### `.github/workflows/arch-ontology.yml` (not `.md`; read because it runs this skill's tests)
**Read:** ✓  
**Critical Workflows:** on pull requests touching `skills/arch/**`, `tests/arch-ontology/**`, `examples/components-ontology/**`: `python -I -m unittest discover -s tests/arch-ontology`, then `node --check` on every viewer `.js`

#### Durable store — standing decisions that bind this change
**Read:** ✓  
- `2026-12-13.additive_components_format` — "no existing key is removed or changes meaning."  
- `2026-12-14.format_changes_stay_additive` — "Every change to `components.json` and to the taxonomy file stays additive: no key is removed or changes meaning."  
- `2026-12-13.service_contract_for_every_component` — "Operations stay with the roles that own them."  
- `2026-12-13.contract_method_record` — "Overloads are separate entries."  
- `2026-12-13.taxonomy_pluggable` — no IDesign role name is hard-wired.  
- `2026-12-13.view_logic_tested_with_node` — "The viewer's pure functions (box content and sizes per detail level, line cutting, trace marks, positions) live in `layout.js` with no DOM access; a Python unit test runs them with `node` …"  

#### Durable store — lessons that bear on this change
**Read:** ✓  
- `2026-12-14.viewer_or_taxonomy_change_makes_the_sample_stale` — rebuild the sample last.  
- `2026-12-13.check_a_generated_sample_for_empty_collections` — "the view showed only Manager operations, so no reader saw it" (the same blind spot this request removes).  
- `2026-12-13.compare_decision_text_with_the_build` — read each decided text against the code before recording it.

No system ontology exists in this repository (`.speccen/architecture/` is absent); no data
store is touched by this change.

### Performance Characteristics

- `list(q)` is O(C·M + K·P + T) per keystroke (components × contract methods, models ×
  properties, tables), rebuilt as one string; at the sample's 17 components / 37 methods it is
  negligible. A codebase of several hundred components × 10 methods gives thousands of rows per
  keystroke — still linear, with no debounce today.
- Chains: one DFS per operation today; O(V+E) per start over the call graph. Chains for every
  contract method multiply this by (methods / operations): 37 / 9 in the sample. Each chain
  stores `reaches`, which repeats paths; the size of `components.json` grows with Σ|reaches|.
  The sample's `components.json` is 151,548 bytes and is inlined in `view.html` (134,270 bytes
  minus the viewer source is mostly that data).
- Consumers of a component: one pass over `data.calls` (29 in the sample); trivial.

### Relationship to Similar Components

- `arch-ontology-data-store/viewer/` is the sibling viewer (tables); it has its own `app.js` and is
  out of scope.
- Inside this viewer, `showModel` already highlights a set of nodes (`st.hiNodes`) and dims the
  rest through `svg.tracing` — the same visual mechanism a consumer highlight needs. Edges are
  marked only by a trace (`m.edges`).

### Known Issues & Code Commentary

No `TODO`, `FIXME`, `HACK` or `XXX` in the skill. Relevant commentary, verbatim:

- `SKILL.md:216` — "**chains** — per operation: every method it reaches, whether the chain has a cycle, and the tables and APIs at its end."
- `scripts/render_view.py` docstring — "a click on an operation traces its chain."
- `viewer/index.html:42` — "Click an operation to trace it, a model for its properties, a box for its details."
- `viewer/index.html:28` — `aria-label="Operations and components"`.

<a id="outcome"></a>
## Executive Summary

- **Dominant finding.** The pane navigates by `operations`, which only the role that owns
  operations has; every other component is one line with a method count. The data the request
  needs is already there: every contract method is in `components.json`, calls and data and API
  links are keyed per method, and calls give every consumer.
- **Root cause.** Chains are built only for operations (`component_model.py:558–573`), the pane
  lists only operations, and a click only outlines the box.
- **Key insight.** `chains` is documented as "per operation" (`SKILL.md:216`) — filling it for
  every method changes what the key means, which the standing additive rule forbids; how the
  method chains are keyed is the Phase 03 decision ([O-3](../phase-01-feature-analysis/phase.md#o-3)).
  Second: the pane and click logic live in `app.js`, which no test runs; testable logic needs a
  pure seam beside `Model` and `Layout`.

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| <a id="p02-1"></a>P02-1 | [P02-1 \| How are the chains of every contract method keyed, without changing the meaning of `chains`?] — binding, carries O-3 | Phase 03 |
| <a id="p02-2"></a>P02-2 | [P02-2 \| Where does the pane and consumer logic live so a node test can reach it?] | Phase 03 |
| <a id="p02-3"></a>P02-3 | [P02-3 \| How do two overloads show in the pane, given they share one chain key?] | Phase 04 |
| <a id="p02-4"></a>P02-4 | [P02-4 \| What happens to the Markdown pages: does a component page get a chain per contract method?] | Phase 03 |

Closed by this phase: O-1 (→ the pane), O-2 (→ a click on a box), H-1, H-2, H-3, H-6 (confirmed).

<a id="binding-decisions"></a>
## Binding decisions for Phase 03

| DD | Subject | Tests that hold |
|---|---|---|
| [DD-4](../delegated-decisions.md#dd-4) | [DD-4 \| Every contract method can be traced, from a chain recorded in components.json] — carried from Phase 01 | B-1, B-6 |

No new delegated decision was taken in this phase.
