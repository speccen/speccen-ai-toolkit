---
type: Specification
status: COMPLETE
description: The arch-ontology-components-behaviour skill — integration rules on call chains and one explanatory page per operation, assembled from Phases 01–04
---

<a id="top"></a>
# arch-ontology-components-behaviour — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md) · [HTML](./specification.html) · [Reference (outcome)](./reference.html)

---

Reduced projection of [specification.html](./specification.html). The phase files are the
source: [01](../phase-01-feature-analysis/phase.md) · [02](../phase-02-code-analysis/phase.md) ·
[03](../phase-03-compliance-review/phase.md) · [04](./phase.md).

<a id="built"></a>
## 1. What is being built

The system ontology has three layers: data stores, components and domain (state rules). This
feature adds the fourth layer, **behaviour**. The behaviour layer records the **integration
rules** of a .NET / EF Core codebase. An integration rule controls how one component calls the
next along the call chain of an operation. There are five kinds:

| Kind | The rule says |
|---|---|
| `gate` | the next component call happens only if the rule holds |
| `route` | the rule chooses which component is called |
| `reject` | the rule ends the operation |
| `sequence` | the rule sets the order of calls, or undoes earlier calls |
| `derive` | the rule computes what the next call receives |

The Architect asked that the layer explains behaviour: "the ontology detailts needs to explain
the behaviour, the business rules triggering the behaviour, the conditions and contraints,
invariants in play, ...". So each operation gets one page. The page shows:

1. the steps of the operation, as a call tree;
2. the rules that trigger, block, route, end or feed each step;
3. the conditions and constraints on the way;
4. the invariants in play, linked to the domain and data-store layers.

The layer is an inventory for AI agents and skills first and for people second. It records
facts with provenance, not verdicts.

Out of scope: the business capability layer; languages other than C#; any change to what the
data-store, components or domain skills read; configuration values.

<a id="exists"></a>
## 2. What already exists

- `arch-ontology-components` writes `components.json`: components, operations, calls,
  `method_chains` and data links. It keeps **one call record per caller and callee**, at the
  first call site. A second call site of the same pair has no record of its own.
- `arch-ontology-components-domain` writes `domain.json`: state rules in the shared rule
  format. Its scanner has text helpers that find the conditions around any statement
  (`_guards`) and every method call with its arguments (`_invocations`).
- No code reads `try` / `catch` / `finally`, early `return` statements or validator classes.
- `skills/arch/rule_model.py` already knows the five integration kinds. Its documented element
  types have no `call`.
- No fixture or sample has an integration rule between components.

<a id="decisions"></a>
## 3. Decisions and constraints

| Decision | Source |
|---|---|
| Every integration rule is anchored on its operations and the call edges it governs | DD-1, ADR `rules_anchored_on_operations_and_call_edges` (pending) |
| An integration rule that reads a state links to the domain rule by its id | DD-2, ADR `integration_rules_link_domain_rules_by_id` (pending) |
| Request validation at an operation's entry is `reject`; conditions on an entity stay domain `invariant` | DD-3, ADR `request_validation_is_reject` (pending) |
| The skill requires the components layer and reads the domain layer when it exists | DD-4 |
| The same readers as the domain layer are wired in | DD-5, DD-16 |
| Each operation page explains its behaviour | DD-6, ADR `operation_page_explains_behaviour` (pending) |
| The scanner finds every call site itself and matches it to the call record | DD-7 |
| The rule model gets a `call` element type, additively | DD-8, ADR `call_element_type` (pending) |
| The layer is written to `ontology/behaviour/<codebase>/`, one page per operation | DD-9, ADR `behaviour_layer_layout` (pending) |
| Three new readers: early return, `try`/`catch`/`finally`, FluentValidation | DD-10 |
| A `derive` rule is traced one call level | DD-11; standing `transition_value_one_call_level` |
| Integration rule ids per kind | DD-12, ADR `integration_rule_ids` (pending) |
| The rules in play for an operation, with their link provenance | DD-13, ADR `rules_in_play` (pending) |
| Handler chains of raised events are steps of the operation | DD-14; standing `state_and_component_side_of_a_rule` |
| Sample, needs attention, view | DD-15, DD-17, DD-18 |

The design complies with seventeen standing decisions (Phase 03 ADR table): among them the
shared rule model, stable rule ids, provenance on every link, the certification file, the
layer-aware index, configuration values never recorded and the generated STE explanation.

<a id="how"></a>
## 4. How it will be built

The skill has the four scripts of every layer skill. `scan_behaviour.py` finds every call site,
its conditions, early returns and `try` context, its arguments, the validators and the events.
`behaviour_model.py` matches the sites to the call records, builds the rules, links them to the
domain layer and puts each operation together. `render_behaviour_view.py` writes `view.html`.
`inspect_behaviour.py` checks the inputs, writes the files and rebuilds the index.

Plan phases, each with its reason:

| Phase | What | Why |
|---|---|---|
| 1 | fixture, seams, failing tests | each Proof test must fail on an assertion first |
| 2 | rule model and index | the format and the index accept the layer before the first writer |
| 3 | behaviour scanner | the rules sit on call sites that the components layer records once only |
| 4 | behaviour model | sites become rules, links and operations |
| 5 | pages, view, entry script | agents read pages, people read the view |
| 6 | skill, readers, sample | the layer must be found and used |
| 7 | validation | the whole suite passes and every generated sentence is read |

<a id="requirements"></a>
## Requirements & acceptance scenarios

### Requirement R-1: The rule model has a `call` element type
The system SHALL accept and document `call` as an element type of `governs`, without a format change.

#### Scenario: a gate on a call
- WHEN a `gate` rule has `governs` `{"type": "call", "ref": "OrderManager.Place->ReviewAccess.Flag"}`
- THEN `rule_model.validate` reports no problem, and `rule-model.md` lists `call` and one id example per integration kind

### Requirement R-2: The components layer is required; the domain layer is read when present
The system SHALL stop without the components layer, read the domain layer when it exists, and record the SHA-256 of each layer it read.

#### Scenario: missing components layer
- WHEN `components/<codebase>/components.json` does not exist
- THEN the exit code is 2, the message names `/speccen:arch-ontology-components`, and nothing is written

#### Scenario: foreign domain layer
- WHEN `domain.json` has another format
- THEN the exit code is 2

#### Scenario: no domain layer
- WHEN no `domain.json` exists
- THEN the run succeeds, `domain_sha256` is `null`, and needs attention names the missing domain layer

### Requirement R-3: Every call site is found
The system SHALL find every call site of a component call, with its own location, and match it to the call record of its caller and callee.

#### Scenario: two sites of one pair
- WHEN `OrderManager.Place` calls `OrderAccess.Cancel` in a `catch` block and, through `Fulfil`, in a `switch`
- THEN both sites are found with their own file and line, and both match `call:OrderManager.Place->OrderAccess.Cancel`

### Requirement R-4: Gates
The system SHALL record a call under a condition with no other calling branch as a `gate` rule, with the condition as written.

#### Scenario: review gate
- WHEN `Place` calls `ReviewAccess.Flag` inside `if (order.Total > 1000)`
- THEN `gate:OrderManager.Place->ReviewAccess.Flag#<hash>` exists, `declared`, with the condition at its line

### Requirement R-5: Routes
The system SHALL record an `if`/`else` chain or a `switch` whose branches call different components as one `route` rule with its branches.

#### Scenario: route by if and else
- WHEN `Place` calls `VipDeskAccess.Notify` if `customer.IsVip` and `MailAccess.Send` otherwise
- THEN one route has the two branches, and neither call has a gate

#### Scenario: route by switch on a state
- WHEN `Fulfil` switches on `order.Status`, `Paid` calls `ShippingAccess.Ship` and `Draft` calls `OrderAccess.Cancel`
- THEN `route:OrderManager.Fulfil#<hash>` has the two branches and governs `OrderManager.Fulfil` and `OrderManager.Place`

### Requirement R-6: Rejects
The system SHALL record throw guards and early returns before a later call, validators, and validation attributes on request models as `reject` rules.

#### Scenario: throw and early return
- WHEN `Place` throws `ArgumentException` if `req.Quantity > 50`, and returns if `customer.IsBlocked`
- THEN one reject has `throws` `ArgumentException`, and one reject has `returns`

#### Scenario: validator and attribute
- WHEN `PlaceOrderValidator` checks `PlaceOrderRequest`, and `Quantity` has `[Range(1, 100)]`
- THEN `reject:PlaceOrderRequest@PlaceOrderValidator` governs `OrderManager.Place`, and `reject:PlaceOrderRequest.Quantity@Range` has a `declared` point and an `inferred` operation link with its reason

#### Scenario: validator of an unused model
- WHEN `OrphanValidator` checks a model that no operation takes
- THEN needs attention lists it, and no rule is recorded for it

### Requirement R-7: Sequences
The system SHALL record a `catch` or `finally` block that calls a component, and the handler chain of a raised event, as `sequence` rules.

#### Scenario: compensation
- WHEN `PaymentAccess.Charge` sits in a `try` whose `catch` calls `OrderAccess.Cancel`
- THEN `sequence:OrderManager.Place@catch#<hash>` has `protects` `PaymentAccess.Charge` and `undoes` `OrderAccess.Cancel`

#### Scenario: event handler chain
- WHEN `ShippingAccess.Ship` publishes `OrderShipped` and `OrderShippedHandler` handles it
- THEN `sequence:OrderShipped=>OrderShippedHandler.Handle` holds the handler chain, which reaches `MailAccess.Send`

#### Scenario: empty catch
- WHEN a `catch` block calls nothing and does not rethrow
- THEN needs attention lists it, and no sequence rule is recorded for it

### Requirement R-8: Derived arguments
The system SHALL record an argument computed from an earlier call or an expression as a `derive` rule, traced one call level.

#### Scenario: price from the pricing engine
- WHEN `Place` passes `price`, the result of `PricingEngine.Quote`, to `OrderAccess.Create`
- THEN a `derive` rule has the argument `price`, the callee parameter and the source `PricingEngine.Quote`

#### Scenario: plain parameter
- WHEN an argument is a plain parameter such as `req.CustomerId`
- THEN no derive rule is recorded for it

### Requirement R-9: Links to the domain layer
The system SHALL link an integration rule whose condition reads a state property to the domain rules by id, with the weaker provenance.

#### Scenario: switch on a state
- WHEN the domain layer exists
- THEN the `Fulfil` route links to `lifecycle:Order.Status` and `state-dependent:Order.Status@OrderManager.Fulfil`

#### Scenario: no domain layer
- WHEN no domain layer exists
- THEN the same route has no links

### Requirement R-10: Rules in play
The system SHALL list, per operation, the domain rules and data-store constraints in play, each with its link provenance.

#### Scenario: in play for Place
- WHEN the operation is `OrderManager.Place`
- THEN it lists the transition to `Shipped` (rule provenance), the `Fulfil` state-dependent rule (`declared`), `lifecycle:Order.Status` (`inferred`, "the chain reaches its table"), and `ck_order_total` and the foreign key on `customer_id` (`inferred`)

### Requirement R-11: Operation pages explain behaviour
The system SHALL write one page per operation with an STE explanation and the sections Steps, Rules triggering the behaviour, Conditions and constraints, and Invariants in play.

#### Scenario: Place page
- WHEN the run ends
- THEN `operations/OrderManager.Place.md` has the four sections, and its explanation names `ReviewAccess.Flag` and `order.Total > 1000`

#### Scenario: sentence length
- WHEN any `explanation` in `behaviour.json` is read
- THEN each sentence has at most 20 words outside code spans, and every rule has an explanation

### Requirement R-12: Deterministic, safe, certifiable outputs
The system SHALL write the same bytes for the same code, refuse to write a configuration value, and apply certifications.

#### Scenario: files and determinism
- WHEN the skill runs twice on the fixture
- THEN `behaviour.json`, `summary.md`, the operation pages and `view.html` are identical, and a stale operation page is deleted

#### Scenario: configuration value
- WHEN an output would contain an `appsettings` value
- THEN the exit code is 4 and nothing is written

#### Scenario: certification
- WHEN `certified.json` lists a rule id and an unknown id
- THEN the rule is `certified`, and the unknown id is listed as stale; every rule passes `rule_model.validate`

### Requirement R-13: The index shows the behaviour layer
The system SHALL add a Behaviour section to `index.md` and count behaviour inventories in the store line, and leave the other sections unchanged.

#### Scenario: index
- WHEN the skill writes its layer
- THEN `index.md` links `behaviour/<codebase>/summary.md`, the other sections are unchanged, and the store line names "1 behaviour inventory"

### Requirement R-14: A view for people
The system SHALL write one self-contained `view.html` that uses the full window width.

#### Scenario: view
- WHEN `view.html` is opened
- THEN it has no external link or script, no `max-width` on the body, and one card per operation with its explanation and rule ids

### Requirement R-15: Readers know the behaviour layer
The system SHALL name the behaviour layer in the readers: the system-ontology reference, `code-review`, `arch-data-probe`, the durable-store reference and the domain skill.

#### Scenario: readers
- WHEN the reader files are read
- THEN each names the behaviour layer as DD-16 states, the skill names what it cannot see, and the guardrail check passes

### Requirement R-16: A worked example
The system SHALL ship a behaviour sample that its `make_sample.py` regenerates exactly, on the extended realistic sample.

#### Scenario: sample
- WHEN `make_sample.py` runs
- THEN the committed files are regenerated exactly, `BookingManager.Book` has a gate, a reject, a sequence and a derive rule, and the components and domain samples regenerate exactly too
