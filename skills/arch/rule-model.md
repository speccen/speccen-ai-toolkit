---
type: Reference
kind: rule-model
description: The shared rule model of the system ontology — one record format (speccen.ontology.rules/1) for business rules of the state, integration and calculation families
---

# The shared rule model

Every business rule that a scan finds is one record in format `speccen.ontology.rules/1`.
`rule_model.py`, next to this file, builds and validates the records. Every rule skill loads it by
path, so all rule layers write the same shape:

- `arch-ontology-components-domain`: the state family, written to `domain/<codebase>/domain.json`;
- `arch-ontology-components-behaviour`: the integration family, written to
  `behaviour/<codebase>/behaviour.json`.

The rules layer (`arch-ontology-rules-reading`) does not use this record. An agent reads these rules from code and comments, and many of them
span more than one kind. They have a format of their own, `speccen.ontology.rules-reading/1`, and can point to a rule of this
model with `rule_id`.

## Families and kinds

The set is fixed. A new kind comes only with an additive version of the model.

| Family | Kind | A rule of this kind says |
|---|---|---|
| state | `lifecycle` | which states one state property of an entity can have, and how it moves between them |
| state | `transition` | one write that moves a state property to a value, with its guards and the operations that perform it |
| state | `invariant` | a condition over two or more properties (or columns) of one entity that must hold |
| state | `side-effect` | a value the system sets without the caller asking: on every save, by a database default or computed column, a soft delete, a concurrency token |
| state | `visibility` | a filter that hides rows from reads, for example an EF Core query filter; a filtered index is recorded too, `inferred`, because it shows which rows queries read without hiding any |
| state | `state-dependent` | a condition on a state property inside one component: the component behaves differently per state |
| state | `reaction` | an event raised together with a transition, and the types that handle it |
| integration | `gate` | the next component call happens only if the rule holds |
| integration | `route` | the rule chooses which component is called |
| integration | `reject` | the rule ends the operation |
| integration | `sequence` | the rule sets the order of calls, or undoes earlier calls |
| integration | `derive` | the rule computes what the next call receives |
| integration | `failure` | what occurs when a call fails: the fault is returned, ignored, translated or retried |
| integration | `transaction` | which changes succeed or fail together, or that they do not |
| integration | `permission` | who can call an operation, or which layer can call which layer |
| calculation | `limit` | a value must stay in a limit; the rule only checks |
| calculation | `correction` | the rule changes a value or a choice to make it valid |

The behaviour scan finds a `failure` and the `permission` of a caller. No scanner finds a `retry`, the `permission` of
a layer, a `transaction`, a `limit` or a `correction` yet. The format, the STE sentences and the DSL text are
ready for them.

A state rule controls how state changes. An integration rule controls how components call each
other. Where the two meet, the state side belongs to the domain layer and the component side to
the behaviour layer. For example, the domain layer records that a switch on `Order.Status`
exists, and the behaviour layer records that its branches call different components.

## The record

```json
{
  "id": "transition:Order.Status->Submitted@OrderAccess.Submit",
  "family": "state",
  "kind": "transition",
  "statement": {"text": "A draft order can be submitted; any other order cannot.", "provenance": "inferred"},
  "governs": [{"type": "property", "ref": "Order.Status"}, {"type": "column", "ref": "sales.order.status"},
              {"type": "operation", "ref": "OrderManager.Submit"}],
  "enforced_at": [{"source": "code", "file": "Access/OrderAccess.cs", "line": 30,
                   "text": "order.Status = OrderStatus.Submitted", "provenance": "declared"}],
  "provenance": "declared"
}
```

| Key | Meaning |
|---|---|
| `id` | stable, built from what the rule governs (see below) |
| `family`, `kind` | one of the pairs above |
| `statement` | the rule in one plain sentence, or `null`. An agent writes it, so it is `inferred` until the person certifies the rule |
| `governs` | the elements the rule applies to: `entity`, `property`, `table`, `column`, `operation`, `component`, `method`, `call` (a call between components, ref `<Component>.<Method>-><Component>.<Method>`, the components layer's call id without `call:`), `model` (a request or DTO model of the components layer). An element may carry its own `provenance` and `reason` when its link is weaker than the rule |
| `enforced_at` | every place that enforces the rule: `source` (`code` or `database`), `file` and `line` (code), `table` and `constraint` (database), `text` as written, `provenance`, and `reason` when `inferred` |
| `provenance` | `certified` when the person lists the id in `certified.json`; otherwise the strongest provenance of its enforcement points |

A layer may add keys to its own rules, for example `guards` and `value` on a transition, or
`states` on a lifecycle. Readers ignore keys they do not know. The integration rules add:
`condition` (gate, route, reject: the condition as written), `branches` (route: per branch its
`when` and the `calls`), `throws` or `returns` (reject by a guard clause), `validator` and `checks`
(reject by a validator), `attribute`, `model` and `property` (reject by a validation attribute),
`protects`, `undoes` or `always` and `catches` (sequence by `catch` or `finally`), `event`,
`handler`, `raised_by` and `reaches` (sequence by an event), `argument`, `parameter` and `source`
(derive), and `links` (the domain rules the rule depends on, each with `id`, `provenance` and
`reason`).

**`explanation`** (optional, every rule layer): the rule in Simplified Technical English,
generated from the rule's facts only by one fixed template per kind. It uses short active
sentences, at most 20 words per sentence outside code spans, and puts code in backticks. It adds
no meaning, so it has no provenance of its own: it is as sure as the rule. Example:
"`OrderAccess.Submit` sets `Order.Status` to `Submitted`. It throws `InvalidOperationException`
when `order!.Status != OrderStatus.Draft` is true. The operation `OrderManager.Submit` starts it."
The `statement` is different: it is the agent's sentence about what the rule means, also in STE,
and stays `inferred` until the person certifies the rule.

**`dsl`** (optional, every rule layer): the rule in the rule DSL ([`rule-dsl.md`](rule-dsl.md)), generated
from the same facts as `explanation`. The checker accepts every text. **`dsl_gap`**: when the facts have no
certain text in the DSL, a sentence that says why. A generated rule has one of the two keys, never both. A
file from before these keys has neither, and it stays valid.

```json
{"dsl": "on OrderManager.Place\nwhen order.Total > 1000\ncall ReviewAccess.Flag"}
{"dsl_gap": "`_clock.Now(…)` has no certain form in the DSL."}
```

Some facts keep a text exact. A rule has them only where they apply: `earlier` (gate: the conditions of the
branches before this one, which were false), `shared_with` (gate: the other `case` conditions that run the same
call), `falls_through` (a route branch: the next label, because this one has no code of its own), `filter` (a
sequence: the `when` of its `catch`), `chained` (a guard of a transition that is an `else if`), `throws_other` (a
sequence: the exception that its `catch` throws in place of the caught one), `exits` (a side-effect of a save
hook: the conditions before the write that leave or throw), and `leaves` (a reject: `lambda` or `local function` when
the exit leaves only that code; `stops` has only the later calls in it).

The keys of the five kinds that came later:

| Kind | Keys |
|---|---|
| `failure` | `call`; `on`: `fault` or `exception`; `types`: the names, or an empty list for all; `does`: `return`, `ignore`, `translate` (with `to`) or `retry` (with `times`, `wait` and optional `step`, for example `2s`); `throws`: `true` when a fault is translated to an exception; `filter` and `earlier`: what limits the `catch` |
| `transaction` | `atomic`: `true` or `false`; `calls` |
| `permission` | `operation` with `condition` and `outcome` for a caller, with `anonymous: true` when each caller can use it, or with `attribute` when the source does not show the condition (`attribute_class` is the place of an attribute class of the codebase); `enters` has the operations that an action of a controller calls; `source`, `target` and `allowed` for a layer |
| `limit` | `condition`; optional `operation`, `when`, `outcome` and `unknown` |
| `correction` | `property` and `value`, or `does`; optional `operation`, `when` and `unknown` |

## Ids

`<kind>:<subject>[@<where>][#<hash>]`

- `subject` is what the rule governs: `Order.Status`, `Order.Status->Submitted` or `Order`.
- `where` is where the rule is enforced or found: a method (`OrderAccess.Submit`), a hook, a
  constraint or an index name, or `query-filter`.
- `hash` is the first 8 hex characters of the SHA-1 of the whitespace-normalised condition text.
  It is used only where a rule has no name, such as a guard condition.

Examples:

- `lifecycle:Order.Status`;
- `transition:Order.Status->Submitted@OrderAccess.Submit`;
- `invariant:Order@ck_order_closed`;
- `invariant:Order#3f1c9a20`;
- `side-effect:Order.ModifiedAt@AppDbContext.SaveChangesAsync`;
- `visibility:Order@query-filter`;
- `state-dependent:Order.Status@ShippingEngine.Quote`;
- `reaction:Order.Status->Submitted=>OrderSubmitted`;
- `gate:OrderManager.Place->ReviewAccess.Flag#7271d49c` (the hash of the condition);
- `route:OrderManager.Fulfil#6eb5a9ff` (the hash of the switch expression or first condition);
- `reject:OrderManager.Place#7eceeff3`, `reject:PlaceOrderRequest@PlaceOrderValidator`,
  `reject:PlaceOrderRequest.Quantity@Range`;
- `sequence:OrderManager.Place@catch#b6342118` (the hash of the catch header),
  `sequence:OrderShipped=>OrderShippedHandler.Handle`;
- `derive:OrderManager.Place->OrderAccess.Create.total` (the callee's parameter);
- `failure:OrderManager.Place->PaymentAccess.Charge@exception#31881149` (the hash of the types; no hash for all. When a method
  handles the same call in two ways, the hash is of the types and the handling),
  `failure:OrderManager.Place->StockAccess.Reserve@fault`;
- `transaction:OrderManager.Place#96cd691f` (the hash of the calls);
- `permission:OrderManager.Approve#14056316` (the hash of the condition; no hash for each caller), `permission:Manager->Engine`;
- `limit:Order.Discount@PricingEngine.Quote#e56c1e71`;
- `correction:Order.Quantity@PricingEngine.Quote#7dddaf26` (the hash
  of the condition; `@` and the operation only when there is one).

Views and pages address a rule by the anchor `r=<rule id>`, with the id exact, and an entity by
`e=<Entity>`, next to the components layer's `c=`, `o=`, `m=` and the data-store layer's `t=`. A link
percent-encodes the part after `=` (`skills/arch/ontology_links.py`).

The same code gives the same ids on every run, so certifications and references stay valid. When
the code changes, an id may disappear. A certified id that no longer exists is listed as stale,
never dropped silently.

## Provenance

- `declared`: read from the source at its location.
- `inferred`: derived by a rule or a convention, with its reason.
- `certified`: confirmed by the person.

When a fact rests on two links, for example a value passed through a call, it has the weaker of
the two provenances. A guess is never shown as a fact.
