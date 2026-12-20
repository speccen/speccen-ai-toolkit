---
type: Specification
status: COMPLETE
description: Intent and acceptance scenarios for behaviour-ontology-navigation — reduced projection of specification.html
---

# behaviour-ontology-navigation — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md) · [HTML](./specification.html) · [Reference (outcome)](./reference.html)

---

<a id="built"></a>
## 1. What is being built

The system ontology has four layers: data stores, components, domain and behaviour. Each layer has a view for people (`view.html`) and pages for agents. Today a person cannot move between the views. The behaviour view has no link to another layer. The domain view has no anchor that another view can link to.

This change makes the behaviour ontology readable and navigable for a person. It has four parts:

| Part | What changes |
|---|---|
| Domain anchors | The domain view gets one anchor per entity and per rule. Each domain rule links to the operations that it names. |
| Link scheme | The behaviour view and pages link to the layer that owns each fact: operations, components and models to the components view, tables to the data-store view, domain rules to the domain view. Rule marks link to rule rows. Rule rows link back to operations. |
| State changes on steps | A step that changes a state shows it, for example "sets `Booking.StatusCode` → `cancelled`". The facts come from the domain layer. |
| Readability | Business sentences first, one line per rule, labels instead of ids, a colour and a legend per kind, source locations folded, entry checks at the top, database defaults grouped, an operation index. |

The rule records do not change. `behaviour.json` gets one new key, `state_changes`. No scanner changes.

Terms: a **view** is a layer's `view.html`, for people. A **page** is a Markdown page, for agents. A **deep link** is a URL with a hash that opens a view on one element. A **state change** is a domain transition or reaction.

<a id="exists"></a>
## 2. What already exists

| View | How it is built | Opens a deep link | Links out |
|---|---|---|---|
| `data-stores/<db>/view.html` | JavaScript viewer | `#t=<schema.table>` | — |
| `components/<cb>/view.html` | JavaScript viewer | `#c=`, `#o=`, `#m=` | tables, to the data-store view |
| `domain/<cb>/view.html` | static, Python | section anchors only | none |
| `behaviour/<cb>/view.html` | static, Python | `#op-<Op>` cards | none |

`behaviour.json` and `domain.json` already hold every name a link needs: `codebase`, `data_store`, operation, component, model and table names, and domain rule ids. A domain transition and a reaction name the method that writes the state. A behaviour step names the same method in `to` or `method`.

The static views have no JavaScript (standing decision `2026-12-19.domain_view_rendered_in_python`). The test T-14 of the behaviour layer rejects `<script`.

<a id="decisions"></a>
## 3. Decisions and constraints

| Decision | Status | What it says |
|---|---|---|
| `2026-12-20.view_links_to_the_owning_layer` (DD-2) | proposed, binding | The behaviour view links to the components view's `#o=` trace. It draws no chain diagram of its own. |
| `2026-12-20.views_link_by_relative_path_and_hash` (DD-3) | proposed, binding | Views link by relative path plus a hash. Every view opens the element in its hash. |
| `2026-12-20.state_changes_joined_from_the_domain_layer` (DD-4) | proposed, binding | State changes come from domain transitions and reactions, joined to steps by method. |
| `2026-12-20.anchor_keys_for_ontology_elements` (DD-7) | proposed, binding | An anchor is `<key>=<element id>`: `o=`, `c=`, `m=`, `t=`, `e=`, `r=`. |
| `2026-12-20.state_changes_stored_on_steps` (DD-11) | proposed, binding | `state_changes` is stored on steps in `behaviour.json`, additively. |
| `2026-12-20.shared_ontology_links_module` (DD-14) | proposed, binding | The link helpers live in `skills/arch/ontology_links.py`. |
| DD-6 | delegated | A link is written only when its target view exists. |
| DD-8 | delegated | The components and data-store viewers do not change in this bundle. |
| DD-10 | delegated | No search box. An operation index and the browser's own find replace it. |
| `2026-12-19.domain_view_rendered_in_python` | standing | The static views stay static: no `<script>`. |
| `2026-12-14.format_changes_stay_additive` | standing | Formats change only by added keys. |

<a id="design"></a>
## 4. How it will be built

A shared module, `skills/arch/ontology_links.py`, gives every renderer the same three helpers: `anchor`, `href` and `view_targets`. `view_targets` lists the sibling views that exist on disk. The writers of the behaviour and domain layers pass the targets to the views and pages.

```
behaviour/<cb>/view.html                      domain/<cb>/view.html
  card  id="o=<Op>"  ──── #r=<rule id> ─────────▶  row   id="r=<rule id>"
    │ call chain ── #o=<Op> ──▶ components/<cb>/view.html ◀── #o=<Op> ── row operations
    │ component  ── #c=<C>  ──▶ components/<cb>/view.html
    │ model      ── #m=<M>  ──▶ components/<cb>/view.html ◀── #m=<Entity> ── entity id="e=<E>"
    │ table      ── #t=<s.t> ─▶ data-stores/<db>/view.html
    └ rule mark  ── #r=<id> ──▶ rule row (same page) ── #o=<Op> ──▶ card
```

| Plan phase | Why |
|---|---|
| 1. Safety net, seams, failing tests | The rule records must not change, so they are pinned first, on the unchanged code. |
| 2. Link helpers and state changes | Every renderer needs the anchors and targets. The views need `state_changes` in the model. |
| 3. Behaviour view | The view is what a person reads. It is the core of the request. |
| 4. Behaviour pages | Agents read the pages. The same links make the pages navigable. |
| 5. Domain view and pages | Nothing can link into the domain view until it has anchors. |
| 6. Wiring, documents, samples | The links appear only when the writers pass the targets. Samples must match the code. |

Full plan: [phase.md](./phase.md#implementation-plan).

<a id="requirements"></a>
## 5. Requirements and acceptance scenarios

### Requirement R-1: State changes on steps
The behaviour layer SHALL store, on each step whose called or own method writes a state, the domain transitions and reactions of that method as `state_changes`.

#### Scenario: A step performs a transition and a reaction
- WHEN `OrderManager.Fulfil` calls `ShippingAccess.Ship`, and the domain layer has the transition to `Shipped` and the reaction `OrderShipped` on that method
- THEN that step has `state_changes` with both rules, property `Order.Status`, value `Shipped`, and event `OrderShipped` on the reaction

#### Scenario: No domain layer
- WHEN the behaviour skill runs without a domain layer
- THEN no step has `state_changes`

### Requirement R-2: The explanation names the state changes
The explanation of an operation SHALL name each state change of its steps, in STE sentences of at most 20 words.

#### Scenario: An operation that changes a state
- WHEN the explanation of `OrderManager.Fulfil` is generated
- THEN it holds "It sets `Order.Status` to `Shipped`." and "This raises `OrderShipped`."

### Requirement R-3: The behaviour view links to the owning layer
The behaviour view SHALL link each operation, component, model, table and domain rule it names to the view of the layer that owns it, and only when that view exists.

#### Scenario: All targets exist
- WHEN the components and domain views exist
- THEN the card `o=OrderManager.Place` links its call chain, its components, its entry-check models and its in-play domain rules to those views

#### Scenario: A target view is missing
- WHEN the data-store view or the domain layer does not exist
- THEN the behaviour view has no link to it

### Requirement R-4: Rule marks and rule rows link both ways
Each rule mark in a card SHALL link to the rule's row, and each rule row SHALL link to every operation it governs.

#### Scenario: A rule on a step
- WHEN a card shows a rule
- THEN the mark links `#r=<encoded id>`, the row has `id="r=<id>"`, and the row links each operation `#o=`

### Requirement R-5: The domain view has anchors and back-links
The domain view SHALL have one anchor per rule and per entity, and SHALL link each operation a rule names. Entity pages SHALL have one anchor per rule.

#### Scenario: A transition names operations
- WHEN the domain view is written and the behaviour view exists
- THEN the transition's row has `id="r=<id>"` and links its operations to the behaviour view

#### Scenario: No behaviour view
- WHEN the behaviour view does not exist
- THEN the operations link to the components view

### Requirement R-6: The card reads for a person
A behaviour card SHALL show kind labels instead of ids, no source location as visible text in the steps, the entry checks, a legend, the operation index and folded database defaults, without a script.

#### Scenario: The card of an operation with many rules
- WHEN a person opens the card of `OrderManager.Place`
- THEN rule marks show the kind label, entry checks list the attribute and validator rejects, and the page holds no `<script`

### Requirement R-7: Every link resolves
Every relative link of the four views SHALL open an existing file and an existing element.

#### Scenario: The sample ontology
- WHEN every `href` of the sample's four views is followed
- THEN the file exists, and the element exists: by `id` in a static view, by name in the JSON of a JavaScript view

### Requirement R-8: The behaviour pages link too
An operation page SHALL link each called component page, each in-play domain rule's entity page anchor, and SHALL show the state changes under their steps.

#### Scenario: The page of an operation that changes a state
- WHEN the page of `OrderManager.Fulfil` is written
- THEN it links the component pages, shows "sets `Order.Status` to `Shipped`" under the `ShippingAccess.Ship` step, and links the domain rules to `entities/<Entity>.md#r=<encoded id>`

<a id="tests"></a>
## 6. How we will know it is done

| Test | Class | Proves |
|---|---|---|
| T-1 | safety-net | the behaviour rule records and steps are unchanged |
| T-2 | safety-net | the domain rule records are unchanged |
| T-3 | proof-1 | R-1 |
| T-4 | proof-1 | R-1 |
| T-5 | proof-1 | R-2 |
| T-6 | proof-1 | R-3 |
| T-7 | proof-1 | R-3 |
| T-8 | proof-1 | R-4 |
| T-9 | proof-1 | R-5 |
| T-10 | proof-1 | R-6 |
| T-11 | proof-1 | R-7 |
| T-12 | proof-1 | R-8 |
| T-13 | logic | R-3 |

Test level: light. Full Test Plan: [phase.md](./phase.md#test-plan).
