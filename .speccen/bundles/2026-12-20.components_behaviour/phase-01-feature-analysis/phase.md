---
type: Phase
phase: "01 — Feature Analysis"
status: COMPLETE
description: The arch-ontology-components-behaviour skill that inventories the integration rules (gate, route, reject, sequence, derive) along the operations' call chains of a .NET / EF Core codebase, in the shared rule model, for agents
---

<a id="phase-top"></a>
# arch-ontology-components-behaviour — Feature Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| — | — | No extensions for this phase |

<a id="feature-description"></a>
## Request Description

### Request Summary

**Kind:** feature.

The Architect: "next is the arch-ontology-components-behaviour". The request is the second of
the two business-rule skills that the Architect proposed in the domain bundle
(`bundles/2026-12-19.components_domain/log.md` 21:42: "therefore I see tend to see two additional
skills: (1) arch-ontology-components-behaviour, and (2) arch-ontology-components-domain"). The
domain skill and the shared rule model are merged (PR #67). The domain reference names this
bundle as next: "`arch-ontology-components-behaviour`, the integration family (gate, route,
reject, sequence, derive), in the same rule format. It reads this layer's transitions and the
state side of each state-dependent rule." (`features/2026-12-19.components_domain/reference.md:193`).

The skill inventories the **integration rules** of a .NET / EF Core codebase: the business rules
that, in the Architect's words, "should drive the behaviour of component integration"
(domain log 21:42). An integration rule sits on an operation's call chain and controls how one
component calls the next. The five kinds are fixed by the shared rule model
(`skills/arch/rule-model.md` → Families and kinds; standing decision
`2026-12-19.fixed_rule_kinds_additive`):

| Kind | The rule says |
|---|---|
| `gate` | the next component call happens only if the rule holds |
| `route` | the rule chooses which component is called |
| `reject` | the rule ends the operation |
| `sequence` | the rule sets the order of calls, or undoes earlier calls |
| `derive` | the rule computes what the next call receives |

The skill also records the **component side** where a state rule meets integration (standing
decision `2026-12-19.state_and_component_side_of_a_rule`): a state check that changes which
component is called, and the handler chain that an event raised by a transition starts.

It writes every rule as a record of the shared model (`skills/arch/rule_model.py`,
`speccen.ontology.rules/1`; standing decisions `2026-12-19.shared_rule_model_module`,
`2026-12-19.rule_id_and_record_format`), with stable ids, enforcement points with `file:line` and
provenance, and a generated STE `explanation` (standing decision
`2026-12-20.generated_ste_explanation`). Like every `arch-ontology-*` skill it records facts, not
verdicts, laid out for agents first: per-element pages, a source `.json` and a `view.html`. It
wires the readers in, as the domain bundle did.

**Done when:** open, settled in Phase 04. Proposed: running `arch-ontology-components-behaviour`
on a .NET / EF Core codebase that has a components layer writes a behaviour inventory. Every
integration rule of the five kinds that the codebase contains is recorded in the shared model,
on the operations and call edges it governs, with its enforcement points, provenance and STE
explanation, and linked to the domain rules it depends on where a domain layer exists. Agents and
speccen skills find and load it through the ontology index and `references/system-ontology.md`.

### Domain Context

The domain is speccen's system ontology: an inventory of a system under development for AI
agents, speccen skills and people. Its layers so far are the data store, the components (with
operations, call chains in `method_chains`, and links to tables and APIs) and the domain (state
rules). The behaviour layer is the last piece below the planned business capability layer: that
layer is built from operations and the rules that drive them (memory of the roadmap; domain
Phase 01 Domain Context).

The capability this bundle serves: an agent or skill can answer questions about how an operation
behaves across components without reading the whole codebase. Examples: "when does placing an
order not reach payment", "which component handles a refund, and on what condition", "what
undoes the reservation when the payment fails" and "what decides the price that the invoice
receives". Such rules are written as conditions, guard clauses, validators, try/catch blocks and
event handlers around the calls that `components.json` already records.

### Scope

**In scope:**

- the `arch-ontology-components-behaviour` skill for the integration family, all five kinds
  (`gate`, `route`, `reject`, `sequence`, `derive`);
- the component side of state-dependent behaviour and reactions (standing decision
  `2026-12-19.state_and_component_side_of_a_rule`);
- rules anchored on the components layer's operations and call edges, linked to domain rules by
  id where a domain layer exists ([DD-1](../decisions.md#dd-1), [DD-2](../decisions.md#dd-2));
- facts, not verdicts: an inventory laid out like the existing layers (pages, `.json`,
  `view.html`), certification and agent proposals as in the other layers;
- the readers wired in: `references/system-ontology.md`, `ontology_index.py`, and at least
  `code-review` and `arch-data-probe` ([DD-5](../decisions.md#dd-5)).

**Out of scope:**

- any change to the shared rule model other than additive (`2026-12-19.fixed_rule_kinds_additive`);
- the business capability layer;
- languages other than .NET / EF Core: the skill is anchored on the components layer, which reads
  .NET / EF Core only;
- any change to what `arch-ontology-data-store`, `arch-ontology-components` or
  `arch-ontology-components-domain` extract. A gap one of them has is named, not filled here.
- configuration values (standing decision `2026-12-13.configuration_values_never_recorded`):
  a retry count or a feature flag value is not recorded, only that the rule reads it.

**Unclear:** see [Open Questions](#open-items).

### Key Concepts & Terminology

| Term | Meaning, as the Architect uses it |
|---|---|
| business rule ("biz rule") | A rule of the business that the system enforces. Part of the system ontology: "an ontology is not an ontology if is not aware of biz rules" (domain bundle). |
| integration rule | A business rule that drives the behaviour of component integration: it gates, routes, rejects, sequences or derives along an operation's call chain. The subject of this bundle. |
| state rule | An internal state-handling rule that does not surface in behaviour. Recorded by `arch-ontology-components-domain`; read here, not written. |
| component integration | How components call each other along an operation's call chain, as `components.json` records it (`calls`, `method_chains`). |
| call edge | One call from a component method to another component's method, with its `file:line` in `components.json`. |
| component side / state side | Where a state rule meets integration, the domain layer records the state side and the behaviour layer the component side (standing decision `2026-12-19.state_and_component_side_of_a_rule`). |
| shared rule model | `skills/arch/rule_model.py` + `skills/arch/rule-model.md`, format `speccen.ontology.rules/1`. |
| inventory ("inventorize") | What every `arch-ontology-*` skill does: take stock of the system for AI agents and skills. Facts with provenance, no verdicts. |
| provenance | `declared`, `inferred`, `certified` (standing decision `2026-12-13.provenance_on_every_link`); a fact on two links has the weaker one. |

<a id="hypotheses"></a>
## Working Hypotheses

| # | Hypothesis | Confirms or refutes it | Phase |
|---|---|---|---|
| H-1 | The behaviour skill extends the standard-library C# text scanner and reuses the domain scanner's text helpers; no build, no Roslyn. The scanner declares the facts (conditions around call sites, guard clauses that throw or return, validator classes, try/catch around calls, handler registrations) and the agent proposes only what no rule matches. | Standing decisions `2026-12-13.code_layer_stdlib_scanner`, `2026-12-19.domain_scanner_reuses_text_helpers`. Phase 02 checks whether the text helpers can tie a call site to the condition and block that enclose it. | 02 |
| H-2 | Each call edge in `components.json` has a `file:line` that lets the scanner find the enclosing `if`/`switch`/`try` and the guard clauses before it in the same method. | Phase 02 reads `components.json` and the scanner's call records. | 02 |
| H-3 | Certification and agent proposals follow the domain layer: the person's `certified.json`, the agent's `proposals.json`, re-applied on every run. | Standing decision `2026-12-13.certification_file`; domain layer layout. Phase 02 checks whether the domain code can be reused. | 02 |
| H-4 | The output sits at `.speccen/architecture/ontology/behaviour/<codebase>/` with `behaviour.json`, `summary.md`, one page per operation, `view.html`, `certified.json` and `proposals.json`; `ontology_index.py` gets a Behaviour section. One page per operation, because integration rules live along an operation's chain. | Standing decisions `2026-12-19.domain_layer_layout`, `2026-12-13.layer_aware_ontology_index`. Phase 03 decides. | 02 / 03 |
| H-5 | Integration rule ids follow `<kind>:<subject>[@<where>][#<hash>]` with the call edge or operation as subject, for example `gate:OrderManager.Place->PaymentAccess.Charge#3f1c9a20`. | Standing decision `2026-12-19.rule_id_and_record_format`; `rule-model.md` → Ids names no integration examples. Phase 03 or 04 decides. | 03 / 04 |
| H-6 | Event handler chains can be found by text: handler interfaces (`INotificationHandler<T>`, `IConsumer<T>` and similar) and publish calls, and the domain layer's `reaction` rules name the event and its handler types. | Phase 02 reads the domain layer's `reaction` records and the sample codebase. | 02 |
| H-7 | A `derive` rule is traced one call level, like a transition value, with the weaker provenance. | Standing decision `2026-12-19.transition_value_one_call_level` ("the behaviour skill traces values by the same rule"). Phase 03 confirms the scope of `derive`. | 03 |
| H-8 | Each integration kind gets one fixed STE explanation template. | Standing decision `2026-12-20.generated_ste_explanation` ("the behaviour skill must explain its rules the same way"). Phase 04 plans the templates. | 04 |

<a id="open-items"></a>
## Open Questions

| # | Question | Phase |
|---|---|---|
| O-1 | [O-1 \| Can the text scanner tie a call edge to the condition, guard or try block around it?] Its limits shape which rules are `declared` and which only `inferred` (H-1, H-2). | 02 |
| O-2 | [O-2 \| Which sample codebase proves the skill?] Are the existing fixtures and realistic sample rich enough in conditional calls, validators, compensation and event handlers, or is a new fixture needed? (Lesson `2026-12-13.realistic_sample_finds_what_fixtures_miss`.) | 02 |
| O-3 | [O-3 \| How are event handler chains found, and does the domain layer already name the handlers?] (H-6) | 02 |
| O-4 | [O-4 \| What is the layout and the page unit of the behaviour layer?] (H-4) | 03 |
| O-5 | [O-5 \| What is the id form of an integration rule?] (H-5) | 03 / 04 |
| O-6 | [O-6 \| How far is a `derive` rule traced?] (H-7) | 03 |
| O-7 | [O-7 \| What exactly does done mean?] The acceptance scenarios, the STE templates (H-8), and the depth of the `code-review` and `arch-data-probe` changes ([DD-5](../decisions.md#dd-5)). | 04 |

None of them blocks Phase 02.

<a id="binding-decisions-for-phase-03"></a>
## Binding decisions for Phase 03

| DD | Subject | Tests that hold |
|---|---|---|
| [DD-1](../decisions.md#dd-1) | [DD-1 \| Every integration rule is anchored on the operations and the call edges it governs] | B-1 — the business capability layer and every reader find rules through these anchors |
| [DD-2](../decisions.md#dd-2) | [DD-2 \| An integration rule that depends on a state links to the domain rule by its id] | B-1 — sets how the behaviour and domain layers refer to each other; later layers follow it |
| [DD-3](../decisions.md#dd-3) | [DD-3 \| Validation on a request model at an operation's entry is a `reject` rule; validation on an entity stays a domain `invariant`] | B-1 — sets the boundary between the two rule skills, like `2026-12-19.state_and_component_side_of_a_rule`; B-6 — extends that standing decision |

<a id="interview"></a>
## Interview

The brief and the basis settle kind, problem, intended outcome and most of the scope: the
Architect named the skill and its purpose in the domain bundle, and the standing decisions fix the
kinds, the record, the boundary with the domain skill and the explanation rule. Done when stays
open for Phase 04. Facts in the code are recorded as hypotheses for Phase 02 and are not asked.
The delegate answered these questions under delegation (autonomous).

**Round 1**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 01/1 | Is every integration rule anchored on the operations whose chains it lies on and on the call edges it governs (caller method → callee method), with the condition as written in the code? | — | binding (B-1) — record as ADR: yes. `governs` holds the operations (from `method_chains`) and the call edges; `enforced_at` holds the condition, guard or block with its `file:line`. | delegate: as proposed — basis: domain log.md 21:42 "biz rules, as I see these, should drive the behaviour of component integration"; standing decision `2026-12-16.chain_for_every_contract_method` — [DD-1](../decisions.md#dd-1) |
| 01/2 | Does an integration rule whose condition reads a state link to the domain rule (lifecycle, transition or state-dependent) by its id? | — | binding (B-1) — record as ADR: yes, by the domain rule id, with the weaker provenance; without a domain layer the link is left out and the summary says so. | delegate: as proposed — basis: standing decisions `2026-12-19.rule_id_and_record_format` ("the later behaviour skill refer to rules by id"), `2026-12-19.transition_links_to_operations`, `2026-12-19.state_and_component_side_of_a_rule` — [DD-2](../decisions.md#dd-2) |
| 01/3 | Is validation of a request model at an operation's entry (validator classes, attributes on a request or DTO, guard clauses that throw) a `reject` rule, while a condition on an entity's own properties stays a domain `invariant`? | — | binding (B-1, B-6) — record as ADR: yes. What ends an operation before it calls the next component is `reject`; a condition over an entity's properties that must always hold is the domain skill's `invariant`. | delegate: as proposed — basis: `skills/arch/rule-model.md` → Families and kinds (`reject`: "the rule ends the operation"; `invariant`: "a condition over two or more properties … of one entity"); standing decision `2026-12-19.state_and_component_side_of_a_rule` — [DD-3](../decisions.md#dd-3) |
| 01/4 | Does the behaviour skill require a components layer, refuse to run without one, read the domain layer when it exists, and record the generation stamp of each layer it read? | — | yes; without a domain layer it runs, leaves out the domain links, and the summary names that gap | delegate: as proposed — basis: domain DD-3 (same precondition); `reference.md:193` "It reads this layer's transitions"; lesson `2026-12-14.viewer_or_taxonomy_change_makes_the_sample_stale` — [DD-4](../decisions.md#dd-4) |
| 01/5 | Are the same readers wired in as for the domain layer: `references/system-ontology.md`, `ontology_index.py`, `code-review` and `arch-data-probe`? | — | yes; the depth of each change is settled in Phase 04 | delegate: as proposed — basis: domain bundle scope (domain Phase 01, "the readers wired in"); purpose of every `arch-ontology-*` skill: "inventorize the system, useable for an AI agent, skill" (domain log) — [DD-5](../decisions.md#dd-5) |

<a id="outcome"></a>
## Outcome

The request is a feature: the `arch-ontology-components-behaviour` skill, which inventories the
five kinds of integration rule along the operations' call chains of a .NET / EF Core codebase, in
the shared rule model, anchored on the components layer and linked to the domain layer, for agents
and skills. Phase 02 starts from eight working hypotheses about the scanner, call-edge context,
certification, layout, ids, event handlers, value tracing and explanations. Three binding
decisions (DD-1, DD-2, DD-3) are carried to Phase 03.
