---
type: Reference
phase: "08 — Reference"
status: COMPLETE
description: Technical reference of the behaviour layer skill — reduced projection of reference.html
---

# arch-ontology-components-behaviour — Reference

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

> Reduced view. [reference.html](./reference.html) is the full, authoritative reference, with the diagrams.

| Fact | |
|---|---|
| **4** | ontology layers (behaviour is new) |
| **5** | integration kinds: gate, route, reject, sequence, derive |
| **13 / 17** | rules on the fixture / the harbour_events sample |
| **138** | tests in tests/arch-ontology (+21) |
| **8** | ADRs decided; 23 delegated decisions adopted |
| **v26.1220.3** | merged as PR #70, 5629946 |

<a id="glance"></a>
## 1. At a glance

The system ontology records facts about a system for agents and people. It had three layers: data stores, components and domain. This skill adds the fourth layer, **behaviour**.

The behaviour layer records the **integration rules** of a .NET / EF Core codebase. An integration rule controls how one component calls the next along the call chain of an operation. Each operation gets one page that explains its steps, the rules that trigger them, the conditions and constraints, and the invariants in play.

*L1 diagram — see reference.html.* **The skill reads the code as text and the lower layers as JSON.** It writes `behaviour/<codebase>/`. It never builds or runs the code and never connects to a database.

<a id="layers"></a>
## 2. The layers it reads

*L2 diagram — see reference.html.* **The components layer is required; the domain layer is optional.** The data store's `schema.json` gives the constraints of the tables a chain reaches. The behaviour layer records the SHA-256 of each layer it read, so a newer layer shows as a different hash.

| File | For | Content |
|---|---|---|
| `behaviour.json` | scripts | format `speccen.ontology.behaviour/1`; rules in `speccen.ontology.rules/1`; operations; sites; needs attention; stale certifications; counts |
| `summary.md` | agents | counts, the operations, the rules by kind, needs attention |
| `operations/<Component>.<Operation>.md` | agents | one page per operation (section 6) |
| `view.html` | people | one card per operation with its call tree, the rule tables |
| `certified.json` | the person | certified rule ids, read on every run |
| `proposals.json` | the agent | proposed STE statements, read on every run |

<a id="kinds"></a>
## 3. The five integration kinds

| Kind | The rule says | Id form | Found from |
|---|---|---|---|
| `gate` | the next call happens only if the rule holds | `gate:<From>-><To>#<hash of the condition>` | an `if` around one call, with no `else` call |
| `route` | the rule chooses which component is called | `route:<From>#<hash>`, with `branches` | an `if`/`else if`/`else` chain or a `switch` whose branches call different components |
| `reject` | the rule ends the operation | `reject:<From>#<hash>`; `reject:<Model>@<Validator>`; `reject:<Model>.<Prop>@<Attr>` | a guard that throws or returns early; a FluentValidation validator; a validation attribute on a model an operation takes |
| `sequence` | the rule sets the order of calls, or undoes calls | `sequence:<From>@catch#<hash>`, `@finally#<hash>`; `sequence:<Event>=><Handler>.Handle` | a `catch` that calls a component (compensation); a `finally`; an event handler chain |
| `derive` | the rule computes what the next call receives | `derive:<From>-><To>.<parameter>` | an argument from a local whose value came from another component call, traced one call level |

Every rule is a record of the shared rule model (`skills/arch/rule_model.py`). `governs` holds its operations, call edges, components and models. `enforced_at` holds each point with `file:line` and provenance. `links` holds the domain rules it depends on. Each rule has a generated STE `explanation` and an optional agent `statement`. The same code gives the same ids on every run.

```json
{
  "id": "gate:BookingManager.Book->BillingManager.Invoice#2425a422",
  "kind": "gate", "family": "integration", "provenance": "declared",
  "condition": "price > 0",
  "governs": [
    {"type": "operation", "ref": "BookingManager.Book"},
    {"type": "call", "ref": "BookingManager.Book->BillingManager.Invoice", "provenance": "declared"},
    {"type": "component", "ref": "BillingManager"}, {"type": "component", "ref": "BookingManager"}
  ],
  "enforced_at": [{"source": "code", "file": "Managers/BookingManager.cs", "line": 47,
                   "text": "price > 0", "provenance": "declared"}],
  "explanation": "`BookingManager.Book` calls `BillingManager.Invoice` only when `price > 0` is true.",
  "statement": {"text": "A free booking gets no invoice.", "provenance": "inferred"}
}
```

<a id="inside"></a>
## 4. Inside the skill

*L3 diagram — see reference.html.* **All new code is in accent.** The scanner reuses the domain scanner's text helpers, which reuse the components scanner. The model turns the scanner's facts into rules, then builds the operations from the components layer's `method_chains`.

*argument diagram — see reference.html.* **Call sites come from the scanner, not from `components.json`.** The components layer keeps one call record per caller and callee, at the first site. The scanner finds every site with its branch and `try` context, and the model matches each site to the record.

### Component API

There is no business service contract: the skill is a set of scripts behind one entry script. The functions below are the internal API that tests and the sample builder call.

| Function | Purpose |
|---|---|
| `scan_behaviour.scan(root)` | the facts: types with receivers, methods with sites, chains, exits, tries and locals, validators, events |
| `behaviour_model.build(facts, components, domain=None, schema=None, certified=None, proposals=None, components_sha256=None, domain_sha256=None)` | the model of `behaviour.json` |
| `behaviour_model.explain(rule)`, `explain_operation(model, op)` | the generated STE explanations |
| `behaviour_model.render(model)`, `pages(model)` | the JSON text and the Markdown pages |
| `render_behaviour_view.render(model)` | `view.html` |
| `inspect_behaviour.write_layer(onto, model, secrets)`, `main(argv)` | the leak check, the write and the index; the entry point with exit codes 0, 2, 4 |

<a id="run"></a>
## 5. One run, call by call

*L4 diagram — see reference.html.* **One run of the skill.** The preconditions stop the run before any scan. The leak check stops it before any write.

| Exit | Meaning |
|---|---|
| 0 | written |
| 2 | usage or input error: no folder, no or foreign `components.json`, a foreign `domain.json`, an unknown data store, a bad JSON file |
| 4 | an output would contain a configuration value; nothing written |

<a id="page"></a>
## 6. The operation page

The Architect asked that the layer explains behaviour: the business rules that trigger it, the conditions and constraints, the invariants in play. So each operation gets one page with a fixed structure.

| Section | What it holds |
|---|---|
| Explanation | one STE text from the steps, the rules and the in-play facts |
| Steps | the call tree: calls, own methods, exits, published events with their handlers; each with `file:line` and its rules |
| Rules triggering the behaviour | every integration rule of the operation, with its explanation, where, provenance, the domain rules it depends on, and its statement |
| Conditions and constraints | the conditions of its rules, the validators and attributes, and the checks, unique keys and foreign keys of the reached tables |
| Invariants in play | the domain rules in play, with the link provenance and the reason |

### Rules in play

| Source | Which rules | Link provenance |
|---|---|---|
| (a) domain | transitions and reactions that name the operation | the rule's own |
| (b) domain | state-dependent rules whose method the chain reaches, own methods included | `declared` |
| (c) domain | lifecycle, invariant, side-effect and visibility rules of an entity whose table the chain reaches | `inferred` — "the chain reaches its table" |
| (d) data store | checks, unique keys and foreign keys of the reached tables | `inferred` |

A rule whose condition reads a state property links to the domain rule by its id. The link goes to `lifecycle:<E>.<P>`, to `state-dependent:<E>.<P>@<method>`, or to a transition or invariant at the same point. A link has the weaker provenance of the two.

<a id="why"></a>
## 7. What was decided, and why

*argument diagram — see reference.html.* **The boundary between the two rule skills.** Validation that ends an operation is a behaviour `reject`. A condition that must always hold for an entity stays a domain `invariant`.

| Decision (ADR) | Status | Rejected alternatives | Verdict |
|---|---|---|---|
| `rules_anchored_on_operations_and_call_edges` | DECIDED | anchor on the component method only; on operations only | required: readers find a rule from an operation or a call |
| `integration_rules_link_domain_rules_by_id` | DECIDED | copy the state facts; join by element names | required: one source per fact |
| `request_validation_is_reject` | DECIDED | all validation is reject; all validation is invariant | required: one owner per rule |
| `operation_page_explains_behaviour` | DECIDED | a flat rule catalogue with no per-operation explanation; copy the domain and data-store facts into each page | required: the Architect's request |
| `call_element_type` — `call` in the rule model, additively | DECIDED | the call edge in `enforced_at` text only; a new format `rules/2` | required for anchoring on call edges |
| `behaviour_layer_layout` — one page per operation | DECIDED | one page per component; one page per rule | placement choice |
| `integration_rule_ids` | DECIDED | sequential ids; ids from `file:line` | required: stable across runs |
| `rules_in_play` | DECIDED | only rules that name the operation; every rule of every reached entity as `declared` | required: honest provenance |

| Delegated decision | Status | Basis |
|---|---|---|
| DD-4 — the components layer is required; the domain layer is read when present | ADOPTED | the domain skill's same precondition |
| DD-7 — the scanner finds every call site and matches it to the call record by id | ADOPTED | `component_model.py:409` keeps one record per caller and callee; the other skills' extraction stays unchanged |
| DD-11 — a `derive` rule is traced one call level | ADOPTED | standing decision `2026-12-19.transition_value_one_call_level` |
| DD-14 — an operation includes the handler chains of the events it raises | ADOPTED | standing decision `2026-12-19.state_and_component_side_of_a_rule` |
| DD-17 — needs attention lists facts only | ADOPTED | the domain skill's rule: facts, no verdicts |
| DD-18 — the view shows each operation as a call tree with rule badges | ADOPTED | standing decision `2026-12-19.domain_view_rendered_in_python` |

All 23 delegated decisions were adopted in the review round. The full list is in the bundle's `decisions.md`.

<a id="deviations"></a>
## 8. Deviations

| Deviation | Planned | Actual | Decision |
|---|---|---|---|
| 1 | `rule-model.md` documents `call` | it also documents `model` and per-element provenance | APPROVED (delegated); DD-19 |
| 2 | the plan's list of readers | `README.md`, `ARCHITECTURE.md` and the governing skill also name the skill | APPROVED (delegated); DD-20 |
| 3 | the guardrail lock changes only planned sentences | it also takes four sentences that `main` already missed | APPROVED (delegated); DD-21; lesson graduated |
| 4 | needs attention lists any attributed request model no operation takes | attribute rejects only on models an operation takes; DTOs between components give no rule | APPROVED (delegated); DD-22; lesson graduated |
| 5 | T-13 and T-16 as first written | setup corrected (a copy filter, a missing-file check); assertions unchanged | APPROVED (delegated); DD-23 |

<a id="tests"></a>
## 9. Testing

| Test | Proves |
|---|---|
| T-1 | the rule model accepts a `call` element; `rule-model.md` lists it with one id example per kind |
| T-2 | no `components.json`: exit 2, nothing written |
| T-3 | both call sites of one caller and callee are found, each with its own context |
| T-4 … T-8 | one test per kind: gate, route, reject, sequence, derive, on the fixture |
| T-9 | rules link to domain rules by id |
| T-10 | the rules in play of an operation, with their provenance |
| T-11 | the operation page sections and the STE explanations (at most 20 words per sentence) |
| T-12 | outputs exist; two runs give identical bytes; a stale page is deleted; the leak check exits 4 |
| T-13 | the index gets a Behaviour section; the other sections do not change |
| T-14 | the view: no network, no script, full width, one card per operation |
| T-15 | the readers name the layer |
| T-16 | the sample regenerates exactly |
| T-17 | none: the existing suites of the other layers cover them |

16 proof-1 tests (21 test methods) and one `none` row, at test level light. Run: `python3 -I -m unittest discover -s tests/arch-ontology`.

<a id="limits"></a>
## 10. What it cannot see

- Conditions in other forms: ternaries, pattern matching with `is`, LINQ predicates, and nested `if` chains beyond the innermost one around a call.
- Values traced further than one call.
- Events raised through other methods than `Publish`, `Send`, `AddDomainEvent` and `Raise`; delegates and C# events.
- Resilience and pipelines: Polly, middleware, action filters, MediatR pipeline behaviours.
- Validation outside FluentValidation and the listed attributes, and whether model binding runs.
- Reflection, configuration-driven flows, raw SQL, stored procedures, triggers and table data.

These rules are missing, not wrong. The skill text tells the agent to say so when it matters.

A later change, `2026-12-20.behaviour_ontology_navigation` (PR #73), rewrote the view and added links between the layers and state changes on steps. This reference describes the skill as merged in PR #70.

<a id="refs"></a>
## 11. References

| Source (at 5629946) | What |
|---|---|
| `skills/arch/arch-ontology-components-behaviour/SKILL.md` | rules, steps, exit codes, layout, what it cannot see |
| `…/scripts/scan_behaviour.py:87-253` | `_chains`, `_exits`, `_tries`, `_initializers`, `_argument`, `_sites`, `scan` |
| `…/scripts/behaviour_model.py:165-528` | `build`: site resolution (208), rules per method (229), validators (337), handler chains (373), certification (398), operations (413) |
| `…/scripts/behaviour_model.py:530-620` | `explain`, `explain_operation` |
| `…/scripts/behaviour_model.py:662-750` | `summary_page`, `operation_page`, `pages` |
| `…/scripts/inspect_behaviour.py:72-171` | `write_layer`, `main` |
| `skills/arch/rule-model.md` | the `call` element, integration keys, id examples |
| `tests/arch-ontology/test_behaviour_ontology.py` | T-1 … T-16 |

Intent: [the specification](../phase-04-specification/specification.md) — what this change set out to build. This reference is the outcome.

Decisions: the eight ADRs above, in the durable store under `.speccen/decisions/2026-12-20.*`; lessons `2026-12-20.attribute_reject_only_on_operation_request` and `2026-12-20.compare_guardrail_lock_with_main`.
