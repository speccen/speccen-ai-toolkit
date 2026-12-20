---
type: Phase
phase: "02 — Code Analysis"
status: COMPLETE
description: The domain scanner's text helpers already see conditions and guard clauses around any statement; components.json keeps one call per caller–callee pair, so the behaviour scanner must find call sites itself; no sample has integration rules
---

<a id="phase-top"></a>
# arch-ontology-components-behaviour — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| — | — | No extensions for this phase |

<a id="architect-input"></a>
## Architect input during this phase

log.md 08:17 — "the ontology detailts needs to explain the behaviour, the business rules
triggering the behaviour, the conditions and contraints, invariants in play, ..."

This widens what the behaviour layer shows: not only a list of integration rules, but per
operation an explanation of its behaviour, with the rules that trigger each path, the conditions
and constraints, and the invariants in play. It is recorded as [DD-6](../decisions.md#dd-6) and
is checked against the code below ([Data Model](#data-model), [Behavioural Analysis](#behaviour)).

<a id="code-analysis"></a>
## Code Analysis

Sources read: the durable store (`.speccen/decisions/`, `.speccen/lessons/`, the domain feature
node and reference); `skills/arch/rule_model.py`, `skills/arch/rule-model.md`,
`skills/arch/ontology_index.py`; `skills/arch/arch-ontology-components-domain/` (SKILL.md and all
four scripts); `skills/arch/arch-ontology-components/scripts/scan_csharp.py` and
`component_model.py`; the readers `skills/arch/arch-data-probe/SKILL.md`,
`skills/code/code-review/references/RECON.md`,
`skills/sdd/sdd-governing-workflow/references/system-ontology.md`; the fixtures under
`tests/arch-ontology/fixtures/` and the sample `examples/components-ontology/src`. No system
ontology exists in this repository (`.speccen/architecture/ontology/` is absent): no gap, the
skill under analysis is itself an ontology writer.

<a id="architecture"></a>
### Architecture Overview

The behaviour skill will be the fourth `arch-ontology-*` layer writer. The layers and their
dependencies today:

```
 arch-ontology-data-store ──► data-stores/<name>/schema.json
            │ (optional input)
            ▼
 arch-ontology-components ──► components/<cb>/components.json   (calls, method_chains, data_links)
            │ (required input)
            ▼
 arch-ontology-components-domain ──► domain/<cb>/domain.json    (state rules, speccen.ontology.rules/1)
            │ (to read, when present — DD-4)
            ▼
 arch-ontology-components-behaviour ──► behaviour/<cb>/…        (integration rules — this bundle)

 shared:  skills/arch/rule_model.py     (format, kinds, rule_id, make_rule, validate)
          skills/arch/ontology_index.py (index.md, one section per layer, store line)
```

- **Code sharing is by path loading, never by package.** `scan_domain.py` loads
  `scan_csharp.py` with `importlib.util.spec_from_file_location` (`scan_domain.py:54-58`) and
  uses its helpers (`mask`, `match_brace`, `match_paren`, `_members`, `Source`, `TYPE_DECL`);
  `domain_model.py:37` loads `rule_model.py` the same way. `scan_csharp.py` is not changed by
  the domain skill (its docstring, `scan_domain.py:5-7`). Standing decisions
  `2026-12-13.code_layer_stdlib_scanner`, `2026-12-19.domain_scanner_reuses_text_helpers`.
- **Each layer skill has the same four scripts:** a scanner (`scan_*.py`), a model builder
  (`*_model.py`: `build`, `render`, `pages`), a view renderer (`render_*_view.py`) and an entry
  script (`inspect_*.py`: arguments, preconditions, write, index).
- **Lifecycle of a run:** stateless. Every run re-scans the source, rebuilds the model and
  replaces the generated files; `certified.json` and `proposals.json` are read and never written
  (`inspect_domain.py:69-91`).

<a id="behaviour"></a>
### Behavioural Analysis

The behaviour skill mirrors the domain skill's entry script. The domain entry's flow
(`inspect_domain.py:94-155`):

```
            ┌───────────────────────────────────────────┐
            │ inspect_domain.py <source> --name --root  │
            └─────────────────────┬─────────────────────┘
                                  ▼
                       ┌─────────────────────┐
                       │ source is a folder? │
                       └───┬─────────────┬───┘
                         no│             │yes
                           ▼             ▼
                 ┌────────────────┐ ┌──────────────────────────┐
                 │ exit 2         │ │ components.json present? │
                 └────────────────┘ └───┬──────────────────┬───┘
                                      no│                  │yes
                                        ▼                  ▼
                              ┌────────────────┐ ┌────────────────────────────┐
                              │ exit 2: run    │ │ valid JSON and format      │
                              │ components     │ │ speccen.ontology.components/1? │
                              └────────────────┘ └───┬──────────────────┬─────┘
                                                   no│                  │yes
                                                     ▼                  ▼
                                           ┌────────────────┐ ┌──────────────────────────┐
                                           │ exit 2         │ │ data store named?        │
                                           └────────────────┘ └───┬──────────────────┬───┘
                                                                yes│                  │no
                                                                   ▼                  │
                                                     ┌──────────────────────────┐     │
                                                     │ schema.json present?     │     │
                                                     └───┬──────────────────┬───┘     │
                                                       no│                  │yes      │
                                                         ▼                  ▼         ▼
                                               ┌────────────────┐ ┌──────────────────────────────┐
                                               │ exit 2         │ │ read certified.json,         │
                                               └────────────────┘ │ proposals.json (optional)    │
                                                                  │ scan(source) → facts         │
                                                                  │ build(facts, components, …)  │
                                                                  └──────────────┬───────────────┘
                                                                                 ▼
                                                                  ┌──────────────────────────────┐
                                                                  │ any output holds a config    │
                                                                  │ value? (write_layer)         │
                                                                  └───┬──────────────────────┬───┘
                                                                   yes│                      │no
                                                                      ▼                      ▼
                                                            ┌────────────────┐  ┌────────────────────────────┐
                                                            │ exit 4,        │  │ write files, rebuild       │
                                                            │ nothing written│  │ index.md, print counts and │
                                                            └────────────────┘  │ store line → exit 0        │
                                                                                └────────────────────────────┘
```

What the existing code can already see, per integration kind:

| Kind | Source pattern | Seen today by | Gap |
|---|---|---|---|
| `gate` | a call inside `if (…) { … }` or after a braceless `if` | `_guards` (`scan_domain.py:140`) returns the enclosing `if`, `else if`, `else`, `case` and a braceless `if` for any offset; `_invocations` (`scan_domain.py:225`) returns every `receiver.Member(args)` with its line | nothing for the condition; the call site must be tied to a component call (see below) |
| `route` | `if/else` or `switch` whose branches call different components | `_guards` gives `else` and `case`; `_conditions` (`scan_domain.py:252`) gives `switch (x.P)` with its case values, but only on a member access | `switch` on a local or a method result is not seen as a route condition |
| `reject` | `if (…) throw new X(…)` before the next call | `_guards` "guard" kind with `throws` (`scan_domain.py:165-175`) | `if (…) return …;` early exits are not seen; validator classes (FluentValidation `AbstractValidator<T>`, `RuleFor`) are not seen anywhere; DataAnnotations on request models are in `components.json` models (`attributes` with argument text, `component_model.py:485`) |
| `sequence` | order of calls in one method; `try { … } catch { compensate }`; `finally` | the call order is the line order of `_invocations` | no code reads `try`/`catch`/`finally` today (`grep -n "catch" scan_domain.py` finds only the keyword set) |
| `derive` | an argument computed before the call (`var price = engine.Quote(o); access.Save(o, price)`) | `_invocations` records each argument's text; `_locals` (`scan_domain.py:177`) records local declarations | data flow from one call's result to the next call's argument is not traced; the standing one-call-level rule (`2026-12-19.transition_value_one_call_level`) applies |

**How components.json records calls** (`component_model.py:366-417`):

- Only **public** methods start a call record (`component_model.py:371`); a private helper's
  calls are folded into the public method that invokes it (`_effective_calls`,
  `component_model.py:166-181`), and the record's `file` is the helper's file
  (`loc`, `component_model.py:376`).
- **One record per caller → callee pair**: `if cid in calls: continue`
  (`component_model.py:409`). When `OrderManager.Place` calls `PaymentAccess.Charge` in two
  branches, only the first site's line is kept. A behaviour rule that sits on the second site
  cannot take its location from `components.json`.
- Calls on the `DbContext` and on `HttpClient` become `data_links` and `api_links`, not calls
  (`component_model.py:377-397`).

So the behaviour scanner finds every call site itself, with `_invocations`, resolves the receiver
to a component through the type's fields and constructor dependencies (the same receivers map
`scan_csharp.scan` builds, `scan_csharp.py:609-619`), and matches the site to the
`components.json` call record by its id `call:<from>-><to>`. Changing the components layer to keep
every site is out of scope (Phase 01 Scope). Recorded as [DD-7](../decisions.md#dd-7).

**Event handler chains** (O-3): the domain layer's `reaction` rules carry the event and the names
of its `INotificationHandler<Event>` types (`domain_model.py:504-506`). Handler classes are
components (`_is_component`, `component_model.py:130-143`: a class with dependencies or methods),
classified `unclassified` under IDesign in the domain fixture, and each has a `method_chains`
entry: built in scratch from `tests/arch-ontology/fixtures/domain/src`,
`method_chains` holds `OrderSubmittedHandler.Handle`. The behaviour skill can link
event → handler → chain from facts that exist; with no domain layer, it reads the handlers from
its own scan (the domain scanner's `events` facts).

<a id="data-model"></a>
### Data Model

Inputs the behaviour layer reads:

| Input | Key facts | Cardinality (fixtures / sample) |
|---|---|---|
| `components.json` (`speccen.ontology.components/1`) | `components[]` (name, role, operations, contract), `calls[]` (`id` `call:<from>-><to>`, `from`, `to`, `file`, `line`, `provenance`, `takes`, `returns`), `method_chains{<Comp>.<Method>: {reaches, cycle, tables, apis}}`, `data_links[]` (component, entity, schema, table, `methods`), `models[]` with property `attributes` | domain fixture: 8 components, 6 operations, 6 calls, 2 data links |
| `domain.json` (`speccen.ontology.domain/1`), optional | `rules[]` in `speccen.ontology.rules/1`; `transition` rules carry `guards` and operations in `governs`; `reaction` rules carry `handlers`; `invariant`, `side-effect`, `visibility` rules govern entities, properties, tables and columns | domain fixture: rules of all seven state kinds (`tests/arch-ontology/test_domain_ontology.py`) |
| `schema.json`, optional | checks, unique keys, foreign keys with actions, per table | — |

The rule record (`make_rule`, `rule_model.py:56`) already takes integration rules: `KINDS` includes
`gate`, `route`, `reject`, `sequence`, `derive` (`rule_model.py:19-22`), and `governs` accepts
`operation`, `component` and `method` types. It has **no `call` element type**:
`rule-model.md` → The record lists `entity`, `property`, `table`, `column`, `operation`,
`component`, `method`, while `validate` checks only that `type` and `ref` exist
(`rule_model.py:87-88`). DD-1 anchors rules on call edges, so a `call` element type is an
additive change to the documented model (standing decision `2026-12-19.fixed_rule_kinds_additive`
fixes kinds, not element types; `2026-12-14.format_changes_stay_additive`). For Phase 03.

**What "invariants in play" can rest on** (DD-6):

- An operation's chain lists the **tables** it reaches (`method_chains[…].tables`) and the
  methods it reaches. `data_links` give, per component, the entity and the methods that use its
  `DbSet` — **not whether the method reads or writes** (keys checked in scratch: `id, component,
  entity, context, schema, table, mapping_source, mapping_provenance, mapping_reason, match,
  provenance, methods, file, line`). So "in play" can be stated as "the chain reaches this
  entity / table", not "the chain writes it".
- Domain rules that name an operation (`transition`, through `governs` type `operation`) are in
  play exactly; other domain rules (`invariant`, `side-effect`, `visibility`) are in play through
  the entity or table the chain reaches — a weaker, `inferred` link.
- Data-store constraints (checks, unique keys, foreign keys) on reached tables come from
  `schema.json`; the domain layer already turns multi-column checks into `invariant` rules, and a
  one-column check stays in the data-store layer (`SKILL.md` → What the script records).

<a id="patterns"></a>
### Coding Patterns & Style

- **Standard library only**, Python 3, no install (every script's docstring; CI runs
  `python -I -m unittest discover -s tests/arch-ontology`, `.github/workflows/arch-ontology.yml:23`).
- **Facts with provenance at `file:line`**: a pattern reports a fact only where it states it
  with certainty (`scan_domain.py:8-9`); a fact on two links takes the weaker provenance
  (`rule_model.weakest`).
- **Deterministic output:** no timestamps; the same code gives identical files
  (domain `SKILL.md` rule 7); rule ids from what a rule governs.
- **Configuration-value leak check:** every output is checked against the values of
  `appsettings*.json`; exit 4 and nothing written (`inspect_domain.py:76-80`).
- **Error handling:** a `Fail(message, code)` exception mapped to exit codes 2 and 4
  (`inspect_domain.py:34`, `144-146`).
- **Generated STE explanation per kind** in one `explain(rule)` function with one branch per kind
  (`domain_model.py:564-661`); standing decision `2026-12-20.generated_ste_explanation`.
- **Pages:** `summary.md` plus one page per element, with YAML frontmatter (`_front`), table
  cells escaped (`_cell`), links to the components layer's pages.
- **View:** rendered in Python into a single `view.html` with the shared design tokens
  (`render_domain_view.py`; standing decision `2026-12-19.domain_view_rendered_in_python`;
  memory: generated pages use the full window width).

**Test conventions:**

- `unittest`, one file per layer under `tests/arch-ontology/` (`test_domain_ontology.py`,
  `test_components_ontology.py`, …), run with `python -I -m unittest discover -s tests/arch-ontology`.
- Fixtures are small C# source trees under `tests/arch-ontology/fixtures/<layer>/src` with a
  `schema.json`; a `Workspace` helper builds the components layer in a temporary root first
  (`test_domain_ontology.py:47`).
- Test classes per rule kind (`TransitionTests`, `InvariantTests`, … `ExplanationTests`), plus
  `OutputTests`, `IndexTests`, `ReaderTests` (reader skill text), `ViewTests`, `SampleTests`.
- Samples under `examples/<layer>/` are regenerated by `make_sample.py` with the skill's own code.
- Test markers `<bundle id>/T-<n>` in comments (governing skill → Tests).
- `scripts/check_guardrails.py` locks every guardrail sentence of the governing skill and its
  references in `scripts/guardrails.lock`; an edit to
  `skills/sdd/sdd-governing-workflow/references/system-ontology.md` (a reader to wire, DD-5) can
  change locked sentences (lesson `2026-12-19.derive_lock_changes_from_planned_text`).

<a id="performance"></a>
### Performance Characteristics

- `_guards` walks from the method start to the offset for every statement (`_enclosing`,
  `scan_domain.py:104-112`, and the guard-clause loop `scan_domain.py:165-175`): O(m²) per method
  of length m when applied to every call site. Methods are short in practice; the domain skill
  applies it to every write already.
- `_chain` is a DFS per start method over `out_calls` (`component_model.py:196-211`), already done
  by the components layer; the behaviour layer reads the result.
- Linking rules "in play" per operation is a join of operations × reached tables × domain rules:
  O(operations × rules) — small.
- No I/O beyond reading the source and three JSON files.

<a id="similar"></a>
### Relationship to Similar Components

| Concern | Domain skill (peer) | Behaviour skill (to build) |
|---|---|---|
| Anchor | entity and state property | operation and call edge (DD-1) |
| Page unit | `entities/<Entity>.md` | per operation (H-4, DD-6) |
| Scanner | `scan_domain.py` on `scan_csharp.py` helpers | the same helpers, plus `scan_domain.py`'s `_guards`, `_invocations`, `_conditions`, `_locals` |
| Rules | 7 state kinds | 5 integration kinds, same record |
| Cross-layer | reads `components.json`, `schema.json` | reads `components.json`, `domain.json`, `schema.json` |
| Explanation | per rule | per rule, and per operation (DD-6) |

`scan_domain.py`'s helpers `_guards`, `_invocations`, `_locals`, `_parts` are module-private
names (leading underscore) but are loadable by path exactly as `scan_domain.py` uses
`scan_csharp.py`'s private `_members` (`scan_domain.py:342`). The domain skill set that
precedent.

<a id="template"></a>
### Template Structure

Not applicable — no document template.

<a id="commentary"></a>
### Known Issues & Code Commentary

No `TODO`, `FIXME` or `HACK` in `skills/arch/` (`grep -rn "TODO\|FIXME\|HACK" skills/arch --include=*.py` finds none).
Documented limits, verbatim, that the behaviour skill inherits or must name:

- domain `SKILL.md:231`: "**Guards in other forms:** ternaries, pattern matching with `is`, LINQ
  predicates, and validation frameworks."
- domain `SKILL.md:233`: "**Events raised through other methods:** methods other than
  `Publish`, `Send`, `AddDomainEvent` and `Raise`; delegates and C# events."
- domain `SKILL.md`: "**Writes in entity methods:** these are not linked to operations, because
  calls on entities are not traced."
- `component_model.py:388`: "SaveChanges, Database, Set<T>(): data access on the context, not a
  call between components".

**Fixtures and sample (O-2):** no fixture or sample has an integration rule between components.
`grep -rn "catch\|AbstractValidator\|RuleFor\|INotificationHandler\|Publish(\|throw new\|return null\|if ("
examples/components-ontology/src | wc -l` = 3, and none of the 3 is a conditional component call (all three are `Publish(` names: `Clients/EventsController.cs:22`, `Managers/EventManager.cs:10`, `:26`);
the domain fixture's managers call one access method each with no condition
(`tests/arch-ontology/fixtures/domain/src/Managers/OrderManager.cs:15-21`). A new fixture with
gates, routes, rejects (throw, early return, validator, request attributes), compensation and
derived arguments is needed (lesson `2026-12-13.realistic_sample_finds_what_fixtures_miss`).

<a id="conventions"></a>
## Project Conventions Confirmation

#### `.claude/`
**Read:** ✓ — the folder exists and is empty. No project-specific Claude instructions.

#### `.github/SECURITY.md`
**Read:** ✓  
**CRITICAL/MANDATORY Rules:** "Please do not report security vulnerabilities through public GitHub issues, discussions, or pull requests."  
**Architecture Boundaries:** N/A  
**Technology Constraints:** N/A  
**Naming Conventions:** calendar-based versions (`YY.MDD.N`)  
**Critical Workflows:** private vulnerability reporting through the Security tab  
**Hard Constraints:** in-scope issues include "Instructions or commands that could cause an assistant to run unintended or destructive actions" and "Prompt-injection weaknesses in the skills and workflows" — the behaviour skill reads source code as data (domain `SKILL.md` rule 4 carries over).

#### `.github/CODEOWNERS`
**Read:** ✓ (not `.md`; read for completeness)  
**Hard Constraints:** `/.github/` and `/.claude-plugin/` owned by `@speccen/team-leads`; this feature does not change either.

#### `.github/workflows/*.yml`
**Read:** ✓ (not `.md`)  
**Critical Workflows:** `arch-ontology.yml` runs `python -I -m unittest discover -s tests/arch-ontology` and `node --check` on the data-store and components viewer `.js` files; `guardrails.yml` runs `python scripts/check_guardrails.py`; `bump-version.yml` bumps the version on merge.

No other convention files. Project conventions also come from the standing decisions read in
Step 2 (listed in [Architecture Overview](#architecture) and [Coding Patterns & Style](#patterns)).

<a id="binding-decisions-for-phase-03"></a>
## Binding decisions for Phase 03

| DD | Subject | Tests that hold |
|---|---|---|
| [DD-6](../decisions.md#dd-6) | [DD-6 \| Each operation page explains its behaviour: paths, triggering rules, conditions and constraints, invariants in play] | B-1 — readers and the business capability layer read the operation page and its links |

<a id="outcome"></a>
## Executive Summary

The behaviour skill slots into the existing layer pattern. The dominant finding is that the
**conditions are already visible and the call sites are not**: the domain scanner's `_guards`
returns the enclosing `if`/`else`/`case` and the throw-guards for any statement, but
`components.json` keeps one call record per caller–callee pair at its first site
(`component_model.py:409`). So the behaviour scanner must find every call site itself and match
it to the call record by id (DD-7). Three source patterns have no reader yet: `try`/`catch`
compensation, `if (…) return` early exits and validator classes. The rule record needs one
additive element type, `call`. The Architect's 08:17 requirement (DD-6) is supported by existing
facts, with one limit: the chain shows which entities and tables an operation reaches, not
whether it writes them, so most "invariants in play" are `inferred` links. No fixture or sample
contains an integration rule; a new fixture is needed.

<a id="open-items"></a>
## Open Items

| # | Item | Phase |
|---|---|---|
| O-1 | [O-1 \| Can the text scanner tie a call edge to the condition, guard or try block around it?] — answered for conditions and throw-guards (`_guards`); `try`/`catch`, early `return` and validators need new readers | 03 (scope of the new readers) |
| O-2 | [O-2 \| Which sample codebase proves the skill?] — answered: a new fixture is needed; its content is planned in Phase 04 | 04 |
| O-3 | [O-3 \| How are event handler chains found?] — answered: domain `reaction` rules name the handlers, handlers are components with `method_chains` | closed |
| O-4 | [O-4 \| What is the layout and the page unit of the behaviour layer?] — page unit set by DD-6 (per operation); folder and files for Phase 03 | 03 |
| O-5 | [O-5 \| What is the id form of an integration rule?] | 03 / 04 |
| O-6 | [O-6 \| How far is a `derive` rule traced?] | 03 |
| O-7 | [O-7 \| What exactly does done mean?] | 04 |
| O-8 | [O-8 \| Does the rule model get a `call` element type, as an additive change?] (Data Model) | 03 |
| O-9 | [O-9 \| Which domain and data-store rules count as "in play" for an operation, and with which provenance?] (Data Model; DD-6) | 03 |

None of them blocks Phase 03.
