---
type: Decisions
description: Decisions taken under delegation — review, adopt or override
---

# behaviour-ontology-navigation — Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — A provisional refactoring: rule records unchanged, rendering changes, keys only added

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-20 09:08 |
| **Question** | Is this a refactoring in which the rule records stay the same (ids, kinds, conditions, enforcement points, provenance, links, in-play sets, existing `.json` keys), and only rendering changes and keys are added? |
| **Interview question** | `01/1` |
| **Decision** | Decided under delegation (autonomous). Yes, provisional. Phase 03 confirms the kind, because part 3 adds facts to steps (O-7). |
| **Basis** | session start answer "refactoring" (log.md 09:04); [files/analysis-report.md](./files/analysis-report.md) parts 1–4 |
| **Alternatives** | (a) A feature: the request adds links, anchors, state changes and a search box that do not exist. (b) A fix of the view. |
| **Materiality** | not material — the Architect chose the kind; this records what must stay the same |
| **Reach** | local — sets this feature's safety-net scope only |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 20:01) |

<a id="dd-2"></a>
## DD-2 — The behaviour view links to the components view's `#o=` trace

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-20 09:08 |
| **Question** | Does the behaviour view link to the components view's `#o=` trace instead of drawing a chain diagram of its own? |
| **Interview question** | `01/2` |
| **Decision** | Decided under delegation (autonomous). Yes, link; one source per fact. |
| **Basis** | [files/analysis-report.md](./files/analysis-report.md) ("Linking keeps one source and is my recommendation"); the request text given to `/speccen:start` (log.md 09:03). The Architect did not answer the report's question in their own words. |
| **Alternatives** | (a) Embed a small chain diagram in each operation card. (b) Both. |
| **Materiality** | MATERIAL — unconfirmed (sets the shape of the human view) |
| **Reach** | binding (B-1) — sets that a layer's view links to the layer that owns a fact instead of drawing it again; later views follow it |
| **ADR** | [2026-12-20.view_links_to_the_owning_layer](./adrs/2026-12-20.view_links_to_the_owning_layer.md) — binding placeholder, written at the start of Phase 03 — DECIDED in the review round |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 20:01) |

<a id="dd-3"></a>
## DD-3 — Views link by relative path and deep-link hash; every view opens its hash on load

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-20 09:08 |
| **Question** | Do the views link to each other by relative path in the ontology tree plus a deep-link hash, and does every view open the element named in its hash on load? |
| **Interview question** | `01/3` |
| **Decision** | Decided under delegation (autonomous). Yes. |
| **Basis** | the Architect: "a human should be able to navigate around"; the deep links the components view already accepts (`#c=`, `#o=`, `#m=`; [files/analysis-report.md](./files/analysis-report.md) § 1) |
| **Alternatives** | (a) One combined view for all layers. (b) Absolute links from a configured base URL. |
| **Materiality** | MATERIAL — unconfirmed (a contract between the views) |
| **Reach** | binding (B-1) — every later layer view must accept and emit these links |
| **ADR** | [2026-12-20.views_link_by_relative_path_and_hash](./adrs/2026-12-20.views_link_by_relative_path_and_hash.md) — binding placeholder, written at the start of Phase 03 — DECIDED in the review round |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 20:01) |

<a id="dd-4"></a>
## DD-4 — State changes on a step come from the domain layer, joined by method

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-20 09:08 |
| **Question** | Do the state changes on a step come from the domain layer's transition and reaction rules, joined to the step by method, with no new scanning? |
| **Interview question** | `01/4` |
| **Decision** | Decided under delegation (autonomous). Yes. Without a domain layer, steps show no state change and the summary says so. |
| **Basis** | the Architect: "cause a behaviour is triggered by domain state changes anyway"; standing decision `2026-12-20.integration_rules_link_domain_rules_by_id`; [files/analysis-report.md](./files/analysis-report.md) § 2 |
| **Alternatives** | (a) The behaviour scanner finds state writes itself. (b) Show state changes only in the domain view. |
| **Materiality** | MATERIAL — unconfirmed (adds facts to the behaviour model) |
| **Reach** | binding (B-1, B-6) — sets how the behaviour layer reads domain facts (B-1); extends `2026-12-20.integration_rules_link_domain_rules_by_id` (B-6) |
| **ADR** | [2026-12-20.state_changes_joined_from_the_domain_layer](./adrs/2026-12-20.state_changes_joined_from_the_domain_layer.md) — binding placeholder, written at the start of Phase 03 — DECIDED in the review round |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 20:01) |

<a id="dd-5"></a>
## DD-5 — The Markdown pages are in scope too

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-20 09:08 |
| **Question** | Are the Markdown operation pages and summary in scope too, not only `view.html`? |
| **Interview question** | `01/5` |
| **Decision** | Decided under delegation (autonomous). Yes. |
| **Basis** | the Architect: "links to the other ontology parts"; [files/analysis-report.md](./files/analysis-report.md) § 1, last paragraph |
| **Alternatives** | (a) `view.html` only. |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 20:01) |

<a id="dd-6"></a>
## DD-6 — A link is written only when its target layer exists

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-20 09:24 |
| **Question** | What does a link show when the target layer is not generated? |
| **Interview question** | `03/1` |
| **Decision** | Decided under delegation (autonomous). A link is written only when the target view exists in the ontology tree at generation time (`components/<cb>/view.html`, `data-stores/<db>/view.html`, `domain/<cb>/view.html`); otherwise the name is shown as code, with no link. The components layer always exists (precondition); a missing domain layer is already named in the summary. |
| **Basis** | the Architect: "a human should be able to navigate around" — a broken link does not navigate; Phase 02 Behavioural Analysis (the components layer is a precondition, the domain layer is optional) |
| **Alternatives** | (a) Always link; a missing layer gives a broken link. (b) Link and add a note per missing layer. |
| **Materiality** | not material |
| **Reach** | local — follows the existing precondition rule |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 20:01) |

<a id="dd-7"></a>
## DD-7 — Anchors are `<key>=<element id>`

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-20 09:24 |
| **Question** | What is the anchor form for an ontology element, given that rule ids hold `:`, `#`, `>`, `@` and `=`? |
| **Interview question** | `03/2` |
| **Decision** | Decided under delegation (autonomous). `<key>=<element id>`: `o=` operation, `c=` component, `m=` model, `t=` table (as the JavaScript viewers use today), `e=` entity and `r=` rule (new). The `id` holds the exact element id; an `href` percent-encodes the part after `=`. The behaviour view's cards move from `op-<Op>` to `o=<Op>`; Markdown pages put the same anchor in an `<a id>` before each element. |
| **Basis** | the deep-link keys of the JavaScript viewers (Phase 02 K-2, K-3); [DD-3](#dd-3); no page links to `op-<Op>` today (Phase 02 K-5, K-6: no view links into another) |
| **Alternatives** | (a) A slug that replaces unsafe characters (two forms, possible collisions). (b) A numeric anchor (unstable across runs). |
| **Materiality** | MATERIAL — unconfirmed (a contract between the views) |
| **Reach** | binding (B-1) — every view, page and later layer links to elements by these anchors |
| **ADR** | [2026-12-20.anchor_keys_for_ontology_elements](./adrs/2026-12-20.anchor_keys_for_ontology_elements.md) — binding placeholder — DECIDED in the review round |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 20:01) |

<a id="dd-8"></a>
## DD-8 — The domain view gets back-links; the components and data-store viewers do not change

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-20 09:24 |
| **Question** | Do the components and data-store views get back-links to the behaviour view? |
| **Interview question** | `03/3` |
| **Decision** | Decided under delegation (autonomous). No, not in this bundle. The domain view links each rule's operations to the behaviour view (`#o=`) and to the components view; the behaviour view links out to every layer. The two JavaScript viewers stay as they are: they cannot tell whether a behaviour layer exists, and a change there needs a Node test (`2026-12-13.view_logic_tested_with_node`). The summary of this bundle names the gap for a later change. |
| **Basis** | Phase 02 Relationship to Similar Components; standing decision `2026-12-13.view_logic_tested_with_node`; [DD-1](#dd-1) (rendering only, least change) |
| **Alternatives** | (a) Add a behaviour link to the components viewer's trace panel, always shown. (b) Write the list of generated layers into `components.json`. |
| **Materiality** | MATERIAL — unconfirmed (a person cannot go from the components view to the behaviour view, except back in the browser) |
| **Reach** | local — no rule for later code; a later change can add the link |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 20:01) |

<a id="dd-9"></a>
## DD-9 — The kind stays refactoring; the test profile is safety-net plus Proof for what changes

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-20 09:24 |
| **Question** | Does the kind stay refactoring, given that part 3 adds facts to the steps? |
| **Interview question** | `03/4` |
| **Decision** | Decided under delegation (autonomous). Yes. The Architect chose refactoring (log.md 09:04). The rule records stay identical (safety-net tests pin them); the new rendering and the `state_changes` key are requirements that change, so they get Proof tests, as the refactoring profile allows. |
| **Basis** | session start answer "refactoring" (log.md 09:04); the refactoring profile in `sdd-specification` ("Proof only for a requirement that changes") |
| **Alternatives** | (a) Change the kind to feature (only the Architect does that) |
| **Materiality** | not material — the Architect's own answer; the test level stays light |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 20:01) |

<a id="dd-10"></a>
## DD-10 — No search box: a JavaScript-free operation index instead

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-20 09:24 |
| **Question** | Is the search box an inline script in a static view, or a JavaScript-free operation index? |
| **Interview question** | `03/5` |
| **Decision** | Decided under delegation (autonomous). A JavaScript-free operation index at the top of the behaviour view: every operation grouped by component, each a link to its card (`#o=`), with its kind badges; the browser's own find searches the page. No `<script>`. |
| **Basis** | standing decision `2026-12-19.domain_view_rendered_in_python` ("a static page rendered in Python, with no JavaScript viewer"); T-14 of `2026-12-20.components_behaviour` bans `<script` (Phase 02 K-12, K-13). The search box came from the analysis report, not from the Architect's own words. |
| **Alternatives** | (a) An inline filter script (needs an override of the standing decision, which only the Architect writes). (b) No aid. |
| **Materiality** | MATERIAL — unconfirmed (the report proposed a search box) |
| **Reach** | local — follows the standing decision |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 20:01) |

<a id="dd-11"></a>
## DD-11 — State changes are stored on steps in `behaviour.json`

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-20 09:24 |
| **Question** | Is the state change stored on the step in `behaviour.json`, or only computed at render time? |
| **Interview question** | `03/6` |
| **Decision** | Decided under delegation (autonomous). Stored, additively: `state_changes: [{rule, kind, property, value, event?, provenance}]` on each step that performs one. Pages and view read it from the model. |
| **Basis** | standing decisions `2026-12-14.format_changes_stay_additive`, `2026-12-13.additive_components_format`; [DD-1](#dd-1) (keys only added); agents read `behaviour.json` and the pages |
| **Alternatives** | (a) Compute at render time from `domain.json` only. |
| **Materiality** | MATERIAL — unconfirmed (adds a key to the behaviour model) |
| **Reach** | binding (B-1) — readers of `behaviour.json` rely on the key and its shape |
| **ADR** | [2026-12-20.state_changes_stored_on_steps](./adrs/2026-12-20.state_changes_stored_on_steps.md) — binding placeholder — DECIDED in the review round |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 20:01) |

<a id="dd-12"></a>
## DD-12 — The operation index groups operations by component, with kind marks

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-20 09:40 |
| **Question** | What does the operation index list and how is it grouped? |
| **Interview question** | `04/1` |
| **Decision** | Decided under delegation (autonomous). Every operation grouped by its component, as links to its card (`#o=`), each with one coloured mark per rule kind it holds and the count of state changes. |
| **Basis** | [DD-10](#dd-10); the Architect: "a human should be able to navigate around" |
| **Alternatives** | (a) A flat alphabetical list. (b) Grouped by rule kind. |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 20:01) |

<a id="dd-13"></a>
## DD-13 — Done means the acceptance scenarios R-1 … R-8

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-20 09:40 |
| **Question** | What exactly does done mean? |
| **Interview question** | `04/2` |
| **Decision** | Decided under delegation (autonomous). The acceptance scenarios R-1 … R-8 of the specification; every link of the sample's four views resolves (R-7). |
| **Basis** | Phase 01 Done when (proposed); [DD-1](#dd-1) |
| **Alternatives** | (a) A visual review only. |
| **Materiality** | not material — follows the Phase 01 proposal |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 20:01) |

<a id="dd-14"></a>
## DD-14 — Link helpers in one shared module `skills/arch/ontology_links.py`

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-20 09:40 |
| **Question** | Where do the link helpers live? |
| **Interview question** | `04/3` |
| **Decision** | Decided under delegation (autonomous). One shared module `skills/arch/ontology_links.py` (`anchor`, `href`, `view_targets`), loaded by path by the layer renderers, like `rule_model.py`. |
| **Basis** | standing decision `2026-12-19.shared_rule_model_module`; [DD-3](#dd-3), [DD-7](#dd-7) |
| **Alternatives** | (a) A copy of the helpers in each renderer. (b) The helpers inside `ontology_index.py`. |
| **Materiality** | not material — no contract beyond DD-3 and DD-7 |
| **Reach** | binding (B-1) — every later layer renderer uses the module for its links |
| **ADR** | [2026-12-20.shared_ontology_links_module](./adrs/2026-12-20.shared_ontology_links_module.md) — binding placeholder — DECIDED in the review round |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 20:01) |

<a id="dd-15"></a>
## DD-15 — The behaviour sample writes the domain layer again after the behaviour layer

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-20 09:40 |
| **Question** | How does the sample show the domain view's back-links, given that the domain layer is written first? |
| **Interview question** | `04/4` |
| **Decision** | Decided under delegation (autonomous). The behaviour sample's `make_sample.py` writes the domain layer again after the behaviour layer; both `SKILL.md` files tell a person to run the domain skill again after the behaviour skill to get the back-links. |
| **Basis** | [DD-6](#dd-6) (link only to what exists) |
| **Alternatives** | (a) The behaviour skill rewrites the domain view (a skill would write another layer). (b) Always link to the behaviour view. |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 20:01) |

<a id="dd-16"></a>
## DD-16 — A rule's human label is its kind title and the subject of its id

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-20 09:40 |
| **Question** | What is the human label of a rule? |
| **Interview question** | `04/5` |
| **Decision** | Decided under delegation (autonomous). The kind's singular title and the subject of the id, with `->` as `→`, `=>` as `⇒`, `@` as "at"; the full id in the `title` attribute and in the rule row. |
| **Basis** | [files/analysis-report.md](./files/analysis-report.md) § 3 item 2; `skills/arch/rule-model.md` id form |
| **Alternatives** | (a) The rule's statement as the label (not every rule has one). |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 20:01) |

<a id="dd-17"></a>
## DD-17 — A table links only when the data store holds it

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-20 13:05 |
| **Question** | A chain names a table the data store does not hold (`core.Speakers`); link it or not? |
| **Interview question** | — ([Deviation 1](./phase-05-implementation/phase.md#deviations)) |
| **Decision** | Decided under delegation (autonomous). Link a table only when the data store's `schema.json` holds it (`ontology_links.store_tables`). |
| **Basis** | [DD-6](#dd-6); T-11 (R-7); the components viewer's rule (`viewer/app.js:23-24`) |
| **Alternatives** | (a) Always link when the data-store view exists (broken links). |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 20:01) |

<a id="dd-18"></a>
## DD-18 — T-4 and T-7 strengthened from their scenarios; two selectors follow the new markup

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-20 13:05 |
| **Question** | T-4 and T-7 passed before the behaviour existed; two selectors read replaced markup. What changes? |
| **Interview question** | — ([Deviation 2](./phase-05-implementation/phase.md#deviations)) |
| **Decision** | Decided under delegation (autonomous). Add the contrasting case of each scenario to T-4 and T-7; narrow T-12's selector to the step line; let the domain grouping test's row selector include the new `id`. No assertion weakened. |
| **Basis** | governing skill → Tests (a test that passes before the behaviour exists proves nothing); plan § Files to be modified (existing tests: selectors only) |
| **Alternatives** | (a) Keep T-4 and T-7 as they were and record a red-first pass. |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 20:01) |
