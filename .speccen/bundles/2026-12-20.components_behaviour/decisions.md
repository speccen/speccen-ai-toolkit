---
type: Decisions
description: Decisions taken under delegation — review, adopt or override
---

# arch-ontology-components-behaviour — Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — Every integration rule is anchored on its operations and call edges

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-20 08:15 |
| **Question** | Is every integration rule anchored on the operations whose chains it lies on and on the call edges it governs (caller method → callee method), with the condition as written in the code? |
| **Interview question** | `01/1` |
| **Decision** | Decided under delegation (autonomous). Yes. `governs` holds the operations (from `method_chains`) and the call edges; `enforced_at` holds the condition, guard or block with its `file:line`. |
| **Basis** | domain bundle log.md 21:42 — "biz rules, as I see these, should drive the behaviour of component integration"; standing decision `2026-12-16.chain_for_every_contract_method` |
| **Alternatives** | (a) Anchor on the component method only, without the call edge. (b) Anchor on operations only. |
| **Materiality** | MATERIAL — unconfirmed (sets the data model of the behaviour inventory) |
| **Reach** | binding (B-1) — the business capability layer and every reader find integration rules through these anchors |
| **ADR** | to be written as a binding placeholder at the start of Phase 03 |
| **Status** | PROPOSED |

<a id="dd-2"></a>
## DD-2 — An integration rule that reads a state links to the domain rule by id

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-20 08:15 |
| **Question** | Does an integration rule whose condition reads a state link to the domain rule (lifecycle, transition or state-dependent) by its id? |
| **Interview question** | `01/2` |
| **Decision** | Decided under delegation (autonomous). Yes, by the domain rule id, with the weaker provenance of the two. Without a domain layer the link is left out and the summary says so. |
| **Basis** | standing decisions `2026-12-19.rule_id_and_record_format` ("certifications, readers and the later behaviour skill refer to rules by id"), `2026-12-19.transition_links_to_operations`, `2026-12-19.state_and_component_side_of_a_rule` |
| **Alternatives** | (a) Copy the state facts into the behaviour rule. (b) No cross-layer link; readers join by element names. |
| **Materiality** | MATERIAL — unconfirmed (data model; cross-layer contract) |
| **Reach** | binding (B-1) — sets how the behaviour and domain layers refer to each other; later layers follow it |
| **ADR** | to be written as a binding placeholder at the start of Phase 03 |
| **Status** | PROPOSED |

<a id="dd-3"></a>
## DD-3 — Request validation at an operation's entry is `reject`; entity conditions stay `invariant`

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-20 08:15 |
| **Question** | Is validation of a request model at an operation's entry (validator classes, attributes on a request or DTO, guard clauses that throw) a `reject` rule, while a condition on an entity's own properties stays a domain `invariant`? |
| **Interview question** | `01/3` |
| **Decision** | Decided under delegation (autonomous). Yes. What ends an operation before it calls the next component is `reject`; a condition over an entity's properties that must always hold is the domain skill's `invariant`. |
| **Basis** | `skills/arch/rule-model.md` → Families and kinds (`reject`: "the rule ends the operation"; `invariant`: "a condition over two or more properties (or columns) of one entity that must hold"); standing decision `2026-12-19.state_and_component_side_of_a_rule` |
| **Alternatives** | (a) All validation is `reject`, entity checks included. (b) All validation is domain `invariant`. |
| **Materiality** | MATERIAL — unconfirmed (sets which skill records a rule) |
| **Reach** | binding (B-1, B-6) — sets the boundary between the two rule skills (B-1); extends the standing decision `2026-12-19.state_and_component_side_of_a_rule` (B-6) |
| **ADR** | to be written as a binding placeholder at the start of Phase 03 |
| **Status** | PROPOSED |

<a id="dd-4"></a>
## DD-4 — The behaviour skill requires the components layer and reads the domain layer when present

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-20 08:15 |
| **Question** | Does the behaviour skill require a components layer, refuse to run without one, read the domain layer when it exists, and record the generation stamp of each layer it read? |
| **Interview question** | `01/4` |
| **Decision** | Decided under delegation (autonomous). Yes. Without a domain layer it runs, leaves out the domain links, and the summary names that gap. |
| **Basis** | domain bundle DD-3 (the same precondition, ADOPTED); `features/2026-12-19.components_domain/reference.md:193` "It reads this layer's transitions and the state side of each state-dependent rule."; lesson `2026-12-14.viewer_or_taxonomy_change_makes_the_sample_stale` |
| **Alternatives** | Require the domain layer too. |
| **Materiality** | not material |
| **Reach** | local — a precondition of this skill only |
| **ADR** | none — local |
| **Status** | PROPOSED |

<a id="dd-5"></a>
## DD-5 — The same readers as the domain layer are wired in

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-20 08:15 |
| **Question** | Are the same readers wired in as for the domain layer: `references/system-ontology.md`, `ontology_index.py`, `code-review` and `arch-data-probe`? |
| **Interview question** | `01/5` |
| **Decision** | Decided under delegation (autonomous). Yes; the depth of each change is settled in Phase 04. |
| **Basis** | domain bundle Phase 01 scope ("the readers wired in"); domain log — "all arch-ontolog-* skills will inventorize the system, useable for an AI agent, skill, etc ..." |
| **Alternatives** | Only the index and `references/system-ontology.md`. |
| **Materiality** | not material |
| **Reach** | local — follows the pattern the domain bundle set |
| **ADR** | none — local |
| **Status** | PROPOSED |

<a id="dd-6"></a>
## DD-6 — Each operation page explains its behaviour: paths, triggering rules, conditions and constraints, invariants in play

|     | Info |
| --- | --- |
| **Phase** | CODE ANALYSIS PHASE |
| **When** | 2026-12-20 08:30 |
| **Question** | How does the behaviour layer meet "the ontology detailts needs to explain the behaviour, the business rules triggering the behaviour, the conditions and contraints, invariants in play"? |
| **Interview question** | — (Architect input during Phase 02; Phase 03 asks the open parts as O-9) |
| **Decision** | Decided under delegation (autonomous). One page per operation explains its behaviour: (1) the paths through its call chain, as steps; (2) for each step or branch, the integration rules that trigger, block, route, end or feed it; (3) the conditions and constraints on the way: guards, validation, and the data-store constraints of the tables the chain reaches; (4) the invariants in play: the domain rules on the entities and tables the chain reaches, and the transitions the operation performs. Rules of other layers are linked by id with their provenance, not copied. The page opens with a generated STE explanation of the operation's behaviour, built from these facts only. |
| **Basis** | log.md 08:17 — "the ontology detailts needs to explain the behaviour, the business rules triggering the behaviour, the conditions and contraints, invariants in play, ..."; standing decision `2026-12-20.generated_ste_explanation`; DD-2 (link by id) |
| **Alternatives** | (a) A flat rule catalogue with no per-operation explanation. (b) Copy the domain and data-store facts into each operation page. |
| **Materiality** | MATERIAL — unconfirmed (the Architect set what the page must explain; the composition into four parts and "in play = reached by the chain" is the delegate's reading — see O-9) |
| **Reach** | binding (B-1) — readers and the business capability layer read the operation page and its links |
| **ADR** | to be written as a binding placeholder at the start of Phase 03 |
| **Status** | PROPOSED |

<a id="dd-7"></a>
## DD-7 — The behaviour scanner finds every call site itself and matches it to the call record by id

|     | Info |
| --- | --- |
| **Phase** | CODE ANALYSIS PHASE |
| **When** | 2026-12-20 08:30 |
| **Question** | Where does the behaviour layer take the location of a call site from, when `components.json` keeps one call record per caller–callee pair? |
| **Interview question** | — (Phase 02 finding) |
| **Decision** | Decided under delegation (autonomous). The behaviour scanner finds every call site with the domain scanner's `_invocations`, resolves the receiver through the type's fields and constructor dependencies, and matches each site to the `components.json` call record `call:<from>-><to>`. The call's provenance comes from the record; the site's location from the scan. `arch-ontology-components` is not changed. |
| **Basis** | Phase 01 Scope — "any change to what … `arch-ontology-components` … extract[s]" is out of scope; `component_model.py:409` (`if cid in calls: continue`); standing decision `2026-12-19.domain_scanner_reuses_text_helpers` |
| **Alternatives** | Change `components.json` to keep every call site (out of scope). |
| **Materiality** | not material |
| **Reach** | local — follows the domain skill's precedent of reusing scanner helpers by path |
| **ADR** | none — local |
| **Status** | PROPOSED |
