---
type: Specification
status: COMPLETE
description: Components domain — the shared rule model and arch-ontology-components-domain, assembled from Phases 01–04 (intent and acceptance scenarios)
---

# Components domain — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

> Outcome: [reference.html](./reference.html). Reduced projection of [specification.html](./specification.html). The phase files are the
> source: [01](../phase-01-feature-analysis/phase.md) · [02](../phase-02-code-analysis/phase.md) ·
> [03](../phase-03-compliance-review/phase.md) · [04](./phase.md).

## 1. What is being built

The system ontology describes the structure of a system: data stores and components. It does
not describe business rules. This feature adds the first rule layer.

- **A shared rule model** for two families of business rules. Integration rules drive how
  components call each other. State rules control how state changes inside the system and do
  not show in the call chain.
- **The skill `arch-ontology-components-domain`.** The skill makes an inventory of the state
  rules of a .NET / EF Core codebase, in six kinds:
  - lifecycle and transition;
  - cross-field invariant;
  - implicit side effect;
  - hidden visibility;
  - state-dependent behaviour;
  - reaction.

The inventory is for AI agents and skills first and for people second. It records facts with
provenance, not verdicts.

Out of scope:
- the integration family's skill (`arch-ontology-components-behaviour`, the next bundle);
- the business capability layer;
- languages other than C#;
- any change to the data-store skill or to what the components skill reads.

## 2. What already exists

- `arch-ontology-data-store` writes `data-stores/<db>/schema.json`. It holds checks,
  defaults, computed columns and filtered indexes, and never reads table data.
- `arch-ontology-components` writes `components/<codebase>/components.json`, with
  components, operations, calls, `method_chains`, and models with entities, tables and
  columns. Its scanner reads method bodies only for calls. It records no assignment,
  condition or EF rule except table mapping.
- `ontology_index.py` builds `index.md` for two hard-coded layers.
- In a realistic codebase, state is often a string code. The set of states is often data in a
  lookup table. The value is often decided one component up from the write.

## 3. Decisions and constraints

| Decision | Source |
|---|---|
| State side to the domain skill, component side to the behaviour skill | DD-1, ADR `state_and_component_side_of_a_rule` (pending) |
| Fixed rule kinds, changed only additively | DD-2, ADR `fixed_rule_kinds_additive` (pending) |
| The skill requires the components layer and records its SHA-256 | DD-3, DD-6 |
| A "needs attention" section with facts only | DD-4 |
| Each transition links to the operations that perform it | DD-5, ADR `transition_links_to_operations` (pending) |
| The shared model is `skills/arch/rule_model.py` + `rule-model.md` | DD-7, ADR `shared_rule_model_module` (pending) |
| Built-in state detection; the agent proposes the rest | DD-8 |
| A state set held as data is marked, never read | DD-9, ADR `state_set_held_as_data` (pending) |
| The domain scanner reuses `scan_csharp.py`'s helpers, which stay unchanged | DD-10, ADR `domain_scanner_reuses_text_helpers` (pending) |
| One call level of value tracing; the weaker provenance | DD-11, ADR `transition_value_one_call_level` (pending) |
| Triggers out of scope | DD-12, ADR `triggers_out_of_scope` (pending) |
| `certified.json` and `proposals.json`; the leak check | DD-13, DD-14 |
| Layout `ontology/domain/<codebase>/` | DD-15, ADR `domain_layer_layout` (pending) |
| Rule ids and record format `speccen.ontology.rules/1` | DD-16, ADR `rule_id_and_record_format` (pending) |
| A view rendered in Python | DD-17, ADR `domain_view_rendered_in_python` (pending) |
| No single-column constraints as rules | DD-18 |
| Standing decisions complied with | FR-1 to FR-11 |

## 4. How it will be built

The plan has seven phases:
1. fixture, seams and failing tests;
2. the shared rule model;
3. the domain scanner;
4. the domain model;
5. outputs, view and index;
6. the skill, the readers, the documents and the sample;
7. validation.

The full plan and each phase's **Why** are in [phase.md](./phase.md#implementation-plan).
The target-state flow is in [phase.md](./phase.md#target-flow).

<a id="requirements"></a>
## Requirements & acceptance scenarios

### Requirement R-1: A shared rule model
The system SHALL provide `skills/arch/rule_model.py`, which builds stable rule ids from what a rule governs, builds rule records in format `speccen.ontology.rules/1`, and validates them.

#### Scenario: stable ids and validation
- WHEN `rule_id("transition", "Order.Status->Submitted", where="OrderAccess.Submit")` is called twice, and `rule_id` is called with condition text that differs only in whitespace
- THEN both calls give `transition:Order.Status->Submitted@OrderAccess.Submit`, and the two hashed ids are equal
- AND `validate` reports an unknown kind, a kind outside its family, an unknown provenance and a `declared` code point without a line
- AND `validate` accepts a `gate` rule in family `integration` and rejects it in family `state`

### Requirement R-2: The components layer is required and identified
The system SHALL refuse to run without the codebase's `components.json`, and SHALL record the SHA-256 of the `components.json` it read.

#### Scenario: missing components layer
- WHEN `inspect_domain.py` runs for a codebase with no `components/<codebase>/components.json`
- THEN it exits 2, names `/speccen:arch-ontology-components`, and writes nothing

#### Scenario: hash recorded
- WHEN it runs on the fixture
- THEN `domain.json` `components_sha256` equals the SHA-256 of that `components.json`

### Requirement R-3: State properties are detected
The system SHALL detect state properties of entities by built-in rules (enum type; name ending in Status, State, Stage or StatusCode; named bool flags), each `declared`, and SHALL add properties the agent proposes in `proposals.json` as `inferred`.

#### Scenario: fixture state properties
- WHEN the fixture is read
- THEN `Order.Status`, `Invoice.StatusCode` and `Order.IsDeleted` are state properties and `Order.Total` is not
- AND a proposal `Order.Paid` adds it as `inferred`, and a proposal `Order.Nope` is listed under needs attention

### Requirement R-4: Transitions with guards and operations
The system SHALL record each write to a state property as a transition with its value, its guards as written, its thrown exception type, and the operations that reach it, tracing a parameter value one call level with the weaker provenance.

#### Scenario: guarded transition
- WHEN `OrderAccess.Submit` writes `OrderStatus.Submitted` after `if (order.Status != OrderStatus.Draft) throw new InvalidOperationException(...)`
- THEN `transition:Order.Status->Submitted@OrderAccess.Submit` is `declared`, lists that guard and `InvalidOperationException` with their lines, and names the operation `OrderManager.Submit`

#### Scenario: one-level trace
- WHEN `InvoiceManager.Issue` calls `SetStatus(id, "issued")` and `SetStatus` writes its parameter
- THEN the transition `Invoice.StatusCode->issued` is linked to `InvoiceManager.Issue`
- AND `OrderManager.Reopen`, which passes its own parameter, gives the value `unknown` and a needs-attention line

### Requirement R-5: States, including sets held as data
The system SHALL list each state property's states from enum members, written values and the values of checks and index filters on its column, and SHALL mark a state set held in a lookup table as held as data, without reading the table.

#### Scenario: states and lookup table
- WHEN the fixture is read
- THEN `Order.Status` has the five enum members, with `Closed` also sourced from `ck_order_closed`
- AND `Invoice.StatusCode` has `issued` and `void` and `held_as_data` `billing.invoice_status`

### Requirement R-6: Cross-field invariants
The system SHALL record a guard condition naming two or more members of one entity, and a check constraint naming two or more of its columns, as an invariant, and SHALL NOT record a check on one column.

#### Scenario: invariants
- WHEN the fixture is read
- THEN invariants exist for the guard `order.Paid < order.Total` and for `ck_order_closed`, and none exists for `ck_order_total`

### Requirement R-7: Implicit side effects
The system SHALL record properties set by `SaveChanges` overrides and save interceptors, soft deletes, database defaults and computed columns, EF default and computed values, and concurrency tokens as side effects.

#### Scenario: side effects
- WHEN the fixture is read
- THEN `Order.ModifiedAt` has side effects from the `SaveChangesAsync` override, `AuditInterceptor` and the database default; `Order.IsDeleted` has a soft delete; `Order.RowVersion` is a concurrency token; `balance` is a computed column

### Requirement R-8: Hidden visibility
The system SHALL record EF Core query filters and filtered indexes on an entity's table as visibility rules, with their text.

#### Scenario: visibility
- WHEN the fixture is read
- THEN `visibility:Order@query-filter` holds `o => !o.IsDeleted` with its line, and `visibility:Order@order_open_idx` holds the filter text

### Requirement R-9: State-dependent behaviour, state side only
The system SHALL record each condition on a state property inside a component method with its compared values, and SHALL NOT record which components its branches call.

#### Scenario: switch on a state
- WHEN `ShippingEngine.Quote` switches on `order.Status`
- THEN `state-dependent:Order.Status@ShippingEngine.Quote` holds the value `Approved` and no called component

### Requirement R-10: Reactions
The system SHALL record an event raised in the same method as a transition as a reaction, with the names of its handler types, and SHALL NOT trace the handler chain.

#### Scenario: event after a transition
- WHEN `OrderAccess.Submit` publishes `OrderSubmitted` after the transition to `Submitted`
- THEN `reaction:Order.Status->Submitted=>OrderSubmitted` names `OrderSubmittedHandler`

### Requirement R-11: Deterministic, safe, certifiable outputs
The system SHALL write `domain.json`, `summary.md`, one page per entity with state rules and `view.html` under `ontology/domain/<codebase>/`, byte-identical on a re-run, SHALL write nothing when an output holds a configuration value, and SHALL apply `certified.json` and list stale ids.

#### Scenario: files and determinism
- WHEN the skill runs twice on the fixture
- THEN the files exist, are byte-identical, a stale entity page is deleted, and every rule passes `rule_model.validate`

#### Scenario: configuration value
- WHEN a configuration value appears as a literal state
- THEN the exit code is 4 and no file is written

#### Scenario: certification
- WHEN `certified.json` lists one rule id and one unknown id
- THEN that rule is `certified` and the unknown id is listed as stale

### Requirement R-12: The index shows the domain layer
The system SHALL add a Domain section to `ontology/index.md` and a domain count to the store line, and SHALL leave the other sections unchanged.

#### Scenario: index
- WHEN the domain layer is written next to one data store and one codebase
- THEN `index.md` links `domain/<codebase>/summary.md`, the other sections are byte-identical to a build without it, and the store line ends with "1 data store, 1 codebase, 1 domain inventory"

### Requirement R-13: Readers know the domain layer
The system SHALL describe the domain layer in `references/system-ontology.md`, SHALL make `code-review` recon and `arch-data-probe` read it, and SHALL name the skill in the durable store's System ontology rule, with the guardrails check passing.

#### Scenario: readers
- WHEN the reader files are read
- THEN each names the domain layer as planned, the skill's "What it cannot see" names triggers and values traced further than one call, and `scripts/check_guardrails.py` exits 0

### Requirement R-14: A view for people
The system SHALL write a self-contained `view.html` with one state diagram per lifecycle.

#### Scenario: view
- WHEN `view.html` is read
- THEN it has no external reference, and one SVG per lifecycle shows every state and every transition label

### Requirement R-15: A worked example
The system SHALL keep a committed worked example of all three layers for `harbour_events` that its script regenerates exactly.

#### Scenario: sample current
- WHEN `examples/components-domain-ontology/make_sample.py` regenerates the example
- THEN the files equal the committed ones, and `Event.StatusCode` has `published` traced to `EventManager.Publish` and `held_as_data` `events.event_status`

### Requirement R-16: The view renders code spans
The system SHALL render text marked with backticks in the view's "Needs attention" items and statements as code, and SHALL show no literal backtick.

#### Scenario: needs attention
- WHEN a needs-attention item reads "`Booking.StatusCode`: the full set of states is held as data …"
- THEN the view shows `<code>Booking.StatusCode</code>` and holds no backtick character
- (Repair 1, log.md 23:40)

### Requirement R-17: The view groups repeated database defaults
The system SHALL show database-default side effects that share a property or column name on two or more entities as one group row in the view, listing every rule id, and SHALL keep every other side effect as a row of its own; `domain.json` and the pages SHALL NOT change.

#### Scenario: created_at on the sample
- WHEN the `harbour_events` view is rendered
- THEN one row reads "database default of `created_at` on 14 entities", every grouped id is still in the page, and `side-effect:Booking.BookedAt@default` has its own row
- (Repair 1, log.md 23:40)

### Requirement R-18: Every rule is explained in STE
The system SHALL give every rule a generated `explanation` in Simplified Technical English, built from the rule's facts only, with no sentence longer than 20 words outside code spans.

#### Scenario: transition, filter and lifecycle on the fixture
- WHEN the fixture is read
- THEN `transition:Order.Status->Submitted@OrderAccess.Submit` is explained as "`OrderAccess.Submit` sets `Order.Status` to `Submitted`. It throws `InvalidOperationException` when `order!.Status != OrderStatus.Draft` is true. The operation `OrderManager.Submit` starts it."
- AND the query filter as "Every EF Core query on `Order` reads only rows where `o => !o.IsDeleted` is true."
- AND the `Invoice.StatusCode` lifecycle says "The database holds the full list of states in `billing.invoice_status`. The ontology does not read it."
- (Repair 2, log.md 00:05)

### Requirement R-19: Explanations are shown, and agent statements are STE
The system SHALL show each rule's explanation in `summary.md`, the entity pages and `view.html`, SHALL require agent statements in STE, and SHALL keep STE statements for the worked example in `proposals.json`.

#### Scenario: pages, view and sample
- WHEN the fixture and the sample are written
- THEN the entity page and the summary show the explanation, the view renders it with code spans, and the sample's `published` transition has an `inferred` STE statement from `proposals.json`
- AND `SKILL.md` Step 3 requires STE by `ste-style.md`
- (Repair 2, log.md 00:05)

