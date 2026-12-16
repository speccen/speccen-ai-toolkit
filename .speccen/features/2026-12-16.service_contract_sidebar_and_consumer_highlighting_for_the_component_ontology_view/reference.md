---
type: Reference
phase: "08 — Reference"
status: COMPLETE
description: Reduced Markdown projection of reference.html — the service contract sidebar, method_chains, a trace for any method and the consumer marks
---

# Service contract sidebar and consumer highlighting for the component ontology view — Reference

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

> This is the reduced view. [reference.html](./reference.html) is the full, authoritative reference; it holds the diagrams.

The sidebar of `view.html` lists the service contract of every component. A click on any method traces its chain. A click on a component box marks the components that call it. The script writes the chain of every method into `components.json`, under the new key `method_chains`. The key `chains` does not change.

- **98/98** — tests in tests/arch-ontology pass (93 before, 5 new: T-1 – T-5)
- **9 → 37** — traceable entries in the sample: operations before, contract methods after
- **17/17** — sample components in the sidebar (before: only the Managers' operations)
- **0** — keys removed or changed in components.json; format id still /1
- **18** — delegated decisions, all ADOPTED by the Architect
- **2** — binding ADRs, both DECIDED and graduated

Test level: light. T-1 – T-5 failed first on assertions (`8f048c7`) and passed after the feature (`dd2b2f8`, `b68754d`). No mutant checks ran at this level. Base of the change: `faabcbe`. Every fact on this page was read in the code at `9801c9e` (branch `feat/contract-sidebar-consumer-highlight`), and the 98 tests were run at that code.

## 1 · Context — Where the change lives

**L1** The skill `arch-ontology-components` reads C# source as text. It writes the components layer of the system ontology: Markdown pages, `components.json` and one self-contained page, `view.html`. An architect opens the page in a browser. This feature changes what the page shows and what `components.json` holds. The Markdown pages do not change.

*Diagram (in reference.html): C4 level 1: the architect, the C# source, the skill, components.json and view.html; components.json and view.html are changed.*

***L1.** Accent: changed outputs. Grey: unchanged.*

## 2 · Containers — The parts of the skill

**L2** The skill has a Python side and a viewer side. `component_model.py` builds the model. `render_view.py` inlines six viewer modules and the model into `view.html`. The modules `model.js` and `layout.js` have no DOM access, so node tests run them. `app.js` wires the page; no test runs it.

*Diagram (in reference.html): C4 level 2: component_model.py, components.json, render_view.py and the six viewer modules; component_model.py, model.js, layout.js and app.js changed.*

***L2.** Accent: changed. Grey: unchanged. `render_view.py` got a new docstring only.*

## 3 · Components — Every function on the path

**L3** The scope has no business service contract. The skill is a command-line tool and a static page. Its public surface is the file format `components.json` (section 5) and the page. The functions below are the component API of the change: internal functions that other parts of the skill call.

| Function | Hosted in | Purpose | Result | Change |
|---|---|---|---|---|
| `_chain(start, out_calls, method_tables, method_apis)` | `component_model.py:196` | Walks the calls from one method, depth first, and notes a cycle. | `{reaches, cycle, tables, apis}`, each list sorted | **new** (moved out of `build`) |
| `build(…)` | `component_model.py`, chains at `:579`, `:580–586` | Builds `chains` per operation, then `method_chains` per contract method and operation. | The model with both keys (`:604`) | **changed** |
| `Model.chainOf(data, key)` | `model.js:47` | Finds the chain of one method. | The entry from `method_chains`, else from `chains`, else `null` | **new** |
| `Model.trace(data, op)` | `model.js:33` | The node ids and edge keys of a chain. | `{nodes, edges}` as sets, or `null` | **changed**: uses `chainOf` |
| `Layout.marks(data, op)` | `layout.js:47` | What a trace marks: nodes, edges, method rows. | Sorted arrays; all empty for an unknown key | **changed**: uses `chainOf` |
| `Layout.consumers(data, name)` | `layout.js:54` | The distinct other components with a call to `name`. | `{nodes: ["c:X"…], edges: ["c:X>c:name"…]}`, sorted | **new** |
| `Layout.contractList(data, q)` | `layout.js:59` | The sidebar list, per role, filtered by `q`. | `[{role, components: [{name, inferred, methods: [{name, key, text, hit}]}]}]` | **new** |
| `Layout.paneHtml(data, q)` | `layout.js:75` | The sidebar list as HTML; every value through `Core.esc`. | An HTML string | **new** |
| `list(q)`, `trace(op)`, `showComponent(name)`, `remark()`, `reset()` | `app.js:235`, `:131`, `:170`, `:104`, `:121` | Page wiring: fill the sidebar, trace, mark consumers, apply marks, clear state. | DOM changes | **changed** |

## 4 · Two runs — A click on a box, and a click on a method

**L4** Run 1: the architect clicks the box `SeatingEngine` in the sample. `showComponent` asks `Layout.consumers` for the callers and stores them as marks. `remark` applies the marks. The page dims every other box and edge.

*Diagram (in reference.html): Sequence: click on SeatingEngine, showComponent, Layout.consumers returns BookingManager, remark marks the node and the edge.*

***Run 1.** Solid: calls. Dashed: returns. Accent: new in this change.*

Run 2: the architect clicks the row `Assign` under `SeatingEngine` in the sidebar. The row carries `data-op="SeatingEngine.Assign"`. `trace` reads the chain with `Model.chainOf`; before this change it returned at once, because `chains` had no such key. `remark` asks `Layout.marks`, which marks `SeatingEngine`, `BookingAccess`, `EventAccess` and three tables (5 edges). The detail panel says "Method of SeatingEngine". The row gets the class `on`. The deep link is `#o=SeatingEngine.Assign`.

## 5 · The data format — Two keys, one record shape

Format `speccen.ontology.components/1` gets one key: `method_chains`. It has one entry per contract method and per operation of every component, unclassified components too. The key is `.`. The entries are sorted by key. Each entry has the same four fields as a `chains` entry. An operation's entry equals its `chains` entry, because `_chain` makes both.

*Diagram (in reference.html): Argument diagram: chains holds 9 operation keys and keeps its meaning; method_chains holds 37 keys, a superset; a reader without method_chains falls back to chains.*

***Argument.** Putting every method into `chains` would change what the key means. Standing decision `2026-12-14.format_changes_stay_additive` forbids that.*

| Rule | Effect | Proved by |
|---|---|---|
| Overloads share one key | Calls are recorded per method name, so the two `ShowcaseEngine.Run` overloads in the fixture have one chain. The contract keeps two entries; the sidebar shows two rows with one key. | T-1, T-2 |
| Empty chain | `VenueAccess.Get` calls nothing: `reaches` is empty, its own tables stay. | T-1, T-3 |
| Cycle | `AuditEngine.Record` calls back into its caller: `cycle` is true; the walk stops at the repeat. | T-1 |
| No contract | A component with no contract method and no operation has no key (`MarkerEngine`). | T-1 |
| Older file | Without `method_chains`, the view traces operations from `chains`; another method gives no marks. | T-3 |

## 6 · The sidebar and the marks — What the architect sees

The sidebar has one heading per role, in taxonomy order. `unclassified` comes last when it exists. Under a role, each component is a `` group. Its summary links the component and shows its method count. Each contract entry is a row `a.meth` with `data-op`, `href="#o="` and the signature as `title`. A component with no contract shows "no contract methods". The Models and Tables lists follow, as before. The Operations list is gone; the operations are rows under their component.

Search keeps a component whose name or one of whose method names contains the text. It shows all of that component's methods and marks the matching rows with `hit`. The search is case-insensitive.

*Diagram (in reference.html): Argument diagram: a click on SeatingEngine marks its caller BookingManager, not its callees BookingAccess and EventAccess.*

***Argument.** Sample `harbour_events`. Only direct callers are marked, and a self-call does not count.*

## 7 · What changed, and why — Decisions, alternatives and verdicts

Two binding decisions shape the data. The Architect decided both in the review round and both graduated to the durable store. The delegate took 18 decisions during the autonomous run; the Architect adopted all 18.

| Decision | Status | Basis |
|---|---|---|
| ADR `2026-12-16.chain_for_every_contract_method`: every contract method has a chain in `components.json` (option B) | **DECIDED** | The Architect chose option B; binding B-1, B-6 |
| ADR `2026-12-16.method_chains_key`: the chains go under the new key `method_chains`; `chains` keeps its meaning | **DECIDED** | standing `format_changes_stay_additive`; binding B-1, B-6 |
| DD-5: the Operations section leaves the sidebar only; the Markdown pages keep their operations | **ADOPTED** | the Architect: "drop the Operations section" |
| DD-6, DD-7, DD-14: a click marks the direct callers only; a self-call does not count | **ADOPTED** | the Architect: "highlights the components … consuming it" |
| DD-10: the logic is in pure functions in `layout.js` | **ADOPTED** | standing `view_logic_tested_with_node` |
| DD-12: the groups start open; each can be closed | **ADOPTED** | the Architect: "list the service contracts of every component" |
| DD-13, DD-15, DD-16: search rule; "no contract methods"; `#o=` for any method | **ADOPTED** | the search rule that existed; "every component" |

### Rejected alternatives

| Alternative | Why it was not taken |
|---|---|
| The view computes the chains from `calls` (option A) | The Architect chose option B: one file holds every trace, for the view and for later layers. |
| Put every method into `chains` | The meaning of the key changes; the standing additive decisions forbid that. |
| One chain entry per overload | Calls are recorded per method name; there is no data to split the walk. |
| Mark callers and callees, or every caller up the chain | The request was "consuming it"; the trace already shows what a method reaches. |
| A custom collapse control with remembered state | More state in `app.js`, which no test runs; `` needs no script. |

### Verdicts

| Change | Verdict | Note |
|---|---|---|
| `method_chains` | **required** | Without it, a method that is not an operation has no trace. |
| `_chain` helper | **required for correctness** | One walk for both keys, so an operation's two entries cannot differ. |
| `chainOf` fallback to `chains` | **required for correctness** | An older `components.json` still traces its operations. |
| `contractList` and `paneHtml` in `layout.js` | **placement choice** | Could live in `app.js`; placed in `layout.js` so node tests run them. |
| `hiEdges` in the page state | **required** | Before, only nodes could be marked outside a trace. |

### Deviations during implementation

| Deviation | Resolution |
|---|---|
| 1 — after the seams, three earlier tests failed on the stale sample, not two as the plan said | Approved (DD-17); the sample rebuild fixed all three. The count in the plan was wrong; the cause is lesson `viewer_or_taxonomy_change_makes_the_sample_stale`. |
| 2 — the first code used other `contractList` field names and a sans-serif row font | Approved (DD-18); `b68754d` made the code follow the plan. |

## 8 · Limits, security and tests — What the change does not do, how it stays safe, and how it is proved

- A click on a table or an API box does not mark its users.
- A click marks direct callers only. It does not mark what the component calls.
- Overloads share one chain: the data cannot tell which overload a call uses.
- The Markdown pages do not show `method_chains`.
- No test runs `app.js`. A headless Chrome check covered the wiring once (Phase 05). It did not check how a group closes on a real click, or the look.
- Security: component and method names come from scanned code. `paneHtml` escapes every value; T-2 shows a name with `<` as text.

| Test | Requirement | What it proves | Location |
|---|---|---|---|
| T-1 | R-1 | `method_chains` on the fixture: 17 keys, the walk edges, `chains` and every earlier key unchanged | `test_components_ontology.py:935` |
| T-2 | R-2 | Sidebar list and HTML: order, overloads, empty contracts, search, escaping, no Operations section | `:962` |
| T-3 | R-3 | Trace marks for any method, an empty chain, the fallback, an unknown key | `:996` |
| T-4 | R-4 | Consumers: one, many, a cycle, none, unknown; the edges match the drawn edges | `:1015` |
| T-5 | R-5 | `SKILL.md`, the legend text, 37 sample keys, the sample equals a fresh build | `:1031` |

All five are `proof-1` unit tests in class `ContractSidebarTests`. Run: `python3 -I -m unittest discover -s tests/arch-ontology`. CI also runs `node --check` on every viewer file.

## 9 · References — Source map and basis

| Source | What it holds |
|---|---|
| `skills/arch/arch-ontology-components/scripts/component_model.py` | `_chain`, `chains`, `method_chains` |
| `skills/arch/arch-ontology-components/viewer/model.js`, `layout.js`, `app.js`, `viewer.css`, `index.html` | The viewer |
| `skills/arch/arch-ontology-components/SKILL.md` | The documented view and format |
| `tests/arch-ontology/test_components_ontology.py` | T-1 – T-5 |
| `examples/components-ontology/` | The `harbour_events` sample and `make_sample.py` |
| [specification.html](./specification.html) | The intent: requirements R-1 – R-5 and their scenarios |
| Durable store `.speccen/decisions/2026-12-16.chain_for_every_contract_method.md`, `2026-12-16.method_chains_key.md` | The two graduated decisions |
| Bundle `2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view` | Phases 01 – 06, the ADRs, 18 delegated decisions, the test register |
