---
type: Phase
phase: "03 — Compliance & Review"
status: COMPLETE
description: Eight binding placeholders (anchors, domain links, reject boundary, operation page, call type, layout, ids, rules in play); every standing ADR complied with; open items answered under delegation; Definition of Ready met
---

<a id="phase-top"></a>
# arch-ontology-components-behaviour — Compliance & Review

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="adrs"></a>
## ADRs in scope

| ADR | Tier | Status | Decision | Compliance |
|---|---|---|---|---|
| [2026-12-20.behaviour_layer_layout](../adrs/2026-12-20.behaviour_layer_layout.md#decision) | bundle | PENDING | The behaviour layer is written to `ontology/behaviour/<codebase>/`, one page per operation | pending decision |
| [2026-12-20.call_element_type](../adrs/2026-12-20.call_element_type.md#decision) | bundle | PENDING | The rule model gets a `call` element type, additively | pending decision |
| [2026-12-20.integration_rule_ids](../adrs/2026-12-20.integration_rule_ids.md#decision) | bundle | PENDING | Integration rule ids per kind | pending decision |
| [2026-12-20.integration_rules_link_domain_rules_by_id](../adrs/2026-12-20.integration_rules_link_domain_rules_by_id.md#decision) | bundle | PENDING | An integration rule that reads a state links to the domain rule by its id | pending decision |
| [2026-12-20.operation_page_explains_behaviour](../adrs/2026-12-20.operation_page_explains_behaviour.md#decision) | bundle | PENDING | Each operation page explains its behaviour: paths, triggering rules, conditions and constraints, invariants in play | pending decision |
| [2026-12-20.request_validation_is_reject](../adrs/2026-12-20.request_validation_is_reject.md#decision) | bundle | PENDING | Request validation at an operation's entry is `reject`; conditions on an entity stay domain `invariant` | pending decision |
| [2026-12-20.rules_anchored_on_operations_and_call_edges](../adrs/2026-12-20.rules_anchored_on_operations_and_call_edges.md#decision) | bundle | PENDING | Every integration rule is anchored on its operations and the call edges it governs | pending decision |
| [2026-12-20.rules_in_play](../adrs/2026-12-20.rules_in_play.md#decision) | bundle | PENDING | Which rules are in play for an operation, and with which provenance | pending decision |
| `.speccen/decisions/2026-12-13.code_layer_stdlib_scanner.md` | standing | DECIDED | C# facts come from a standard-library text scanner; the agent classifies only the rest | compliant |
| `.speccen/decisions/2026-12-13.provenance_on_every_link.md` | standing | DECIDED | Every ontology role and link carries file:line and a provenance | compliant |
| `.speccen/decisions/2026-12-13.certification_file.md` | standing | DECIDED | Certification and agent proposals live in files a regeneration keeps | compliant |
| `.speccen/decisions/2026-12-13.layer_aware_ontology_index.md` | standing | DECIDED | One shared module builds the ontology index from every layer | compliant |
| `.speccen/decisions/2026-12-13.configuration_values_never_recorded.md` | standing | DECIDED | Configuration values are never recorded — key names only, with a leak check | compliant |
| `.speccen/decisions/2026-12-14.format_changes_stay_additive.md` | standing | DECIDED | Changes to components.json and the taxonomy file stay additive | compliant |
| `.speccen/decisions/2026-12-16.chain_for_every_contract_method.md` | standing | DECIDED | A trace chain for every contract method in components.json | compliant |
| `.speccen/decisions/2026-12-19.domain_layer_layout.md` | standing | DECIDED | The domain layer is written to `ontology/domain/<codebase>/` | compliant |
| `.speccen/decisions/2026-12-19.domain_scanner_reuses_text_helpers.md` | standing | DECIDED | The domain scanner reuses `scan_csharp.py`'s text helpers by path and leaves it unchanged | compliant |
| `.speccen/decisions/2026-12-19.domain_view_rendered_in_python.md` | standing | DECIDED | The domain view is a static page rendered in Python, with no JavaScript viewer | compliant |
| `.speccen/decisions/2026-12-19.fixed_rule_kinds_additive.md` | standing | DECIDED | Fixed rule kinds, changed only additively | compliant |
| `.speccen/decisions/2026-12-19.rule_id_and_record_format.md` | standing | DECIDED | Rule ids come from what a rule governs; every rule is one record in `speccen.ontology.rules/1` | compliant |
| `.speccen/decisions/2026-12-19.shared_rule_model_module.md` | standing | DECIDED | The shared rule model is `skills/arch/rule_model.py` plus `skills/arch/rule-model.md` | compliant |
| `.speccen/decisions/2026-12-19.state_and_component_side_of_a_rule.md` | standing | DECIDED | State side to the domain skill, component side to the behaviour skill | compliant |
| `.speccen/decisions/2026-12-19.transition_links_to_operations.md` | standing | DECIDED | Each transition links to the operations that perform it | compliant |
| `.speccen/decisions/2026-12-19.transition_value_one_call_level.md` | standing | DECIDED | A transition value is traced one call level; its provenance is the weaker link | compliant |
| `.speccen/decisions/2026-12-20.generated_ste_explanation.md` | standing | DECIDED | Every rule gets a generated STE explanation from its facts; agent statements are STE too | compliant |

All eight bundle ADRs are **binding placeholders** written under delegation (autonomous): they hold
the delegate's proposal, not a decision, wait for the review round and do not block the gate.

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| — | — | No extensions for this phase |

<a id="compliance"></a>
## Compliance Iterations

### Iteration 1 — 2026-12-20

**Bundle ADRs.** No ADR by the Architect is in `adrs/`. The binding decisions of Phases 01 and 02
(DD-1, DD-2, DD-3, DD-6) got their binding placeholders at the start of this phase. The interview
below added four more (DD-8, DD-9, DD-12, DD-13).

**Standing (Tier-2) ADRs, checked against the analysis and every proposal:**

| Standing ADR | How the behaviour skill complies |
|---|---|
| `code_layer_stdlib_scanner`, `domain_scanner_reuses_text_helpers` | standard-library text scanner; loads `scan_csharp.py` and `scan_domain.py` by path and changes neither (DD-7, DD-10) |
| `provenance_on_every_link` | every rule point and every cross-layer link has `file:line` or a table, and a provenance (DD-1, DD-2, DD-13) |
| `certification_file` | `certified.json` (person) and `proposals.json` (agent), never written by the skill (DD-9) |
| `layer_aware_ontology_index` | `ontology_index.py` gets a Behaviour section; the skill loads it by path after it writes (DD-9) |
| `configuration_values_never_recorded` | the leak check runs on every output, exit 4; a rule that reads configuration records the key name only |
| `format_changes_stay_additive` | `components.json` is read, never changed (DD-7); the rule model change is additive (DD-8) |
| `chain_for_every_contract_method` | operation steps come from `method_chains` (DD-1, DD-6) |
| `domain_layer_layout`, `domain_view_rendered_in_python` | the behaviour layer follows the same pattern: own folder, source JSON, pages, a Python-rendered `view.html` (DD-9) |
| `fixed_rule_kinds_additive` | only the five integration kinds are used; no new kind (DD-12) |
| `rule_id_and_record_format`, `shared_rule_model_module` | every rule is built with `rule_model.make_rule`, ids in the standing form (DD-12) |
| `state_and_component_side_of_a_rule` | records the component side only; state facts are linked, not re-derived (DD-2, DD-3, DD-14) |
| `transition_links_to_operations` | an operation page lists the transitions that name it (DD-13 a) |
| `transition_value_one_call_level` | `derive` is traced one call level (DD-11) |
| `generated_ste_explanation` | one fixed STE template per integration kind, and one for the operation summary (DD-6) |

No proposal contradicts a standing ADR; no scoped override is needed.

**Open items from Phases 01 and 02:**

| # | Item | Resolution |
|---|---|---|
| O-1 | [O-1 \| Can the text scanner tie a call edge to the condition, guard or try block around it?] | resolved: conditions by `_guards`; three new readers decided in 03/3 ([DD-10](../decisions.md#dd-10)) |
| O-2 | [O-2 \| Which sample codebase proves the skill?] | carried to Phase 04: a new fixture (Phase 02) |
| O-3 | [O-3 \| How are event handler chains found?] | resolved in Phase 02; use decided in 03/7 ([DD-14](../decisions.md#dd-14)) |
| O-4 | [O-4 \| What is the layout of the behaviour layer?] | resolved in 03/2 ([DD-9](../decisions.md#dd-9)) |
| O-5 | [O-5 \| What is the id form of an integration rule?] | resolved in 03/5 ([DD-12](../decisions.md#dd-12)) |
| O-6 | [O-6 \| How far is a `derive` rule traced?] | resolved in 03/4 ([DD-11](../decisions.md#dd-11)) |
| O-7 | [O-7 \| What exactly does done mean?] | carried to Phase 04 |
| O-8 | [O-8 \| Does the rule model get a `call` element type?] | resolved in 03/1 ([DD-8](../decisions.md#dd-8)) |
| O-9 | [O-9 \| Which rules are in play for an operation?] | resolved in 03/6 ([DD-13](../decisions.md#dd-13)) |

**Kind confirmed:** feature (a new skill; no existing behaviour changes).

<a id="domain"></a>
### Domain understanding deepened

The Architect's 08:17 input asks the layer to *explain* behaviour. Put together, an operation page
answers four questions from facts that the layers already hold or that the new scanner adds:

| Question | Source | Provenance |
|---|---|---|
| What does the operation do, step by step? | `method_chains` (reached methods), the behaviour scan's call sites in line order, handler chains (DD-14) | declared |
| Which business rules trigger or block each step? | `gate`, `route`, `reject`, `sequence`, `derive` rules on the steps (DD-1, DD-10, DD-12) | declared, or inferred with a reason |
| Which conditions and constraints apply on the way? | the rules' conditions as written; request attributes and validators (DD-3, DD-10); data-store constraints of reached tables (DD-13 d) | declared / inferred |
| Which invariants are in play? | domain rules linked by id (DD-2, DD-13) | the link's own provenance |

The page opens with a generated STE paragraph built only from these rows (DD-6), so an agent can
read the behaviour without opening the code.

<a id="interview"></a>
## Interview

The delegate answered these questions under delegation (autonomous). Facts in the code were taken
from Phase 02.

**Round 1**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 03/1 | Does the rule model get a `call` element type for `governs`, documented in `rule-model.md` as an additive change? | — | binding (B-1) — record as ADR: yes; ref `<Component>.<Method>-><Component>.<Method>`; no code change in `rule_model.py`; format name unchanged | delegate: as proposed — basis: DD-1; `2026-12-14.format_changes_stay_additive`; `rule_model.py:87-88` — [DD-8](../decisions.md#dd-8) |
| 03/2 | Is the behaviour layer written to `ontology/behaviour/<codebase>/` with `behaviour.json`, `summary.md`, `operations/<Component>.<Operation>.md`, `view.html`, `certified.json`, `proposals.json`, and a Behaviour section in the index? | — | binding (B-1) — record as ADR: yes | delegate: as proposed — basis: `2026-12-19.domain_layer_layout`; `2026-12-13.layer_aware_ontology_index`; DD-6 — [DD-9](../decisions.md#dd-9) |
| 03/3 | Does the scanner add three readers (early `return`, `try`/`catch`/`finally`, FluentValidation validators) and take request attributes from `components.json` as `inferred` rejects? | — | yes; everything else is listed under what it cannot see | delegate: proposal taken (MATERIAL — unconfirmed) — basis: Phase 02 per-kind table; `rule-model.md` kinds; DD-3 — [DD-10](../decisions.md#dd-10) |
| 03/4 | Is a `derive` rule traced one call level, like a transition value? | — | yes: a local from an earlier call's result, or an expression over parameters and locals; weaker provenance | delegate: as proposed — basis: `2026-12-19.transition_value_one_call_level` — [DD-11](../decisions.md#dd-11) |
| 03/5 | Are integration rule ids built per kind as `gate:<From>-><To>#<hash>`, `route:<From>#<hash>`, `reject:<From>#<hash>` / `reject:<Model>@<Validator>` / `reject:<Model>.<Property>@<Attribute>`, `sequence:<From>@catch#<hash>` / `sequence:<Event>=><Handler>.<Method>`, `derive:<From>-><To>.<parameter>`? | 03/1 | binding (B-1) — record as ADR: yes | delegate: proposal taken (MATERIAL — unconfirmed) — basis: `2026-12-19.rule_id_and_record_format`; DD-1 — [DD-12](../decisions.md#dd-12) |
| 03/6 | Are the rules in play for an operation (a) domain rules naming it, (b) `state-dependent` rules in its chain (`declared` link), (c) lifecycle, invariant, side-effect and visibility rules of reached entities (`inferred`), (d) data-store constraints of reached tables (`inferred`)? | — | binding (B-1) — record as ADR: yes, linked, never copied | delegate: proposal taken (MATERIAL — unconfirmed) — basis: log.md 08:17; DD-6; Phase 02 Data Model — [DD-13](../decisions.md#dd-13) |

**Round 2**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 03/7 | Does an operation's page include the handler chains of the events it raises, as `sequence:<Event>=><Handler>.<Method>` rules? | 03/5 | yes; from domain `reaction` rules, or the scan's own `events` facts without a domain layer | delegate: as proposed — basis: `2026-12-19.state_and_component_side_of_a_rule` — [DD-14](../decisions.md#dd-14) |

<a id="open-items"></a>
## Open Items

| # | Item | Phase |
|---|---|---|
| O-2 | [O-2 \| Which sample codebase proves the skill?] — a new fixture with gates, routes, rejects (throw, early return, validator, attributes), compensation, derived arguments and an event handler | 04 |
| O-7 | [O-7 \| What exactly does done mean?] — acceptance scenarios, STE templates, depth of the reader changes | 04 |
| DD-10 | [DD-10 \| Three new readers: early return, try/catch/finally, FluentValidation validators] — MATERIAL — unconfirmed | review |
| DD-12 | [DD-12 \| Integration rule ids per kind] — MATERIAL — unconfirmed, binding | review |
| DD-13 | [DD-13 \| Which rules are in play for an operation, and with which provenance] — MATERIAL — unconfirmed, binding | review |

<a id="readiness"></a>
## Definition of Ready

| Criterion | Met | Evidence |
|---|---|---|
| Every ADR has a compliance response | yes — exception applies | all eight are binding placeholders (`status: PENDING`, `reach: binding`): they get their response when decided |
| Open questions resolved or escalated | yes | O-1, O-3–O-6, O-8, O-9 resolved; O-2, O-7 carried to Phase 04 (Open Items) |
| Project Conventions Confirmation complete | yes | Phase 02 [conventions](../phase-02-code-analysis/phase.md#conventions) |
| Domain understanding sufficient for a plan | yes | [Domain understanding deepened](#domain); layout, ids, readers, in-play set decided |
| No ambiguity that misleads the plan | yes | the MATERIAL — unconfirmed proposals are explicit and reversible before Phase 05 |
| Phase 01 items for 02/03 resolved, kind confirmed | yes | Open-items table; kind: feature |
| Prototypes | n/a | none run (`prototypes: 0`) |
| Readiness signalled by the delegate | yes | this table; basis: the decisions above |

Definition of Ready satisfied. All criteria met. Ready for Phase 04 upon approval by the Architect or its delegate.

<a id="outcome"></a>
## Outcome

Eight binding decisions now have placeholders for the review round; the analysis complies with all
seventeen standing ADRs in scope; the open items are resolved except the fixture and the acceptance
scenarios, which Phase 04 settles.
