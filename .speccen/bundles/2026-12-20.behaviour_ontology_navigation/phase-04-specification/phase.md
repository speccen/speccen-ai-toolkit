---
type: Phase
phase: "04 — Specification"
status: COMPLETE
description: Six-phase plan — safety net and seams, shared link helpers and state changes, behaviour view, behaviour pages, domain view and pages, wiring and samples; 2 safety-net + 10 proof-1 + 1 logic tests
---

<a id="phase-top"></a>
# behaviour-ontology-navigation — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| — | — | No extensions for this phase |

<a id="implementation-plan"></a>
## Implementation Plan

### Proposed Changes Summary

**Files to be created**

| File | Purpose |
|---|---|
| `skills/arch/ontology_links.py` | Shared link helpers for every layer: `anchor(key, element_id)`, `href(path, key, element_id)` (percent-encoded), `view_targets(onto, layer_folder, codebase, data_store)` — which sibling views exist, as relative paths ([DD-14](../decisions.md#dd-14)) |
| `tests/arch-ontology/test_ontology_navigation.py` | T-1 … T-13 of this bundle |
| `tests/arch-ontology/fixtures/navigation/behaviour_before.json`, `domain_before.json` | Safety-net snapshots of the fixture's rule records and steps, taken on the unchanged code (T-1, T-2) |

**Files to be modified**

| File | Change |
|---|---|
| `skills/arch/arch-ontology-components-behaviour/scripts/behaviour_model.py` | `state_changes` on steps from domain transitions and reactions joined by method ([DD-4](../decisions.md#dd-4), [DD-11](../decisions.md#dd-11)); operation explanation names the state changes; operation pages link to component, model and domain entity pages and show state changes; explicit `<a id>` anchors |
| `skills/arch/arch-ontology-components-behaviour/scripts/render_behaviour_view.py` | Rewritten view: operation index, legend and colour per kind, cards with links out, state-change chips, entry checks, folded `file:line`, in-play panel with grouped defaults; rule rows with `r=` anchors and back-links; `render(model, targets=None)` |
| `skills/arch/arch-ontology-components-behaviour/scripts/inspect_behaviour.py` | `write_layer` passes `view_targets(...)` to the view and pages |
| `skills/arch/arch-ontology-components-domain/scripts/render_domain_view.py` | `e=` and `r=` anchors, an entity index, operations column linking to the components and behaviour views; `render(model, targets=None)` |
| `skills/arch/arch-ontology-components-domain/scripts/domain_model.py` | Entity pages: `<a id="r=<id>">` before each rule heading; operations link to behaviour pages when the behaviour layer exists |
| `skills/arch/arch-ontology-components-domain/scripts/inspect_domain.py` | `write_layer` passes `view_targets(...)` |
| `skills/arch/arch-ontology-components-behaviour/SKILL.md`, `skills/arch/arch-ontology-components-domain/SKILL.md` | The view and page descriptions: links, anchors, state changes; "run the domain skill again after the behaviour skill to get the back-links" |
| `skills/arch/rule-model.md` | One paragraph: the anchor form `r=<rule id>` and `e=<Entity>` ([DD-7](../decisions.md#dd-7)) |
| `examples/components-behaviour-ontology/make_sample.py` | Writes the domain layer again after the behaviour layer, so the sample shows the back-links ([DD-15](../decisions.md#dd-15)) |
| `examples/components-behaviour-ontology/ontology/**`, `examples/components-domain-ontology/ontology/**` | Regenerated |
| `tests/arch-ontology/test_behaviour_ontology.py`, `test_domain_ontology.py` | Only where an existing assertion reads markup this change replaces (to be found by running them); never weakened |

**Files to be deleted:** none.

**New patterns:** one shared link module for all layer views and pages (like `rule_model.py` for
rules); `<key>=<element id>` anchors in static views and pages.

**Patterns replaced:** the behaviour view's single-colour badges with the rule id as label;
the one-paragraph explanation in the card; `op-<Op>` card ids.

**Data stores whose structure changes:** None. `behaviour.json` gets one additive key
(`state_changes` on steps); `domain.json` and `components.json` do not change.

### Target-State Execution Flow

```
        ┌──────────────────────────────────────┐
        │ inspect_behaviour.py <root>          │
        └──────────────────┬───────────────────┘
                           ▼
        ┌──────────────────────────────────────┐
        │ build(): rules, steps, in_play       │
        │ + for each step: domain transitions  │
        │   and reactions whose governs method │
        │   = step.to or step.method           │──── no domain layer ──▶ no state_changes
        │   → step.state_changes (additive)    │
        │ + explanation names state changes    │
        └──────────────────┬───────────────────┘
                           ▼
        ┌──────────────────────────────────────┐
        │ targets = view_targets(onto, …):     │
        │ components / data-stores / domain    │
        │ view.html that exist on disk         │
        └──────────────────┬───────────────────┘
                           ▼
        ┌──────────────────────────────────────┐
        │ view.render(model, targets)          │
        │ pages(model, targets)                │
        │  link to a target? ── target missing ──▶ name as <code>, no link
        │        │ yes                          │
        │        ▼                              │
        │  href = ../../<layer>/<name>/view.html│
        │         #<key>=<percent-encoded id>   │
        └──────────────────┬───────────────────┘
                           ▼
              ┌──────────────────────┐
              │ leak check passes?   │── no ──▶ exit 4, nothing written
              └──────────┬───────────┘
                         ▼ yes
        ┌──────────────────────────────────────┐
        │ files written; index rebuilt         │
        └──────────────────────────────────────┘

        inspect_domain.py: same targets step; domain view and entity pages get
        e= / r= anchors and operation links (behaviour view only when it exists).
```

Changed relative to the current state: the state-change join in `build()`, the targets step, and
links in every renderer. [Current-state flow](../phase-02-code-analysis/phase.md#behaviour).

### Strategy Evaluation

The strategy questions were settled in Phase 03 (DD-6 … DD-11). This phase settled four more
with the interview below. No competing approach is open.

<a id="interview"></a>
#### Interview

The delegate answered these questions under delegation (autonomous). One round.

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 04/1 | [O-4 \| What does the operation index list and how is it grouped?] | — | every operation grouped by its component, as links to its card (`#o=`), each with one coloured mark per rule kind it holds and the count of state changes | delegate: as proposed — basis: DD-10; Architect: "a human should be able to navigate around" — [DD-12](../decisions.md#dd-12) |
| 04/2 | [O-5 \| What exactly does done mean?] | — | the acceptance scenarios R-1 … R-8 below; the sample's links all resolve (R-7) | delegate: as proposed — basis: Phase 01 Done when (proposed); DD-1 — [DD-13](../decisions.md#dd-13) |
| 04/3 | Where do the link helpers live? | — | binding (B-1) — record as ADR: one shared module `skills/arch/ontology_links.py`, loaded by path like `rule_model.py` | delegate: as proposed — basis: standing decision `2026-12-19.shared_rule_model_module`; DD-3, DD-7 — [DD-14](../decisions.md#dd-14) |
| 04/4 | How does the sample show the domain view's back-links to behaviour, given that the domain layer is written first? | — | the behaviour sample's `make_sample.py` writes the domain layer again after the behaviour layer; the skill text tells a person to do the same | delegate: as proposed — basis: DD-6 (link only to what exists) — [DD-15](../decisions.md#dd-15) |
| 04/5 | What is the human label of a rule? | — | the kind's singular title and the subject of the id, with `->` as `→`, `=>` as `⇒`, `@` as "at"; the full id in the `title` attribute and in the rule row | delegate: as proposed — basis: files/analysis-report.md § 3 item 2; `rule-model.md` id form — [DD-16](../decisions.md#dd-16) |

<a id="adrs-raised"></a>
### ADRs raised in this phase

| ADR | Status | Reach | Decision |
|---|---|---|---|
| [2026-12-20.shared_ontology_links_module](../adrs/2026-12-20.shared_ontology_links_module.md#decision) | PENDING | B-1 | Link helpers for every ontology layer live in one shared module, `skills/arch/ontology_links.py` |

### Implementation Phases

#### Phase 1: Safety net, seams and failing tests ⬜

**Why:** The rule records must not change (DD-1), so they are pinned first, on the unchanged code.
The Proof tests then fail against the seams before any behaviour exists. — source: DD-1, DD-9; governing skill → Tests

##### 1.1 Safety net
- [x] Write `tests/arch-ontology/test_ontology_navigation.py` with the fixture `Workspace` from `test_behaviour_ontology.py` (imported by path).
- [x] T-1: on the unchanged code, write `fixtures/navigation/behaviour_before.json` = the fixture model's `rules` and, per operation, `id`, `rules`, `tables`, `apis`, `in_play` and `steps`; the test compares a fresh model with it, ignoring only the key `state_changes` inside steps.
- [x] T-2: the same for `domain_before.json` = the fixture `domain.json` `rules` and `state_properties`.
- [x] Run T-1 and T-2 on the unchanged code: both pass.

##### 1.2 Seams
- [x] [seam] `skills/arch/ontology_links.py` with `anchor`, `href`, `view_targets`, each raising `NotImplementedError`.
- [x] [seam] `render_behaviour_view.render(model, targets=None)` and `render_domain_view.render(model, targets=None)`; `behaviour_model.pages(model, targets=None)`, `domain_model.pages(model, targets=None)`; the new argument unused.

##### 1.3 Failing Proof tests
- [x] Write T-3 … T-12 from the Test Plan and the scenarios only.
- [x] Run them: each red for the right reason (assertion or `NotImplementedError`).

##### 1.4 Build and Validate
- [x] `python3 -I -m unittest discover -s tests/arch-ontology`: the existing suite and T-1, T-2 pass; T-3 … T-12 fail as recorded.

#### Phase 2: Link helpers and state changes ⬜

**Why:** Every renderer needs the anchors and the targets, and the views need `state_changes` in the model, so these come before any view. — source: DD-7, DD-11, DD-14

##### 2.1 `ontology_links.py`
- [x] `anchor(key, element_id)` → `f"{key}={element_id}"`.
- [x] `href(path, key, element_id)` → `f"{path}#{key}={quote(element_id, safe='')}"`; `path` empty → a same-page link.
- [x] `view_targets(onto, codebase, data_store)` → `{"components": "../../components/<cb>/view.html", "data-store": "../../data-stores/<db>/view.html", "domain": "../../domain/<cb>/view.html", "behaviour": "../../behaviour/<cb>/view.html"}`, each only when the file exists; `data_store` None → no data-store entry.

##### 2.2 `state_changes` on steps (`behaviour_model.build`)
- [x] Index domain `transition` and `reaction` rules by each `governs` entry of type `method`.
- [x] In `steps()`, for a call step use `to`, for an own-method step use `method`; when the index has entries, add `state_changes`: per rule `{"rule", "kind", "property", "value", "provenance"}`, plus `"event"` for a reaction; `value` of a reaction from its `transition` rule; sorted by rule id. No key when there is none.
- [x] `explain_operation`: after the reach sentence, one sentence per distinct state change: "It sets `<E.P>` to `<value>`." and for a reaction "This raises `<Event>`."; keep "No integration rule controls it." when there is no rule.

##### 2.3 Build and Validate
- [x] T-1, T-2 still pass; T-3, T-4, T-5, T-13 pass.

#### Phase 3: Behaviour view ⬜

**Why:** The view is what a person reads; it is the core of the request. — source: log.md (earlier session) "lacking human readability, links to the other ontology parts"; DD-2, DD-3, DD-7, DD-10, DD-12, DD-16

##### 3.1 Structure and style
- [x] CSS: one colour pair per kind (light and dark) as `.k-gate`, `.k-route`, `.k-reject`, `.k-sequence`, `.k-derive`, `.k-state`; a legend in the header listing the kinds present, with the state-change mark.
- [x] Section 1 "Operation index": per component (sorted), a list of its operations as links `#o=<Op>`, each with one mark per rule kind it holds and the number of state changes (DD-12).

##### 3.2 Operation card (`id="o=<Op>"`)
- [x] Title: the operation name; links "call chain" → components `#o=<Op>` and the component → components `#c=<Component>`, only when the components view exists (DD-6).
- [x] Lead: the statements of the operation's rules (business sentences), when present; then the state changes as sentences.
- [x] "Rules": one list item per rule: the kind mark, the human label (DD-16) linked to `#r=<id>`, the rule's explanation.
- [x] "Entry checks": the attribute and validator rejects of the operation (rules on no step), each with its model linked to components `#m=<Model>`.
- [x] Steps tree: each called component's name links `#c=`; a state-change chip "sets `E.P` → `value`" (reaction: "→ raises `Event`"), its `r=` link to the domain view when it exists; rule marks as links to `#r=`, label = kind, `title` = id; `file:line` only in the `title` of a small "source" mark; an exit step lists the later calls it stops in a `<details>`.
- [x] "In play": domain rules grouped by kind, each linked to the domain view `#r=` when it exists; database defaults (`@default`) folded into one `<details>` line per column name; data-store constraints with their table linked to the data-store view `#t=` when it exists.

##### 3.3 Rule tables
- [x] Each row `id="r=<id>"`: human label with the id in code below it, explanation, statement, provenance, "Operations" (links `#o=`), "Depends on" (domain links), source locations in a `<details>`.

##### 3.4 Build and Validate
- [x] No `<script`, no `http`, no `<link`; full width; T-6, T-7, T-8, T-10 pass; T-14 of `2026-12-20.components_behaviour` still passes.

#### Phase 4: Behaviour pages ⬜

**Why:** Agents read the pages; the same links make the pages navigable too. — source: DD-5

##### 4.1 Operation page
- [x] Step lines: each called component as a link to `../../../components/<cb>/components/<Component>.md`; a state change line under its step ("sets `E.P` to `value`", linked to the entity page anchor).
- [x] Domain rules in play and "Depends on": links to `../../../domain/<cb>/entities/<Entity>.md#r=<percent-encoded id>` when a domain layer was read.
- [x] Models of entry checks: links to the components model pages.

##### 4.2 Summary page
- [x] `<a id="r=<id>"></a>` before each rule row group and `<a id="o=<Op>"></a>` in the operations table.

##### 4.3 Build and Validate
- [x] T-12 passes; the existing page tests pass.

#### Phase 5: Domain view and pages ⬜

**Why:** Nothing can link into the domain view until it has anchors; back-links close the loop. — source: Phase 02 Executive Summary; DD-3, DD-7, DD-8

##### 5.1 Domain view
- [x] `id="r=<id>"` on every rule row, every grouped default item and every lifecycle figure.
- [x] Section "Entities": per entity `id="e=<Entity>"`, its rules as links `#r=`, its model linked to components `#m=<Entity>` when the components view exists.
- [x] Rule tables: an "Operations" column — each operation linked to the behaviour view `#o=` when it exists, else to the components view `#o=`.

##### 5.2 Entity pages
- [x] `<a id="r=<id>"></a>` before each rule heading; operations link to the behaviour operation page when the behaviour layer exists, else to the component page as today.

##### 5.3 Build and Validate
- [x] T-9 passes; existing domain tests pass.

#### Phase 6: Wiring, documents and samples ⬜

**Why:** The links only appear when the writers pass the targets; samples and documents must match the code. — source: DD-6, DD-15; lesson `2026-12-14.viewer_or_taxonomy_change_makes_the_sample_stale`

##### 6.1 Wiring
- [x] `inspect_behaviour.write_layer` and `inspect_domain.write_layer`: compute `view_targets(onto, codebase, data_store)` and pass it to `render` and `pages`.

##### 6.2 Documents
- [x] Behaviour and domain `SKILL.md`: the view and page lines; the order note (domain again after behaviour for the back-links).
- [x] `rule-model.md`: the anchor paragraph.

##### 6.3 Samples
- [x] `examples/components-behaviour-ontology/make_sample.py`: write the domain layer again after the behaviour layer.
- [x] Regenerate `examples/components-domain-ontology/` and `examples/components-behaviour-ontology/`.

##### 6.4 Build and Validate
- [x] `python3 -I -m unittest discover -s tests/arch-ontology`, `tests/code-review`, `tests/sdd-implementation`: all pass; T-11 passes.
- [x] `python3 scripts/check_guardrails.py`: ok.
- [x] Open the sample behaviour view in a browser render (`qlmanage`) in light and dark; check that it reads. — [dark rendered and checked; light not rendered: `qlmanage` follows the system appearance. See Phase 05 record]

### Risk Mitigation

| Risk | Impact | Mitigation |
|---|---|---|
| A rule record changes by accident | High | T-1, T-2 safety net on the unchanged code |
| A link points at an element that does not exist | Medium | T-11 resolves every `href` of the sample's four views against the target file and its ids or JSON names |
| `#` or `>` in an id breaks a link | Medium | `href` percent-encodes; T-13 |
| The view grows unreadable with many operations | Medium | operation index; folded `file:line` and defaults |
| Domain back-links missing because the domain layer is older than the behaviour layer | Low | DD-15: skill text and sample order; links only to what exists (DD-6) |
| An existing test reads markup that changes | Low | adjust only selectors, never the assertion's intent; record as a deviation if intent changes |

<a id="test-plan"></a>
### Test Plan

Test Plan — kind refactoring, profile default, level light.

| ID | Target | Type | Class | Traces to | When | Retire when | What must be true |
|---|---|---|---|---|---|---|---|
| T-1 | behaviour rule records and steps of the fixture | integration | safety-net | plan Phase 2 | before | the bundle 2026-12-20.behaviour_ontology_navigation is merged to main | the fixture's behaviour `rules` and each operation's `id`, `rules`, `tables`, `apis`, `in_play` and `steps` (ignoring `state_changes`) equal the snapshot taken on the unchanged code |
| T-2 | domain rule records of the fixture | integration | safety-net | plan Phase 5 | before | the bundle 2026-12-20.behaviour_ontology_navigation is merged to main | the fixture's domain `rules` and `state_properties` equal the snapshot taken on the unchanged code |
| T-3 | `state_changes` on steps | integration | proof-1 | R-1 | first | — | in `OrderManager.Fulfil`, the step to `ShippingAccess.Ship` has `state_changes` with the transition `transition:Order.Status->Shipped@ShippingAccess.Ship` (property `Order.Status`, value `Shipped`) and the reaction `reaction:Order.Status->Shipped=>OrderShipped` (event `OrderShipped`); the step to `OrderAccess.Cancel` has the `Cancelled` transition |
| T-4 | no domain layer | integration | proof-1 | R-1 | first | — | without a domain layer, no step of any operation has `state_changes` |
| T-5 | explanation names state changes | integration | proof-1 | R-2 | first | — | the explanation of `OrderManager.Fulfil` holds "It sets `Order.Status` to `Shipped`." and "This raises `OrderShipped`."; every sentence has at most 20 words |
| T-6 | behaviour view links out | integration | proof-1 | R-3 | first | — | the card `id="o=OrderManager.Place"` links to `../../components/behaviour/view.html#o=OrderManager.Place`; every component it calls links `#c=<Component>`; every in-play domain rule links `../../domain/behaviour/view.html#r=<encoded id>`; each entry-check model links `#m=<Model>` |
| T-7 | no link to a missing view | integration | proof-1 | R-3 | first | — | the fixture has no data-store view: the behaviour view holds no `data-stores/` link; without a domain layer it holds no `domain/` link |
| T-8 | badges and rule rows | integration | proof-1 | R-4 | first | — | every rule of every card is a link `#r=<encoded id>`; every rule has exactly one element `id="r=<id>"`; each row links back to every operation in its `governs` (`#o=`) |
| T-9 | domain view and pages | integration | proof-1 | R-5 | first | — | the domain view has `id="r=<id>"` for every rule and `id="e=<Entity>"` for every entity; every rule that names an operation links it (behaviour view when it exists, else components); each entity page holds `<a id="r=<id>"></a>` before each rule heading |
| T-10 | readable card | integration | proof-1 | R-6 | first | — | in the `OrderManager.Place` card: rule marks show the kind label, not the id (id in `title`); no `file:line` appears as visible text in the steps; the attribute and validator rejects are listed under "Entry checks"; the legend names each kind present; the operation index links every operation; database defaults are folded; no `<script` |
| T-11 | every link resolves | integration | proof-1 | R-7 | first | — | in the sample ontology, every relative `href` of the four views opens an existing file; a static target holds an element with the fragment's decoded id; a JavaScript-view target names a component, operation, model or table that exists in that layer's JSON |
| T-12 | behaviour pages link | integration | proof-1 | R-8 | first | — | the `OrderManager.Fulfil` page links each called component page, shows "sets `Order.Status` to `Shipped`" under the `ShippingAccess.Ship` step, and links each in-play domain rule to `../../../domain/behaviour/entities/<Entity>.md#r=<encoded id>` |
| T-13 | `ontology_links` | unit | logic | R-3 | after | — | `href` percent-encodes `:`, `#`, `>`, `@`, `=`; `anchor` keeps the id exact; `view_targets` lists only views that exist and none for a missing data store |

Mutant checks: required none; not required T-3, T-4, T-5, T-6, T-7, T-8, T-9, T-10, T-11, T-12.

Behaviours to cover (from the scenarios): the missing-layer edge (T-4, T-7); ids with `#`, `>`,
`:`, `@`, `=` (T-8, T-11, T-13); a reaction as well as a transition (T-3); an operation with no
integration rule but a state change (T-5, sample `BookingManager.Cancel` through T-11's sample);
no side effect on the rule records (T-1, T-2).

<a id="not-covered"></a>
**Not covered:** how the view looks (colour, spacing) — checked by eye in the Phase 6 render, not
by a test; the components and data-store viewers (unchanged, DD-8); back-links in a domain layer
generated before the behaviour layer (DD-15, documented); Markdown renderers' handling of
`<a id>` with `:` and `=` (agents read the pages by path).

**Coverage intent:** every requirement R-1 … R-8 has its Proof test; the missing-layer and
encoding edges are covered. No numeric target.

### Deviations Protocol

> "Any deviation from this Implementation Plan during Phase 05 must be:
> 1. Stopped immediately
> 2. Documented in `phase-05-implementation/phase.md` under the `deviations` anchor
> 3. Reviewed by the Architect before implementation continues"

In this autonomous run, the delegate decides deviations within implementation detail and stops on
the rest (Delegated Execution → Stop conditions).

<a id="outcome"></a>
## Outcome

Selected approach: one shared link module, `state_changes` joined from the domain layer, and
rewritten static views and pages that link to the owning layer by `<key>=<id>` anchors — only to
views that exist. Six plan phases; 13 tests (2 safety-net, 10 proof-1, 1 logic).

<a id="open-items"></a>
## Open Items

| # | Item | Phase |
|---|---|---|
| DD-14 | [DD-14 \| Link helpers in one shared module `skills/arch/ontology_links.py`] — binding | review |
| DD-12 | [DD-12 \| The operation index groups operations by component, with kind marks] | review |
| — | Residual risk: domain back-links depend on the order in which the layers are generated (DD-15) | 05 |
