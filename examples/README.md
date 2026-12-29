# Examples

Reference artifacts that set the quality bar for what the workflow produces.

## `pump-safety-rules-refactor.html`

A worked example of a **Phase 08 Reference** — the layered,
designed HTML page that the `sdd-reference` skill produces.

It documents a fictional water-pump safety-rule refactor on a generic rule engine
(Specification + Remedy + FactBag). The subject is invented; the **structure and craft are
the point**.

**Imitate its structure and visual craft:**

- **Progressive disclosure** — the document descends from the highest level to the deepest,
  and a reader can stop at any layer with a true picture.
- **C4 layering** of the architecture diagrams — L1 context → L2 containers → L3 components →
  L4 runtime sequence, each a zoom-in of the last.
- **Delta-highlighting** — every structural diagram makes what *changed* stand out and mutes
  what stayed.
- **Argument-diagrams** — a diagram that exists to make one subtle point visible (here, that a
  crash and a real violation look identical except for one field).
- **The "why" on the page** — rejected-alternatives and verdict tables at the key decisions,
  not just links out.
- **Grounded header** — test counts, commit, "baselines changed."

**Do not imitate its prose voice.** This example was built outside the workflow and is **not**
written in Simplified Technical English (STE); it uses rhetorical questions and narrative
framing that STE forbids. Everything the workflow itself produces follows STE (see the
STE-style rules in `skills/sdd/sdd-governing-workflow/SKILL.md`). The example is the bar for
*layout and depth*, not for *sentences*.

## `data-store-ontology/`

A worked example of what **`arch-ontology-data-store`** writes, for an invented PostgreSQL
event-booking database (`harbour_events`: 4 schemas, 24 tables, 2 views, 34 foreign keys). The
database does not exist; [`make_sample.py`](data-store-ontology/make_sample.py) describes it as
the skill would read it from the catalog and writes the files with the skill's own code.

- [`ontology/data-stores/harbour_events/view.html`](data-store-ontology/ontology/data-stores/harbour_events/view.html)
  — the browsable diagram, one self-contained page: download it and open it in a browser.
- [`ontology/index.md`](data-store-ontology/ontology/index.md) → `summary.md` →
  `tables/<schema>.<table>.md` — the path an agent follows, loading only what its task needs.
- `schema.json` — the full structure, for scripts.
- `ossie.json` — the same structure as an Apache Ossie semantic model, for tools that read Ossie.

In a real repository these files live in `.speccen/architecture/ontology/`. After a change to the
viewer or the page writers, rerun `python -I examples/data-store-ontology/make_sample.py`;
`tests/arch-ontology` fails while the committed sample is out of date.

## `components-ontology/`

A worked example of what **`arch-ontology-components`** writes: an invented .NET / EF Core codebase,
[`src/`](components-ontology/src/), laid out by Löwy's IDesign Method over the `harbour_events`
tables above — two Clients, four Managers, three Engines, six ResourceAccess components and a
Utility. [`make_sample.py`](components-ontology/make_sample.py) builds the whole system ontology
into [`ontology/`](components-ontology/ontology/): the data store (with the data-store sample's own
builder) and the components layer (with the skill's own code, default taxonomy), so links from
operations to tables work.

- [`ontology/components/harbour_events/view.html`](components-ontology/ontology/components/harbour_events/view.html)
  — components by role, then tables and external APIs; click an operation to trace it.
- [`ontology/index.md`](components-ontology/ontology/index.md) → `components/harbour_events/summary.md`
  → `components/<Name>.md` → the data store's table pages — the path an agent follows.
- What the sample shows on purpose: a Manager calling another Manager (`BookingManager.Book` →
  `BillingManager.Invoice`, flagged as not allowed by the taxonomy); an unregistered interface
  resolved to its only implementer (`inferred`); a table named by convention that the database
  does not have (`core.Speakers`, `unmatched`); a hand mapping that matches on case only
  (`billing.Refund`); a typed `HttpClient` whose base address is in configuration (no host
  recorded) and a named one with a literal address.
- Models: requests (`BookRequest`, positional records with `[property: Range]`), contracts
  (`BookingDto` with `[Required]`, `[MaxLength]`, `[JsonPropertyName]`, a computed `Total`), an
  enum, and the entities with their columns (`[Column("booked_at")]` declared, the rest by name).
  `BookingDto` → `Booking` and `InvoiceDto` ↔ `Invoice` are declared by an AutoMapper profile;
  `RefundRequest` → `Refund` is inferred from its name and shared properties.

Rerun `python -I examples/components-ontology/make_sample.py` after a change to either skill's
page writers or viewers, or to `src/`.

## `components-domain-ontology/`

A worked example of what **`arch-ontology-components-domain`** writes: the state rules of the
invented `harbour_events` codebase (the source of [`components-ontology/src/`](components-ontology/src/)).
[`make_sample.py`](components-domain-ontology/make_sample.py) builds all three layers into
[`ontology/`](components-domain-ontology/ontology/): the data store and the components layer with
their samples' own builders, and the domain layer with the skill's own code.

- [`ontology/domain/harbour_events/summary.md`](components-domain-ontology/ontology/domain/harbour_events/summary.md)
  → `entities/<Entity>.md` — the path an agent follows; [`view.html`](components-domain-ontology/ontology/domain/harbour_events/view.html)
  shows one state diagram per lifecycle.
- What the sample shows on purpose:
  - **A traced state value.** State is a string code, and its value is decided one component up:
    `EventManager.Publish` passes `"published"` to `EventAccess.SetStatus`. The transition is traced
    one call level and linked to the operation.
  - **State sets held as data.** Both sets of states are rows of lookup tables
    (`events.event_status`, `booking.booking_status`): named, never read, and listed under "needs
    attention".
  - **Database facts as rules.** Cross-field checks (`event_period_check`) become invariants. The
    `created_at` defaults become side effects. A filtered index (`event_upcoming_idx`) becomes an
    `inferred` visibility rule.
  - **Two columns.** Each rule is in Simplified Technical English and in the rule DSL
    ([`skills/arch/rule-dsl.md`](../skills/arch/rule-dsl.md)).

## `components-behaviour-ontology/`

A worked example of what **`arch-ontology-components-behaviour`** writes: the integration rules of the
invented `harbour_events` codebase (the source of [`components-ontology/src/`](components-ontology/src/)).
[`make_sample.py`](components-behaviour-ontology/make_sample.py) builds all five layers into
[`ontology/`](components-behaviour-ontology/ontology/): the data store, the components and the domain layer
with their samples' own builders, and the behaviour and the rules layer with the skills' own code.

- [`ontology/behaviour/harbour_events/summary.md`](components-behaviour-ontology/ontology/behaviour/harbour_events/summary.md)
  → `operations/<Component>.<Operation>.md` — the path an agent follows; [`view.html`](components-behaviour-ontology/ontology/behaviour/harbour_events/view.html)
  shows one card per operation with its sequence diagram and its call tree. `CateringManager.RepeatForSeason` has each
  kind of step.
- What the sample shows on purpose, on `BookingManager.Book`:
  - **A reject.** The operation throws `ArgumentException` when a booking asks for more than 10 seats; the
    `[Range(1, 10)]` attribute on `BookRequest.Quantity` is a second, `inferred` reject.
  - **A compensation.** When `SeatingEngine.Assign` throws `NoSeatsLeftException`, the operation cancels
    the booking and throws the error again.
  - **A gate.** Only a booking with a price above zero reaches `BillingManager.Invoice`.
  - **Derived arguments.** The price that `PricingEngine.Price` calculates is passed to
    `BookingAccess.Create`, traced one call level.
  - **Invariants in play.** The operation page lists the domain rules of the booking tables the chain
    reaches, with their link provenance.
  - **Faults and permissions**, on `CateringManager`. `Order` returns a fault to its caller, and ignores the exception of
    a mail. `ChangeMenu` translates a fault. `Repeat` ignores one, and it is the only operation without an
    authorization attribute: both are under "Needs attention".
  - **A rule without a DSL text.** Two derived arguments read the time from `_clock`. The DSL has no certain form for
    this, so the rule says why it has no text.

### The rules layer in this sample

[`rules.txt`](components-behaviour-ontology/rules.txt) is what an agent writes with **`arch-ontology-rules-reading`**, and
[`ontology/rules/harbour_events/`](components-behaviour-ontology/ontology/rules/harbour_events/rules.md) is what its script makes of it. The
sample shows on purpose:

- **Each conclusion.** `HE-1`: a comment names a setting that no code reads, so the code is probably wrong. `HE-3`: a comment is wrong.
  `HE-4`: no code uses an operation.
- **An anchor** in a proof, because `_bookings.Cancel(booking.Id)` or a status can be in a file more than one time.
- **An issue key** (`HE-1`), **a closed key** (`HE-2`), and rules that point to **a rule of the domain or behaviour layer**.
- **A rule that no scan finds.** Each seat costs 25: a calculation in `PricingEngine`.

## `software-factory-dashboard/`

A worked example of the page that **`software-factory-dashboard`** builds, for an invented library
project. Open [`index.html`](software-factory-dashboard/index.html) in a browser; GitHub shows only its
source. [`make_sample.py`](software-factory-dashboard/make_sample.py) describes the project as the four
connectors would read it, and builds the page with the skill's own engine.

- What the sample shows on purpose, in the *Work items* tab:
  - **Waiting.** LIB-121 waits for two reviewers, LIB-123 for its author, and LIB-118 and LIB-128 for the
    Architect. LIB-128 is a finished factory run with a draft pull request.
  - **Blocked.** LIB-124 is a factory run that ended unfinished. Its card on the *Workflow* tab gives the
    reason on hover.
  - **On its way.** LIB-129 is only in the sprint branch, LIB-119 is merged, LIB-116 is on DEV and LIB-112
    is on ACC.
- The phase-duration chart shows all five run modes.
- The links to Jira and to pull requests lead nowhere, because the project does not exist.
