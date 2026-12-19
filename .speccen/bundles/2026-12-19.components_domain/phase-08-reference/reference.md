---
type: Reference
phase: "08 — Reference"
status: COMPLETE
description: Technical reference of the shared rule model and arch-ontology-components-domain — the domain layer of the system ontology
---

# Components domain — the state rules of a codebase

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

> Reduced view. [reference.html](./reference.html) is the full, authoritative reference: it holds the five diagrams (L1 context, L2 containers, L3 components, L4 one run, the one-level-trace argument), which this view lists by caption only.

A shared rule model and the skill `arch-ontology-components-domain`. The skill reads a .NET / EF Core codebase and its components layer, and writes the internal state rules as the third layer of the system ontology. The rules are facts with provenance, each explained in Simplified Technical English, for agents first.

- **117** tests pass (98 → 117)
- **19** proof-1 tests: 15 at `79ca749`, 2 in Repair 1, 2 in Repair 2 (`01a1999`)
- **0** lines changed in `arch-ontology-components`
- **1** guardrail lock line changed
- **11** ADRs decided, **1** pending · **21** delegated decisions adopted, **2** to review
- test level **light**

## Where the domain layer lives

The system ontology is a set of files about one system. Agents, speccen phases, code review and the data probe read it. Before this feature it had two layers: the data stores and the components. The domain layer adds the state rules. It reads the C# source and the two existing layers. It never reads a database.

*Diagram (see reference.html):* New in this feature: the `domain/` layer and its readers (orange). The structure layers stay as they are (grey).

## The parts that changed

One new skill folder and one new shared module carry the feature. The shared index learns a third layer. The readers get one paragraph each. The components skill does not change: the domain scanner loads its text helpers by path (ADR `domain_scanner_reuses_text_helpers`).

*Diagram (see reference.html):* The whole change sits in `skills/arch/` and in five reader files. No code outside the toolkit changes, and no data store changes.

## The pipeline inside the skill

One entry script runs a second pipeline after the components one. It reads three inputs, builds the rules through the shared model, checks every output for configuration values, and writes the layer and the index.

*Diagram (see reference.html):* Every box with a line reference is a function in the committed code. `build` works in eight steps: transitions, states and lifecycles, invariants, side effects, visibility, state-dependent behaviour, reactions, STE explanations (`explain`, Repair 2), and statements with certification.

## Service contract and component API

The skill has no business service contract: it registers no service and no controller consumes it. Its contract with its readers is the **file format**, and its contract with people is the **command line**.

| Contract | Kind | Operations / content | Guarantees |
|---|---|---|---|
| `domain/<codebase>/` files | reader contract (service-like) | `domain.json` (`speccen.ontology.domain/1`), `summary.md`, `entities/<Entity>.md`, `view.html` | deterministic bytes; no timestamp; every rule passes `rule_model.validate` and has an STE `explanation`; stale ids listed; no configuration value |
| `inspect_domain.py` | command line | `<source> --name --data-store --root` | exit 0 written · 2 input error (names `/speccen:arch-ontology-components` when the layer is missing) · 4 configuration value, nothing written |
| `rule_model` | component API, shared | `rule_id`, `make_rule`, `validate`, `strongest`, `weakest` | ids are a pure function of kind, subject, where and normalised text |
| `scan_domain.scan(root)` | component API | writes, guards, conditions, EF rules, save hooks, events, invocations, DbSets, config | a fact only where a pattern states it; `file:line` on each |
| `domain_model.build / render / pages` | component API | facts + components + schema → model → text | rule records only through `make_rule` |
| `ontology_index.build_index / store_line` | component API, shared, changed | a `## Domain` section; "N domain inventories" | the data-store and components sections stay byte-identical (T-12) |

## How `Order.Status → Approved` is found

On the fixture, `OrderAccess.SetStatus` writes its parameter. The value is decided one component up, in `OrderManager.Approve`. This sequence shows how the skill turns that into one transition with an operation.

*Diagram (see reference.html):* Solid = a call, dashed = a return. The orange steps are new behaviour: the one-level trace (ADR `transition_value_one_call_level`) and the record through the shared model (ADR `rule_id_and_record_format`), and the STE explanation of the record (ADR `generated_ste_explanation`, pending).

## The rule record and the six state kinds

Every rule is one record in `speccen.ontology.rules/1` (`skills/arch/rule-model.md`). The domain layer adds a few keys per kind. `domain.json` also holds `components_sha256`, `counts`, `state_properties`, `needs_attention` and `stale`.

| Key | Meaning |
|---|---|
| `id` | `<kind>:<subject>[@<where>][#<8 hex>]`; the hash only where a rule has no name |
| `family`, `kind` | `state`: lifecycle, transition, invariant, side-effect, visibility, state-dependent, reaction · `integration`: gate, route, reject, sequence, derive |
| `explanation` | the rule in STE, generated from its facts by one template per kind; at most 20 words per sentence outside code spans; adds no meaning (Repair 2) |
| `statement` | the agent's STE sentence about what the rule means, from `proposals.json`, `inferred` until the rule is certified; else `null` |
| `governs` | `entity`, `property`, `table`, `column`, `operation`, `component`, `method` |
| `enforced_at` | each point: `source` code or database, `file`+`line` or `table`+`constraint`, `text` as written, `provenance`, `reason` |
| `provenance` | `certified` if listed in `certified.json`; else the strongest enforcement provenance |

Example of a generated explanation: "`OrderAccess.Submit` sets `Order.Status` to `Submitted`. It throws `InvalidOperationException` when `order!.Status != OrderStatus.Draft` is true. The operation `OrderManager.Submit` starts it."

### The six kinds, with the fixture's rules

| Kind | Fixture example | Read from | Extra keys | Generated explanation (STE) |
|---|---|---|---|---|
| lifecycle | `lifecycle:Order.Status`: Draft, Submitted, Approved, Closed, Cancelled | enum members, written values, check and filter values, FK to a lookup table | `states` (with sources), `transitions`, `held_as_data` | `Order.Status` has 5 known states: `Draft`, `Submitted`, `Approved`, `Closed`, `Cancelled`. 4 recorded writes change it. |
| transition | `transition:Order.Status->Submitted@OrderAccess.Submit`, guard `order!.Status != OrderStatus.Draft`, throws `InvalidOperationException` | writes, guards, invocations, `method_chains` | `value`, `guards`, `from` | `OrderAccess.Submit` sets `Order.Status` to `Submitted`. It throws `InvalidOperationException` when `order!.Status != OrderStatus.Draft` is true. The operation `OrderManager.Submit` starts it. |
| invariant | `invariant:Order@ck_order_closed`; `invariant:Order#764907a4` (`order!.Paid < order.Total`) | guards over ≥ 2 members; checks over ≥ 2 columns | `condition`, `throws` | `OrderAccess.Close` throws `InvalidOperationException` when `order!.Paid < order.Total` is true. |
| side-effect | `side-effect:Order.ModifiedAt@AppDbContext.SaveChangesAsync`; soft delete on `Order.IsDeleted` | save hooks, defaults, computed columns, concurrency tokens | `effect`, `when`, `hook` | A delete of `Order` does not remove the row. `AppDbContext.SaveChangesAsync` sets `Order.IsDeleted` to `true`. |
| visibility | `visibility:Order@query-filter` (`o => !o.IsDeleted`) | `HasQueryFilter`; filtered indexes (`inferred`) | `effect` | Every EF Core query on `Order` reads only rows where `o => !o.IsDeleted` is true. |
| state-dependent | `state-dependent:Order.Status@ShippingEngine.Quote`, value Approved | `switch` / `if` on a state property in a component | `values`, `form` | `ShippingEngine.Quote` acts differently for these values of `Order.Status`: `Approved`. |
| reaction | `reaction:Order.Status->Submitted=>OrderSubmitted`, handler `OrderSubmittedHandler` | an event raised in the transition's method | `event`, `transition`, `handlers` | When `Order.Status` becomes `Submitted`, `OrderAccess.Submit` publishes `OrderSubmitted`. `OrderSubmittedHandler` handles it. |

## Two points a reader can miss

### Argument 1 — one call level, and no further

Two managers call the same writer. One passes an enum member; the other passes its own parameter. The skill records the first as a fact and the second as `unknown`, and says so under "needs attention". A guess is never shown as a fact.

*Diagram (see reference.html):* The same write gives two records. The difference is only what the caller passes. In the realistic sample, the same path traces `EventManager.Publish` → `published`.

### Argument 2 — a query filter hides rows; a filtered index does not

|  | `HasQueryFilter(o => !o.IsDeleted)` | `order_open_idx WHERE status <> 'Closed'` |
|---|---|---|
| What a read sees | only rows that match, on every EF Core query | every row; the index covers only some of them |
| Recorded as | visibility, `declared` | visibility, `inferred`, with the reason |
| Why it is a rule at all | it changes what every read returns | it shows that queries read the rows that match the filter |

The plan put both under visibility (R-8). The implementation kept that, but marked the index `inferred`. This is graduated as the lesson `2026-12-19.filtered_index_is_no_visibility_rule`.

### Rejected alternatives

| Decision | Chosen | Rejected, and why |
|---|---|---|
| How the scanner reads statements | a new `scan_domain.py` on `scan_csharp.py`'s helpers, loaded by path | extend `scan_csharp.py`: changes a stable skill and its tests · copy the helpers: two copies drift · agent-only reading: not deterministic, not testable |
| Rule ids | built from what a rule governs | sequential ids: change on a re-run · file:line ids: change on any edit |
| A state set in a lookup table | named (`held_as_data`), never read | read the rows: breaks the metadata-only rule · leave it unmarked: hides the gap |
| Value tracing | one call level, the weaker provenance | no tracing: `published` is lost · full data flow: beyond a text scanner |
| The people view | a static page rendered in Python | a JavaScript viewer: more code and a Node test, for a page agents do not read |
| Where the rule model lives | `skills/arch/rule_model.py` + `rule-model.md` | inside the domain skill: the behaviour skill would copy it |

### Verdicts

| Addition | Verdict |
|---|---|
| `rule_model.py` | required — the behaviour skill must write the same records |
| `scan_domain.py` invocation facts | required for correctness — the one-level trace reads the caller's argument at the call's line |
| `components_sha256` | required — the components layer has no timestamp by design |
| Domain section in `ontology_index.py` | required — the index is the only entry point |
| Readers (RECON, data probe, references) | required — an inventory nobody reads has no value |
| `explanation` on every rule | required — without it a rule is only an id; the agent step that writes statements does not always run (Repair 2) |
| `view.html` | placement choice — for people only; could have waited. Repair 1 renders code spans and groups repeated defaults |
| Side effects from every database default | placement choice — honest but noisy: 16 of the sample's 23 rules are database defaults, 14 of them `created_at`. `domain.json` keeps all 16 for agents; since Repair 1 the view shows the 14 as one expandable row |

## ADRs and delegated decisions

The run was autonomous. The delegate proposed every decision. The Architect decided all 11 binding ADRs and adopted all 21 delegated decisions in the review round (log.md 22:55). After close-out, the repairs added DD-22 (view grouping) and DD-23 (STE explanations): both are DELEGATED, not yet reviewed, and DD-23 has a pending binding ADR.

| ADR | Reach | Status | Decision |
|---|---|---|---|
| `state_and_component_side_of_a_rule` | B-1 | DECIDED | state side to the domain skill, component side to the behaviour skill |
| `fixed_rule_kinds_additive` | B-1, B-6 | DECIDED | fixed rule kinds, changed only additively |
| `transition_links_to_operations` | B-1 | DECIDED | each transition links to the operations that perform it |
| `shared_rule_model_module` | B-1 | DECIDED | `skills/arch/rule_model.py` + `rule-model.md` |
| `state_set_held_as_data` | B-5 | DECIDED | a state set held as data is named, never read |
| `domain_scanner_reuses_text_helpers` | B-1 | DECIDED | the domain scanner reuses `scan_csharp.py`'s helpers by path |
| `transition_value_one_call_level` | B-1 | DECIDED | values traced one call level; the weaker provenance |
| `triggers_out_of_scope` | B-5 | DECIDED | database triggers are a named gap |
| `domain_layer_layout` | B-1 | DECIDED | `ontology/domain/<codebase>/` |
| `rule_id_and_record_format` | B-1 | DECIDED | ids from what a rule governs; `speccen.ontology.rules/1` |
| `domain_view_rendered_in_python` | B-4 | DECIDED | a static view rendered in Python |
| `generated_ste_explanation` (Repair 2) | B-1 | PENDING | proposed: every rule gets a generated STE explanation; agent statements are STE too — not decided yet |

Other delegated decisions that shaped the outcome, all ADOPTED: DD-3 (the components layer is required), DD-4 (needs attention lists facts only), DD-6 (SHA-256 instead of a timestamp), DD-8 (built-in state detection), DD-13 (certified.json and proposals.json), DD-14 (leak check), DD-18 (no single-column constraints as rules). Standing decisions complied with: FR-1 to FR-11, all `complies`.

## Three local deviations, and two repairs

| # | Planned | Actual | Decision |
|---|---|---|---|
| 1 | no seam for the sample script | a seam, so T-15 failed on `NotImplementedError`, not on a missing file | APPROVED (delegated), DD-19, adopted |
| 2 | T-12 compares two index sections | the test helper strips the trailing separator; the byte comparison stays | APPROVED (delegated), DD-20, adopted |
| 3 | the two older samples not listed | both regenerated: only their `index.md` intro changed | APPROVED (delegated), DD-21, adopted |

**Repair 1** (after close-out, requested by the Architect): the view showed literal backticks under "Needs attention", and 14 `created_at` defaults filled the side-effect table. The view now renders code spans and groups repeated defaults (R-16, R-17, DD-22 DELEGATED). The data and the agent pages do not change.

**Repair 2** (requested by the Architect): the rules had no explanation in plain language. Every rule now has a generated STE `explanation` of its facts, shown in the summary, the entity pages and the view. Agent statements must be STE too, and the sample keeps STE statements in `proposals.json` (R-18, R-19, DD-23 DELEGATED, ADR pending).

## Proof per requirement

Test level `light`: every test seen red first, no mutant check. The fixture `tests/arch-ontology/fixtures/domain/` holds every kind. T-15 regenerates the worked example and compares it byte for byte.

| Tests | Requirement | Proves |
|---|---|---|
| T-1 | R-1 | stable ids, validation, both families, provenance order |
| T-2 | R-2 | exit 2 without the components layer; the SHA-256 recorded |
| T-3 – T-10 | R-3 – R-10 | state properties, transitions and tracing, states and `held_as_data`, invariants, side effects, visibility, state-dependent behaviour, reactions |
| T-11 | R-11 | files, determinism, stale page removal, leak check exit 4, certification and stale ids |
| T-12 | R-12 | the Domain section; other sections unchanged; the store line |
| T-13 | R-13 | the readers name the layer; the guardrails check passes |
| T-14 | R-14 | a self-contained view, one SVG per lifecycle |
| T-15 | R-15 | the worked example is current; `published` traced to `EventManager.Publish` |
| T-16 | — | none: the existing durable tests pin the unchanged skills |
| T-17, T-18 | R-16, R-17 | Repair 1: the view renders code spans, and groups database defaults that share a name |
| T-19, T-20 | R-18, R-19 | Repair 2: every rule has an STE explanation of at most 20 words per sentence; pages and view show it; agent statements are STE |

## What it cannot see, and what comes next

- Database triggers: `schema.json` does not record them.
- Values traced further than one call: recorded as `unknown`.
- Writes in entity methods: not linked to operations.
- Guards as ternaries, `is` patterns, LINQ predicates, validation frameworks.
- Events raised through other method names, delegates or C# events.
- Reflection, source generators, raw SQL, stored procedures, configuration-held rules, table data.
- Several `DbContext` classes that map one entity differently.

Next: `arch-ontology-components-behaviour`, the integration family (gate, route, reject, sequence, derive), in the same rule format. It reads this layer's transitions and the state side of each state-dependent rule.

## Source map and basis

| Area | Where |
|---|---|
| Rule model | `skills/arch/rule_model.py` (99 lines), `skills/arch/rule-model.md` |
| Skill | `skills/arch/arch-ontology-components-domain/SKILL.md`; scripts: `scan_domain.py` (398), `domain_model.py` (678), `render_domain_view.py` (89), `inspect_domain.py` (159) |
| Index | `skills/arch/ontology_index.py:113` (`_domain_section`) |
| Readers | `references/system-ontology.md`, governing `SKILL.md`, `references/durable-store.md`, `skills/code/code-review/references/RECON.md`, `skills/arch/arch-data-probe/SKILL.md` |
| Tests and example | `tests/arch-ontology/test_domain_ontology.py`, `tests/arch-ontology/fixtures/domain/`, `examples/components-domain-ontology/` |
| Bundle | phases 01–06, [decisions.md](../decisions.md), [adrs/](../adrs/), [test-register.md](../test-register.md), [specification](../phase-04-specification/specification.html) |
| Durable store | feature node `features/2026-12-19.components_domain/`; 11 decisions and 2 lessons it produced |
