---
type: Phase
phase: "04 — Specification"
status: COMPLETE
description: Seven plan phases build the arch-ontology-components-behaviour skill (scanner, model, operation pages, view, index, readers, sample); Test Plan of 16 proof-1 rows and 1 none row at level light
---

<a id="phase-top"></a>
# arch-ontology-components-behaviour — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| — | — | No extensions for this phase |

<a id="interview"></a>
## Interview

Material choices left open after Phase 03, answered under delegation (autonomous). None is binding.

**Round 1**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 04/1 | Is the realistic sample's source (`examples/components-ontology/src`) extended with a few integration rules, and are the components, domain and new behaviour samples regenerated with their own `make_sample.py`? | — | yes: one booking flow with a gate, a route, a throw and an early-return reject, a compensation and a derived argument; all three samples regenerated | delegate: as proposed — basis: lesson `2026-12-13.realistic_sample_finds_what_fixtures_miss`; lesson `2026-12-14.viewer_or_taxonomy_change_makes_the_sample_stale`; Phase 02 O-2 (no sample has an integration rule) — [DD-15](../decisions.md#dd-15) |
| 04/2 | How deep is each reader change: `references/system-ontology.md` (behaviour reading order, what it can establish), `ontology_index.py` (Behaviour section, store line), `code-review` `RECON.md` (operation pages of changed operations as references), `arch-data-probe` `SKILL.md` (gate and reject rules on operations that reach a table as hypothesis bases), `durable-store.md`, `guardrails.lock`, and the domain `SKILL.md`'s "planned" wording? | — | each gets one short paragraph or line, as the domain bundle did for its layer | delegate: as proposed — basis: DD-5; domain bundle T-13 (the same set of readers) — [DD-16](../decisions.md#dd-16) |
| 04/3 | Which facts does the behaviour summary list under "needs attention"? | — | facts only: a call site not matched to a call record; a validator or attributed request model that no operation takes; a `catch` block that calls no component and does not rethrow; a stale certified id; an unknown proposal; no domain layer | delegate: as proposed — basis: domain DD-4 (facts, no verdict); DD-10 — [DD-17](../decisions.md#dd-17) |
| 04/4 | Does `view.html` show each operation as an indented call tree with rule badges (no SVG), plus the rule tables by kind? | — | yes: one section per operation in a responsive grid, the full window width, the shared design tokens | delegate: as proposed — basis: standing decision `2026-12-19.domain_view_rendered_in_python`; memory: generated pages use the full width — [DD-18](../decisions.md#dd-18) |

<a id="adrs-raised"></a>
## ADRs raised in this phase

| ADR | Status | Reach | Decision |
|---|---|---|---|
| — | — | — | none |

<a id="implementation-plan"></a>
## Implementation Plan

### Proposed Changes Summary

**Files to be created:**

| File | Purpose |
|---|---|
| `skills/arch/arch-ontology-components-behaviour/SKILL.md` | the skill: rules, steps, exit codes, layout, what it records and cannot see |
| `…/scripts/scan_behaviour.py` | call sites with their guards, early returns, `try`/`catch`/`finally` context, derived arguments, validators, events — on `scan_csharp.py` and `scan_domain.py` helpers |
| `…/scripts/behaviour_model.py` | `build`, `explain`, `explain_operation`, `render`, `pages` — rules in `speccen.ontology.rules/1` |
| `…/scripts/render_behaviour_view.py` | `render(model)` → `view.html` |
| `…/scripts/inspect_behaviour.py` | entry: arguments, preconditions, write, index, counts |
| `tests/arch-ontology/test_behaviour_ontology.py` | T-1 … T-16 |
| `tests/arch-ontology/fixtures/behaviour/src/**.cs`, `…/behaviour/schema.json` | the fixture (Phase 1.1) |
| `examples/components-behaviour-ontology/make_sample.py`, `…/ontology/**`, `…/proposals.json` | the worked example |

**Files to be modified:**

| File | Change |
|---|---|
| `skills/arch/rule-model.md` | `call` element type (DD-8); the integration ids and keys (DD-12); line 14 "`arch-ontology-components-behaviour` (planned)" loses "(planned)" |
| `skills/arch/rule_model.py` | docstring only: "and later arch-ontology-components-behaviour" becomes present tense; no code change |
| `skills/arch/ontology_index.py` | `BEHAVIOUR_FORMAT`, `_behaviour_section`, intro paragraph, store line counts behaviour inventories (DD-9) |
| `skills/arch/arch-ontology-components-domain/SKILL.md` | "the planned `arch-ontology-components-behaviour`" → the existing skill |
| `skills/sdd/sdd-governing-workflow/references/system-ontology.md` | the behaviour layer: on disk, reading order, what it can establish, citation form, staleness (DD-16) |
| `skills/sdd/sdd-governing-workflow/references/durable-store.md` | the System ontology line names the behaviour skill |
| `skills/code/code-review/references/RECON.md` | operation pages of changed operations as references (DD-16) |
| `skills/arch/arch-data-probe/SKILL.md` | gate and reject rules as hypothesis bases (DD-16) |
| `scripts/guardrails.lock` | regenerated for the changed reference sentences |
| `examples/components-ontology/src/**`, `…/ontology/**` | one booking flow with integration rules; sample regenerated (DD-15) |
| `examples/components-domain-ontology/ontology/**` | regenerated from the extended source (DD-15) |
| `examples/README.md` | the behaviour example |
| `.github/workflows/arch-ontology.yml` | none: the new tests run under the existing `discover` step |

**Files to be deleted:** none. **Patterns eliminated:** none.

**New patterns:** none beyond the layer pattern; the new readers (early return, `try`/`catch`/
`finally`, FluentValidation validators) live in `scan_behaviour.py` only, and `scan_csharp.py`
and `scan_domain.py` are not changed (DD-7, DD-10).

**Data stores whose structure changes:** none. The skill reads `schema.json`; it never connects
to a database.

### Target-State Execution Flow

The flow of `inspect_behaviour.py`. Compared with the domain entry
([current-state flow](../phase-02-code-analysis/phase.md#behaviour)), it adds the optional domain
layer read and the operation pages.

```
        ┌───────────────────────────────────────────────┐
        │ inspect_behaviour.py <source> --name --root   │
        └───────────────────────┬───────────────────────┘
                                ▼
                     ┌─────────────────────┐
                     │ source is a folder? │──no──► exit 2
                     └──────────┬──────────┘
                                │yes
                                ▼
                  ┌──────────────────────────────┐
                  │ components.json present,     │──no──► exit 2: run /speccen:arch-ontology-components
                  │ valid, format components/1?  │
                  └──────────────┬───────────────┘
                                 │yes
                                 ▼
                  ┌──────────────────────────────┐
                  │ domain.json present?         │──yes─► read it; must be format domain/1, else exit 2
                  └──────────────┬───────────────┘        record its SHA-256
                                 │no: record "no domain layer" (needs attention)
                                 ▼
                  ┌──────────────────────────────┐
                  │ data store named and         │──named, missing──► exit 2
                  │ schema.json present?         │
                  └──────────────┬───────────────┘
                                 ▼
                  ┌──────────────────────────────┐
                  │ read certified.json,         │
                  │ proposals.json (optional)    │
                  │ scan_behaviour.scan(source)  │
                  └──────────────┬───────────────┘
                                 ▼
                  ┌──────────────────────────────┐
                  │ build: match call sites to   │
                  │ call records; rules per kind │
                  │ (gate, route, reject,        │
                  │ sequence, derive); links to  │
                  │ domain rules; rules in play  │
                  │ per operation; explanations  │
                  └──────────────┬───────────────┘
                                 ▼
                  ┌──────────────────────────────┐
                  │ any output holds a config    │──yes─► exit 4, nothing written
                  │ value?                       │
                  └──────────────┬───────────────┘
                                 │no
                                 ▼
                  ┌──────────────────────────────┐
                  │ write behaviour.json,        │
                  │ summary.md, operations/*.md, │
                  │ view.html; delete stale      │
                  │ pages; rebuild index.md;     │
                  │ print counts + store line    │──► exit 0
                  └──────────────────────────────┘
```

### Strategy Evaluation

One approach. The analysis and the Phase 03 decisions fix the skill's place (DD-9), its inputs
(DD-4, DD-7), its rule format (DD-8, DD-12) and its readers (DD-5, DD-16). The one alternative
Phase 02 raised — changing `components.json` to keep every call site — is out of scope
(Phase 01).

| Strategy | Impact | Risk | Complexity | Verdict |
|---|---|---|---|---|
| New layer skill on the existing scanners, reading components and domain layers | ★★★★★ | Low | Medium | ✅ Selected |
| Change `components.json` to keep every call site, then derive rules from it | ★★★☆☆ | Medium | Medium | ❌ Not selected — out of scope (Phase 01 Scope) |

### Implementation Phases

#### Phase 1: Fixture, seams and failing tests

**Why:** Every Proof test must fail on an assertion before its behaviour exists, so the fixture
and the seams come first. — source: governing skill → **Tests**; Phase 02 Known Issues (no fixture
has an integration rule)

##### 1.1 Fixture
- [ ] `tests/arch-ontology/fixtures/behaviour/src/Data/Entities.cs`: `Order` (`Id`, `CustomerId`,
  `Status: OrderStatus`, `Total`), `Customer` (`Id`, `IsBlocked`, `IsVip`, `Tier`),
  `enum OrderStatus { Draft, Placed, Paid, Shipped, Cancelled }`.
- [ ] `Data/AppDbContext.cs`: `DbSet<Order> Orders`, `DbSet<Customer> Customers`, `ToTable` to
  `sales.order` and `sales.customer`.
- [ ] `Contracts/PlaceOrderRequest.cs`: `CustomerId` with `[Required]`, `Quantity` with
  `[Range(1, 100)]`; `Contracts/OrderShipped.cs`: `record OrderShipped(long OrderId) : INotification`.
- [ ] `Validators/PlaceOrderValidator.cs`: `AbstractValidator<PlaceOrderRequest>` with
  `RuleFor(x => x.Quantity).GreaterThan(0);`.
- [ ] `Managers/OrderManager.cs`, `Place(PlaceOrderRequest req)`, in this order:
  1. `if (req.Quantity > 50) throw new ArgumentException("too many");` — throw reject;
  2. `Customer customer = await _customers.Get(req.CustomerId);` — typed locals, so receivers resolve to entities;
  3. `if (customer.IsBlocked) return null;` — early-return reject;
  4. `var price = _pricing.Quote(req.Quantity, customer.Tier);`
  5. `Order order = await _orders.Create(req.CustomerId, price);` — derived argument `price`;
  6. `try { await _payments.Charge(order.Id, price); } catch (PaymentFailedException) { await _orders.Cancel(order.Id); throw; }` — compensation;
  7. `if (order.Total > 1000) { await _reviews.Flag(order.Id); }` — gate;
  8. `if (customer.IsVip) await _vipDesk.Notify(order.Id); else await _mail.Send(order.Id);` — route by `if`/`else`;
  9. `await Fulfil(order);` — a call of an own public method, folded into `Place`;
  10. `try { await _audit.Log(order.Id); } catch (Exception) { }` — a `catch` that calls nothing and does not rethrow.
- [ ] `OrderManager.Fulfil(Order order)`: `switch (order.Status) { case OrderStatus.Paid: await _shipping.Ship(order.Id); break; case OrderStatus.Draft: await _orders.Cancel(order.Id); break; }` — a route by `switch` on a state of a parameter (the domain layer records its `state-dependent` rule), and, folded into `Place`, a second call site of `OrderManager.Place → OrderAccess.Cancel`.
- [ ] `Managers/CustomerManager.cs`, `Register(RegisterCustomerRequest req)` → `_customers.Add(req)`;
  `RegisterCustomerRequest` with `[EmailAddress]` on `Email`, and no operation takes the
  `Contracts/OrphanRequest.cs` model that `OrphanValidator : AbstractValidator<OrphanRequest>` checks.
- [ ] `Engines/PricingEngine.cs`: `Quote(int quantity, string tier)`.
- [ ] `Access/CustomerAccess.cs` (`Get`, `Add`), `Access/OrderAccess.cs` (`Create`, `Cancel`),
  `Access/PaymentAccess.cs` (`Charge`), `Access/ReviewAccess.cs` (`Flag`), `Access/VipDeskAccess.cs`
  (`Notify`), `Access/MailAccess.cs` (`Send`), `Access/AuditAccess.cs` (`Log`),
  `Access/ShippingAccess.cs` (`Ship`: `var order = await _db.Orders.FindAsync(id);`
  `order.Status = OrderStatus.Shipped;` `await _db.SaveChangesAsync();`
  `_mediator.Publish(new OrderShipped(id));`); `OrderAccess` and `CustomerAccess` use `_db.Orders` and
  `_db.Customers`, so the chains reach `sales.order` and `sales.customer`.
- [ ] `Handlers/OrderShippedHandler.cs`: `INotificationHandler<OrderShipped>`, `Handle` →
  `_mail.Send(n.OrderId)`.
- [ ] `Program.cs`: DI registrations for the managers, the engine, the accesses and the handler.
- [ ] `tests/arch-ontology/fixtures/behaviour/schema.json` (format `speccen.ontology.data-store/1`):
  `sales.order` with check `ck_order_total` `(total >= 0)` and FK `customer_id` →
  `sales.customer(id)`; `sales.customer` with unique `uq_customer_email`.

##### 1.2 Seams
- [ ] [seam] `skills/arch/arch-ontology-components-behaviour/scripts/scan_behaviour.py`:
  `scan(root)` raises `NotImplementedError`.
- [ ] [seam] `…/scripts/behaviour_model.py`: `build(facts, components, domain=None, schema=None,
  certified=None, proposals=None, components_sha256=None, domain_sha256=None)`, `explain(rule)`,
  `explain_operation(model, op)`, `render(model)` and `pages(model)` raise `NotImplementedError`.
- [ ] [seam] `…/scripts/render_behaviour_view.py`: `render(model)` raises `NotImplementedError`.
- [ ] [seam] `…/scripts/inspect_behaviour.py`: `main(argv)` parses the arguments and returns 2
  for usage errors; past argument parsing it raises `NotImplementedError`.
- [ ] [seam] `skills/arch/ontology_index.py`: `BEHAVIOUR_FORMAT = "speccen.ontology.behaviour/1"`;
  `_behaviour_section` returns `[]`.

##### 1.3 Failing tests
- [ ] Write T-1 to T-16 in `tests/arch-ontology/test_behaviour_ontology.py`, each with its marker
  `2026-12-20.components_behaviour/T-<n>` in a comment. A shared helper builds `components.json`
  and `domain.json` for the fixture with those skills' own code into a temporary root.
- [ ] Run each one and see it fail on an assertion or `NotImplementedError`, never on an import
  or setup error. Record the runs in Phase 05 `test-runs`.

##### 1.4 Build and Validate
- [ ] `python3 -I -m unittest discover -s tests/arch-ontology`: the existing tests pass, and T-1
  to T-16 fail for the right reason.
- [ ] `python3 -W error -c "import ast,sys; [ast.parse(open(p).read()) for p in sys.argv[1:]]" <new modules>`: no warnings.

#### Phase 2: Rule model and index

**Why:** The rule format and the index must accept the new layer before the first writer. —
source: DD-8, DD-9; standing decisions `2026-12-19.shared_rule_model_module`,
`2026-12-13.layer_aware_ontology_index`

##### 2.1 Rule model
- [ ] `skills/arch/rule-model.md` → The record: add `call` to the `governs` element types, with
  the ref form `<Component>.<Method>-><Component>.<Method>` (DD-8).
- [ ] `rule-model.md` → Ids: add one example per integration kind (DD-12); describe the
  integration keys `condition`, `branches`, `throws`, `returns`, `protects`, `undoes`, `event`,
  `handler`, `argument`, `parameter`, `source`, `links`.
- [ ] `rule_model.py` docstring (line 4): "and later arch-ontology-components-behaviour" →
  present tense.
- [ ] `rule-model.md` line 14: drop "(planned)" after `arch-ontology-components-behaviour`. `rule_model.py` code is not changed (`validate` already accepts any element type,
  `rule_model.py:87-88`).

##### 2.2 Index
- [ ] `ontology_index.py`: `_behaviour_section(onto)` lists each `behaviour/<codebase>/summary.md`
  with its counts from `behaviour.json`; `build_index` places it after Domain; the intro gets a
  **Behaviour** bullet and the format list names `behaviour.json`; `store_line` adds
  "N behaviour inventor(y|ies)".
- [ ] The module docstring lists the fourth layer.

##### 2.3 Build and Validate
- [ ] T-1 and T-13 pass; the existing `IndexTests` of the domain and components suites pass.

#### Phase 3: Behaviour scanner

**Why:** Integration rules sit on call sites that `components.json` records only once per
caller–callee pair, and on three patterns no reader sees today. — source: Phase 02
[Behavioural Analysis](../phase-02-code-analysis/phase.md#behaviour); DD-7, DD-10, DD-11

##### 3.1 Loading
- [ ] Load `scan_csharp.py` and `scan_domain.py` by path, as `scan_domain.py:54-58` loads
  `scan_csharp.py`. Change neither file.

##### 3.2 Call sites
- [ ] Per type and method (`CS._members`): every invocation (`DOM._invocations`) whose receiver is
  a field or constructor dependency of the type (receivers as `scan_csharp.scan` builds them),
  and every call of an own method, with `file`, `line`, `receiver`, `receiver_type`, `member`,
  `args`.
- [ ] Per site: `guards` from `DOM._guards`; `returns_before`: each `if (…) return …;` earlier in
  the same method at the same or an outer block, with condition text and line (new helper,
  modelled on the guard-clause loop of `_guards`); `block`: `try`, `catch` (with the caught type)
  or `finally`, with the `try` statement's line, when the site sits in one (new helper over
  `match_brace`).
- [ ] Per `try` statement: its `catch` clauses (type, line, the sites in it, whether it has
  `throw;` or `throw new`) and its `finally` block.

##### 3.3 Arguments
- [ ] Per argument of a site: `kind` `literal`, `parameter`, `local-from-call` (a local assigned
  from an earlier site in the same method: that site's index), `expression` or `other`, using
  `DOM._locals` and the local's initializer text.

##### 3.4 Validators and events
- [ ] Validators: classes with a base `AbstractValidator<T>`, with each `RuleFor(…)…;` statement's
  text and line.
- [ ] Events: reuse `DOM.scan(root)["events"]` (types, handlers, raises).

##### 3.5 Build and Validate
- [ ] `python3 scan_behaviour.py tests/arch-ontology/fixtures/behaviour/src` prints JSON; T-3 passes.

#### Phase 4: Behaviour model

**Why:** The model turns call-site facts into rules of the five kinds, links them to the domain
layer and puts each operation's behaviour together. — source: DD-1, DD-2, DD-3, DD-6, DD-11,
DD-12, DD-13, DD-14; log.md 08:17

##### 4.1 Matching
- [ ] Resolve each site's receiver type to a component as `component_model._resolve` does
  (registration, then the only implementer); a site matches the call record
  `call:<From>-><To>`; `From` is the public method that folds the site in (as
  `_effective_calls`); the rule's call provenance is the record's. An unmatched site goes to
  needs attention.

##### 4.2 Rules
- [ ] `gate`: a site under an `if` (or braceless `if`) whose chain has no other branch that calls a
  component → `gate:<From>-><To>#<hash of the condition>`, `condition`, enforced at the condition's
  line, `declared`.
- [ ] `route`: an `if`/`else` chain or a `switch` whose branches call different callees →
  `route:<From>#<hash>`, `branches` (per branch: condition or case, and the calls), `declared`.
- [ ] `reject` (DD-3, DD-10): a throw guard before a later site → `reject:<From>#<hash>` with
  `throws`; an early return before a later site → with `returns`; a validator →
  `reject:<Model>@<Validator>` with its `RuleFor` statements, governing the operations whose
  contract takes `<Model>`, `declared`; an attribute (`Required`, `Range`, `StringLength`,
  `MinLength`, `MaxLength`, `RegularExpression`, `EmailAddress`) on a property of a model an
  operation takes → `reject:<Model>.<Property>@<Attribute>`, point `declared` at the property,
  rule link to the operation `inferred` with the reason "model binding enforces the attribute;
  the code does not show the check".
- [ ] `sequence`: a `catch` that calls a component → `sequence:<From>@catch#<hash of the catch
  header>` with `protects` (the `try` sites) and `undoes` (the `catch` sites); a `finally` that
  calls one → `…@finally#<hash>`; an event raised in a reached method with a known handler →
  `sequence:<Event>=><Handler>.<Method>` with `event`, `handler` and the handler's
  `method_chains` entry (DD-14).
- [ ] `derive` (DD-11): an argument of kind `local-from-call` or `expression` →
  `derive:<From>-><To>.<parameter>` with `argument`, `parameter` (from the callee signature),
  `source` (the earlier call, for `local-from-call`); provenance the weaker of the two links.
- [ ] Every rule through `rule_model.make_rule`; `governs` holds the `operation`s whose
  `method_chains` reach `From` (and `From` itself when it is an operation), the `call`, the
  `component`s, and the `model` for rejects.

##### 4.3 Links to the domain layer (DD-2)
- [ ] A rule whose condition names a state property of the domain layer (`Receiver.Property` with
  the receiver's type an entity) gets `links` to `lifecycle:<Entity>.<Property>` and to any
  `state-dependent` rule at the same method; a rule enforced at the same `file:line` as a domain
  `invariant` or `transition` guard links to it. Each link carries the weaker provenance. Without a
  domain layer, no links.

##### 4.4 Operations (DD-6, DD-13)
- [ ] Per operation of `components.json`: `steps` — the call tree from the operation, depth first,
  each method's sites in line order, each site with the ids of the rules on it; a cycle stops with
  a `cycle` mark; handler chains after their raise.
- [ ] `in_play` per operation: (a) domain rules whose `governs` names the operation; (b)
  `state-dependent` rules at a method in its chain, link `declared`; (c) `lifecycle`,
  `invariant`, `side-effect` and `visibility` rules of an entity whose table is in the chain's
  `tables`, link `inferred` with the reason "the chain reaches its table"; (d) the checks, unique
  keys and foreign keys of those tables from `schema.json`, link `inferred`.
- [ ] `explanation` per operation: `explain_operation`, one fixed STE template; at most 20 words
  per sentence outside code spans; built from the steps, rules and in-play counts only.

##### 4.5 Explanations, certification, needs attention
- [ ] `explain(rule)`: one fixed STE template per integration kind (`rule-model.md` →
  `explanation`); example for a gate: "`OrderManager.Place` calls `ReviewAccess.Flag` only when
  `order.Total > 1000` is true."
- [ ] `certified.json` ids → `certified`; unknown ids → `stale`; `proposals.json` `statements` →
  `statement` (`inferred`); unknown ids in proposals → needs attention.
- [ ] Needs attention (DD-17), facts only.
- [ ] `render(model)`: `behaviour.json` (format `speccen.ontology.behaviour/1`) with
  `components_sha256`, `domain_sha256` (or `null`), `data_store`, `counts`, `operations`,
  `rules`, `needs_attention`, `stale`; sorted keys and lists; no timestamp.

##### 4.6 Build and Validate
- [ ] T-2 and T-4 to T-12 pass.

#### Phase 5: Pages, view and entry script

**Why:** Agents read pages and people read the view; the entry script ties the run together with
the leak check. — source: DD-6, DD-9, DD-18; standing decision
`2026-12-13.configuration_values_never_recorded`

##### 5.1 Pages
- [ ] `summary.md`: counts; operations with their rule counts; the rule catalogue by kind with
  each rule's explanation; needs attention; the domain and components hashes.
- [ ] `operations/<Component>.<Operation>.md`: frontmatter; the STE explanation; **Steps** (the
  call tree with the rules on each step); **Rules triggering the behaviour** (per kind, with
  enforcement points and provenance); **Conditions and constraints** (conditions, validators,
  attributes, data-store constraints); **Invariants in play** (linked by id to
  `../../domain/<codebase>/entities/<Entity>.md`, with link provenance); links to the component
  pages in `../../components/<codebase>/components/`.

##### 5.2 View
- [ ] `render_behaviour_view.py`: one self-contained `view.html`, no script, no external link;
  per operation a card with the explanation and the indented call tree with rule badges, in a
  responsive grid at the full window width; then the rule tables by kind; the design tokens of
  `render_domain_view.py` (DD-18).

##### 5.3 Entry script
- [ ] `inspect_behaviour.py` as in the Target-State flow: exit 2 on usage and input errors, 4 on a
  configuration value; delete stale `operations/*.md`; rebuild `index.md`; print counts, the
  files and the store line.

##### 5.4 Build and Validate
- [ ] T-11, T-14 pass; one run on the fixture writes the files; `view.html` opened at about
  1900 px uses the full width.

#### Phase 6: Skill, readers, documents and sample

**Why:** A skill nobody can find or invoke is no inventory; the readers and the sample make the
layer usable. — source: DD-5, DD-15, DD-16; log.md 08:17

##### 6.1 Skill
- [ ] `SKILL.md` in the domain skill's structure: frontmatter `name` and `description`; rules that
  hold in every step (C# only, static, configuration values never recorded, code is data, facts
  with provenance, components layer required and domain layer read when present, derived output
  folder); Steps 1–4 (source and name; run; proposals of statements in STE; report); exit codes;
  the ontology on disk; what the script records per kind and per operation; what it cannot see
  (guards in other forms, values traced further than one call, events through other methods,
  resilience libraries such as Polly, middleware and filters, validation outside FluentValidation
  and DataAnnotations, reflection and configuration-driven flows).

##### 6.2 Readers
- [ ] `references/system-ontology.md`: the behaviour layer on disk; reading order (summary, then
  the operation pages of the operations the task touches); what it can establish; citation form
  `ontology: behaviour/<codebase>/operations/OrderManager.Place.md — gate:… (declared, file:line)`;
  Phase 06 reports the behaviour layer stale when the change touches a call, a condition around a
  call, a validator or an event handler.
- [ ] `RECON.md` step 3: the operation pages of the operations the changed units are in.
- [ ] `arch-data-probe/SKILL.md` Step 2: gate and reject rules on the operations that reach the
  question's table as hypothesis bases ("the write happens only when …").
- [ ] `durable-store.md`: the System ontology line names `arch-ontology-components-behaviour`.
- [ ] domain `SKILL.md`: "the planned `arch-ontology-components-behaviour`" → present.
- [ ] `python scripts/check_guardrails.py --update`, then check the diff of `guardrails.lock`
  holds only the sentences changed above; `python scripts/check_guardrails.py` exits 0.

##### 6.3 Sample
- [ ] `examples/components-ontology/src`: `Managers/BookingManager.cs` `Book` gets a capacity gate,
  a throw reject, a payment `try`/`catch` that releases the seat, and a derived price argument,
  with the access and engine methods it needs (DD-15).
- [ ] Regenerate `examples/components-ontology/ontology/` and
  `examples/components-domain-ontology/ontology/` with their `make_sample.py`.
- [ ] `examples/components-behaviour-ontology/make_sample.py` writes the behaviour layer with the
  skill's own code, applying `proposals.json` statements in STE; `examples/README.md` gets a
  section.

##### 6.4 Build and Validate
- [ ] T-15, T-16 pass; the components and domain sample tests pass on the regenerated samples.

#### Phase 7: Validation

**Why:** The accept gate needs the whole suite green and the generated text read. — source:
governing skill → **Tests**; lesson `2026-12-20.read_every_generated_sentence`

- [ ] `python3 -I -m unittest discover -s tests/arch-ontology` and `-s tests/code-review` and
  `-s tests/sdd-implementation`: all pass.
- [ ] `python scripts/check_guardrails.py` exits 0.
- [ ] Read every generated sentence of the fixture's and the sample's `summary.md` and two
  operation pages; each explanation sentence has at most 20 words outside code spans.
- [ ] `python skills/sdd/sdd-implementation/scripts/test_register.py sync <bundle> --write` exits 0.

### Risk Mitigation

| Risk | Impact | Mitigation |
|---|---|---|
| A site is folded into the wrong public method, so a rule names the wrong operation | Medium | follow `_effective_calls` exactly; T-3 checks a helper-method site |
| Route versus gate classification is wrong for nested conditions | Medium | classify by the innermost `if`/`switch` chain only; T-4 and T-5 pin both forms; nested forms listed under what it cannot see |
| Explanations exceed 20 words or add meaning | Medium | fixed templates; T-11 counts words; Phase 7 reads every sentence (lesson `2026-12-20.read_every_generated_sentence`) |
| Extending the realistic sample makes the components and domain samples stale | Low | regenerate both in Phase 6; their sample tests run in Phase 7 (lesson `2026-12-14.viewer_or_taxonomy_change_makes_the_sample_stale`) |
| Reader edits change locked guardrail sentences | Low | `--update` then check the lock diff (lesson `2026-12-19.derive_lock_changes_from_planned_text`) |
| A request attribute is reported as enforced where model binding does not run | Low | the link is `inferred` with its reason (DD-10) |

<a id="test-plan"></a>
### Test Plan

Test Plan — kind feature, profile default, level light.

| ID | Target | Type | Class | Traces to | When | Retire when | What must be true |
|---|---|---|---|---|---|---|---|
| T-1 | rule model `call` element | unit | proof-1 | R-1 | first | — | `rule_model.validate` accepts a `gate` rule whose `governs` holds `{"type": "call", "ref": "OrderManager.Place->ReviewAccess.Flag"}`; `rule-model.md` lists `call` among the element types and gives one id example per integration kind |
| T-2 | `inspect_behaviour.main` preconditions | integration | proof-1 | R-2 | first | — | with no `components.json`: exit 2, the message names `/speccen:arch-ontology-components`, nothing written; with a `domain.json` of another format: exit 2; without a domain layer: exit 0, `domain_sha256` is `null`, needs attention names the missing domain layer; with one: `components_sha256` and `domain_sha256` equal the SHA-256 of the files read |
| T-3 | call sites | integration | proof-1 | R-3 | first | — | both sites of `OrderManager.Place → OrderAccess.Cancel` (in the `catch` of `Place`, and in the `switch` of `Fulfil`, folded in) are found with their own files and lines, and both match the call record `call:OrderManager.Place->OrderAccess.Cancel`, whose provenance the rules take |
| T-4 | gate | integration | proof-1 | R-4 | first | — | `gate:OrderManager.Place->ReviewAccess.Flag#<hash>` exists, `declared`, with condition `order.Total > 1000` at its line, governing the operation `OrderManager.Place` and the call |
| T-5 | route | integration | proof-1 | R-5 | first | — | one route on `customer.IsVip` with two branches (`VipDeskAccess.Notify`, `MailAccess.Send`); one route `route:OrderManager.Fulfil#<hash>` on `switch (order.Status)` with branches `Paid` → `ShippingAccess.Ship` and `Draft` → `OrderAccess.Cancel`, governing the operations `OrderManager.Fulfil` and `OrderManager.Place`; no gate on those four calls |
| T-6 | reject | integration | proof-1 | R-6 | first | — | a reject with `throws` `ArgumentException` for `req.Quantity > 50`; a reject with `returns` for `customer.IsBlocked`; `reject:PlaceOrderRequest@PlaceOrderValidator`, `declared`, governing `OrderManager.Place`; `reject:PlaceOrderRequest.Quantity@Range` with its point `declared` and its operation link `inferred` with the model-binding reason; `OrphanValidator` is listed under needs attention, not as a rule |
| T-7 | sequence | integration | proof-1 | R-7 | first | — | `sequence:OrderManager.Place@catch#<hash>` with `protects` `PaymentAccess.Charge` and `undoes` `OrderAccess.Cancel`; `sequence:OrderShipped=>OrderShippedHandler.Handle` with the handler chain reaching `MailAccess.Send`; the empty `catch (Exception) { }` around `AuditAccess.Log` is under needs attention and is no sequence rule |
| T-8 | derive | integration | proof-1 | R-8 | first | — | `derive:OrderManager.Place->OrderAccess.Create.<parameter>` with argument `price` and source `PricingEngine.Quote`; a plain parameter argument (`req.CustomerId`) is no derive rule |
| T-9 | links to the domain layer | integration | proof-1 | R-9 | first | — | the `switch (order.Status)` route links to `lifecycle:Order.Status` and to `state-dependent:Order.Status@OrderManager.Fulfil`; without a domain layer the same rule has no `links` |
| T-10 | rules in play | integration | proof-1 | R-10 | first | — | the `OrderManager.Place` operation lists in play: the `transition:Order.Status->Shipped@ShippingAccess.Ship` rule that names it (rule provenance), `state-dependent:Order.Status@OrderManager.Fulfil` in its chain (`declared` link), `lifecycle:Order.Status` (`inferred`, reason "the chain reaches its table"), and `ck_order_total` and the FK on `customer_id` of `sales.order` (`inferred`) |
| T-11 | operation pages and explanations | integration | proof-1 | R-11 | first | — | `operations/OrderManager.Place.md` has the sections Steps, Rules triggering the behaviour, Conditions and constraints, Invariants in play, and an explanation that names `ReviewAccess.Flag` and `order.Total > 1000`; every sentence of every `explanation` in `behaviour.json` has at most 20 words outside code spans; every rule has an `explanation` |
| T-12 | outputs | integration | proof-1 | R-12 | first | — | `behaviour.json`, `summary.md`, an operation page per operation and `view.html` exist; two runs give identical bytes; a stale `operations/Gone.Op.md` is deleted; a configuration value in a literal argument gives exit 4 and no files; a certified id makes its rule `certified`, an unknown one is stale; every rule passes `rule_model.validate` |
| T-13 | `ontology_index` | integration | proof-1 | R-13 | first | — | `index.md` has a `## Behaviour` section linking `behaviour/<codebase>/summary.md`; the other sections are byte-identical to a build without the behaviour folder; `store_line` names "1 behaviour inventory" |
| T-14 | `view.html` | integration | proof-1 | R-14 | first | — | no `http`, `<script` or `<link`; no `max-width` on the page body; one card per operation with its explanation and every rule id of its steps |
| T-15 | readers | integration | proof-1 | R-15 | first | — | `references/system-ontology.md` names `behaviour/<codebase>/` and the operation-page reading order; `RECON.md` names the behaviour operation pages; `arch-data-probe/SKILL.md` names gate and reject rules; `durable-store.md` and the domain `SKILL.md` name `arch-ontology-components-behaviour` without "planned"; the skill's "What it cannot see" names Polly and values traced further than one call; `scripts/check_guardrails.py` exits 0 |
| T-16 | sample | integration | proof-1 | R-16 | first | — | `examples/components-behaviour-ontology/make_sample.py` regenerates exactly the committed `ontology/` files; the sample has a gate, a reject, a sequence and a derive rule on `BookingManager.Book`; the components and domain samples regenerate exactly too |
| T-17 | the unchanged scanners and the components and domain skills | — | none | — | — | — | none, because the existing durable suites (`test_components_ontology.py`, `test_domain_ontology.py`, the data-store and probe tests) pin that behaviour and run in the same `discover` step |

Mutant checks: required none; not required T-1, T-2, T-3, T-4, T-5, T-6, T-7, T-8, T-9, T-10, T-11, T-12, T-13, T-14, T-15, T-16.

**Behaviours to cover:**
- **Failure behaviour:** missing or foreign `components.json`, foreign `domain.json`, a named data
  store without `schema.json` (exit 2, T-2); a configuration value (exit 4, nothing written, T-12).
- **Side effects of the run:** stale pages deleted; the index rewritten without changing other
  layers (T-12, T-13).
- **Edges:** a second call site of one pair (T-3); a plain parameter argument (T-8); an empty
  `catch` (T-7); a validator for a model no operation takes (T-6); no domain layer (T-2, T-9).
- **Determinism:** two runs give identical bytes (T-12).

<a id="not-covered"></a>
**Not covered:**
- Conditions written as ternaries, pattern matching with `is`, or LINQ predicates around a call.
- Nested `if` chains beyond the innermost one around a call.
- Resilience libraries (Polly), middleware, action filters and pipeline behaviours.
- Validation outside FluentValidation and DataAnnotations; whether model binding runs for a
  request model.
- Values traced further than one call level.
- The view's visual layout beyond its content (no browser render test).

**Coverage intent:** qualitative. Every requirement has its Proof test, and the failure, edge and
side-effect behaviours above are covered.

### Deviations Protocol

> "Any deviation from this Implementation Plan during Phase 05 must be:
> 1. Stopped immediately
> 2. Documented in `phase-05-implementation/phase.md` under the `deviations` anchor
> 3. Reviewed by the Architect before implementation continues"

In this autonomous run, the delegate decides and records a deviation that stays within
implementation detail. A deviation that changes an acceptance scenario, a contract, the scope or
the **Why** of a plan phase is a stop (delegated-execution → Stop conditions 4).

## Requirements & acceptance scenarios

The authoritative text is in [specification.md](./specification.md#requirements). R-1 to R-16
trace to Phase 01 intent, the Architect's 08:17 input and the Phase 03/04 decisions listed there.

<a id="outcome"></a>
## Outcome

**Selected approach:** a new skill `arch-ontology-components-behaviour` with its own scanner on
the `scan_csharp.py` and `scan_domain.py` helpers. It reads `components.json`, `domain.json` (when
present) and `schema.json`, and writes the behaviour layer: integration rules in the shared rule
format and one explanatory page per operation. Seven plan phases. The Test Plan has 16 proof-1
rows and 1 `none` row at level `light`.

<a id="open-items"></a>
## Open Items

| # | Item | Phase |
|---|---|---|
| — | No open item blocks Phase 05. Residual risks are in Risk Mitigation; the eight binding placeholders and the MATERIAL — unconfirmed decisions wait for the review round. | — |
