---
type: DelegatedDecisions
description: Decisions taken under delegation in autonomous mode — review, adopt or override
---

# service contract and navigation for the component ontology view — Delegated Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — The request is a feature

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 19:58 UTC |
| **Question** | Is this a feature (an extension of arch-ontology-components) rather than a refactoring? |
| **Interview question** | `01/1` |
| **Decision** | Feature. The session-start guess "refactoring" is not kept: the brief adds recorded facts and view behaviour. — decided under delegation (autonomous). |
| **Basis** | log.md: "at least the service contract public method should be registered in the models and visible in the HTML representation"; session-start answer "refactoring" (a first guess that Phase 01 settles) |
| **Alternatives** | refactoring |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/11) |

<a id="dd-2"></a>
## DD-2 — Both readers are served

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 19:58 UTC |
| **Question** | Are people (view.html) and agents and scripts (components.json, pages) both served? |
| **Interview question** | `01/2` |
| **Decision** | Both. — decided under delegation (autonomous). |
| **Basis** | log.md: "registered in the models and visible in the HTML representation" |
| **Alternatives** | view only; data only |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/12) |

<a id="dd-3"></a>
## DD-3 — Every classified component gets a service contract

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 19:58 UTC |
| **Question** | Does every classified component get a service contract, not only the roles that own operations? |
| **Interview question** | `01/4` |
| **Decision** | Yes. Operations stay with the roles that own them; the contract is recorded for every classified component. — decided under delegation (autonomous). |
| **Basis** | log.md: "the public service contract methods with their parameters and also the return type" (no role named); the confirmed scope "for all roles, not only Managers" — "yes, create it and start Phase 01" |
| **Alternatives** | Managers only (the operations) |
| **Materiality** | MATERIAL — unconfirmed (it changes the data model; the basis supports it but the Architect did not name the roles) |
| **Reach** | binding (B-1) — readers of components.json, such as the business-capability layer, will rely on a contract for every component |
| **ADR** | [2026-12-13.service_contract_for_every_component](./adrs/2026-12-13.service_contract_for_every_component.md) (written in Phase 03) |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/7); ADR [2026-12-13.service_contract_for_every_component](./adrs/2026-12-13.service_contract_for_every_component.md) DECIDED |

<a id="dd-4"></a>
## DD-4 — What a contract method records

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 19:58 UTC |
| **Question** | Does each contract method record ordered parameters (name, type as written, nullability, default, model link), the return type (as written, unwrapped, async), file:line and provenance? |
| **Interview question** | `01/5` |
| **Decision** | Yes. — decided under delegation (autonomous). |
| **Basis** | log.md: "with their parameters and also the return type"; standing ADR provenance_on_every_link |
| **Alternatives** | parameter types only; model types only (today) |
| **Materiality** | not material — the basis determines it |
| **Reach** | binding (B-1) — it fixes a part of the components.json format that later layers read |
| **ADR** | [2026-12-13.contract_method_record](./adrs/2026-12-13.contract_method_record.md) (written in Phase 03) |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/8); ADR [2026-12-13.contract_method_record](./adrs/2026-12-13.contract_method_record.md) DECIDED |

<a id="dd-5"></a>
## DD-5 — Existing behaviour stays

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 19:58 UTC |
| **Question** | Must takes / returns, the deep links, a self-contained byte-identical view.html and read-only access to the code stay? |
| **Interview question** | `01/6` |
| **Decision** | Yes. — decided under delegation (autonomous). |
| **Basis** | standing ADRs code_layer_layout and code_layer_stdlib_scanner |
| **Alternatives** | replace takes / returns with the signature |
| **Materiality** | not material |
| **Reach** | local — it follows the standing ADRs |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/13) |

<a id="dd-6"></a>
## DD-6 — The benchmark's navigation aids, without dragging

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 19:58 UTC |
| **Question** | Does the benchmark bring zoom percentage, double-click zoom-to, + / - keys and a sidebar toggle, but not dragging boxes and Reset layout? |
| **Interview question** | `01/7` |
| **Decision** | Yes. — decided under delegation (autonomous). |
| **Basis** | log.md: "the data store ontology HTML representation is the benchmark for the component ontology HTML representation"; dragging was out of the confirmed scope |
| **Alternatives** | minimap only; full parity including dragging |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/14) |

<a id="dd-7"></a>
## DD-7 — The contract is the codebase interfaces a class implements

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 20:03 UTC |
| **Question** | Which interfaces form a component's service contract (O-1, H-1)? |
| **Interview question** | `03/1` |
| **Decision** | Every interface declared in the scanned source that the class lists as a base, with the interfaces those extend; framework interfaces (`IDisposable`) left out; no such interface → the public methods, `inferred`. Interface properties and events are not recorded. — decided under delegation (autonomous). |
| **Basis** | H-1; Phase 02 Data Model (14 of 17 components implement one own interface, three none); log.md "the public service contract methods" |
| **Alternatives** | only the own `I<Name>`; the class's public methods always |
| **Materiality** | MATERIAL — unconfirmed (data model; the basis does not name the rule) |
| **Reach** | binding (B-1) — every reader of `components.json` reads the contract by this rule |
| **ADR** | [2026-12-13.service_contract_for_every_component](./adrs/2026-12-13.service_contract_for_every_component.md) |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/7); ADR [2026-12-13.service_contract_for_every_component](./adrs/2026-12-13.service_contract_for_every_component.md) DECIDED |

<a id="dd-8"></a>
## DD-8 — The format change is additive under /1

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 20:03 UTC |
| **Question** | Is the change to `components.json` additive, with the format id unchanged (O-3, H-2)? |
| **Interview question** | `03/2` |
| **Decision** | Additive under `speccen.ontology.components/1`; no key removed or changed in meaning. — decided under delegation (autonomous). |
| **Basis** | Phase 02: `ontology_index.py:67`, `:92-99`; no other reader (K-7, run 1); standing ADR `code_layer_layout` |
| **Alternatives** | a new format id `/2` |
| **Materiality** | MATERIAL — unconfirmed (a public data format) |
| **Reach** | binding (B-6) — it extends the standing ADR `code_layer_layout` |
| **ADR** | [2026-12-13.additive_components_format](./adrs/2026-12-13.additive_components_format.md) |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/9); ADR [2026-12-13.additive_components_format](./adrs/2026-12-13.additive_components_format.md) DECIDED |

<a id="dd-9"></a>
## DD-9 — The minimap is an adapted copy

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 20:03 UTC |
| **Question** | Is the minimap copied into the components viewer or shared (O-4, H-3)? |
| **Interview question** | `03/3` |
| **Decision** | An adapted copy: a `minimap.js` module in the components viewer, inlined by its `render_view.py`; no code is shared between the two viewers. — decided under delegation (autonomous). |
| **Basis** | Phase 02: each skill inlines only its own `viewer/` folder; `minimap.js` depends only on an SVG helper and the `st` shape |
| **Alternatives** | a shared module in `skills/arch/` |
| **Materiality** | not material |
| **Reach** | local — it follows the existing rule that each view is one self-contained file |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/15) |

<a id="dd-10"></a>
## DD-10 — summary.md counts contract methods

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 20:03 UTC |
| **Question** | Does `summary.md` list the contracts (O-6)? |
| **Interview question** | `03/4` |
| **Decision** | No full contracts in `summary.md`: its component table gets a contract-method count; the full contract is on each component page and in `components.json`. — decided under delegation (autonomous). |
| **Basis** | `references/system-ontology.md`: the summary is read first and stays compact; component pages are read selectively |
| **Alternatives** | full contracts in the summary |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/16) |

<a id="dd-11"></a>
## DD-11 — Remembered theme and zoom-based simplification

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 20:03 UTC |
| **Question** | Does the components view also get the remembered theme and the zoom-based simplification (O-8)? |
| **Interview question** | `03/5` |
| **Decision** | Yes, both, as the benchmark: theme stored per codebase; below a zoom threshold boxes show only their name. — decided under delegation (autonomous). |
| **Basis** | log.md "the data store ontology HTML representation is the benchmark"; Phase 02 (`data-store/viewer/app.js:241`, `render.js:4`, `:201`) |
| **Alternatives** | leave out |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/17) |

<a id="dd-12"></a>
## DD-12 — Parameter and return record

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 20:03 UTC |
| **Question** | What does each parameter and the return type record (O-2)? |
| **Interview question** | `03/6` |
| **Decision** | Per parameter: `name`, `type` without modifier, `modifier`, `nullable`, `default`, `models`; return: `type`, `unwrapped`, `async`, `models`; `generics`; overloads as separate entries; the parser keeps `[]`, tuples and defaults. — decided under delegation (autonomous). |
| **Basis** | log.md "with their parameters and also the return type"; Phase 02 parameter-parsing table |
| **Alternatives** | the type text only |
| **Materiality** | not material — the basis determines that parameters and return type are recorded; this is their shape |
| **Reach** | binding (B-1) — part of the method record |
| **ADR** | [2026-12-13.contract_method_record](./adrs/2026-12-13.contract_method_record.md) |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/8); ADR [2026-12-13.contract_method_record](./adrs/2026-12-13.contract_method_record.md) DECIDED |

<a id="dd-13"></a>
## DD-13 — Operations and calls carry the signature

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 20:03 UTC |
| **Question** | Do operations and calls carry the full signature too? |
| **Interview question** | `03/7` |
| **Decision** | Yes: each operation gets the `signature` object and `contract` (`<Interface>.<Method>`) where it is in the contract; each call gets its target's `signature`. — decided under delegation (autonomous). |
| **Basis** | the confirmed scope "operations get a full signature" (log.md, "yes, create it and start Phase 01") |
| **Alternatives** | contract only |
| **Materiality** | not material |
| **Reach** | binding (B-1) — part of the method record |
| **ADR** | [2026-12-13.contract_method_record](./adrs/2026-12-13.contract_method_record.md) |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/8); ADR [2026-12-13.contract_method_record](./adrs/2026-12-13.contract_method_record.md) DECIDED |

<a id="dd-14"></a>
## DD-14 — Long signatures in a box

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 20:03 UTC |
| **Question** | How does a box show a long signature (O-5)? |
| **Interview question** | `03/8` |
| **Decision** | Box width grows to its longest line up to 460 px; a longer line is cut with "…"; the full text is in the line's tooltip and the panel. — decided under delegation (autonomous). |
| **Basis** | Phase 02: signatures up to ~70 characters, boxes 210 px |
| **Alternatives** | wrap lines; fixed width |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/18) |

<a id="dd-15"></a>
## DD-15 — The level is remembered; Contract is the default

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 20:03 UTC |
| **Question** | Where is the chosen level kept, and what is the default? |
| **Interview question** | `03/9` |
| **Decision** | In `localStorage` per codebase (as the benchmark per database); default level `Contract`. — decided under delegation (autonomous). |
| **Basis** | benchmark `data-store/viewer/app.js:11`, `core.js` `ERD.store`; log.md "Names / Contract / Signatures (Recommended)" |
| **Alternatives** | default Names (today's look) |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/19) |

<a id="dd-16"></a>
## DD-16 — Trace marks the reached methods

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 20:03 UTC |
| **Question** | What does a trace show at the detailed levels (H-4)? |
| **Interview question** | `03/10` |
| **Decision** | At Contract and Signatures the reached methods are marked inside their boxes; at Names only the boxes and edges, as today. — decided under delegation (autonomous). |
| **Basis** | H-4; the confirmed scope "tracing highlights reached methods at detailed levels" |
| **Alternatives** | boxes only |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/20) |

<a id="dd-17"></a>
## DD-17 — Tests extend the fixture; the view is also rendered

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 20:03 UTC |
| **Question** | How are the contract and the view tested (H-6)? |
| **Interview question** | `03/11` |
| **Decision** | The C# fixture gains an interface with an array, a default, `ref`/`out`, a tuple, an overload and a generic method; a class with `IDisposable` and its own interface; a component without an interface. Unit tests check scanner, model, pages and the view page (mode buttons, minimap host, embedded data); a headless browser render of the sample is checked before the accept, as the components bundle did. — decided under delegation (autonomous). |
| **Basis** | Phase 02 test conventions; lessons `realistic_sample_finds_what_fixtures_miss`, `scenario_example_values_come_from_the_fixture` |
| **Alternatives** | a JS test runner (a new dependency) |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/21) |

<a id="dd-18"></a>
## DD-18 — The viewer gets the benchmark's state-and-sizes structure

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION |
| **When** | 2026-12-13 20:05 UTC |
| **Question** | How is the components viewer restructured for levels and the minimap? |
| **Interview question** | `04/1` |
| **Decision** | Modules `core.js` (helpers, store), `model.js` (graph), `layout.js` (pure: box content and sizes per level, positions, line cutting, trace marks), `draw.js` (SVG), `minimap.js`, `app.js` (one state object `st = {level, view, pos, sizes, sel}`); `render_view.py` inlines them in that order. — decided under delegation (autonomous). |
| **Basis** | Phase 02 Relationship to Similar Components; DD-9 |
| **Alternatives** | extend the three modules in place |
| **Materiality** | not material |
| **Reach** | local — follows the data-store viewer's structure |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/22) |

<a id="dd-19"></a>
## DD-19 — The zoom threshold is the benchmark's

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION |
| **When** | 2026-12-13 20:05 UTC |
| **Question** | At which zoom do boxes show only their name? |
| **Interview question** | `04/2` |
| **Decision** | Below `k = 0.45`, as `render.js:4` in the benchmark. — decided under delegation (autonomous). |
| **Basis** | DD-11; Phase 02 |
| **Alternatives** | another threshold |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/23) |

<a id="dd-20"></a>
## DD-20 — How the signature text is written

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION |
| **When** | 2026-12-13 20:05 UTC |
| **Question** | How is `signature.text` written? |
| **Interview question** | `04/3` |
| **Decision** | `<return type as written> <Name><generic list>(<modifier> <type> <name> = <default>, …)`, single spaces, no attributes — e.g. `Task Cancel(int bookingId)`. — decided under delegation (autonomous). |
| **Basis** | the ADR `contract_method_record` placeholder ("the method written in one line") |
| **Alternatives** | the source text verbatim (with attributes, line breaks) |
| **Materiality** | not material |
| **Reach** | local — the structured fields carry the facts; the text renders them |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/24) |

<a id="dd-21"></a>
## DD-21 — View logic proved in Node from unittest

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION |
| **When** | 2026-12-13 20:05 UTC |
| **Question** | How are the detail levels proved by a test? |
| **Interview question** | `04/4` |
| **Decision** | The pure layout functions run in `node` from a Python unit test; skipped with a reason when `node` is absent; no npm package. — decided under delegation (autonomous). |
| **Basis** | Phase 02 test conventions (CI runs `node --check`); DD-17 |
| **Alternatives** | a static page check only; a JS test runner |
| **Materiality** | not material — no new dependency |
| **Reach** | binding (B-4) — a test mechanism the suite has not used before |
| **ADR** | [2026-12-13.view_logic_tested_with_node](./adrs/2026-12-13.view_logic_tested_with_node.md) |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/10); ADR [2026-12-13.view_logic_tested_with_node](./adrs/2026-12-13.view_logic_tested_with_node.md) DECIDED |

<a id="dd-22"></a>
## DD-22 — The earlier sample check stays red until the sample is regenerated

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION |
| **When** | 2026-12-13 20:13 UTC |
| **Question** | Deviation 1: plan item 1.4 expects the earlier tests to pass after the seams, but the view seam makes the committed sample stale. |
| **Interview question** | — (Phase 05 deviation) |
| **Decision** | APPROVED: the earlier sample check stays red until plan Phase 6 regenerates the sample; 1.4's "T-11" is read as the Node tests T-9 and T-10. — decided under delegation (autonomous). |
| **Basis** | plan Phase 6.2 (regenerate the sample); `make_sample.py` docstring "Rerun it after a change to either skill's page writers or viewers" |
| **Alternatives** | regenerate the sample in Phase 1 |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/25) |
