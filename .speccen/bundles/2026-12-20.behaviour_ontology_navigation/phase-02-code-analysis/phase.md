---
type: Phase
phase: "02 — Code Analysis"
status: COMPLETE
description: The four views and the behaviour pages read; every link target and the state-change join exist in the data; the domain view has no anchors; a search box meets the no-JavaScript decision
---

<a id="phase-top"></a>
# behaviour-ontology-navigation — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| — | — | No extensions for this phase |

<a id="code-analysis"></a>
## Code Analysis

Read: `render_behaviour_view.py`, the page functions of `behaviour_model.py`, `inspect_behaviour.py`,
`render_domain_view.py`, the page functions of `domain_model.py`, the components viewer
(`viewer/app.js`), the data-store viewer (`viewer/app.js`), the generated `harbour_events` sample
(`examples/components-behaviour-ontology/ontology/`), the view tests, and the standing decisions
on views and formats. The repository has no `.speccen/architecture/ontology/` of its own; the
samples under `examples/` are the evidence of the generated output.

<a id="architecture"></a>
### Architecture Overview

The ontology is one tree, one folder per layer and name:

```
ontology/
├── index.md                                links to each layer's summary, pages and view
├── data-stores/<db>/view.html              JavaScript viewer (skills/arch/arch-ontology-data-store/viewer/)
├── components/<cb>/view.html               JavaScript viewer (skills/arch/arch-ontology-components/viewer/)
├── domain/<cb>/view.html                   static, rendered in Python (render_domain_view.py)
└── behaviour/<cb>/view.html                static, rendered in Python (render_behaviour_view.py)
```

- **Relative links between views already exist in one place.** The components viewer links a table
  to `../../data-stores/${data_store}/view.html#t=${table}` (`skills/arch/arch-ontology-components/viewer/app.js:24`).
  H-1 holds: a fixed tree, relative paths, no configuration.
- **Deep links on load.** The components viewer reads `location.hash` once at start and opens
  `c=` (component), `o=` (operation trace) or `m=` (model) (`viewer/app.js:296-299`). The data-store
  viewer reads `#t=` at start (`arch-ontology-data-store/viewer/app.js:293`) and keeps the hash in
  step with the selection (`:164-165`). H-2 holds. Neither listens for `hashchange`, which a link
  from another page does not need.
- **The behaviour view** is built by `render(model)` (`render_behaviour_view.py:58-103`) from
  `behaviour.json` only, with the domain view's `STYLE`, `_e`, `_text`, `_tag` loaded by path
  (`:26-36`). `inspect_behaviour.write_layer` writes `behaviour.json`, the pages and `view.html`
  in one step (`inspect_behaviour.py:78`).
- **The domain view** is built by `render(model)` (`render_domain_view.py:111-169`) from
  `domain.json` only. Its only ids are the section ids (`lifecycles`, one per kind, `attention`).
- **The names the links need are in the models.** `behaviour.json` holds `codebase` and
  `data_store` (`behaviour_model.py:514`); `domain.json` holds the same two keys
  (`domain_model.py:549`). H-4 holds: every target folder can be built from the model.
- **Standing decisions that bind this change:** `2026-12-19.domain_view_rendered_in_python`
  (the domain view is "a static page rendered in Python, with no JavaScript viewer"; the behaviour
  view reuses it), `2026-12-14.format_changes_stay_additive` and
  `2026-12-13.additive_components_format` (no key removed or changed), `2026-12-13.view_logic_tested_with_node`
  (JavaScript view logic gets a Node test), `2026-12-20.integration_rules_link_domain_rules_by_id`,
  `2026-12-20.rules_in_play`, `2026-12-20.operation_page_explains_behaviour`, and the memory rule that
  generated pages use the full window width.

<a id="behaviour"></a>
### Behavioural Analysis

**How the behaviour layer is written today** (`inspect_behaviour.py`, `behaviour_model.py`):

```
        ┌───────────────────────────────┐
        │ inspect_behaviour.py <root>   │
        └───────────────┬───────────────┘
                        ▼
              ┌───────────────────┐
              │ components.json   │── missing ──▶ exit 2
              │ present?          │
              └─────────┬─────────┘
                        │ yes
                        ▼
              ┌───────────────────┐
              │ domain.json       │── no ──▶ domain = None (no links, no in-play domain rules)
              │ present & format? │── bad format ──▶ exit 2
              └─────────┬─────────┘
                        │ yes
                        ▼
        ┌───────────────────────────────┐
        │ scan_behaviour.scan(src)      │
        │ behaviour_model.build(...)    │  rules, steps per operation, in_play, explanation
        └───────────────┬───────────────┘
                        ▼
        ┌───────────────────────────────┐
        │ write_layer: behaviour.json,  │
        │ pages(model), view.render()   │
        └───────────────┬───────────────┘
                        ▼
              ┌───────────────────┐
              │ leak check passes?│── no ──▶ exit 4, nothing written
              └─────────┬─────────┘
                        │ yes
                        ▼
        ┌───────────────────────────────┐
        │ files written; stale pages    │
        │ deleted; ontology index built │
        └───────────────────────────────┘
```

**The behaviour view, card by card** (`render_behaviour_view.py:79-84`): `<h3>` with the
operation id (no link), the operation's `explanation` as one paragraph, the step tree, and a line
"N rules · M rules and constraints in play". The step tree (`_tree`, `:39-55`) shows each step as
"calls `X`", "runs `X`", "throws/returns when `c`" or "publishes `E` → `H`", always followed by
`file:line`, then one badge per rule id, all badges in one colour (`.badge`, `:31`). Then one
table per kind: id, explanation, statement, provenance, where (`:85-95`). The view has 5 links,
all to its own sections (sample `view.html`: `#operations`, `#gate`, `#reject`, `#sequence`,
`#derive`).

**The operation page** (`operation_page`, `behaviour_model.py:695-744`): links only to the
summary and to its own component page (`:700`); tables link to data-store table pages (`:727`);
domain rules in play are bare ids, with one link to the domain `entities/` folder (`:737`).

**The explanation** (`explain_operation`, `behaviour_model.py:594-618`) joins: the count of
component methods reached, then every rule's `explanation` in turn, the tables, the in-play
counts, and "No integration rule controls it." when the operation has no rule. It never names a
state change. Sample: `BookingManager.Cancel` and `EventManager.Publish` read "… No integration
rule controls it." (`behaviour.json`).

**State changes are in the domain layer, keyed by method.** A transition governs the method that
writes the state (`{"type": "method", "ref": "BookingAccess.Cancel"}`) and names its operations
(sample `domain.json`, `transition:Booking.StatusCode->cancelled@BookingAccess.Cancel`). A reaction
governs the property and the writer method and names the event and its transition
(`domain_model.py:503-516`). A behaviour step carries `to` (the callee method,
`behaviour_model.py:429`) or `method` (an own method, `:423`). H-3 holds: the join is
`step.to == governs[method]` or `step.method == governs[method]`, with no new scan. The transition
already sits in the operation's `in_play` with reason "the rule names the operation".

**The domain view**: lifecycle figures with an `<h3>` of the property and an inline SVG
(`render_domain_view.py:136-142`), then one table per kind; database defaults that occur on two
or more entities are grouped in one `<details>` row per name (`_default_groups`, `:58-65`,
`:150-160`). No element has an id of its own, and no link leaves the page.

**The domain entity page** (`entity_page`, `domain_model.py:740-786`) links to the components
model page and, for each operation a rule names, to the component page. Each rule is a heading
``### `<rule id>` `` (`:758`), so its anchor is whatever slug the Markdown renderer makes of the id.

<a id="data-model"></a>
### Data Model

| Element | Key in the model | Needed for |
|---|---|---|
| operation | `operations[].id` = `Component.Operation`; `component`; `file`, `line` | `#o=` and `#c=` targets |
| step | `to` (callee method), `method` (own method), `exit` + `condition`, `event` + `handler`; `file`, `line`, `rules`, `steps` | badges, state-change join, folded `file:line` |
| rule | `id`, `kind`, `explanation`, `statement`, `provenance`, `enforced_at`, `links` (domain rule ids), `governs` (operations, calls, models) | rule anchors, badge ↔ row, model `#m=` targets |
| in play | `in_play[]`: domain `{id, kind, layer, provenance, reason}`; data store `{table, constraint, kind, text, …}` | links to domain anchors and to `#t=` |
| names | `codebase`, `data_store` | the target folders |
| domain rule | `id` = `<kind>:<subject>[@<where>]`; `governs` with `method`, `operation`, `property`, `entity`, `column` | anchors, the state-change join, back-links |

- **Cardinalities in the sample:** 9 operations, 17 behaviour rules (1 gate, 5 reject, 1 sequence,
  10 derive); 23 domain rules (16 side-effect, 2 invariant, 2 lifecycle, 2 transition,
  1 visibility); 14 entity pages; in play per operation up to 23 entries.
- **Ids hold characters that are not safe in every anchor form** — `:`, `.`, `>`, `@`, `#`,
  `=` (for example `transition:Booking.StatusCode->cancelled@BookingAccess.Cancel`). HTML5 allows
  any non-space character in an `id`, and a URL fragment must percent-encode some of them (O-3).
- **Database defaults** are side-effect rules whose id ends in `@default`
  (`render_domain_view.py:62`). H-6 holds by id form, not by a field.

<a id="patterns"></a>
### Coding Patterns & Style

The conventions of the previous bundle's Phase 02 still hold (no `.claude/` or `.github/` change
since `bd44c64`):

- Standard library only, Python 3, no install; CI runs `python -I -m unittest discover -s tests/arch-ontology`
  and `node --check` on the two JavaScript viewers (`.github/workflows/arch-ontology.yml`).
- Deterministic output: no timestamps; the same input gives identical files.
- Static views share the domain view's tokens (`STYLE`) and helpers; HTML escaped through `_e`,
  code spans through `_text`.
- Pages: YAML frontmatter, cells escaped with `_cell`, links relative inside the ontology tree.
- Configuration-value leak check over every output (exit 4).
- Samples regenerated by `make_sample.py` with the skill's own code; a test fails when a sample is
  out of date.

**Test conventions:** `unittest`, one file per layer in `tests/arch-ontology/`; fixtures under
`fixtures/<layer>/`; a `Workspace` helper builds the lower layers in a temporary root; test classes
`OutputTests`, `ViewTests`, `SampleTests`, `ReaderTests`, …; markers `<bundle id>/T-<n>` in
comments. View tests read the page as text and assert banned strings and counts:
`test_behaviour_ontology.py:409-418` (T-14 of `2026-12-20.components_behaviour`) asserts no
`http`, no `<script`, no `<link`, full width, one `class="op"` per operation, and every rule id of
`OrderManager.Place` in the page. `test_domain_ontology.py` asserts the same banned strings
(`<script src`), the SVG per lifecycle and the grouped defaults.

<a id="performance"></a>
### Performance Characteristics

- Rendering is linear in rules and steps. The state-change join is a lookup from method to domain
  rules, built once (O(rules)); each step looks it up in O(1).
- Back-links from domain rules to operations are already in the rules' `governs` (operations), so
  no search across layers is needed at render time.
- The sample `view.html` files are small (one line of HTML each); adding links and anchors grows
  them by a constant per element.

<a id="similar"></a>
### Relationship to Similar Components

- The **components viewer** already has what the request asks of the behaviour view: a search box
  (`viewer/app.js:253`), role colours and a legend (`:286-292`), deep links (`:296-299`) and links
  out to the data store (`:24`). It is JavaScript, tested with Node
  (`2026-12-13.view_logic_tested_with_node`).
- The **data-store viewer** keeps its selection in the hash (`:164-165`).
- The **domain view** already groups database defaults (`_default_groups`) — the behaviour view's
  in-play list can use the same rule (`render_domain_view.py:58-65`).
- The behaviour view deviates from its peers in having no outgoing link and no per-kind colour.

<a id="template"></a>
### Template Structure

Not applicable: the views are generated HTML strings; no template files.

<a id="known-issues"></a>
### Known Issues & Code Commentary

- No `TODO`, `FIXME` or `HACK` in the four view and page files read.
- `render_behaviour_view.py:2`: "one self-contained page rendered in Python (no JavaScript, no network)."
- `render_domain_view.py:1`: "one self-contained page rendered in Python (no JavaScript, no network)."

<a id="conventions"></a>
## Project Conventions Confirmation

#### `.claude/`
**Read:** ✓ — the folder exists and is empty. No project-specific Claude instructions.

#### `.github/SECURITY.md`
**Read:** ✓  
**CRITICAL/MANDATORY Rules:** "Please do not report security vulnerabilities through public GitHub issues, discussions, or pull requests."  
**Architecture Boundaries:** N/A  
**Technology Constraints:** N/A  
**Naming Conventions:** calendar-based versions (`YY.MDD.N`)  
**Critical Workflows:** private vulnerability reporting through the Security tab  
**Hard Constraints:** prompt-injection and unintended-action weaknesses are in scope; this change renders facts already in the models and reads no new input.

#### `.github/CODEOWNERS`
**Read:** ✓ (not `.md`)  
**Hard Constraints:** `/.github/` and `/.claude-plugin/` owned by `@speccen/team-leads`; this change touches neither.

#### `.github/workflows/*.yml`
**Read:** ✓ (not `.md`)  
**Critical Workflows:** `arch-ontology.yml` runs the unit tests and `node --check` on the viewer `.js` files; `guardrails.yml` runs `scripts/check_guardrails.py`; `bump-version.yml` bumps the version on merge.

No other convention files. The standing decisions under [Architecture Overview](#architecture)
are the binding conventions.

<a id="binding-decisions-for-phase-03"></a>
## Binding decisions for Phase 03

| DD | Subject | Tests that hold |
|---|---|---|
| — | — | none new in this phase; Phase 01 carries DD-2, DD-3, DD-4 |

<a id="outcome"></a>
## Executive Summary

- **Dominant finding:** every fact the request needs is already in `behaviour.json` and
  `domain.json` — operation and component names, models, tables, the data-store name, domain rule
  ids, and the method each transition and reaction runs in. The gaps are in rendering only.
- **Root cause:** each view was built as a stand-alone page in its own bundle; only the components
  viewer links out. The domain view has no element anchors, so nothing can link into it.
- **Key insight:** a link scheme of relative paths plus hash fragments needs no JavaScript in the
  static views (plain `id` anchors) and uses the deep links the two JavaScript viewers already
  accept. The one part that collides with a standing decision is the **search box**: the static
  views are "rendered in Python, with no JavaScript viewer" (`2026-12-19.domain_view_rendered_in_python`),
  and T-14 asserts no `<script` (O-8).
- The state-change join is `step.to` (or `step.method`) = a domain rule's `method` in `governs`;
  it makes the two state-only operations explainable.

<a id="open-items"></a>
## Open Items

| # | Item | Phase |
|---|---|---|
| O-1 | [O-1 \| Which view does each link target, and where are the names?] — **resolved:** `codebase` and `data_store` in both models; targets `../../components/<cb>/view.html#c=|o=|m=`, `../../data-stores/<db>/view.html#t=`, `../../domain/<cb>/view.html#<anchor>` | done |
| O-2 | [O-2 \| What does a link show when the target layer is not generated?] | 03 |
| O-3 | [O-3 \| What is the anchor form for an element whose id holds `:`, `#`, `>` or `@`?] | 03 |
| O-4 | [O-4 \| What does the search aid search?] | 04 |
| O-5 | [O-5 \| What exactly does done mean?] | 04 |
| O-6 | [O-6 \| Do the components and data-store views get back-links to the behaviour view?] — the components viewer is JavaScript with a Node test; a back-link there is a viewer change | 03 |
| O-7 | [O-7 \| Does the kind stay refactoring, given that part 3 adds facts to the steps?] | 03 |
| O-8 | [O-8 \| Is the search box an inline script in a static view, or a JavaScript-free operation index?] — meets `2026-12-19.domain_view_rendered_in_python` and T-14 | 03 |
| O-9 | [O-9 \| Is the state change stored on the step in `behaviour.json`, or only computed at render time?] — additive either way | 03 |
