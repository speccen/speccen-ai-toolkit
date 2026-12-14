---
type: Phase
phase: "04 — Specification"
status: COMPLETE
description: Five-phase plan — validated role styles in the taxonomy, an additive role_styles key, ClientApi and Generic roles, coloured boxes, cylinder tables, a role legend and a coloured minimap; 10 tests at level light
---

<a id="phase-top"></a>
# Design language for the component ontology view — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Requirements | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

Step 2: no Implementation Plan existed in this file before this phase. Step 3: scope, ADRs (7 binding placeholders, 4 standing) and open items reviewed. O-5, P02-6 and P02-7 are settled in the interview below.

<a id="interview"></a>
## Interview

**Round 1** — the frontier after Phase 03 (every question depends on DD-9 – DD-13).

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 04/1 | Are the default fills the legend's colours: ClientApi `#ED7D31`, Client `#70AD47`, Manager `#FFC000`, Engine `#FFC000`, ResourceAccess `#ADB9CA`, Utility `#7030A0`, Generic `#7F6000`, and tables `#4472C4`? | DD-9, DD-12 | yes | delegate: yes — basis: log.md 14:03 (the legend image; values are the Office theme colours the image shows, Phase 01 H-2) — [DD-15](../delegated-decisions.md#dd-15) |
| 04/2 | Does a style have only the key `fill`, used in every theme, with the text colour (black or white) chosen for the higher contrast? | DD-9, DD-13 | yes | delegate: yes — basis: DD-13 (strict keys), Phase 02 (themes via custom properties), `.github/SECURITY.md` — [DD-16](../delegated-decisions.md#dd-16) |
| 04/3 | Does the view show a role legend (a swatch and the role name per styled role, in taxonomy order, then Tables) in the sidebar? | DD-9 | yes | delegate: yes — basis: Phase 01 H-4; Phase 03 "Legend" — [DD-17](../delegated-decisions.md#dd-17) |
| 04/4 | Does the minimap draw each box in its fill? | DD-9 | yes | delegate: yes — basis: P02-6 — [DD-18](../delegated-decisions.md#dd-18) |
| 04/5 | Are the two existing assertions that pin the old default role list (`test_components_ontology.py:92`, `:260`) changed to the new list? | DD-10, DD-11 | yes | delegate: yes — basis: DD-10, DD-11; the change is a planned requirement change, not a weakened test — [DD-19](../delegated-decisions.md#dd-19) |
| 04/6 | Is the test profile refactoring with one Safety-net test (layout sizes and positions) and one `proof-1` per requirement, level light? | DD-14 | yes | delegate: yes — basis: DD-14 (kind), bundle config `tests: light` — [DD-20](../delegated-decisions.md#dd-20) |

None of these is binding (each stays inside this skill's view or this bundle's tests). No question was left for a stop round.

<a id="adrs-raised"></a>
## ADRs raised in this phase

| ADR | Status | Reach | Decision |
|---|---|---|---|
| — | — | — | none |

<a id="implementation-plan"></a>
## Implementation Plan

### Proposed Changes Summary

C = `skills/arch/arch-ontology-components`

| File | Change |
|---|---|
| `C/scripts/component_model.py` | modify — `STYLE_KEYS = ("fill",)`, `HEX` pattern; `load_taxonomy` validates an optional `style` per role; `build` returns `role_styles` |
| `C/taxonomies/idesign.json` | modify — roles `ClientApi` (first) and `Generic` (last); `style` on all seven roles; `may_call` per DD-10, DD-11; `Client` loses suffixes `Controller` and `Endpoint`; description names Client APIs and Generic |
| `C/viewer/layout.js` | modify — pure `ink(fill)`, `look(node, data)`, `legend(data)`, `cylinder(w, h)`, constant `DATA_FILL` |
| `C/viewer/draw.js` | modify — styled boxes (class `styled`, custom properties `--role-fill`, `--role-ink`); tables as a cylinder `path` with class `shape` |
| `C/viewer/minimap.js` | modify — `draw` takes the looks and fills each rectangle |
| `C/viewer/app.js` | modify — renders the role legend into `#role-legend`; passes looks to the minimap |
| `C/viewer/index.html` | modify — a "Roles" block with `<div class="legend" id="role-legend">` above the line legend |
| `C/viewer/viewer.css` | modify — `.node.styled` rules, `.node .shape`, swatch styles |
| `C/SKILL.md` | modify — taxonomy `style`, `role_styles`, the colours, cylinders, legend |
| `README.md` | modify — one phrase: the view colours components by role |
| `tests/arch-ontology/test_components_ontology.py` | modify — new tests T-1 – T-10; lines 92 and 260 take the new role list (DD-19) |
| `examples/components-ontology/ontology/**` | regenerate — `make_sample.py` (controllers become ClientApi; `role_styles`; new `view.html`) |

- New patterns: role styles from data, set only through SVG style custom properties; a computed text colour.
- No pattern removed. No file deleted.
- **Data stores whose structure changes:** none.

### Target-State Execution Flow

```
 ┌───────────────────────────────┐
 │ load_taxonomy(file)           │
 └───────────────┬───────────────┘
                 ▼
        ┌──────────────────┐
        │ role has style?  │
        └──┬────────────┬──┘
         no│            │yes
           │            ▼
           │   ┌────────────────────────────┐
           │   │ style is object, keys ⊆    │── no ──▶ ValueError → exit 2
           │   │ {fill}, fill ~ #RRGGBB ?   │
           │   └────────────┬───────────────┘
           │             yes│
           ▼                ▼
 ┌───────────────────────────────┐
 │ build → components.json       │  + "role_styles": {role: {fill}}
 └───────────────┬───────────────┘    (styled roles, taxonomy order)
                 ▼
 ┌───────────────────────────────┐
 │ render_view → view.html       │  (unchanged)
 └───────────────┬───────────────┘
                 ▼ (browser)
 ┌───────────────────────────────┐
 │ Layout.look(node, data)       │
 └───────────────┬───────────────┘
        ┌────────┴─────────┬────────────────────┐
 component, role styled    component, role       table
        │                  unstyled/unclassified   │
        ▼                  ▼                       ▼
 ┌────────────────┐ ┌────────────────┐ ┌──────────────────────┐
 │ rect, class    │ │ rect, today's  │ │ cylinder path, fill  │
 │ styled; fill = │ │ neutral look   │ │ DATA_FILL, ink by    │
 │ role fill; ink │ │                │ │ contrast             │
 │ by contrast    │ │                │ │                      │
 └────────────────┘ └────────────────┘ └──────────────────────┘
                 ▼
 ┌───────────────────────────────┐
 │ minimap: same fills           │
 │ sidebar: Layout.legend(data)  │
 └───────────────────────────────┘
```

What changed relative to the current state: a validation branch in `load_taxonomy`, one new key in `components.json`, and a `look` step that gives each node a fill, an ink and a shape. API nodes keep today's look. Compare: [current-state flow](../phase-02-code-analysis/phase.md#code-analysis).

### Strategy Evaluation

The material choices were settled in Phase 03 (DD-9 – DD-12) and are binding placeholders for the review round. Only one implementation question had two viable answers:

| Strategy | Impact | Risk | Complexity | Verdict |
|---|---|---|---|---|
| Colours through SVG style custom properties (`--role-fill`) on the node group, CSS reads them | ★★★★★ | Low — values are validated hex; no HTML | Low | ✅ Selected |
| A generated CSS class per role (`.role-Manager`) with the colours in an inlined `<style>` | ★★★☆☆ | Medium — role names in CSS selectors need escaping; colour text enters a style sheet | Medium | ❌ Not selected |

Rationale: the selected strategy keeps role names out of CSS. It sets only validated values, through the DOM style API, and keeps decisions in pure functions that `node` can test (`2026-12-13.view_logic_tested_with_node`).

### Implementation Phases

#### Phase 1: Safety net, seams and failing tests ✅

**Why:** The layout must not move when boxes get colours and tables get a new shape. Pin the layout first, then add the seams so every Proof test runs and fails on an assertion — source: kind refactoring ([DD-14](../delegated-decisions.md#dd-14)), governing skill → Tests.

##### 1.1 Safety net
- [x] Write T-1 (`node`): record `Layout.sizes` and `Layout.place` for the fixture at names, contract and signatures; compare with a snapshot taken from the unchanged code and kept in the test.
- [x] Run T-1 on the unchanged code: it passes.

##### 1.2 Seams
- [x] `[seam]` `layout.js`: add `DATA_FILL = "#4472C4"`, `ink(fill)` returning `null`, `look(node, data)` returning `{ fill: null, ink: null, shape: "box" }`, `legend(data)` returning `[]`, `cylinder(w, h)` returning `""`; export them.
- [x] `[seam]` `minimap.js`: `draw(pos, sizes, bounds, sel, looks)` accepts the extra argument and ignores it.

##### 1.3 Failing Proof tests
- [x] Write T-2 – T-10 (Test Plan). Run them: each fails on an assertion (not on an import, a syntax or a `KeyError`).

##### 1.4 Build and Validate
- [x] `python3 -I -m unittest discover -s tests/arch-ontology`: T-1 and the 83 existing tests pass; T-2 – T-10 fail red.
- [x] `node --check` on every viewer `.js`.

#### Phase 2: Taxonomy validation and the model key ✅

**Why:** The style must be safe before anything can use it, and the view needs it in `components.json` — source: [DD-13](../delegated-decisions.md#dd-13), [DD-9](../delegated-decisions.md#dd-9), [DD-8](../delegated-decisions.md#dd-8).

##### 2.1 `component_model.py`
- [x] Add `STYLE_KEYS = ("fill",)` and `HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")` next to `ROLE_FIELDS`.
- [x] In `load_taxonomy`, for a role with `style`: raise `ValueError(f"{path}: role {name} style must be an object with a #RRGGBB fill")` when `style` is not a dict, when it has a key not in `STYLE_KEYS`, or when `fill` is missing or does not match `HEX`.
- [x] In `build`, add `"role_styles": {r["name"]: {"fill": r["style"]["fill"]} for r in taxonomy["roles"] if "style" in r}` after `"may_call"`. Change no other key.

##### 2.2 Build and Validate
- [x] T-2, T-3 green; all earlier tests still pass.

#### Phase 3: The default taxonomy ✅

**Why:** The legend's eight items need the two missing roles and the colours in the default file — source: [DD-4](../delegated-decisions.md#dd-4), [DD-10](../delegated-decisions.md#dd-10), [DD-11](../delegated-decisions.md#dd-11), [DD-15](../delegated-decisions.md#dd-15).

##### 3.1 `idesign.json`
- [x] Insert role `ClientApi` first: `recognise.suffixes` `["Controller", "Endpoint"]`, `owns_operations` false (as `Client` today, `idesign.json:17`, so the operations list does not change), `accesses_data` false, `accesses_external` false, `may_call` `["Manager", "Utility", "Generic"]`, `style.fill` `#ED7D31`.
- [x] `Client`: `recognise.suffixes` `["Function"]`, folders `["Clients"]` (unchanged), `may_call` `["ClientApi", "Manager", "Utility", "Generic"]`, `style.fill` `#70AD47`.
- [x] `Manager` `#FFC000`, may_call + `Generic`; `Engine` `#FFC000`, may_call + `Generic`; `ResourceAccess` `#ADB9CA`, may_call + `Generic`; `Utility` `#7030A0`, may_call `["Generic"]`.
- [x] Append role `Generic`: `recognise` `{}`, `owns_operations` false, `accesses_data` false, `accesses_external` false, `may_call` `["Utility"]`, `style.fill` `#7F6000`.
- [x] Description: add "Client APIs (controllers, endpoints) are the HTTP surface that Clients call; Generic holds shared, role-free code, assigned through classification.json."

##### 3.2 Existing tests (DD-19)
- [x] `test_components_ontology.py:92`: expect `["ClientApi", "Client", "Manager", "Engine", "ResourceAccess", "Utility", "Generic"]`.
- [x] `test_components_ontology.py:260`: expect `parsed["roles"][:7]` equal to the same list.

##### 3.3 Build and Validate
- [x] T-4 green; all earlier tests pass.

#### Phase 4: The view ✅

**Why:** The view must show the design language: coloured boxes, cylinder tables, a legend and a coloured minimap — source: log.md 14:02 and 14:03, [DD-12](../delegated-decisions.md#dd-12), [DD-16](../delegated-decisions.md#dd-16), [DD-17](../delegated-decisions.md#dd-17), [DD-18](../delegated-decisions.md#dd-18).

##### 4.1 `layout.js`
- [x] `ink(fill)`: WCAG relative luminance of `fill`; return `"#000000"` or `"#FFFFFF"`, whichever has the higher contrast ratio; `null` for a value that is not `#RRGGBB`.
- [x] `look(node, data)`: a `table` node → `{ fill: DATA_FILL, ink: ink(DATA_FILL), shape: "cylinder" }`; a `component` node whose `ref.role` has an entry in `data.role_styles` with a valid fill → `{ fill, ink: ink(fill), shape: "box" }`; anything else → `{ fill: null, ink: null, shape: "box" }`.
- [x] `legend(data)`: one `{ label: role, fill, shape: "box" }` per entry of `data.roles` that has a style, in that order; then `{ label: "Tables", fill: DATA_FILL, shape: "cylinder" }`.
- [x] `cylinder(w, h)`: an SVG path of a cylinder in a `w` × `h` box (top ellipse height 10).

##### 4.2 `draw.js`
- [x] For each node, call `Layout.look`. With a fill: add class `styled`; set `--role-fill` and `--role-ink` with `g.style.setProperty`.
- [x] Shape `cylinder`: draw `path` with `d = Layout.cylinder(w, h)` and class `shape` instead of the `rect`; move the text 4 px down. Shape `box`: the `rect` as today.

##### 4.3 `minimap.js`, `app.js`, `index.html`, `viewer.css`
- [x] `Minimap.draw(..., looks)`: set `style.fill` on a rectangle whose look has a fill.
- [x] `app.js`: compute `looks` once per `rebuild`; pass them to `mini.draw`; render `Layout.legend(data)` into `#role-legend` (a swatch `span` with `style.background`, and the label as text).
- [x] `index.html`: add the block `<h2>Roles</h2><div class="legend" id="role-legend"></div>` before the existing Legend block.
- [x] `viewer.css`: `.node.styled rect { fill:var(--role-fill); }`, `.node.styled text { fill:var(--role-ink); }`, `.node.styled .sub { opacity:.8; }`, `.node .shape { fill:var(--role-fill); stroke:var(--line); }` (tables set `--role-fill`), `.swatch` (box) and `.swatch.cylinder` (rounded) styles. Selection, trace and unclassified rules keep their stroke and opacity.

##### 4.4 Build and Validate
- [x] T-5 – T-8 green; T-1 still passes; `node --check` on every viewer `.js`.
- [x] Open the regenerated sample `view.html` in a headless browser: no console error; boxes coloured; tables are cylinders; the legend lists the 7 styled roles in taxonomy order plus Tables.

#### Phase 5: Documentation and sample ✅

**Why:** The skill page and the committed sample must describe and show what the code does; a test compares the sample byte for byte — source: Phase 02 Test conventions, P02-7.

##### 5.1 Documents
- [x] `SKILL.md` → "The taxonomy file": the optional `style` (`fill` `#RRGGBB`, validated, exit 2), the default colours, `ClientApi` and `Generic`.
- [x] `SKILL.md` → `view.html` paragraph: boxes in their role colour, text in black or white for contrast, tables as cylinders, the Roles legend, the coloured minimap.
- [x] `SKILL.md` → "What the script records": `role_styles`.
- [x] `README.md`: in the components row, "components by role" → "components by role, in the role colours".

##### 5.2 Sample
- [x] Run `python3 -I examples/components-ontology/make_sample.py`.

##### 5.3 Build and Validate
- [x] T-9, T-10 green; the full suite passes; `node --check` passes; `python skills/sdd/sdd-implementation/scripts/test_register.py sync <bundle>` has no divergence.

### Risk Mitigation

| Risk | Impact | Mitigation |
|---|---|---|
| A colour value from a person's file enters the page as markup | High | `load_taxonomy` accepts only `#RRGGBB` and the key `fill` (T-2); the view sets colours only with `style.setProperty` and `style.fill` (T-5, T-8) |
| Text unreadable on a light or dark fill | Medium | `ink` picks the higher-contrast colour (T-5) |
| Boxes move because of the cylinder or the styles | Medium | T-1 pins sizes and positions |
| The sample's controllers change role and earlier tests fail | Medium | planned: DD-19 changes the two assertions; the sample is rebuilt (T-9, T-10) |
| `ClientApi` before `Client` puts the API column left of the Client column | Low | accepted: the order follows classification (DD-10); recorded under Not covered |
| A taxonomy without styles looks different | Medium | `look` returns the neutral look; T-3 and T-5 check it |

<a id="test-plan"></a>
### Test Plan

Test Plan — kind refactoring, profile default, level light.

| ID | Target | Type | Class | Traces to | When | Retire when | What must be true |
|---|---|---|---|---|---|---|---|
| T-1 | `Layout.sizes` + `Layout.place` on the fixture, 3 levels | unit | safety-net | plan Phase 4 | before | this bundle's branch is merged to main | every node's `w`, `h`, `x`, `y` and the bounds equal the values of the unchanged code |
| T-2 | `load_taxonomy` style validation | unit | proof-1 | R-1 | first | — | a role with `style: {"fill": "#FFC000"}` loads; `ValueError` for `style` `"red"`, `{}`, `{"fill": "red"}`, `{"fill": "#FFF"}`, `{"fill": "#12345G"}`, `{"fill": "#FFC000", "stroke": "#000000"}`, `{"fill": "</style>"}` |
| T-3 | `build` → `role_styles` | unit | proof-1 | R-2 | first | — | with the default taxonomy `role_styles` has the 7 roles in taxonomy order with their fills; with a taxonomy without styles it is `{}`; `format` is `speccen.ontology.components/1`; every key the model had before is present |
| T-4 | default taxonomy and classification | unit | proof-1 | R-3 | first | — | role order `ClientApi, Client, Manager, Engine, ResourceAccess, Utility, Generic`; the 7 role fills of R-3; `classify` gives a `…Controller` in `Clients/` → ClientApi, a `…Function` → Client; a fixture build with `classification.json` `{"Fixture.Data.Odd": {"role": "Generic", …}}` gives `Odd` role Generic, and a call from a Manager or Engine to a Generic component is allowed |
| T-5 | `Layout.look`, `Layout.ink`, `Draw.render` with a stub DOM | unit | proof-1 | R-4 | first | — | `ink("#FFC000")` = `#000000`, `ink("#7030A0")` = `#FFFFFF`; the `BookingManager` group has class `styled`, `--role-fill` `#FFC000`, `--role-ink` `#000000`; the unclassified `Odd` group has no `--role-fill`; with a taxonomy without styles no group has class `styled` |
| T-6 | tables as rectangles (iteration 2) | unit | proof-1 | R-5 | first | — | `look` of every table node = box, `DATA_FILL` `#4472C4`, also with a custom taxonomy; `Draw.render` makes a `rect` and no `path` for a table |
| T-7 | `Layout.legend` | unit | proof-1 | R-6 | first | — | for the default taxonomy: 7 role entries in taxonomy order with their fills, then `Tables` (box, `#4472C4`); for a taxonomy without styles: only `Tables` |
| T-8 | `Minimap.draw` with a stub DOM | unit | proof-1 | R-7 | first | — | the rectangle of `c:BookingManager` has `style.fill` `#FFC000`; a table rectangle has `#4472C4`; the `Odd` rectangle has no fill set |
| T-9 | view page | unit | proof-1 | R-6, R-8 | first | — | `view.html` has `id="role-legend"`; the embedded data has `role_styles` and no unescaped `</`; no external URL |
| T-10 | documents and sample | unit | proof-1 | R-9 | first | — | `SKILL.md` names `style`, `role_styles`, `ClientApi`, `Generic` and `` `#4472C4` ``; the sample `components.json` has `BookingsController` and `EventsController` with role `ClientApi` and 7 `role_styles`; the committed sample equals a fresh build |

Mutant checks: required none (level light); not required T-2 – T-10.

**Behaviours to cover:** failure — every invalid style form is an error with exit code 2 and writes nothing (T-2); edges — a taxonomy with no style anywhere (T-3, T-5, T-7), an unclassified component (T-5, T-8), a role with no default rule (T-4); unchanged behaviour — layout (T-1), the format id and every earlier key (T-3), API nodes (T-5 checks only components and tables, the API look stays neutral); security — no markup from a style value (T-2, T-9); side effects — none (the skill writes the same files, plus one key).

<a id="not-covered"></a>
**Not covered:**
- The visual quality of the colours in the dark theme. The fill is the same in both themes, and only the contrast of the text is proven (T-5).
- The pixels of the rendered page. A headless render is checked by hand in plan Phase 4.4, not by a test.
- That the legend colours match the Architect's original legend exactly. The values are the Office theme colours that the image shows (DD-15).
- The column order `ClientApi` before `Client`, which is a result of DD-10, not a requirement.

**Coverage intent:** qualitative. Every requirement has a `proof-1` row, and the error, edge and unchanged-behaviour cases above are covered. There is no numeric target.

### Deviations Protocol

> "Any deviation from this Implementation Plan during Phase 05 must be:
> 1. Stopped immediately
> 2. Documented in `phase-05-implementation/phase.md` under the `deviations` anchor
> 3. Reviewed by the Architect before implementation continues"

In `autonomous` mode the delegate decides a deviation that stays an implementation detail, and records it; a deviation that changes a requirement, a scenario, a contract or the scope is a stop.

<a id="iteration-2"></a>
## Iteration 2 — 2026-12-14 (the Architect overrides DD-12)

The Architect, in the review (log.md 14:35): "a single should not be rendered as a database resource, but rather as a rectangle like outher component/resources;" Read as: a table is drawn as a rectangle like every other box, not as a cylinder; it keeps the data colour `#4472C4`.

- R-5 changes: "The view SHALL draw every table node as a rectangle in the data colour `#4472C4`, for every taxonomy." The legend entry Tables is a box.
- Plan changes (executed in Phase 05, iteration 2): remove `cylinder` and the `path` branch (`layout.js`, `draw.js`), the `.shape` and `.swatch.cylinder` CSS rules; `.node.table rect` takes `var(--role-fill)`; `SKILL.md` says boxes; rebuild the sample.
- Test changes: T-6 becomes "tables as rectangles"; T-7 expects the Tables entry as a box; T-10 checks `#4472C4` in `SKILL.md` instead of "cylinder". The class, the requirement and the strength of each row stay; only the expected shape follows the Architect's decision.

<a id="outcome"></a>
## Outcome

Selected approach: the role colours travel as a validated `style` in the taxonomy and an additive `role_styles` key. The view applies them through SVG style custom properties, decided by pure, tested functions in `layout.js`. Five plan phases: safety net and failing tests, validation and model key, default taxonomy, view, then documents and sample. Ten tests at level light.

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| — | [DD-9 \| Encoding as a taxonomy style], [DD-10 \| ClientApi takes the controllers], [DD-11 \| Generic has no default rule], [DD-12 \| Schema is the Tables column] stay `MATERIAL — unconfirmed`; the plan builds on them | review round |
| — | Seven binding placeholder ADRs are PENDING | review round |

Residual assumption: the default colours are read from the image (DD-15); the Architect can change them in `idesign.json` with no code change.
