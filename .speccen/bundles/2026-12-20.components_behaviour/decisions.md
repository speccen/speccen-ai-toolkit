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
| **ADR** | [2026-12-20.rules_anchored_on_operations_and_call_edges](./adrs/2026-12-20.rules_anchored_on_operations_and_call_edges.md) — binding placeholder, written at the start of Phase 03 — DECIDED in the review round |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 08:53) |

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
| **ADR** | [2026-12-20.integration_rules_link_domain_rules_by_id](./adrs/2026-12-20.integration_rules_link_domain_rules_by_id.md) — binding placeholder, written at the start of Phase 03 — DECIDED in the review round |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 08:53) |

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
| **ADR** | [2026-12-20.request_validation_is_reject](./adrs/2026-12-20.request_validation_is_reject.md) — binding placeholder, written at the start of Phase 03 — DECIDED in the review round |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 08:53) |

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
| **Status** | ADOPTED — review round 2026-12-20 (log.md 08:53) |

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
| **Status** | ADOPTED — review round 2026-12-20 (log.md 08:53) |

<a id="dd-6"></a>
## DD-6 — Each operation page explains its behaviour: paths, triggering rules, conditions and constraints, invariants in play

|     | Info |
| --- | --- |
| **Phase** | CODE ANALYSIS PHASE |
| **When** | 2026-12-20 08:20 |
| **Question** | How does the behaviour layer meet "the ontology detailts needs to explain the behaviour, the business rules triggering the behaviour, the conditions and contraints, invariants in play"? |
| **Interview question** | — (Architect input during Phase 02; Phase 03 asks the open parts as O-9) |
| **Decision** | Decided under delegation (autonomous). One page per operation explains its behaviour: (1) the paths through its call chain, as steps; (2) for each step or branch, the integration rules that trigger, block, route, end or feed it; (3) the conditions and constraints on the way: guards, validation, and the data-store constraints of the tables the chain reaches; (4) the invariants in play: the domain rules on the entities and tables the chain reaches, and the transitions the operation performs. Rules of other layers are linked by id with their provenance, not copied. The page opens with a generated STE explanation of the operation's behaviour, built from these facts only. |
| **Basis** | log.md 08:17 — "the ontology detailts needs to explain the behaviour, the business rules triggering the behaviour, the conditions and contraints, invariants in play, ..."; standing decision `2026-12-20.generated_ste_explanation`; DD-2 (link by id) |
| **Alternatives** | (a) A flat rule catalogue with no per-operation explanation. (b) Copy the domain and data-store facts into each operation page. |
| **Materiality** | MATERIAL — unconfirmed (the Architect set what the page must explain; the composition into four parts and "in play = reached by the chain" is the delegate's reading — see O-9) |
| **Reach** | binding (B-1) — readers and the business capability layer read the operation page and its links |
| **ADR** | [2026-12-20.operation_page_explains_behaviour](./adrs/2026-12-20.operation_page_explains_behaviour.md) — binding placeholder, written at the start of Phase 03 — DECIDED in the review round |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 08:53) |

<a id="dd-7"></a>
## DD-7 — The behaviour scanner finds every call site itself and matches it to the call record by id

|     | Info |
| --- | --- |
| **Phase** | CODE ANALYSIS PHASE |
| **When** | 2026-12-20 08:20 |
| **Question** | Where does the behaviour layer take the location of a call site from, when `components.json` keeps one call record per caller–callee pair? |
| **Interview question** | — (Phase 02 finding) |
| **Decision** | Decided under delegation (autonomous). The behaviour scanner finds every call site with the domain scanner's `_invocations`, resolves the receiver through the type's fields and constructor dependencies, and matches each site to the `components.json` call record `call:<from>-><to>`. The call's provenance comes from the record; the site's location from the scan. `arch-ontology-components` is not changed. |
| **Basis** | Phase 01 Scope — "any change to what … `arch-ontology-components` … extract[s]" is out of scope; `component_model.py:409` (`if cid in calls: continue`); standing decision `2026-12-19.domain_scanner_reuses_text_helpers` |
| **Alternatives** | Change `components.json` to keep every call site (out of scope). |
| **Materiality** | not material |
| **Reach** | local — follows the domain skill's precedent of reusing scanner helpers by path |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 08:53) |

<a id="dd-8"></a>
## DD-8 — The rule model gets a `call` element type, additively

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-20 08:23 |
| **Question** | Does the rule model get a `call` element type for `governs` (ref `<Component>.<Method>-><Component>.<Method>`, the components layer's call id without `call:`), documented in `rule-model.md` as an additive change? |
| **Interview question** | `03/1` |
| **Decision** | Decided under delegation (autonomous). Yes. `rule-model.md` lists `call` among the element types; `rule_model.py` needs no code change (`validate` checks only `type` and `ref`, `rule_model.py:87-88`). The format name stays `speccen.ontology.rules/1`. |
| **Basis** | DD-1 (anchor on call edges); standing decisions `2026-12-14.format_changes_stay_additive`, `2026-12-19.fixed_rule_kinds_additive` (kinds fixed; element types not named); Phase 02 Data Model |
| **Alternatives** | (a) Put the call edge into `enforced_at` text only. (b) A new format version `rules/2`. |
| **Materiality** | material — decided by the basis (additive change to a shared format, as the standing decisions allow) |
| **Reach** | binding (B-1) — every rule reader and later rule skill must accept the `call` element type |
| **ADR** | [2026-12-20.call_element_type](./adrs/2026-12-20.call_element_type.md) — binding placeholder — DECIDED in the review round |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 08:53) |

<a id="dd-9"></a>
## DD-9 — The behaviour layer is written to `ontology/behaviour/<codebase>/`, one page per operation

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-20 08:23 |
| **Question** | Is the behaviour layer written to `.speccen/architecture/ontology/behaviour/<codebase>/` with `behaviour.json` (format `speccen.ontology.behaviour/1`), `summary.md`, `operations/<Component>.<Operation>.md`, `view.html`, and the person's `certified.json` and the agent's `proposals.json`, with a Behaviour section in `ontology_index.py`? |
| **Interview question** | `03/2` |
| **Decision** | Decided under delegation (autonomous). Yes, as proposed. One page per operation of the components layer (`components[].operations`), as DD-6 requires. |
| **Basis** | standing decisions `2026-12-19.domain_layer_layout`, `2026-12-13.layer_aware_ontology_index`, `2026-12-13.certification_file`; DD-6 |
| **Alternatives** | (a) One page per component. (b) One page per rule. |
| **Materiality** | material — decided by the basis (the layout pattern every layer follows) |
| **Reach** | binding (B-1) — readers and later layers read these paths |
| **ADR** | [2026-12-20.behaviour_layer_layout](./adrs/2026-12-20.behaviour_layer_layout.md) — binding placeholder — DECIDED in the review round |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 08:53) |

<a id="dd-10"></a>
## DD-10 — Three new readers: early return, try/catch/finally, FluentValidation validators; request attributes from components.json

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-20 08:23 |
| **Question** | Which source patterns, beyond `_guards`, `_conditions` and `_invocations`, does the behaviour scanner read? |
| **Interview question** | `03/3` |
| **Decision** | Decided under delegation (autonomous). (1) `if (…) return …;` before a later component call in the same method → `reject`; (2) `try { calls } catch (X) { calls } finally { calls }` → `sequence`, with the protected and the undoing calls; (3) FluentValidation `AbstractValidator<T>` classes with their `RuleFor(…)` chains → `reject`, linked to the operations that take `T`; (4) DataAnnotations on request models, read from `components.json` model properties → `reject`, `inferred` (the attribute is declared; that model binding enforces it is not shown in the code). Everything else is listed under what it cannot see. |
| **Basis** | Phase 02 Behavioural Analysis (per-kind table: the three gaps); `rule-model.md` kinds (`reject` ends the operation; `sequence` undoes earlier calls); DD-3; domain `SKILL.md:231` (validation frameworks named as unseen) |
| **Alternatives** | (a) Only `_guards` patterns; validators and compensation unseen. (b) Also Polly / resilience pipelines. |
| **Materiality** | MATERIAL — unconfirmed (FluentValidation is a library the basis does not name; it widens the acceptance scope) |
| **Reach** | local — the scope of this skill's detection; no rule outside it |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 08:53) |

<a id="dd-11"></a>
## DD-11 — A `derive` rule is traced one call level, like a transition value

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-20 08:23 |
| **Question** | How far is a `derive` rule traced? |
| **Interview question** | `03/4` |
| **Decision** | Decided under delegation (autonomous). One call level. An argument of a component call is a `derive` rule when it is (a) a local assigned from an earlier component call's result in the same method, or (b) an expression (not a plain parameter or literal) over parameters and locals. The rule records the argument text, the callee parameter and, for (a), the source call; its provenance is the weaker of the two links. Further sources are not traced. |
| **Basis** | standing decision `2026-12-19.transition_value_one_call_level` ("the behaviour skill traces values by the same rule"); `_invocations` and `_locals` (Phase 02) |
| **Alternatives** | (a) No `derive` rules. (b) Full data-flow tracing (beyond a text scanner). |
| **Materiality** | material — decided by the basis (the standing decision names the behaviour skill) |
| **Reach** | local — complies with a standing binding decision; it sets no new rule |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 08:53) |

<a id="dd-12"></a>
## DD-12 — Integration rule ids per kind

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-20 08:23 |
| **Question** | What is the id form of each integration rule kind? |
| **Interview question** | `03/5` |
| **Decision** | Decided under delegation (autonomous). In the standing form `<kind>:<subject>[@<where>][#<hash>]`: `gate:<From>-><To>#<hash of the condition>`; `route:<From>#<hash of the condition or switch expression>` (its branches listed in a `branches` key); `reject:<From>#<hash>` for a guard that throws or returns, `reject:<Model>@<Validator>` for a validator, `reject:<Model>.<Property>@<Attribute>` for an attribute; `sequence:<From>@catch#<hash of the catch header>` (keys `protects`, `undoes`) and `sequence:<Event>=><Handler>.<Method>` for an event handler chain; `derive:<From>-><To>.<parameter>`. `<From>` and `<To>` are `<Component>.<Method>`. |
| **Basis** | standing decision `2026-12-19.rule_id_and_record_format` (ids from what a rule governs; hash only where a rule has no name); DD-1, DD-8 |
| **Alternatives** | (a) Sequential ids (break on re-run). (b) Ids from `file:line` (break on any edit). |
| **Materiality** | MATERIAL — unconfirmed (the concrete forms are the delegate's) |
| **Reach** | binding (B-1) — certifications, readers and later layers refer to rules by these ids |
| **ADR** | [2026-12-20.integration_rule_ids](./adrs/2026-12-20.integration_rule_ids.md) — binding placeholder — DECIDED in the review round |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 08:53) |

<a id="dd-13"></a>
## DD-13 — Which rules are in play for an operation, and with which provenance

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-20 08:23 |
| **Question** | Which domain and data-store rules count as "in play" for an operation, and with which link provenance? |
| **Interview question** | `03/6` |
| **Decision** | Decided under delegation (autonomous). (a) Domain rules that name the operation (`transition`, `reaction`, through `governs` type `operation`): the link has the rule's provenance. (b) `state-dependent` rules whose method the chain reaches: `declared` link (the chain is declared). (c) Domain `lifecycle`, `invariant`, `side-effect` and `visibility` rules on an entity whose table the chain reaches: `inferred` link, reason "the chain reaches its table" (the chain does not show read or write). (d) Data-store checks, unique keys and foreign keys of the reached tables: `inferred` link to the table page. Each is listed by id or name with a link, never copied. |
| **Basis** | log.md 08:17 ("invariants in play"); DD-6; DD-2; Phase 02 Data Model (data links carry no read/write direction) |
| **Alternatives** | (a) Only rules that name the operation. (b) Every rule of every reached entity as `declared`. |
| **Materiality** | MATERIAL — unconfirmed (the delegate's reading of "in play") |
| **Reach** | binding (B-1) — readers and the business capability layer rely on this set and its provenance |
| **ADR** | [2026-12-20.rules_in_play](./adrs/2026-12-20.rules_in_play.md) — binding placeholder — DECIDED in the review round |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 08:53) |

<a id="dd-14"></a>
## DD-14 — An operation's behaviour includes the handler chains of the events it raises

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-20 08:23 |
| **Question** | Does an operation's page include the handler chains of events its chain raises, as `sequence` rules? |
| **Interview question** | `03/7` |
| **Decision** | Decided under delegation (autonomous). Yes. From the domain layer's `reaction` rules (event and handler names), or from the behaviour scan's own `events` facts when no domain layer exists: each handler's `method_chains` entry becomes a step after the raise, recorded as `sequence:<Event>=><Handler>.<Method>`. |
| **Basis** | standing decision `2026-12-19.state_and_component_side_of_a_rule` (the behaviour skill records "the handler chain an event starts"); Phase 02 (handlers are components with `method_chains`); DD-12 |
| **Alternatives** | Leave handler chains out; link to the handler's component page only. |
| **Materiality** | material — decided by the basis (the standing decision assigns it) |
| **Reach** | local — complies with a standing binding decision |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 08:53) |

<a id="dd-15"></a>
## DD-15 — The realistic sample gets one booking flow with integration rules; all three samples are regenerated

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-20 08:29 |
| **Question** | Is the realistic sample's source extended with a few integration rules, and are the components, domain and new behaviour samples regenerated? |
| **Interview question** | `04/1` |
| **Decision** | Decided under delegation (autonomous). Yes. `examples/components-ontology/src` `BookingManager.Book` gets a capacity gate, a throw reject, a payment `try`/`catch` that releases the seat and a derived price argument. The components, domain and behaviour samples are regenerated with their own `make_sample.py`. |
| **Basis** | lesson `2026-12-13.realistic_sample_finds_what_fixtures_miss`; lesson `2026-12-14.viewer_or_taxonomy_change_makes_the_sample_stale`; Phase 02 O-2 |
| **Alternatives** | (a) A separate sample source for the behaviour layer only. (b) No sample. |
| **Materiality** | not material |
| **Reach** | local — within this skill, its sample and its readers |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 08:53) |

<a id="dd-16"></a>
## DD-16 — Each reader gets one short paragraph or line, as for the domain layer

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-20 08:29 |
| **Question** | How deep is each reader change? |
| **Interview question** | `04/2` |
| **Decision** | Decided under delegation (autonomous). `references/system-ontology.md`: layout, reading order, what it can establish, citation form, staleness. `ontology_index.py`: Behaviour section and store line. `RECON.md`: operation pages of the changed operations. `arch-data-probe/SKILL.md`: gate and reject rules as hypothesis bases. `durable-store.md` and the domain `SKILL.md`: name the skill. `guardrails.lock` regenerated and its diff checked. |
| **Basis** | DD-5; the domain bundle's reader set (domain T-13) |
| **Alternatives** | Index and system-ontology reference only. |
| **Materiality** | not material |
| **Reach** | local — within this skill, its sample and its readers |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 08:53) |

<a id="dd-17"></a>
## DD-17 — Needs attention lists facts only

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-20 08:29 |
| **Question** | Which facts does the behaviour summary list under needs attention? |
| **Interview question** | `04/3` |
| **Decision** | Decided under delegation (autonomous). A call site not matched to a call record; a validator or attributed request model that no operation takes; a `catch` block that calls no component and does not rethrow; a stale certified id; an unknown proposal; no domain layer. |
| **Basis** | domain DD-4 (facts, no verdict); DD-10 |
| **Alternatives** | Add severities or verdicts (not facts). |
| **Materiality** | not material |
| **Reach** | local — within this skill, its sample and its readers |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 08:53) |

<a id="dd-18"></a>
## DD-18 — The view shows each operation as an indented call tree with rule badges

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-20 08:29 |
| **Question** | Does `view.html` show each operation as an indented call tree with rule badges, plus the rule tables by kind? |
| **Interview question** | `04/4` |
| **Decision** | Decided under delegation (autonomous). Yes. One card per operation in a responsive grid at the full window width, with the explanation and the call tree; then the rule tables by kind; the design tokens of the domain view; no SVG, no script. |
| **Basis** | standing decision `2026-12-19.domain_view_rendered_in_python`; memory: generated pages use the full width (the Architect, 2026-12-20) |
| **Alternatives** | An SVG sequence diagram per operation. |
| **Materiality** | not material |
| **Reach** | local — within this skill, its sample and its readers |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 08:53) |

<a id="dd-19"></a>
## DD-19 — `rule-model.md` documents the `model` element type and per-element provenance

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-20 08:48 |
| **Question** | [Deviation 1](./phase-05-implementation/phase.md#deviations) — approve or reject? |
| **Interview question** | — (deviation) |
| **Decision** | Decided under delegation (autonomous). APPROVED. Document the `model` element type and an element's own `provenance` and `reason`, which the plan already uses. |
| **Basis** | Phase 04 plan 4.2 (rejects govern the model); DD-8; standing `2026-12-14.format_changes_stay_additive` |
| **Alternatives** | Leave the key undocumented. |
| **Materiality** | not material — no acceptance scenario, contract or scope changes; the phase's Why holds |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 08:53) |

<a id="dd-20"></a>
## DD-20 — `README.md`, `ARCHITECTURE.md` and the governing `SKILL.md` name the new skill

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-20 08:48 |
| **Question** | [Deviation 2](./phase-05-implementation/phase.md#deviations) — approve or reject? |
| **Interview question** | — (deviation) |
| **Decision** | Decided under delegation (autonomous). APPROVED. Add one paragraph or row each, as for the domain skill. |
| **Basis** | DD-5, DD-16 (the layer must be found) |
| **Alternatives** | Leave the three documents unchanged. |
| **Materiality** | not material — no acceptance scenario, contract or scope changes; the phase's Why holds |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 08:53) |

<a id="dd-21"></a>
## DD-21 — The guardrail lock takes four sentences that `main` already missed

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-20 08:48 |
| **Question** | [Deviation 3](./phase-05-implementation/phase.md#deviations) — approve or reject? |
| **Interview question** | — (deviation) |
| **Decision** | Decided under delegation (autonomous). APPROVED. Keep the four added lines: the lock only gets stricter. |
| **Basis** | `scripts/check_guardrails.py` (fails on removed sentences only); `--update` on `main` adds the same lines |
| **Alternatives** | Remove the four lines by hand (the next `--update` adds them again). |
| **Materiality** | not material — no acceptance scenario, contract or scope changes; the phase's Why holds |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 08:53) |

<a id="dd-22"></a>
## DD-22 — Attribute rejects only on models an operation takes; needs attention only for models nothing exchanges or contains

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-20 08:48 |
| **Question** | [Deviation 4](./phase-05-implementation/phase.md#deviations) — approve or reject? |
| **Interview question** | — (deviation) |
| **Decision** | Decided under delegation (autonomous). APPROVED. Restrict as stated; SKILL.md follows. |
| **Basis** | DD-3 (request validation at an operation's entry); plan 4.2 |
| **Alternatives** | Keep rejects for internal DTOs (model binding never runs there). |
| **Materiality** | not material — no acceptance scenario, contract or scope changes; the phase's Why holds |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 08:53) |

<a id="dd-23"></a>
## DD-23 — T-16 asserts the sample exists first; T-13 copies the ontology and removes only `behaviour/`

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-20 08:48 |
| **Question** | [Deviation 5](./phase-05-implementation/phase.md#deviations) — approve or reject? |
| **Interview question** | — (deviation) |
| **Decision** | Decided under delegation (autonomous). APPROVED. Correct the two test setups; assertions unchanged. |
| **Basis** | governing skill → Tests (red for the right reason; never weaken an assertion) |
| **Alternatives** | Keep the setup errors. |
| **Materiality** | not material — no acceptance scenario, contract or scope changes; the phase's Why holds |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-20 (log.md 08:53) |
