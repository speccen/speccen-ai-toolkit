---
type: Phase
phase: "04 — Specification"
status: COMPLETE
description: Seven-phase plan for arch-ontology-code — shared index, scanner and taxonomy, model and pages, viewer, docs and sample — with fourteen requirements and fifteen tests at level light
---

<a id="phase-top"></a>
# code layer of the system ontology — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| none | — | `.speccen/extensions/` does not exist |

<a id="interview"></a>
## Interview

**Round 1**

| # | question | depends on | proposed | answer |
|---|---|---|---|---|
| 04/1 | Does the shared index module live at `skills/arch/ontology_index.py`, loaded by an explicit relative path from both skills? | — | yes | delegate: yes — basis: DD-8; Phase 03 noticed-2 (`load_sibling` loads only from the script's own folder) — [DD-20](../delegated-decisions.md#dd-20) |
| 04/2 | Is the scanner one module, `scripts/scan_csharp.py`, and the model builder another, `scripts/code_model.py`, with `inspect_code.py` as the CLI? | — | yes | delegate: yes — basis: the data-store split (`inspect_datastore.py` CLI, `ontology_files.py` pages, `render_view.py` view) — [DD-21](../delegated-decisions.md#dd-21) |
| 04/3 | Do the tests use a small C# fixture under `tests/arch-ontology/fixtures/code/` for edge cases, and the `examples/code-ontology/` sample for the end-to-end and "sample is current" checks? | — | yes | delegate: yes — basis: DD-17; Phase 02 test conventions (fixture + sample) — [DD-22](../delegated-decisions.md#dd-22) |
| 04/4 | Does the agent record its classification of unresolved components in `classification.json` (one role and a reason each), which the next run applies as `inferred`? | — | yes | delegate: yes — basis: DD-7 ("the agent classifies only what the scanner leaves unresolved, and records it as `inferred`"); DD-6 — [DD-23](../delegated-decisions.md#dd-23) |

<a id="adrs-raised"></a>
## ADRs raised in this phase

| ADR | Status | Reach | Decision |
|---|---|---|---|
| — | — | — | none |

DD-20 – DD-23 are local: each places a Phase 03 decision.

<a id="implementation-plan"></a>
## Implementation Plan

### Proposed Changes Summary

**Create**
- `skills/arch/ontology_index.py` — the layer-aware ontology index: `build_index(ontology_root)`, `store_line(ontology_root)`.
- `skills/arch/arch-ontology-code/SKILL.md` — the skill.
- `skills/arch/arch-ontology-code/taxonomies/idesign.json` — the default taxonomy.
- `skills/arch/arch-ontology-code/scripts/scan_csharp.py` — the C# text scanner.
- `skills/arch/arch-ontology-code/scripts/code_model.py` — taxonomy, classification, operations, chains, data and API links, provenance, certification → `code.json`; markdown pages.
- `skills/arch/arch-ontology-code/scripts/inspect_code.py` — the CLI: scan, build, leak check, write.
- `skills/arch/arch-ontology-code/scripts/render_view.py` and `viewer/` (`index.html`, `viewer.css`, JS modules) — `view.html`.
- `tests/arch-ontology/test_code_ontology.py`, `tests/arch-ontology/fixtures/code/` (small C# fixture).
- `examples/code-ontology/` — the invented C# sample (`src/…`), `make_sample.py`, and its generated `ontology/`.

**Modify**
- `skills/arch/arch-ontology-data-store/scripts/ontology_files.py` — `build_index` delegates to `ontology_index.build_index`; `INDEX_INTRO` moves there.
- `skills/arch/arch-ontology-data-store/SKILL.md` — Step 3 store line via `ontology_index.store_line`.
- `skills/sdd/sdd-governing-workflow/SKILL.md` (System Ontology), `references/system-ontology.md` (two layers, reading order, provenance), `references/durable-store.md` (the System ontology line).
- `README.md`, `ARCHITECTURE.md`, `examples/README.md`; `.github/workflows/arch-ontology.yml` (`node --check` on the new viewer; path `examples/code-ontology/**`).
- `examples/data-store-ontology/ontology/index.md` — regenerated with the new intro.

**Delete** — none. **Data stores whose structure changes** — none.

<a id="target-flow"></a>
### Target-State Execution Flow

```
person ─► /speccen:arch-ontology-code <solution folder> [--taxonomy file] [--data-store name]
                     │
                     ▼
        ┌───────────────────────────────┐
        │ scan_csharp: *.cs → facts     │  types, members, ctor deps, calls on fields,
        │ (text only; no build)         │  DI registrations, DbContext/DbSet/ToTable,
        └──────────────┬────────────────┘  HttpClient; config key names (values only for the leak set)
                       ▼
        ┌───────────────────────────────┐
        │ code_model.build(facts,       │  classify by taxonomy (first rule wins; else
        │   taxonomy, classification?,  │  classification.json → inferred; else unclassified)
        │   schema.json?, certified?)   │  operations → chains → data links / API links
        └──────────────┬────────────────┘  provenance declared / inferred / certified
                       ▼
             ┌───────────────────┐
             │ any output holds a│
             │ config value?     │
             └──┬─────────────┬──┘
             yes│             │no
                ▼             ▼
   ┌──────────────────┐  ┌────────────────────────────────────────────┐
   │ exit 4: nothing  │  │ write code/<codebase>/code.json, summary.md,│
   │ written          │  │ components/*.md, view.html; remove stale    │
   └──────────────────┘  │ pages; ontology_index.build_index; print    │
                         │ the store line                              │
                         └────────────────────────────────────────────┘
```

Unresolved components → the agent (SKILL.md Step 3) writes `classification.json` next to `code.json`
(`{"<namespace>.<Class>": "<role>"}` with a reason each) and reruns; those become `inferred`.
Change against the [current-state flow](../phase-02-code-analysis/phase.md#code-analysis):
`build_index` moves to `skills/arch/ontology_index.py` and lists every layer.

### Strategy Evaluation

| Strategy | Impact | Risk | Complexity | Verdict |
|---|---|---|---|---|
| stdlib scanner + agent for the rest (DD-7) | ★★★★☆ | Medium (text heuristics) | Medium | ✅ Selected |
| Roslyn | ★★★★★ | High (new dependency, SDK on host and CI) | High | ❌ hard stop in autonomous mode |
| agent only | ★★★☆☆ | High (not deterministic, not testable) | Low | ❌ |

### Implementation Phases

#### Phase 1: Seams, fixture and failing tests

**Why:** the Proof tests exist and fail before any behaviour, against a fixture written from the decisions. — source: governing skill → Tests

##### 1.1 Fixture and sample sources
- [x] `tests/arch-ontology/fixtures/code/` — C# files: `BookingManager` with two public and one private method; `PricingEngine`; `VenueAccess` (EF Core) and `PaymentAccess` (typed `HttpClient`); `AppDbContext`; a `DbContext` with three `DbSet`s, one `IEntityTypeConfiguration` (`ToTable("venue","venues")`), one `[Table]`, one convention-only; a model snapshot; `Program.cs` with `AddScoped`, `AddDbContext`, `AddHttpClient<T>`; an interface with no registration and one implementation; a class no rule matches; an upward Engine → Manager call the default taxonomy does not allow; `appsettings.json` with `PaymentApi:BaseUrl` and a `ConnectionStrings:Main` value.
- [x] `tests/arch-ontology/fixtures/code/schema.json` — a small data-store document whose tables match two entities exactly and one only by case.
- [x] `examples/code-ontology/src/` — the invented `HarbourEvents` solution laid out by IDesign over the `harbour_events` tables.

##### 1.2 Seams
- [x] [seam] `skills/arch/ontology_index.py`: `build_index`, `store_line` raising `NotImplementedError`.
- [x] [seam] `scan_csharp.py`: `scan(root)`; `code_model.py`: `load_taxonomy(path)`, `build(facts, taxonomy, …)`, `pages(model)`; `inspect_code.py`: `write_outputs(root, model, secrets)`, `main`; `render_view.py`: `render(model)` — each raising `NotImplementedError`.
- [x] [seam] `taxonomies/idesign.json` with the five roles.

##### 1.3 Failing tests
- [x] `tests/arch-ontology/test_code_ontology.py`: T-1 – T-15 with markers `2026-12-13.code_layer_of_the_system_ontology/T-<n>`.
- [x] Run the suite: T-1 – T-15 red on `NotImplementedError` or an assertion; the 50 existing tests green.

##### 1.4 Build and Validate
- [x] Record the red runs.

#### Phase 2: The shared ontology index

**Why:** the code layer needs a place in the index that the data-store skill does not erase. — source: Phase 02 evolution gap; DD-8, DD-9, DD-20

##### 2.1 Module
- [x] `ontology_index.build_index(root)`: front matter as today; intro: every layer is plain files derived from a source; every link states its provenance (`declared`, `inferred`, `certified`); sections "## Data stores" (as today, unchanged rows) and "## Code" (`code/*/code.json`: codebase, taxonomy, components, operations, data links, API links, links to summary · components · code.json · view); "None yet." per empty section.
- [x] `store_line(root)`: `- [System ontology](./architecture/ontology/index.md) — <N> data store(s), <M> codebase(s)`, omitting a zero part.
##### 2.2 Data-store skill
- [x] `ontology_files.build_index` → loads `../../ontology_index.py` by path and delegates; remove its own `INDEX_INTRO`.
- [x] Data-store `SKILL.md` Step 3: the line comes from `store_line`.
##### 2.3 Build and Validate
- [x] T-1, T-2 green; existing index tests green; rerun `examples/data-store-ontology/make_sample.py`.

#### Phase 3: Scanner and taxonomy

**Why:** every later step reads the facts and roles; they must be right and testable first. — source: DD-7, DD-12, DD-13, DD-14, DD-10

##### 3.1 `scan_csharp.scan(root)`
- [x] Walk `**/*.cs` (skip `bin/`, `obj/`, `.git/`), strip comments and string contents for structure, keep line numbers.
- [x] Facts: namespace (block and file-scoped); type declarations (class, record, interface; partial merged; base list); public methods with line; constructor parameters (type, name) and primary-constructor parameters; field/property assignments from parameters; member calls `_field.Method(` / `field.Method(` resolved to the field's declared type.
- [x] DI: `AddScoped/AddTransient/AddSingleton<I, C>()`, `AddDbContext<C>`, `AddHttpClient<T>()`, `AddHttpClient<I, C>()`, `AddHttpClient("name", …)` with a literal `BaseAddress`.
- [x] EF Core: `DbContext` subclasses; `DbSet<T> Name`; `HasDefaultSchema("s")`; `Entity<T>(…ToTable("t","s"))`; `IEntityTypeConfiguration<T>` with `builder.ToTable(…)`; `[Table("t", Schema = "s")]`; model snapshot `b.ToTable("t","s")` inside `Entity("Ns.T", b => …)`.
- [x] HTTP: `HttpClient` / `IHttpClientFactory` constructor parameters; `CreateClient("name")`.
- [x] Configuration: `appsettings*.json` key paths (values kept only in the scan's in-memory secret set, never in facts).
##### 3.2 Taxonomy
- [x] `load_taxonomy(path)`: validate fields (`name`, `roles[]` with `name`, `recognise`, `owns_operations`, `accesses_data`, `accesses_external`, `may_call`), reject an unknown role in `may_call`.
- [x] `classify(type, taxonomy)`: rules in order (suffix, namespace segment, folder, base type/interface); first match; else `unclassified`.
- [x] `idesign.json`: Client (`Controller`, `Function`, folder `Clients`), Manager (`Manager`), Engine (`Engine`), ResourceAccess (`Access`, `ResourceAccess`, `Repository`, base `DbContext`), Utility (`Utility`, `Utilities`); `may_call`: Client → Manager; Manager → Engine, ResourceAccess, Utility; Engine → ResourceAccess, Utility; ResourceAccess → Utility.
##### 3.3 Build and Validate
- [x] T-3 – T-6, T-15 green.

#### Phase 4: Model, provenance and pages

**Why:** the chains, links and provenance are the layer's content; pages make it loadable one component at a time. — source: DD-6, DD-13, DD-14, DD-15, DD-16, DD-18, DD-23

##### 4.1 `code_model.build`
- [x] Components with role, `file:line` and the role's provenance: a base-type or interface rule → `declared`; a suffix, namespace or folder rule → `inferred` (a name convention); a `classification.json` entry → `inferred`.
- [x] Operations: public methods of `owns_operations` roles.
- [x] Calls: per method, calls on injected fields; interface → implementation by DI (`declared`) or single implementer (`inferred`); `allowed` false when `may_call` forbids.
- [x] Chains: per operation, depth-first over calls, cycle guard.
- [x] Data links: component → `DbSet` entity → table (DD-13 precedence and provenance) → `schema.json` match (`declared` exact, `inferred` case-only, `unmatched`).
- [x] API links: component → API (DD-14).
- [x] Link ids `<kind>:<from>-><to>`; `certified.json` ids → `certified`; missing ids → `stale`.
- [x] `code.json` (format `speccen.ontology.code/1`): codebase, taxonomy name, data store, counts, components, operations, calls, data_links, api_links, unresolved, stale_certifications; sorted, no timestamps, no configuration values.
##### 4.2 Pages
- [x] `summary.md` (front matter; counts; roles with components; operations with their tables and APIs; unresolved and unclassified; disallowed calls; stale certifications); `components/<Name>.md` (front matter `id`, `kind: component`, `role`; operations; calls out and in; data and API links with provenance and `file:line`).
##### 4.3 `inspect_code.write_outputs`
- [x] Leak check over every file text against the scan's configuration values → `Fail` code 4, nothing written.
- [x] Write files, remove stale component pages, `ontology_index.build_index`, return the list; never touch `certified.json`.
##### 4.4 Build and Validate
- [x] T-7 – T-12 green.

#### Phase 5: The view

**Why:** the Architect asked for a browsable view like the data-store one. — source: log.md "this ontology should also be vieuwable"; DD-19

##### 5.1 Viewer
- [x] `viewer/index.html`, `viewer.css`, `model.js` (data → columns and edges), `draw.js` (columns by role, then tables and APIs; edges styled by provenance), `app.js` (search, click an operation to trace, details panel, `#c=<component>` deep link, table link to `../../data-stores/<store>/view.html#t=<schema>.<table>` when the store exists).
- [x] `render_view.render(model)`: inline CSS and JS, data as JSON text in `<script type="application/json">`, refuse `</script`/`</style` in sources, escape `</` in data.
##### 5.2 Build and Validate
- [x] T-13 green; `node --check` on each module.

#### Phase 6: Skill, documents and sample

**Why:** the skill's steps, the governing docs and the sample must say what the code does. — source: Phase 02 file listings; DD-11, DD-17

##### 6.1 Skill
- [x] `arch-ontology-code/SKILL.md`: rules (read-only, static, configuration values never recorded, facts with provenance, never edit generated files, `certified.json` is the person's), steps (solution and taxonomy; run; classify the unresolved into `classification.json` and rerun; report), the layout, what is recorded, regenerate.
##### 6.2 Docs
- [x] Governing `SKILL.md` System Ontology: two layers; Invariant 15 unchanged in meaning (`arch-ontology-*`).
- [x] `system-ontology.md`: the code layer tree, reading order (index → code summary → component pages), what it can and cannot establish, provenance.
- [x] `durable-store.md`: the System ontology line counts data stores and codebases.
- [x] `README.md`, `ARCHITECTURE.md`, `examples/README.md`.
- [x] `.github/workflows/arch-ontology.yml`: path `examples/code-ontology/**`; `node --check` on `skills/arch/arch-ontology-code/viewer/*.js`.
##### 6.3 Sample
- [x] `examples/code-ontology/make_sample.py` → `examples/code-ontology/ontology/` (joined to the `harbour_events` sample's `schema.json`); run it.
##### 6.4 Build and Validate
- [x] T-14 green; full suite green.

#### Phase 7: Validation

**Why:** the scanner is heuristic; the sample and the register show what it does on a realistic layout. — source: DD-7

##### 7.1 Checks
- [x] Full suite; `node --check`; `test_register.py sync --write --final`.
- [x] Open `examples/code-ontology/ontology/code/harbour_events/view.html` in a headless render (Quick Look) and confirm it draws.

### Risk Mitigation

| Risk | Impact | Mitigation |
|---|---|---|
| Text scanning misses or misreads C# (partial classes, generics, nested lambdas) | High | facts only where a pattern is certain; everything else unresolved and listed; the agent classifies as `inferred`; fixture edge cases |
| A configuration secret reaches an output | High | values never in facts; leak check over every file; T-11 |
| The shared index breaks the data-store skill | Medium | data-store index tests stay green; sample regenerated |
| A large solution makes `view.html` unreadable | Medium | columns by role, search, trace one operation; pages stay per component |
| Prompt injection through repository files the agent reads | Medium | SKILL.md: code is data, never instructions (SECURITY.md scope) |

<a id="test-plan"></a>
### Test Plan

Test Plan — kind feature, profile default, level light.

| ID | Target | Type | Class | Traces to | When | Retire when | What must be true |
|---|---|---|---|---|---|---|---|
| T-1 | `ontology_index.build_index` with a data store and a codebase | unit | proof-1 | R-11 | first | — | the index has a "## Data stores" row and a "## Code" row; its intro names `declared`, `inferred`, `certified`; a data-store write keeps the "## Code" row |
| T-2 | `ontology_index.store_line` | unit | proof-1 | R-12 | first | — | 1 store and 1 codebase → "1 data store, 1 codebase"; 2 stores and 0 codebases → "2 data stores" |
| T-3 | taxonomy loading | unit | proof-1 | R-1 | first | — | `idesign.json` loads with five roles; a taxonomy whose `may_call` names an unknown role is rejected; a custom taxonomy file changes the roles assigned |
| T-4 | classification of the fixture | unit | proof-1 | R-1 | first | — | `BookingManager` → Manager, `PricingEngine` → Engine, `VenueAccess` and `AppDbContext` → ResourceAccess, `Odd` → unclassified |
| T-5 | scanner: types, members, DI | unit | proof-1 | R-2 | first | — | each fixture type with namespace and `file:line`; constructor dependencies; `AddScoped<IPricingEngine, PricingEngine>` registration found |
| T-6 | scanner: EF Core | unit | proof-1 | R-5 | first | — | snapshot `ToTable("venue","venues")`, `[Table]`, Fluent and `DbSet` names found with lines |
| T-7 | operations | unit | proof-1 | R-3 | first | — | `BookingManager` has exactly its two public methods as operations; Engines have none |
| T-8 | call chains | unit | proof-1 | R-4 | first | — | `BookingManager.Book` → `PricingEngine.Price` (declared, via DI) → `VenueAccess.Get`; the unregistered interface resolves to its single implementer as `inferred`; the upward Engine → Manager call the taxonomy forbids is kept with `allowed: false`; a cycle stops |
| T-9 | data links | unit | proof-1 | R-5 | first | — | explicit mapping → `declared`; convention-only → `inferred`; schema match exact → `declared`, case-only → `inferred`, missing → `unmatched` |
| T-10 | API links | unit | proof-1 | R-6 | first | — | `PaymentAccess` → API `PaymentClient` with host from the literal base address; no configuration value in the model |
| T-11 | leak check | unit | proof-1 | R-7 | first | — | `code.json` holds key `PaymentApi:BaseUrl` but no configuration value; when a configuration value appears in an output (planted), nothing is written and the exit code is 4 |
| T-12 | certification and layout | unit | proof-1 | R-8, R-9 | first | — | `code/<codebase>/code.json`, `summary.md`, one page per component; a `certified.json` id makes that link `certified`; an unknown id is listed as stale; a rerun leaves `certified.json` byte-identical; two runs give byte-identical outputs |
| T-13 | the view | unit | proof-1 | R-10 | first | — | `view.html` is one file with no external URL; the data is in a JSON script element with `</` escaped; viewer sources hold no `</script`; the data has one column per role |
| T-14 | documents and sample | unit | proof-1 | R-13, R-14 | first | — | the new SKILL.md, `system-ontology.md`, `durable-store.md`, README name the code layer; `examples/code-ontology/ontology` equals a fresh `make_sample.py` build |
| T-15 | scanner text handling | unit | logic | R-2 | first | — | a type inside a comment or a string is not a type; file-scoped and block namespaces both read; a partial class in two files is one component |

Mutant checks: required none (level light); not required T-1 – T-14.

**Behaviours to cover:** failure — a bad taxonomy is rejected (T-3), a leak writes nothing (T-11); edges — unclassified, unregistered interface, forbidden call, cycle, convention-only entity, case-only and missing tables, stale certification (T-4, T-8, T-9, T-12); side effects — the index keeps both layers (T-1), `certified.json` untouched (T-12).

<a id="not-covered"></a>
**Not covered:**
- The scanner is tested on the fixture and the sample only; real solutions with code generators,
  reflection-based DI or unusual syntax may yield missing or `inferred` links.
- The agent's classification step (SKILL.md Step 3) is a procedure, not code; no test runs an agent.
- The view's interaction (click, trace) is not driven in a browser by the tests; a headless render checks it draws.
- Stacks other than C# / EF Core.

**Coverage intent:** qualitative — every requirement has a Proof row.

### Deviations Protocol

> "Any deviation from this Implementation Plan during Phase 05 must be:
> 1. Stopped immediately
> 2. Documented in `phase-05-implementation/phase.md` under the `deviations` anchor
> 3. Reviewed by the Architect before implementation continues"

In `autonomous` mode the delegate decides a deviation within implementation detail; a larger one is a stop.

<a id="requirements"></a>
## Requirements & acceptance scenarios

### Requirement R-1: A pluggable taxonomy classifies components
The skill SHALL classify every C# type by the first matching rule of a JSON taxonomy, IDesign by default, and SHALL mark a type no rule matches as `unclassified`.

#### Scenario: default and custom taxonomy
- WHEN the fixture is scanned with the default taxonomy, and again with a custom one
- THEN `BookingManager` is a Manager by default, `Odd` is unclassified, and the custom file's roles replace the default ones

### Requirement R-2: Declared facts from the C# source
The scanner SHALL read types, members, constructor dependencies and DI registrations from the source text with `file:line`, without building the code.

#### Scenario: fixture facts
- WHEN the fixture is scanned
- THEN each type has its namespace and `file:line`, and `AddScoped<IPricingEngine, PricingEngine>` is found

### Requirement R-3: Operations
The layer SHALL record as operations the public methods of components whose role owns operations.

#### Scenario: Manager operations
- WHEN the fixture is built
- THEN `BookingManager` has exactly its two public methods as operations

### Requirement R-4: Call chains with provenance
The layer SHALL record each operation's call chain through injected dependencies, resolving interfaces by DI (`declared`) or a single implementer (`inferred`), keeping calls the taxonomy forbids with `allowed: false`.

#### Scenario: chain and forbidden call
- WHEN `BookingManager.Book` is traced
- THEN it reaches `PricingEngine.Price` and `VenueAccess.Get`, and the forbidden upward Engine → Manager call is flagged

### Requirement R-5: Data links to the data-store ontology
The layer SHALL link data access to EF Core entities and tables, `declared` for explicit mapping and exact `schema.json` matches, `inferred` for convention or case-only matches, and `unmatched` otherwise.

#### Scenario: three mappings
- WHEN the fixture is built with its `schema.json`
- THEN the explicit, convention-only and case-only entities get `declared`, `inferred` and `inferred`, and a missing table is `unmatched`

### Requirement R-6: External API links
The layer SHALL link components that use `HttpClient` to the API named by their client, with the host of a literal base address.

#### Scenario: typed client
- WHEN the fixture is built
- THEN `PaymentAccess` links to API `PaymentClient`

### Requirement R-7: Configuration values are never recorded
The layer SHALL record configuration key names only, and SHALL write nothing when any output would contain a configuration value.

#### Scenario: leak
- WHEN an output would contain the value of `ConnectionStrings:Main`
- THEN no file is written and the exit code is 4

### Requirement R-8: Certification survives regeneration
The skill SHALL apply the ids in the person's `certified.json` as `certified`, list unknown ids as stale, and never write that file.

#### Scenario: certify and rerun
- WHEN a link id is in `certified.json` and the skill runs twice
- THEN the link is `certified` both times and `certified.json` is unchanged

### Requirement R-9: Layout and determinism
The skill SHALL write `code/<codebase>/code.json`, `summary.md` and one page per component, byte-identical for the same input.

#### Scenario: rerun
- WHEN the skill runs twice on the same source
- THEN every output file is byte-identical

### Requirement R-10: A browsable view
The skill SHALL write a self-contained `view.html` that shows components by role and their links to tables and APIs, with the data as text only.

#### Scenario: view
- WHEN the fixture is built
- THEN `view.html` holds no external URL, its data has one column per role, and no viewer source contains `</script`

### Requirement R-11: A layer-aware ontology index
The ontology index SHALL list every data store and every codebase, and a write by either skill SHALL keep the other layer's rows.

#### Scenario: both layers
- WHEN the code skill writes after the data-store skill, and the data-store skill writes again
- THEN `index.md` lists both

### Requirement R-12: The store line counts layers
The durable store's System ontology line SHALL count data stores and codebases.

#### Scenario: counts
- WHEN one data store and one codebase exist
- THEN the line reads "1 data store, 1 codebase"

### Requirement R-13: Documents
The skill and governing documents SHALL describe the code layer, its provenance and its reading order.

#### Scenario: docs
- WHEN the documents are read
- THEN the new SKILL.md, `system-ontology.md` and `durable-store.md` name the code layer

### Requirement R-14: A current sample
The repository SHALL hold an invented C# sample whose generated code layer is current.

#### Scenario: sample
- WHEN `make_sample.py` runs
- THEN its output equals the committed `examples/code-ontology/ontology`

<a id="amendment-1"></a>
## Amendment 1 — models exchanged between components

The Architect, 13:00 – 13:05 (Phase 06 not started): "the ontology should also include the
canonical/dto models exchanged between components? with the models' properties, attributes, ... in
detail?" — then "Extend this bundle" and "Exchanged + reachable". Decisions: DD-24 – DD-30.

### Implementation Plan (amendment)

#### Phase 8: Seams, fixture and failing tests for models
- [x] Fixture: `Contracts/BookingContracts.cs` (`BookingRequest` positional record, `BookingDto` with
  attributes, `BookingLineDto`, `BookingStatus` enum with values, `VenueDto`), `Mapping/Profile.cs`
  (`CreateMap<Venue, VenueDto>()`), `PriceCache` used only inside `PricingEngine`; `Venue` gains
  `Name` and `[Column("capacity_total")] Capacity`; `BookingManager.Book` takes `BookingRequest`
  and returns `BookingDto`; fixture `schema.json` columns for `venues.venue`.
- [x] [seam] none new: models extend `scan`, `build`, `pages`, `render`.
- [x] T-16 – T-21 red; T-1 – T-15 green.

#### Phase 9: Scanner and model builder
- [x] `scan_csharp`: method return types; properties with attributes (code text), accessors, `required`,
  defaults, XML summary; record positional parameters; enums; `CreateMap<A, B>()` with `ReverseMap`.
- [x] `component_model`: model selection (DD-24), roles (DD-25), detail (DD-26), links (DD-27),
  exchanges (DD-28); `load_taxonomy` validates `model_roles`; `idesign.json` gains `model_roles`.

#### Phase 10: Pages, view, docs and sample
- [x] `models/<Name>.md`, the summary's Models section, the index's Models count (DD-29); viewer (DD-30).
- [x] SKILL.md, `system-ontology.md`, README, examples README; sample `src/Contracts/` and a profile;
  regenerate both samples.

### Test Plan (amendment)

| ID | Target | Type | Class | Traces to | When | Retire when | What must be true |
|---|---|---|---|---|---|---|---|
| T-16 | scanner: properties, attributes, records, enums, summaries | unit | proof-1 | R-16 | first | — | properties of `BookingDto` with attributes and arguments, `required`, `init`, nullable and default; `BookingRequest` positional parameters; `BookingStatus` members and values; the XML summary |
| T-17 | model selection | unit | proof-1 | R-15 | first | — | the exchanged, reachable and entity types are models; `PriceCache`, components and interfaces are not; `Task<IReadOnlyList<BookingDto>>` unwraps to `BookingDto` |
| T-18 | model roles | unit | proof-1 | R-17 | first | — | Entity declared for `Venue`; Request, Contract, Enumeration inferred; a custom `model_roles` changes them; an unknown rule kind is rejected |
| T-19 | exchanges | unit | proof-1 | R-18 | first | — | `BookingManager.Book` takes `BookingRequest`, returns `BookingDto`; the call to `PricingEngine.Price` carries no model; `BookingDto.exchanged` lists the operation |
| T-20 | model, entity and column links | unit | proof-1 | R-19 | first | — | `VenueDto` → `Venue` declared via `CreateMap`; `BookingDto` → `Booking` inferred with its overlap; `Venue.Capacity` → `capacity_total` declared, `Venue.Name` → `name` inferred; navigation properties have no column |
| T-21 | model pages, view and leak | unit | proof-1 | R-20 | first | — | `models/BookingDto.md` lists `Reference` with `[Required]`; the view JSON has a `models` list; a default equal to a configuration value raises exit 4 and writes nothing |
| T-22 | models that share a short name | unit | proof-1 | R-20 | first | — | two `ReceiptDto` types in different namespaces are both models, named and paged by their full names, each with its own properties and exchanges; a unique name stays short |

**Not covered (amendment):** mappings written by hand in methods, Mapster or source-generated
mappers (no model ↔ entity link beyond the name rule); Fluent `HasColumnName` (columns then match
by name or not at all); attributes whose arguments are built from constants elsewhere (their text
is recorded as written).

### Requirements (amendment)

### Requirement R-15: Models exchanged between components
The layer SHALL record as models the codebase types in component method signatures, the types reachable from them through properties, and the EF Core entities, and no other type.

#### Scenario: models exchanged between components
- WHEN the fixture is built
- THEN `BookingRequest`, `BookingDto`, `BookingLineDto`, `BookingStatus` and the entities are models, and `PriceCache` (used only inside an Engine) is not

### Requirement R-16: Models in detail
The layer SHALL record each model's properties with type, nullability, `required`, accessors, default and attributes with their arguments, positional record parameters as properties, enum members with values, and the XML summary.

#### Scenario: models in detail
- WHEN the fixture is built
- THEN `BookingDto.Reference` has `[Required]` and `[MaxLength(20)]`, `BookingRequest.Quantity` is a record parameter, and `BookingStatus.Cancelled` has value 9

### Requirement R-17: Model roles from the taxonomy
The skill SHALL classify models by the taxonomy's `model_roles`, `declared` for entity and base-type rules and `inferred` otherwise.

#### Scenario: model roles from the taxonomy
- WHEN the fixture is built with the default taxonomy
- THEN `Venue` is an Entity (declared), `BookingRequest` a Request and `BookingDto` a Contract (inferred)

### Requirement R-18: Exchanges
The layer SHALL record the models each operation and call takes and returns, and per model where it is exchanged.

#### Scenario: exchanges
- WHEN `BookingManager.Book` is read
- THEN it takes `BookingRequest` and returns `BookingDto`, and `BookingDto` lists `BookingManager.Book` as returning it

### Requirement R-19: Model, entity and column links
The layer SHALL link a model to an entity by an AutoMapper map (`declared`) or by name and property overlap (`inferred`), and an entity's properties to the table's columns (`declared` by `[Column]`, `inferred` by name).

#### Scenario: model, entity and column links
- WHEN the fixture is built with its `schema.json`
- THEN `VenueDto` → `Venue` is declared, `BookingDto` → `Booking` is inferred, and `Venue.Capacity` → `capacity_total` is declared

### Requirement R-20: Model pages and view
The skill SHALL write one page per model and show models in `view.html`, and the leak check SHALL cover them.

#### Scenario: model pages and view
- WHEN the fixture is written
- THEN `models/BookingDto.md` exists with its properties, the view data holds the models, and a default value equal to a configuration value writes nothing

<a id="outcome"></a>
## Outcome

Selected approach: a standard-library scanner and model builder with a JSON taxonomy, a shared
layer-aware index, per-component pages and a self-contained view, proved by fifteen tests on a C#
fixture and an invented sample joined to `harbour_events`.

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| O-8 | `[O-8 \| What is "done"?]` — answered: R-1 – R-14 | closed |
| ADRs | nine binding placeholders of Phase 03 | review round |
