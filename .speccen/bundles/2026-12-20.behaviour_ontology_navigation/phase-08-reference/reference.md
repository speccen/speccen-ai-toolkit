---
type: Reference
phase: "08 — Reference"
status: COMPLETE
description: Technical reference of the navigable behaviour ontology — reduced projection of reference.html
---

# behaviour-ontology-navigation — Reference

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

> Reduced view. [reference.html](./reference.html) is the full, authoritative reference, with the diagrams.

| Fact | |
|---|---|
| **151** | tests in tests/arch-ontology (13 new) |
| **0** | rule records changed (T-1, T-2) |
| **5 → 268** | links in the sample behaviour view |
| **318** | sample view links, all resolved (T-11) |
| **6** | ADRs decided |
| **v26.1220.6** | merged as PR #73, fe62341 |

<a id="glance"></a>
## 1. At a glance

The system ontology has four layers: data stores, components, domain and behaviour. Each layer has a view for people and pages for agents. Before this change, the behaviour view had no link to another layer. The domain view had no anchor that another view could use.

This change connects the views. A person opens an operation in the behaviour view and follows any name to the view of its own layer. Each step shows the state that it changes. The rule records do not change.

*L1 diagram — see reference.html.* **The ontology is read by people and agents.** The `arch-ontology-*` skills write it from the code and the database. This change touches only what the views and pages show, in accent.

<a id="views"></a>
## 2. The four views and their links

Each view links to the view that owns a fact. A link is a relative path in the ontology tree plus a hash. The hash names one element as `<key>=<element id>`.

*L2 diagram — see reference.html.* **New links are in accent.** The two JavaScript viewers do not change. They already open an element from the hash. The static views open it by a plain `id` anchor, with no script.

| Key | Element | View that owns it | How the view opens it |
|---|---|---|---|
| `c=` | component | components | the viewer reads the hash on load |
| `o=` | operation | components (call chain), behaviour (card) | viewer on load; card `id` |
| `m=` | model or entity | components | the viewer reads the hash on load |
| `t=` | table | data store | the viewer reads the hash on load |
| `e=` | entity (new) | domain | element `id` |
| `r=` | rule (new) | domain, behaviour | element `id`; the same anchor on the Markdown pages |

A link is written only when its target exists: the target view must be on disk, and a table must be in the data store. Without a domain layer, the behaviour view has no domain links.

<a id="parts"></a>
## 3. The parts that changed

*L3 diagram — see reference.html.* **Changed functions in accent; the scanners and the JSON readers are unchanged.** Both writers compute the targets once and pass them to the view and the pages.

### Component API — `skills/arch/ontology_links.py`

There is no business service contract: these are skill scripts, called by their entry scripts. The shared module is the one new internal API. The layer renderers load it by path, like `rule_model.py`.

| Function | Returns | Used by |
|---|---|---|
| `anchor(key, element_id)` | `"<key>=<element id>"` — the exact id of an element | both views, the Markdown pages |
| `href(path, key, element_id)` | `"<path>#<key>=<percent-encoded id>"`; an empty path links in the same page | both views |
| `view_targets(onto, codebase, data_store)` | `{layer: "../../<folder>/<name>/view.html"}` for each view that exists | `inspect_behaviour.write_layer`, `inspect_domain.write_layer` |
| `store_tables(onto, data_store)` | the `schema.table` names of the data store's `schema.json` | `inspect_behaviour.write_layer` |

| Changed signature | Default | Effect |
|---|---|---|
| `render_behaviour_view.render(model, targets=None)` | no links | the view links to each target in `targets` |
| `render_domain_view.render(model, targets=None)` | no links | anchors always; operation and model links per target |
| `behaviour_model.pages(model, targets=None)` | — | pages link by the model's own names |
| `domain_model.pages(model, targets=None)` | component pages | operations link to behaviour pages when that layer exists |

<a id="run"></a>
## 4. One run, call by call

*L4 diagram — see reference.html.* **One run of the behaviour skill's writer.** The join happens in `build`; the targets are computed once; the renderers ask the shared module for every anchor and link. The leak check and the write are unchanged.

<a id="data"></a>
## 5. Data model

`behaviour.json` gets one key. It is additive: no existing key changes. A step that writes a state carries `state_changes`. A step that writes no state has no such key.

```json
{
  "to": "BookingAccess.Cancel",
  "file": "Managers/BookingManager.cs",
  "line": 55,
  "state_changes": [
    {
      "rule": "transition:Booking.StatusCode->cancelled@BookingAccess.Cancel",
      "kind": "transition",
      "property": "Booking.StatusCode",
      "value": "cancelled",
      "provenance": "declared"
    }
  ]
}
```

| Field | Meaning |
|---|---|
| `rule` | the domain rule id: a `transition` or a `reaction` |
| `kind` | `transition` or `reaction`; transitions come first |
| `property` | the state property, `Entity.Property` |
| `value` | the value written; for a reaction, the value of its transition |
| `event` | reactions only: the event that the state change raises |
| `provenance` | the domain rule's provenance |

The operation's `explanation` gets one sentence per state change: "It sets `Booking.StatusCode` to `cancelled`." and, for a reaction, "This raises `OrderShipped`."

<a id="card"></a>
## 6. What a person sees

| Part of the view | What it shows |
|---|---|
| Header | counts, a legend with one colour per rule kind and one for state, links to the other layers' views |
| Operation index | every operation by component, a coloured dot per rule kind, the count of state changes |
| Card title | the operation; links to its call chain and its component in the components view |
| Business sentences | the statements of its rules, when the agent proposed them |
| State changes | "Sets `E.P` to `value`", linked to the domain rule |
| Rules | one line per rule: a kind mark, a label (the id's subject), the explanation; the full id in a tooltip |
| Entry checks | validators and attributes on the request, linked to the model |
| Steps | the call tree; each component links to its view; state chips; the source location in a tooltip; an exit lists the calls it stops |
| In play | domain rules by kind, database defaults folded into one line, data-store constraints with table links |
| Rule tables | one row per rule, anchor `r=`, with its operations, the domain rules it depends on, folded source locations |

The page has no script. The operation index and the browser's find replace a search box.

<a id="why"></a>
## 7. What changed, and why

*argument diagram — see reference.html.* **The state-change join needs no new scanning.** The domain layer already records the method that writes each state. The behaviour step already names the method it calls. Equal names join them.

| Decision (ADR) | Status | Rejected alternatives | Verdict |
|---|---|---|---|
| `view_links_to_the_owning_layer` — link to the components view's call chain | DECIDED | an own chain diagram per card (a second copy of a fact); both | required: one source per fact |
| `views_link_by_relative_path_and_hash` | DECIDED | one combined view; absolute links from a configured base URL | required for navigation; follows the existing components → data-store link |
| `state_changes_joined_from_the_domain_layer` | DECIDED | a new state scan in the behaviour scanner; state only in the domain view | required: the Architect's "triggered by domain state changes" |
| `anchor_keys_for_ontology_elements` — `<key>=<id>` | DECIDED | a slug of the id (two forms, collisions); a numeric anchor (unstable) | required: rule ids hold `:`, `#`, `>`, `@` |
| `state_changes_stored_on_steps` | DECIDED | compute at render time only | placement choice: agents read the JSON, so the fact is stored |
| `shared_ontology_links_module` | DECIDED | a copy per renderer; inside `ontology_index.py` | placement choice, as `rule_model.py` |

| Delegated decision | Status | Basis |
|---|---|---|
| DD-6 — link only to what exists | ADOPTED | "a human should be able to navigate around" |
| DD-8 — no back-links from the components and data-store viewers | ADOPTED | standing decision `2026-12-13.view_logic_tested_with_node`; least change |
| DD-10 — an operation index instead of a search box | ADOPTED | standing decision `2026-12-19.domain_view_rendered_in_python` (no script) |
| DD-12 — the index groups operations by component | ADOPTED | DD-10 |
| DD-15 — the sample writes the domain layer again after the behaviour layer | ADOPTED | DD-6 |
| DD-16 — a rule's label is its kind and the subject of its id | ADOPTED | the analysis report, item 2 |

All 18 delegated decisions were adopted in the review round. The full list is in the bundle's `decisions.md`.

<a id="deviations"></a>
## 8. Deviations

*argument diagram — see reference.html.* **Deviation 1.** A call chain can name a table that the data store does not hold. The link checker (T-11) found `core.Speakers`. A table now links only when the data store holds it.

| Deviation | Planned | Actual | Decision |
|---|---|---|---|
| 1 | tables link when the data-store view exists | tables link only when `schema.json` holds them (`store_tables`) | APPROVED (delegated); DD-17, ADOPTED |
| 2 | T-4 and T-7 red first | both passed red first (absence only); each gained its presence case and then failed; two selectors follow the new markup | APPROVED (delegated); DD-18, ADOPTED |

<a id="tests"></a>
## 9. Testing

| Test | Class | What it proves |
|---|---|---|
| T-1, T-2 | safety-net | the behaviour and domain rule records equal snapshots taken on the old code; retire when merged |
| T-3, T-4 | proof-1 | `state_changes` on the right steps, transition and reaction; none without a domain layer |
| T-5 | proof-1 | the explanation names the state changes; at most 20 words per sentence |
| T-6, T-7 | proof-1 | the card links to every owning view; no link to a missing view |
| T-8 | proof-1 | rule marks link to rows; rows link back to operations; one `r=` anchor per rule |
| T-9 | proof-1 | domain anchors per rule and entity; back-links to components, then to behaviour after a rerun |
| T-10 | proof-1 | labels, not ids; no visible source location; entry checks; legend; index; folded defaults; no script |
| T-11 | proof-1 | every link of the sample's views opens an existing file and element |
| T-12 | proof-1 | the operation pages link component pages and entity anchors and show state changes |
| T-13 | logic | `anchor`, `href` encoding, `view_targets`, `store_tables` |

Test level light: red first and green for every test, no mutant checks. Run: `python3 -I -m unittest discover -s tests/arch-ontology`.

<a id="limits"></a>
## 10. Known limitations

- The components and data-store viewers do not link back to the behaviour view. A person goes back with the browser.
- The domain view links to the behaviour view only when the domain skill runs after the behaviour skill. Both skill files say so.
- The static views have no search box. The browser's find and the operation index replace it.
- Only the dark-mode render was checked by eye.
- A Markdown renderer may not follow an anchor that holds `:` or `=`. Agents read the pages by path.

<a id="refs"></a>
## 11. References

| Source | What |
|---|---|
| `skills/arch/ontology_links.py:20-50` | the shared link helpers |
| `skills/arch/arch-ontology-components-behaviour/scripts/behaviour_model.py:178-200` | the state-change join |
| `…/behaviour_model.py:627-650` | the explanation sentences |
| `…/behaviour_model.py:693-760` | page links and state lines |
| `…/render_behaviour_view.py:74-112`, `:187-230`, `:248` | link context, card, `render` |
| `…/inspect_behaviour.py:79-82` | targets and tables passed to the renderers |
| `skills/arch/arch-ontology-components-domain/scripts/render_domain_view.py:93-140` | operations column, rows, entities |
| `…/domain_model.py:759`, `:779` | entity page anchors and operation links |
| `tests/arch-ontology/test_ontology_navigation.py` | T-1 … T-13 |

Intent: [the specification](../phase-04-specification/specification.md) — what this change set out to build. This reference is the outcome.

Decisions: the six ADRs above, in the durable store under `.speccen/decisions/2026-12-20.*`; lessons `2026-12-20.link_only_to_what_exists` and `2026-12-20.pair_absence_test_with_presence`.
