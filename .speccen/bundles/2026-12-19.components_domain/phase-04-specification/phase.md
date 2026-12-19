---
type: Phase
phase: "04 — Specification"
status: COMPLETE
description: Seven-phase plan for the shared rule model and arch-ontology-components-domain — fixture and seams, rule model, domain scanner, domain model, outputs and index, skill and readers, validation; 15 requirements, 16 test rows at level light
---

<a id="phase-top"></a>
# Components domain — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| none — `.speccen/extensions/specification/` does not exist | — | — |

<a id="interview"></a>
## Interview

The analysis and the Phase 01–03 decisions leave three choices open. The delegate answered them
under delegation (autonomous).

**Round 1**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 04/1 | Is a rule id built from what it governs, as `<kind>:<subject>[@<where>]` (for example `transition:Order.Status->Submitted@OrderAccess.Submit`), with a short SHA-1 of the whitespace-normalised condition text where a rule has no name, and is every rule one record in format `speccen.ontology.rules/1` (id, family, kind, statement, governs, enforced_at, provenance)? | — | binding (B-1) — record as ADR: yes | delegate: as proposed — basis: log.md "all arch-ontolog-* skills will inventorize the system …"; `2026-12-13.certification_file` (stable ids); DD-2, DD-7 — [DD-16](../decisions.md#dd-16) — ADR 2026-12-19.rule_id_and_record_format |
| 04/2 | Is the domain layer's `view.html` a static page that Python renders (lifecycles as inline SVG state diagrams, rule tables), with no JavaScript viewer folder? | — | binding (B-4) — record as ADR: yes | delegate: as proposed — basis: log.md "all arch-ontolog-* skills will inventorize the system, useable for an AI agent, skill, etc ..." (agents read pages, not the view); Phase 02 (`arch-ontology.yml` must list every viewer folder) — [DD-17](../decisions.md#dd-17) — ADR 2026-12-19.domain_view_rendered_in_python |
| 04/3 | Are single-column constraints (`IsRequired`, `HasMaxLength`, a check on one column) left out of the rule inventory, because they fit no state kind and the other layers already record them? | — | yes | delegate: as proposed — basis: DD-2 (the six state kinds); Phase 02 (attributes in `components.json`, checks in `schema.json`) — [DD-18](../decisions.md#dd-18) |

<a id="adrs-raised"></a>
## ADRs raised in this phase

| ADR | Status | Reach | Decision |
|---|---|---|---|
| [2026-12-19.rule_id_and_record_format](../adrs/2026-12-19.rule_id_and_record_format.md#decision) | PENDING | B-1 | Rule ids come from what a rule governs; every rule is one record in `speccen.ontology.rules/1` |
| [2026-12-19.domain_view_rendered_in_python](../adrs/2026-12-19.domain_view_rendered_in_python.md#decision) | PENDING | B-4 | The domain view is a static page rendered in Python, with no JavaScript viewer |

Fence records for this phase: [FR-10](../decisions.md#fr-10) (DD-16) and
[FR-11](../decisions.md#fr-11) (DD-17). Both are `complies`.

<a id="implementation-plan"></a>
## Implementation Plan

### Proposed Changes Summary

**Files to be created:**

| File | What |
|---|---|
| `skills/arch/rule_model.py` | shared rule model: `FORMAT`, `FAMILIES`, `KINDS`, `PROVENANCE`, `rule_id(kind, subject, where=None, text=None)`, `make_rule(...)`, `validate(rule)`, `strongest(provenances)`, `weakest(provenances)` (DD-7, DD-16) |
| `skills/arch/rule-model.md` | the rule record format, families, kinds and id scheme, for agents and both rule skills (DD-7) |
| `skills/arch/arch-ontology-components-domain/SKILL.md` | the skill: rules, steps, exit codes, layout, what it records, what it cannot see |
| `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py` | statement facts from C# text, on `scan_csharp.py`'s helpers loaded by path (DD-10) |
| `skills/arch/arch-ontology-components-domain/scripts/domain_model.py` | facts + `components.json` + `schema.json` + person/agent files → domain model and pages |
| `skills/arch/arch-ontology-components-domain/scripts/render_domain_view.py` | static `view.html` (DD-17) |
| `skills/arch/arch-ontology-components-domain/scripts/inspect_domain.py` | entry point: arguments, preconditions, leak check, writing, index |
| `tests/arch-ontology/fixtures/domain/src/**.cs`, `tests/arch-ontology/fixtures/domain/schema.json` | fixture with every state kind |
| `tests/arch-ontology/test_domain_ontology.py` | the planned tests |
| `examples/components-domain-ontology/make_sample.py`, `examples/components-domain-ontology/ontology/**` | worked example for `harbour_events`, all three layers |

**Files to be modified:**

| File | Change |
|---|---|
| `skills/arch/ontology_index.py` | `DOMAIN_FORMAT`, a `## Domain` section after Components, and the domain count in `store_line` and in the intro |
| `skills/sdd/sdd-governing-workflow/references/system-ontology.md` | domain layer in the tree, the reading order, what it can and cannot establish, citing, stale reporting |
| `skills/sdd/sdd-governing-workflow/SKILL.md` | **System Ontology** section: one paragraph on the domain layer (no locked line changes) |
| `skills/sdd/sdd-governing-workflow/references/durable-store.md` | the `REF` line names `arch-ontology-components-domain` |
| `scripts/guardrails.lock` | the matching `REF` line |
| `skills/code/code-review/references/RECON.md` | step 3: read the domain pages of entities the changed units write, as references |
| `skills/arch/arch-data-probe/SKILL.md` | Step 2: read the domain page of each entity behind a table in the question; hidden-visibility and side-effect rules are hypothesis bases |
| `.github/workflows/arch-ontology.yml` | path `examples/components-domain-ontology/**` |
| `README.md`, `ARCHITECTURE.md`, `examples/README.md` | the new skill, layer and example |

**Files to be deleted:** none.

**New patterns:**
- a shared rule record (`speccen.ontology.rules/1`);
- a second skill that loads another skill's scanner helpers by path (DD-10);
- a view rendered in Python (DD-17).

**Patterns eliminated:** none.

**Data stores whose structure changes:** none. The skill reads `schema.json` only.

<a id="target-flow"></a>
### Target-State Execution Flow

`inspect_domain.py <source> --name <codebase> [--data-store <name>] --root <repo-root>`:

```
        ┌───────────────────────────────────────────────┐
        │ inspect_domain.py <source> --name <codebase> … │
        └───────────────────────┬───────────────────────┘
                                ▼
                     ┌─────────────────────┐
                     │ source is a folder? │──no──► Fail, exit 2
                     └──────────┬──────────┘
                             yes│
                                ▼
             ┌─────────────────────────────────────┐
             │ components/<codebase>/components.json│──missing / bad format──►
             │ exists, format …components/1?        │   Fail "run arch-ontology-
             └──────────────────┬──────────────────┘   components first", exit 2
                             yes│
                                ▼
             ┌─────────────────────────────────────┐
             │ data store: --data-store, else the   │──named but missing──► exit 2
             │ one components.json names, else none │
             └──────────────────┬──────────────────┘
                                ▼
             ┌─────────────────────────────────────┐
             │ read certified.json, proposals.json  │──bad JSON──► exit 2
             │ (domain/<codebase>/, optional)       │
             └──────────────────┬──────────────────┘
                                ▼
             ┌─────────────────────────────────────┐
             │ scan_domain.scan(source)             │
             │ (scan_csharp helpers, by path)       │
             └──────────────────┬──────────────────┘
                                ▼
             ┌─────────────────────────────────────┐
             │ domain_model.build: state properties │
             │ → writes → guards → traced values →  │
             │ operations → states → rules (6 kinds)│
             │ → certify → needs attention          │
             └──────────────────┬──────────────────┘
                                ▼
             ┌─────────────────────────────────────┐
             │ render domain.json, summary, entity  │
             │ pages, view.html; any output holds a │──yes──► Fail, exit 4
             │ config value fragment?               │         (nothing written)
             └──────────────────┬──────────────────┘
                              no│
                                ▼
             ┌─────────────────────────────────────┐
             │ delete stale pages; write files;     │
             │ ontology_index.build_index (3 layers)│
             └──────────────────┬──────────────────┘
                                ▼
             ┌─────────────────────────────────────┐
             │ print counts, files, store line;     │
             │ exit 0                               │
             └──────────────────────────────────────┘
```

What changed relative to the current state: a second pipeline runs after the components one.
It reads the components pipeline's output and the same source, and it leaves that pipeline
unchanged. Compare with the [current-state flow](../phase-02-code-analysis/phase.md#code-analysis).

### Strategy Evaluation

Phase 03 decided the approach (DD-7, DD-10, DD-11, DD-15). No prototype was run.

| Strategy | Impact | Risk | Complexity | Verdict |
|---|---|---|---|---|
| A new skill with its own scanner on `scan_csharp.py`'s helpers, reading `components.json` | ★★★★★ | Low | Medium | ✅ Selected (DD-10) |
| Extend `scan_csharp.py` and `components.json` with statement facts | ★★★★☆ | Medium: changes a stable skill and its tests | Medium | ❌ Not selected |
| Agent-only extraction, no scanner | ★★☆☆☆ | High: not deterministic, not testable | Low | ❌ Not selected (`2026-12-13.code_layer_stdlib_scanner`) |

### Implementation Phases

#### Phase 1: Fixture, seams and failing tests

**Why:** Every Proof test must fail on an assertion before its behaviour exists, so the
fixture and the seams come first. — source: governing skill → **Tests**; Phase 02 (the
components fixture has no state rules)

##### 1.1 Fixture
- [x] `tests/arch-ontology/fixtures/domain/src/Data/Entities.cs`, with:
  - `Order` (`Id`, `Status: OrderStatus`, `ClosedAt: DateTimeOffset?`, `Total`, `Paid`,
    `IsDeleted`, `ModifiedAt`, `RowVersion` with `[Timestamp]`, `Lines`);
  - `Invoice` (`Id`, `StatusCode: string`, `Amount`);
  - `enum OrderStatus { Draft, Submitted, Approved, Closed, Cancelled }`.
- [x] `Data/AppDbContext.cs`, with:
  - `DbSet<Order> Orders`, `DbSet<Invoice> Invoices`;
  - `modelBuilder.Entity<Order>().HasQueryFilter(o => !o.IsDeleted)`;
  - `ToTable("order", "sales", t => t.HasCheckConstraint("ck_order_closed", "closed_at IS NULL OR status = 'Closed'"))`;
  - `Property(o => o.Status).HasConversion<string>()`;
  - `Property(o => o.ModifiedAt).HasDefaultValueSql("now()")`;
  - an override of `SaveChangesAsync` that sets `ModifiedAt` on every modified `Order` and turns
    the delete of an `Order` into `IsDeleted = true`.
- [x] `Data/AuditInterceptor.cs`: `class AuditInterceptor : SaveChangesInterceptor`, which sets
  `ModifiedAt`.
- [x] `Contracts/OrderSubmitted.cs`: `record OrderSubmitted(long OrderId) : INotification`, and
  `Handlers/OrderSubmittedHandler.cs`: `INotificationHandler<OrderSubmitted>`.
- [x] `Managers/OrderManager.cs`, with:
  - `Submit(long id)` → `_access.Submit(id)`;
  - `Approve(long id)` → `_access.SetStatus(id, OrderStatus.Approved)`, a one-level trace with
    an enum member;
  - `Reopen(long id, OrderStatus s)` → `_access.SetStatus(id, s)`, a value from further away.
- [x] `Managers/InvoiceManager.cs`: `Issue(long id)` → `_invoices.SetStatus(id, "issued")`, a
  one-level trace with a literal.
- [x] `Access/OrderAccess.cs`, with:
  - `Submit`: `if (order.Status != OrderStatus.Draft) throw new InvalidOperationException(...)`;
    `order.Status = OrderStatus.Submitted;` `_mediator.Publish(new OrderSubmitted(id));`;
  - `SetStatus(long id, OrderStatus status)`: `order.Status = status;`;
  - `Close`: `if (order.Paid < order.Total) throw ...;` `order.Status = OrderStatus.Closed;`
    `order.ClosedAt = DateTimeOffset.UtcNow;`.
- [x] `Access/InvoiceAccess.cs`: `SetStatus(long id, string status)` → `invoice.StatusCode = status;`,
  and `Void` → `invoice.StatusCode = "void";`.
- [x] `Engines/ShippingEngine.cs`: `Quote(Order order)` with
  `switch (order.Status) { case OrderStatus.Approved: … default: … }`.
- [x] `Program.cs`: DI registrations for the managers, accesses and engine.
- [x] `tests/arch-ontology/fixtures/domain/schema.json` (format `speccen.ontology.data-store/1`):
  - `sales.order`: check `ck_order_closed` over `closed_at` and `status`; check
    `ck_order_total` `(total >= 0)`; `status` check
    `status IN ('Draft','Submitted','Approved','Closed','Cancelled')`; filtered index
    `order_open_idx` with filter `(status <> 'Closed')`; `modified_at` default `now()`;
    computed `balance`;
  - `billing.invoice`: FK `status_code` → `billing.invoice_status(code)`;
  - `billing.invoice_status`: table.

##### 1.2 Seams
- [x] [seam] `skills/arch/rule_model.py`: the constants, and the functions `rule_id`,
  `make_rule`, `validate`, `strongest` and `weakest`, each raising `NotImplementedError`.
- [x] [seam] `skills/arch/arch-ontology-components-domain/scripts/scan_domain.py`: `scan(root)`
  raises `NotImplementedError`.
- [x] [seam] `…/scripts/domain_model.py`: `build(facts, components, schema=None, certified=None, proposals=None, components_sha256=None)`, `render(model)` and `pages(model)` raise `NotImplementedError`.
- [x] [seam] `…/scripts/render_domain_view.py`: `render(model)` raises `NotImplementedError`.
- [x] [seam] `…/scripts/inspect_domain.py`: `main(argv)` parses the arguments and returns 2 for
  usage errors; past argument parsing it raises `NotImplementedError`.
- [x] [seam] `skills/arch/ontology_index.py`: `DOMAIN_FORMAT = "speccen.ontology.domain/1"`;
  `_domain_section` returns `[]`.

##### 1.3 Failing tests
- [x] Write T-1 to T-15 in `tests/arch-ontology/test_domain_ontology.py`, each with its marker
  `2026-12-19.components_domain/T-<n>` in a comment. A shared fixture helper builds
  `components.json` for the domain fixture with the components skill's own code into a
  temporary root.
- [x] Run each one and see it fail on an assertion or `NotImplementedError`, never on an
  import or setup error. Record the runs in Phase 05 `test-runs`.

##### 1.4 Build and Validate
- [x] `python3 -I -m unittest discover -s tests/arch-ontology`: the existing 98 tests pass, and
  T-1 to T-15 fail for the right reason.
- [x] No new warnings from `python3 -W error -c "import ast; ast.parse(open(p).read())"` over
  the new modules.

#### Phase 2: Shared rule model

**Why:** Both rule skills write one format, so the format exists before the first writer. —
source: DD-7, DD-2, DD-16; log.md "yes, go ahead" (one shared rule model)

##### 2.1 `rule_model.py`
- [x] `FORMAT = "speccen.ontology.rules/1"`; `PROVENANCE = ("declared", "inferred", "certified")`;
  `FAMILIES = {"state": (...6 kinds...), "integration": ("gate", "route", "reject", "sequence", "derive")}`.
  The state kinds are `lifecycle`, `transition`, `invariant`, `side-effect`, `visibility`,
  `state-dependent` and `reaction` (lifecycle/transition are two record kinds of one DD-2 kind).
- [x] `rule_id(kind, subject, where=None, text=None)` → `"<kind>:<subject>"`, plus
  `"@<where>"` when given, plus `"#<sha1(text normalised)[:8]>"` when `text` is given and no
  name exists. A `ValueError` for an unknown kind or an empty subject.
- [x] `make_rule(kind, subject, *, where=None, text=None, statement=None, governs=(), enforced_at=())` → a dict with `id`, `family`, `kind`, `statement` (`{"text", "provenance"}` or `None`), `governs` (`[{"type", "ref"}]`), `enforced_at` (`[{"source": "code"|"database", "file", "line", "table", "constraint", "text", "provenance", "reason"}]`) and `provenance` = `strongest` of the enforcement provenances.
- [x] `validate(rule)` → a list of problems: unknown family/kind, a kind outside its family,
  a provenance outside `PROVENANCE`, a missing key, a `declared` code point without `file`
  and `line`.
- [x] `strongest`: `certified` > `declared` > `inferred`. `weakest` is the reverse.

##### 2.2 `rule-model.md`
- [x] The record, every field, both families with every kind and its meaning, the id scheme
  with one example per kind, and the provenance rules (DD-11's weaker link). Frontmatter
  `type: Reference`, `kind: rule-model`.

##### 2.3 Build and Validate
- [x] T-1 passes; the existing tests pass.

#### Phase 3: Domain scanner

**Why:** The model needs statement facts that `scan_csharp.py` does not keep, read with its
own helpers so the components skill stays unchanged. — source: DD-10; Phase 02 (`scan()`
drops body spans, `scan_csharp.py:616-617`)

##### 3.1 Loading
- [x] `_csharp()` loads `../../arch-ontology-components/scripts/scan_csharp.py` by path with
  `importlib.util.spec_from_file_location`, and uses `mask`, `match_brace`, `match_paren`,
  `_members`, `_properties`, `split_top`, `params`, `Source`, `TYPE_DECL`, `_namespaces` and
  `_namespace_at`.

##### 3.2 Facts — `scan(root)` returns `{"types": {...}, "writes": [], "guards": [], "conditions": [], "ef": {...}, "save_hooks": [], "events": {...}}`
- [x] **types**: per type, its name, kind, bases, file:line, properties (from `_properties`)
  and methods with params (from `_members`).
- [x] **writes**: in each method body, assignments `<recv>.<Prop> = <rhs>;` and object
  initializer members `new <Type> { <Prop> = <rhs> }`, each with the type, method, receiver,
  property, rhs text, rhs kind (`literal` string or number, `enum` `X.Y`, `parameter` name of
  the method, `other`), and file:line.
- [x] **guards**: for each write, the conditions of every enclosing `if`/`else if`/`case`
  (text as written, file:line), and every guard clause `if (<cond>) throw …;` earlier in the
  same method body (condition, thrown type, file:line).
- [x] **conditions**: every `switch (<recv>.<Prop>)` and `if (…<recv>.<Prop> ==|!=…)` in a
  method body, with the member, the compared values and file:line.
- [x] **ef**: `HasQueryFilter` (entity, lambda text), `HasCheckConstraint` (entity, name,
  expression, both the `ToTable(t => t.…)` and the direct form), `HasConversion` on a
  property, `HasDefaultValue`/`HasDefaultValueSql`, `HasComputedColumnSql`,
  `IsConcurrencyToken`/`IsRowVersion`/`[Timestamp]`/`[ConcurrencyCheck]`, `ValueGeneratedOn…`,
  each with entity, property, text and file:line.
- [x] **save_hooks**: overrides of `SaveChanges`/`SaveChangesAsync` in a `DbContext`, and
  types with base `SaveChangesInterceptor` or `ISaveChangesInterceptor`; per hook, the
  assignments in it (`<x>.<Prop> = …`, `entry.State = EntityState.<S>`) and the entity types
  it names (`Entries<T>()`, `is T`, `as T`).
- [x] **events**: event types (base `INotification` or a name ending in `Event` raised through
  `Publish`/`Send`/`AddDomainEvent`/`Raise`), handlers (`INotificationHandler<T>`), and raises
  (`<recv>.<Publish|Send|AddDomainEvent|Raise>(new <Event>(…))` with method and file:line).
- [x] Literal text is read from `Source.text` at the masked offsets, so comments never yield
  a fact.

##### 3.3 Build and Validate
- [x] T-4's and T-7's scanner assertions pass; the existing tests pass.

#### Phase 4: Domain model

**Why:** The facts become rules of the six state kinds, joined to components, operations and
tables, with honest provenance. — source: DD-1, DD-5, DD-8, DD-9, DD-11, DD-13, DD-18; Phase 03
[Domain understanding, deepened](../phase-03-compliance-review/phase.md#compliance)

##### 4.1 State properties (DD-8)
- [x] Entities: the models with `entity` set in `components.json`.
- [x] Built-in rules: an entity property whose type is an enum model; a `string` or enum
  property whose name ends in `Status`, `State`, `Stage` or is `StatusCode`; a `bool` named
  `IsDeleted`, `IsArchived`, `IsActive`, `IsCancelled` or `Deleted`. All `declared`, with the
  reason naming the rule.
- [x] `proposals.json` → `state_properties`: `{"<Entity>.<Prop>": {"reason": "…"}}` adds
  `inferred` ones; an unknown entity or property is listed under needs attention.

##### 4.2 Writes, values and operations (DD-5, DD-11)
- [x] A write belongs to a state property when its type is the entity, the receiver's
  declared type is the entity, or it is an initializer of the entity.
- [x] The value comes from the rhs: a `literal` gives that value; `enum` gives the member;
  `parameter` traces one level through every call in `components.json` whose `to` is the
  writing method. It reads the caller's argument text at the call's file:line, binds it to the
  parameter by position (or by `name:`), and takes a literal or enum argument as the value.
  Provenance is `weakest(call provenance, "declared")`. Anything else is the value `unknown`.
- [x] Operations: every key in `method_chains` whose entry `reaches` the writing method (or
  the caller, for a traced value), plus the method itself when it is an operation. A write in
  an entity method gets `operations: []` and the reason "entity methods are not traced".

##### 4.3 States (DD-9)
- [x] Per state property, its states, each with its sources:
  - enum members (`declared`, the enum's file:line);
  - written values;
  - values in `schema.json` checks and index filters on the property's column (parsed from
    `IN (…)`, `= ANY (ARRAY[…])` and `<col> = '<v>'` / `<col> <> '<v>'`).
- [x] When the column has a foreign key to a table, `held_as_data: "<schema>.<table>"`, with
  the statement "The full set of states is held as data in <table>; the ontology does not read
  it."
- [x] A `bool` flag has the states `true` and `false`.

##### 4.4 Rules (DD-1, DD-2, DD-16, DD-18) — each through `rule_model.make_rule`
- [x] `lifecycle:<Entity>.<Prop>`: the states, the transitions and `held_as_data`.
- [x] `transition:<Entity>.<Prop>-><Value>@<Component>.<Method>`: enforcement points are the
  write; `guards` are listed as written; `governs` covers the property, the column and the
  operations.
- [x] `invariant:<Entity>#<hash>` for:
  - a guard condition (enclosing or guard clause with `throw`) that names two or more members
    of the same entity receiver;
  - a check constraint (EF or `schema.json`) whose expression names two or more of the
    entity's columns. The constraint name is the `where`.

  A check on one column is no rule (DD-18).
- [x] `side-effect:<Entity>.<Prop>@<Hook>`, for:
  - every property a save hook assigns, with the entity named in the hook, or every entity
    when the hook names none;
  - `entry.State = EntityState.Modified` after `EntityState.Deleted` → a soft delete on the
    flag it sets;
  - a database default or computed column on the entity's table;
  - `HasDefaultValue(Sql)`, `HasComputedColumnSql`, `ValueGeneratedOn…`;
  - a concurrency token or row version.
- [x] `visibility:<Entity>@<source>`, for:
  - `HasQueryFilter` (source `query-filter`, the lambda text);
  - a filtered index in `schema.json` on the entity's table (source: the index name, the
    filter text).
- [x] `state-dependent:<Entity>.<Prop>@<Component>.<Method>`: every condition on a state
  property in a component method, with the compared values (DD-1: the state side only).
- [x] `reaction:<Entity>.<Prop>-><Value>=><Event>`: an event raised in the same method as a
  transition, with the handler type names (DD-1: no handler chain).

##### 4.5 Statements, certification, needs attention (DD-4, DD-13)
- [x] `proposals.json` → `statements`: `{"<rule id>": "<text>"}` becomes the rule's statement,
  `inferred`. A statement for an unknown id is listed as stale.
- [x] `certified.json` → `{"certified": [ids]}` sets a rule's `provenance` to `certified`; an
  unknown id is listed as stale.
- [x] Needs attention (facts only):
  - a state written in code that a check constraint on its column does not allow;
  - an enum member that no write reaches and no check names;
  - a state property with no write;
  - a lifecycle with `held_as_data`;
  - a traced value `unknown`;
  - a proposal for an unknown property;
  - stale ids.

##### 4.6 Build and Validate
- [x] T-3 to T-10 pass; the existing tests pass.

#### Phase 5: Outputs, view and index

**Why:** An inventory has value only when agents and people can load it, and the index must
show the new layer without erasing the others. — source: DD-15, DD-17, DD-14, DD-6, DD-3;
`2026-12-13.layer_aware_ontology_index`

##### 5.1 `domain_model.render` / `pages`
- [x] `domain.json`: `format`, `codebase`, `components_sha256` (DD-6), `data_store`, `counts`
  (entities with state, state properties, rules per kind, needs attention), `state_properties`,
  `lifecycles`, `rules`, `needs_attention` and `stale`. Keys sorted, rules by id, no
  timestamp.
- [x] `summary.md`: counts, one row per lifecycle (entity, property, states, `held_as_data`),
  the rule catalogue by kind (id, statement or "no statement", provenance, page link) and
  needs attention.
- [x] `entities/<Entity>.md`: frontmatter `type`, `kind: entity-domain`, `id`, `codebase`,
  `description`; the lifecycle (states with sources, a transition table: to, from-guard,
  operation, provenance, `file:line`), then one section per rule kind, and links to the
  model page `../../components/<codebase>/models/<Entity>.md` and the table page.

##### 5.2 `render_domain_view.render` (DD-17)
- [x] One self-contained HTML file with no external URL, no `<script src>` and no network.
  Per entity, an inline SVG state diagram (states as boxes in a row, transitions as labelled
  arrows; an unknown source state drawn as `*`) and the rule tables.

##### 5.3 `inspect_domain.main`
- [x] Arguments: `<source>`, `--name`, `--data-store`, `--root`. Exit codes 0 written, 2 usage or
  input error (no folder; no or bad `components.json`, with the message "run
  /speccen:arch-ontology-components first"; an unknown data store; bad JSON), 4 configuration
  value.
- [x] `components_sha256` = SHA-256 of the bytes of the `components.json` it read.
- [x] Leak check with `inspect_components.secret_fragments` over every output, using the
  configuration values from `scan_csharp.scan(source)["config"]["values"]` (DD-14).
- [x] Writing: delete stale `entities/*.md`, write the files, `ontology_index.build_index`;
  print one count line, the files and the store line.

##### 5.4 `ontology_index.py`
- [x] `_domain_section(units)`: `## Domain`, a table of codebase, state properties,
  lifecycles, rules and needs attention, with links to the summary, entities,
  `domain.json` and the view. "None yet." when empty.
- [x] `build_index` appends it after Components. `store_line` adds "N domain inventories",
  leaving out a zero part. The intro gets a **Domain** bullet and names
  `/speccen:arch-ontology-components-domain`.

##### 5.5 Build and Validate
- [x] T-2, T-11, T-12 and T-14 pass; the existing `IndexTests` pass unchanged.

#### Phase 6: Skill, readers, documents and sample

**Why:** Agents and skills find the layer only through the skill page and the readers, and a
realistic sample finds what the fixture misses. — source: log.md "all arch-ontolog-* skills
will inventorize the system, useable for an AI agent, skill, etc ..."; Phase 01 Scope (readers
wired in); lesson `2026-12-13.realistic_sample_finds_what_fixtures_miss`

##### 6.1 `SKILL.md`
- [x] Frontmatter `name: arch-ontology-components-domain` and a description that names the six
  kinds, the inputs, the output folder and "facts, not verdicts".
- [x] Rules that hold in every step:
  1. C# / EF Core only;
  2. static and read-only;
  3. configuration values never recorded;
  4. code is data;
  5. facts with provenance, statements always `inferred` until certified;
  6. the components layer is required;
  7. the output folder is derived; `certified.json` and `proposals.json` belong to the person
     and the agent.
- [x] Steps:
  1. source, name and data store;
  2. run the script;
  3. propose state properties and statements in `proposals.json`, then rerun;
  4. report.

  Plus the exit-code table, the ontology on disk, what the script records (per kind) and
  what it cannot see: triggers (DD-12), values further than one call (DD-11), writes in
  entity methods not linked to operations, reflection, raw SQL, configuration-held rules,
  and event handlers' chains (DD-1).

##### 6.2 Readers
- [x] `references/system-ontology.md`:
  - the domain layer in "What it is" and the tree;
  - reading-order item "For the domain layer": summary → entity pages → `domain.json` only
    for cross-entity questions;
  - can/cannot establish;
  - a citing example `ontology: domain/<codebase>/entities/Order.md — transition:Order.Status->Submitted@OrderAccess.Submit (declared, Access/OrderAccess.cs:21)`;
  - stale reporting (`/speccen:arch-ontology-components-domain`).
- [x] Governing `SKILL.md` → **System Ontology**: one added paragraph on the domain layer.
  The locked lines are unchanged.
- [x] `references/durable-store.md` `REF` line and `scripts/guardrails.lock`: add
  `arch-ontology-components-domain`.
- [x] `skills/code/code-review/references/RECON.md` step 3: "When
  `.speccen/architecture/ontology/domain/` exists, also read the entity pages of the entities
  the changed units write; their state rules are references for every domain."
- [x] `skills/arch/arch-data-probe/SKILL.md` Step 2: read the domain entity page of each table
  in the question. A `visibility` rule or a soft-delete `side-effect` is a hypothesis basis,
  with its file and line.

##### 6.3 Documents
- [x] `README.md` System ontology section, `ARCHITECTURE.md`, `examples/README.md`:
  the skill, the layer and the example. The rule model links `skills/arch/rule-model.md`.

##### 6.4 Sample
- [x] `examples/components-domain-ontology/make_sample.py` writes `data-stores/harbour_events`
  (with the data-store sample's builder), `components/harbour_events` and
  `domain/harbour_events` (with each skill's code) into
  `examples/components-domain-ontology/ontology/`, from `examples/components-ontology/src`.
- [x] Check the generated sample for empty collections and impossible links (lesson
  `2026-12-13.check_a_generated_sample_for_empty_collections`).
- [x] `.github/workflows/arch-ontology.yml`: add the example path.

##### 6.5 Build and Validate
- [x] T-13 and T-15 pass; `python scripts/check_guardrails.py` exits 0.

#### Phase 7: Validation

**Why:** The accept gate needs the whole suite green and the register clean. — source:
governing skill → **Tests**

##### 7.1 Checks
- [x] `python3 -I -m unittest discover -s tests/arch-ontology`: all tests pass.
- [x] `python scripts/check_guardrails.py` exits 0.
- [x] `python skills/sdd/sdd-implementation/scripts/test_register.py sync <bundle> --write`
  exits 0.
- [x] Run `inspect_domain.py` twice on the fixture: identical files.

### Risk Mitigation

| Risk | Impact | Mitigation |
|---|---|---|
| The text scanner misreads a guard or an assignment in unusual formatting | Medium | Only patterns it states with certainty become `declared`; everything else is left out; "what it cannot see" says so; the realistic sample run finds gaps early (Phase 6.4) |
| Reusing `scan_csharp.py`'s private helpers couples two skills (DD-10) | Medium | The binding ADR records it; T-1…T-15 and the components tests both run in CI on any `skills/arch/**` change |
| A rule id changes when code text changes (hashed conditions) | Medium | Named rules use names; hashes only where no name exists; stale certifications are listed, never dropped silently |
| A lifecycle looks complete when its state set is data | High | `held_as_data` and a needs-attention line (DD-9) |
| Literals in code carry a configuration value | Low | The leak check over every output, exit 4 (DD-14) |
| Changing a locked line breaks the guardrails check | Low | Only the `REF` line changes, with its lock line in the same commit; `check_guardrails.py` in Phase 6.5 |

<a id="test-plan"></a>
### Test Plan

Test Plan — kind feature, profile default, level light.

| ID | Target | Type | Class | Traces to | When | Retire when | What must be true |
|---|---|---|---|---|---|---|---|
| T-1 | `rule_model` | unit | proof-1 | R-1 | first | — | `rule_id` gives `transition:Order.Status->Submitted@OrderAccess.Submit` and the same id on a second call; `rule_id` with `text` adds `#` and 8 hex characters, the same for text that differs only in whitespace; `validate` reports an unknown kind, a kind outside its family, a provenance `guessed`, and a `declared` code point without a line; `strongest(["inferred","declared"])` is `declared`, `weakest` is `inferred`; `validate` accepts a `gate` rule in family `integration` and rejects it in family `state` |
| T-2 | `inspect_domain.main` preconditions | integration | proof-1 | R-2 | first | — | with no `components.json` the exit code is 2, the message names `/speccen:arch-ontology-components`, and nothing is written; on the fixture, `domain.json` `components_sha256` equals the SHA-256 of the `components.json` it read |
| T-3 | state properties on the fixture | integration | proof-1 | R-3 | first | — | `Order.Status` (enum), `Invoice.StatusCode` (name) and `Order.IsDeleted` (flag) are state properties, `declared`; `Order.Total` is not; a `proposals.json` entry `Order.Paid` adds it `inferred` with its reason; an entry for `Order.Nope` is listed under needs attention |
| T-4 | transitions on the fixture | integration | proof-1 | R-4 | first | — | `transition:Order.Status->Submitted@OrderAccess.Submit` exists, `declared`, with the guard `order.Status != OrderStatus.Draft` and the thrown type `InvalidOperationException` at their lines, and the operation `OrderManager.Submit`; the traced `Invoice.StatusCode->issued` is linked to `InvoiceManager.Issue`; the traced `Order.Status->Approved` comes from the enum argument; `OrderManager.Reopen`'s write has the value `unknown` and a needs-attention line |
| T-5 | states on the fixture | integration | proof-1 | R-5 | first | — | `Order.Status` states are the five enum members, with `Closed` also from the check constraint; `Invoice.StatusCode` has `issued` and `void` from code and `held_as_data` `billing.invoice_status`; nothing reads that table |
| T-6 | invariants on the fixture | integration | proof-1 | R-6 | first | — | an invariant from the guard `order.Paid < order.Total` (two members) and one from `ck_order_closed` (two columns) exist; `ck_order_total` (one column) is no rule |
| T-7 | side effects on the fixture | integration | proof-1 | R-7 | first | — | side effects on `Order.ModifiedAt` from the `SaveChangesAsync` override, from `AuditInterceptor` and from the database default; a soft delete on `Order.IsDeleted`; `Order.RowVersion` as a concurrency token; computed `balance` from `schema.json` |
| T-8 | visibility on the fixture | integration | proof-1 | R-8 | first | — | `visibility:Order@query-filter` with the text `o => !o.IsDeleted` at its line; `visibility:Order@order_open_idx` with the filter text |
| T-9 | state-dependent behaviour on the fixture | integration | proof-1 | R-9 | first | — | `state-dependent:Order.Status@ShippingEngine.Quote` with the compared value `Approved`; no handler chain or called component is recorded |
| T-10 | reactions on the fixture | integration | proof-1 | R-10 | first | — | `reaction:Order.Status->Submitted=>OrderSubmitted` with the handler `OrderSubmittedHandler` |
| T-11 | outputs | integration | proof-1 | R-11 | first | — | the files `domain.json`, `summary.md`, `entities/Order.md`, `entities/Invoice.md` and `view.html` exist; two runs give identical bytes; a stale `entities/Gone.md` is deleted; a configuration value written as a literal state gives exit 4 and no files; a certified id makes its rule `certified`, and an unknown one is listed as stale; every rule in `domain.json` passes `rule_model.validate` |
| T-12 | `ontology_index` | integration | proof-1 | R-12 | first | — | `index.md` has a `## Domain` section linking `domain/<codebase>/summary.md`; the Data stores and Components sections are byte-identical to a build without the domain folder; `store_line` ends with "1 data store, 1 codebase, 1 domain inventory" |
| T-13 | readers | integration | proof-1 | R-13 | first | — | `references/system-ontology.md` names `domain/<codebase>/` and the domain reading order; `RECON.md` step 3 names the domain entity pages; `arch-data-probe/SKILL.md` Step 2 names `visibility` rules; `durable-store.md` and `guardrails.lock` name `arch-ontology-components-domain`; the skill's `SKILL.md` "What it cannot see" names triggers and values traced further than one call; `scripts/check_guardrails.py` exits 0 |
| T-14 | `view.html` | integration | proof-1 | R-14 | first | — | the page has no `http`, `<script src` or `<link`; it has one SVG per lifecycle with every state of `Order.Status` and an arrow label per transition |
| T-15 | sample | integration | proof-1 | R-15 | first | — | `examples/components-domain-ontology/make_sample.py` regenerates exactly the committed `ontology/` files; the sample has `Event.StatusCode` with `published` traced to `EventManager.Publish`, and `held_as_data` `events.event_status` |
| T-16 | the unchanged components and data-store skills | — | none | — | — | — | none, because the existing durable tests (`IndexTests`, `ScannerTests`, `ModelTests`, `OutputTests`, `ContractTests` and the data-store tests) already pin that behaviour and run in the same suite |

Mutant checks: required none; not required T-1, T-2, T-3, T-4, T-5, T-6, T-7, T-8, T-9, T-10, T-11, T-12, T-13, T-14, T-15.

**Behaviours to cover:**
- **Failure behaviour:** a missing or foreign-format `components.json` (T-2); bad JSON in the
  person's files, exit 2 (T-11 covers the certified path); a configuration value, exit 4 with
  nothing written (T-11).
- **Side effects of the run:** stale pages deleted, and the index rewritten without changing
  the other layers (T-11, T-12).
- **Edges:** a value that cannot be traced (T-4); a single-column check (T-6); a state set
  held as data (T-5); an unknown proposal and stale certified ids (T-3, T-11).
- **Determinism:** two runs are byte-identical (T-11).

<a id="not-covered"></a>
**Not covered:**
- Guards written in forms other than `if`, `else if`, `case` and guard clauses (ternaries,
  pattern-matching `is`, LINQ predicates) are not proven to be read.
- Event raising through other method names than `Publish`, `Send`, `AddDomainEvent` and
  `Raise`.
- Check-constraint parsing beyond `IN`, `= ANY (ARRAY[…])`, `=` and `<>`.
- The view's visual layout beyond its content (no browser render test).
- A codebase with several `DbContext` classes mapping one entity differently.

**Coverage intent:** qualitative. Every requirement has its Proof test, and the failure, edge
and side-effect behaviours above are covered.

### Deviations Protocol

> "Any deviation from this Implementation Plan during Phase 05 must be:
> 1. Stopped immediately
> 2. Documented in `phase-05-implementation/phase.md` under the `deviations` anchor
> 3. Reviewed by the Architect before implementation continues"

In this autonomous run, the delegate decides and records a deviation that stays within
implementation detail. A deviation that changes an acceptance scenario, a contract, the scope
or the **Why** of a plan phase is a stop (delegated-execution → Stop conditions 4).


<a id="repair-1"></a>
## Repair 1 — two flaws in the domain view

**Why:** The Architect asked to "fix the flaws, update the specs and repair" (log.md 23:40). The
flaws are the two found in the `harbour_events` view after close-out: "Needs attention" shows
Markdown backticks as literal characters, and 16 database-default side effects drown the other
rules. — source: log.md 23:40; [DD-22](../decisions.md#dd-22)

Scope: `render_domain_view.py` only. `domain.json`, the pages and the rule records do not change:
agents still get one rule per default. Grouping is for people only.

##### R1.1 Failing tests
- [x] T-17 and T-18 in `tests/arch-ontology/test_domain_ontology.py`, seen red before the fix.

##### R1.2 The view
- [x] `render_domain_view.py`: a helper renders a `` `text` `` span as `<code>text</code>` after
  escaping, used for "Needs attention" items and statements.
- [x] Side effects: database-default rules (`@default`) whose subjects share a property or column
  name, two or more, become one group row: "database default of `<name>` on N entities", with a
  `<details>` list of every rule id. Other side effects keep one row each.
- [x] Regenerate `examples/components-domain-ontology/` with its `make_sample.py`.

##### R1.3 Build and Validate
- [x] The full suite passes; `test_register.py sync --write --final` exits 0.

Repair test plan (level light, as the bundle):

| ID | Target | Type | Class | Traces to | When | Retire when | What must be true |
|---|---|---|---|---|---|---|---|
| T-17 | `view.html` needs attention | integration | proof-1 | R-16 | first | — | for a needs-attention text with `` `Booking.StatusCode` ``, the view holds `<code>Booking.StatusCode</code>` and no backtick character anywhere |
| T-18 | `view.html` side effects | integration | proof-1 | R-17 | first | — | on the sample, the side-effect table has one group row for `created_at` that names 14 entities, every grouped rule id still appears in the page, and `side-effect:Booking.BookedAt@default` keeps a row of its own |

Mutant checks: not required at level light.

<a id="repair-2"></a>
## Repair 2 — every rule explained in STE

**Why:** The Architect noted that "the domain rules are not explained in STE english" (log.md
00:02) and said "yes" to the proposed fix (log.md 00:05). Rules showed only their ids. Statements
came only from the agent, the sample had none, and STE was not required. — source: log.md
00:02, 00:05; [DD-23](../decisions.md#dd-23)

##### R2.1 Failing tests
- [x] T-19 and T-20 in `tests/arch-ontology/test_domain_ontology.py`, seen red before the change.

##### R2.2 Generated explanation
- [x] `domain_model.py`: an `explanation` key on every rule, built from the rule's facts only by
  one fixed STE template per kind: short active sentences, at most 20 words outside code spans,
  code in backticks. No meaning is added, so the key has no provenance of its own.
- [x] `summary.md` (an Explanation column), `entities/<Entity>.md` (an Explanation line per rule)
  and `view.html` (an Explanation column, code spans rendered) show it.
- [x] `skills/arch/rule-model.md`: `explanation` is an optional generated key of every rule layer,
  STE, from facts only.

##### R2.3 Agent statements in STE
- [x] `SKILL.md` Step 3: statements are written in STE, by the rules of
  `skills/sdd/sdd-governing-workflow/references/ste-style.md`.
- [x] `examples/components-domain-ontology/proposals.json`: STE statements for the sample's
  transitions, lifecycles and visibility rule. `make_sample.py` passes it to the build and writes
  it to `domain/harbour_events/proposals.json`, where a real run keeps it.

##### R2.4 Build and Validate
- [x] Regenerate the sample; the full suite passes; `test_register.py sync --write --final` exits 0.

Repair test plan (level light):

| ID | Target | Type | Class | Traces to | When | Retire when | What must be true |
|---|---|---|---|---|---|---|---|
| T-19 | generated explanations on the fixture | integration | proof-1 | R-18 | first | — | every rule has a non-empty `explanation`; the transition to `Submitted` reads "`OrderAccess.Submit` sets `Order.Status` to `Submitted`. It throws `InvalidOperationException` when `order!.Status != OrderStatus.Draft` is true. The operation `OrderManager.Submit` starts it."; the query filter reads "Every EF Core query on `Order` reads only rows where `o => !o.IsDeleted` is true."; the `Invoice.StatusCode` lifecycle says "The database holds the full list of states in `billing.invoice_status`. The ontology does not read it."; no sentence has more than 20 words outside code spans |
| T-20 | explanations shown; STE statements | integration | proof-1 | R-19 | first | — | `entities/Order.md` holds the `Submitted` explanation; `summary.md` has an Explanation column; `view.html` renders the query-filter explanation with `<code>`; in the sample, `transition:Event.StatusCode->published@EventAccess.SetStatus` has an `inferred` statement from `proposals.json`, shown in its view; `SKILL.md` Step 3 names STE and `ste-style.md`; `rule-model.md` documents `explanation` |

Mutant checks: not required at level light.

<a id="requirements"></a>
## Requirements & acceptance scenarios

The authoritative text is in [specification.md](./specification.md#requirements). R-1 to R-19
trace to Phase 01 intent and the Phase 03/04 decisions listed there.

<a id="outcome"></a>
## Outcome

**Selected approach:** a new skill `arch-ontology-components-domain`, with its own scanner on
`scan_csharp.py`'s helpers. It reads `components.json` and `schema.json` and writes the domain
layer in the shared rule format of `skills/arch/rule_model.py`. Seven plan phases. The Test
Plan has 15 proof-1 rows and 1 `none` row at level `light`.

<a id="open-items"></a>
## Open Items

| # | Item | Phase |
|---|---|---|
| — | No open item blocks Phase 05. Residual risks are in Risk Mitigation; the binding placeholders wait for the review round. | — |
