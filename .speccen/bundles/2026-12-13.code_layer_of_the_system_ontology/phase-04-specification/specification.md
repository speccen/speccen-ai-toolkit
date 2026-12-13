---
type: Specification
phase: "04 — Specification"
status: COMPLETE
description: Reduced Markdown view of specification.html — the code layer's intent, decisions, plan, requirements and tests
---

# Code layer of the system ontology — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md) · [HTML view](./specification.html)

---

Intent specification. A new skill, `arch-ontology-code`, maps a .NET codebase that uses EF Core. It sorts the components by a taxonomy, records each business operation and its call chain, and links the chain to tables and external APIs. Each link shows its source: declared, inferred or certified. A browsable page shows the map.

## Decisions

| Decision | What | Alternative not taken, and why | Status |
|---|---|---|---|
| DD-2 | The taxonomy is pluggable; IDesign is the default example | IDesign hard-wired — the Architect: not the only taxonomy | binding — ADR PENDING |
| DD-6 | Every link has file:line and declared / inferred / certified | links without provenance | binding — ADR PENDING |
| DD-7 | A stdlib scanner reads facts; the agent classifies the rest | Roslyn — a new dependency; agent only — not testable | binding — ADR PENDING; MATERIAL — unconfirmed |
| DD-8 | A shared, layer-aware ontology index | a section the next data-store run erases | binding — ADR PENDING; MATERIAL — unconfirmed |
| DD-10 | Configuration key names only, never values; leak check | record base URLs from configuration | binding — ADR PENDING; MATERIAL — unconfirmed |
| DD-12 | A JSON taxonomy file; first matching rule wins | YAML — needs a library | binding — ADR PENDING; MATERIAL — unconfirmed |
| DD-13 | EF Core mapping; convention-only is inferred | join on names alone | DELEGATED |
| DD-15 | certified.json, owned by the architect, kept across runs | certify inside code.json — lost on regeneration | binding — ADR PENDING |
| DD-16 | ontology/code/`<codebase>`/ with component pages | one big file | binding — ADR PENDING; MATERIAL — unconfirmed |
| DD-19 | A self-contained view.html, like the data-store view | reuse the table viewer — it draws no call chains | DELEGATED |

## How it is built

| Phase | Title | What it does |
|---|---|---|
| 1 | Seams, fixture and failing tests | C# fixture and sample sources; seams; T-1 – T-15 red. |
| 2 | Shared ontology index | ontology_index.py; the data-store skill delegates to it. |
| 3 | Scanner and taxonomy | scan_csharp.py; load and apply the taxonomy; idesign.json. |
| 4 | Model, provenance and pages | operations, chains, data and API links, certification; code.json, summary, component pages; leak check. |
| 5 | The view | viewer/ and render_view.py → view.html. |
| 6 | Skill, documents and sample | SKILL.md; governing docs; CI; examples/code-ontology. |
| 7 | Validation | suite, node --check, register, headless render. |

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

## Tests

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

## Not covered

- The scanner is tested on the fixture and the sample only; real solutions with code generators, reflection-based DI or unusual syntax may yield missing or `inferred` links.
- The agent's classification step (SKILL.md Step 3) is a procedure, not code; no test runs an agent.
- The view's interaction (click, trace) is not driven in a browser by the tests; a headless render checks it draws.
- Stacks other than C# / EF Core.
