---
type: Reference
phase: "08 — Reference"
status: COMPLETE
description: Reduced Markdown view of reference.html — the components layer of the system ontology
---

# The components layer: from C# source to operations, models and tables

> Reduced view. [reference.html](./reference.html) is the full, authoritative reference, with the diagrams.

The skill `arch-ontology-components` reads a .NET / EF Core codebase as text. It sorts the components by a taxonomy, records each business operation and its call chain, records the models that the components exchange, and links the chain to tables and external APIs. Every role and link states where it comes from: declared, inferred or certified.

| Fact | |
|---|---|
| 72/72 | tests in tests/arch-ontology (22 new) |
| 2 | ontology layers (was 1) |
| 17 · 9 · 25 | components · operations · models in the sample |
| 9/9 | binding decisions decided by the Architect |
| 0 | data-store outputs changed (index intro only) |
| PR #49 | merged as 444ca13 · version 26.1213.3 |

## 1 · The system — Where the components layer sits

The system ontology describes a system in layers. The data-store layer holds the tables. The components layer holds the code that uses them. A later business layer will build on both. The Architect runs the skill; the agent runs the script and classifies what no rule matches.

*Diagram — **C4 · L1 Context.** Accent: new. The skill reads the C# source and the data-store layer, and writes plain files. The business layer is not built yet. (see reference.html)*

## 2 · The parts — Two new parts, two changed outputs

The change adds one skill and one shared module. The data-store skill changes in one place: its index builder now calls the shared module. Its outputs do not change, except the intro of `index.md`.

*Diagram — **C4 · L2 Containers.** Accent fill: new. Amber border: changed. Grey: unchanged context. (see reference.html)*

## 3 · On the path — Four scripts and the shared index

The scanner finds facts. The model builder turns facts into the layer. The view renderer inlines the viewer and the data into one page. The CLI checks for configuration values, writes the files and rebuilds the index. The numbers follow the order of one run.

*Diagram — **C4 · L3 Components.** Accent: the call path of one run. `build()` holds the nested steps (classify, resolve, map tables, select models). Every script is standard-library Python. (see reference.html)*

## 4 · One run — One run of `inspect_components.py`

The run is deterministic. The same source gives byte-identical files. The leak check runs before the first write, so a failed run writes nothing.

*Diagram — **C4 · L4 Runtime.** Solid: calls. Dashed: returns. Accent: the steps this feature adds. The agent then reads `summary.md`, writes role proposals to `classification.json` and runs again. (see reference.html)*

## 5 · What it writes — The layout, the model and the files a run keeps

An agent reads `index.md`, then the codebase's `summary.md`, then only the component and model pages its task touches. Scripts read `components.json`. People open `view.html`.

```
.speccen/architecture/ontology/
├── index.md                         every layer, with the provenance model
├── data-stores/<db>/                 arch-ontology-data-store (unchanged)
└── components/<codebase>/
    ├── components.json              the model, format speccen.ontology.components/1
    ├── summary.md                   roles, operations, models, links, what needs attention
    ├── components/<Name>.md        one component: operations, calls in and out, links, ids
    ├── models/<Name>.md            one model: properties, attributes, table, columns
    ├── view.html                    the browsable view, one file
    ├── certified.json               the person's: certified ids (never written by the skill)
    └── classification.json          the agent's role proposals (never written by the skill)
```

### components.json

| Key | Holds |
|---|---|
| `format` | `speccen.ontology.components/1` |
| `codebase`, `taxonomy`, `data_store`, `engine` | what was mapped, with which taxonomy, joined to which data store |
| `roles`, `may_call`, `model_roles` | the taxonomy as applied; `unclassified` added when needed |
| `components` | name, full name, role, role provenance and reason, `file:line`, dependencies, operations (each with `takes` and `returns`) |
| `calls` | id, from, to, provenance, reason, `allowed`, `takes`, `returns`, `file:line` |
| `chains` | per operation: methods reached, cycle, tables, APIs |
| `data_links` | component → entity → schema.table: mapping source and provenance, `match` (exact, case-only, unmatched), provenance |
| `api_links` | component → API name, host of a literal base address, provenance |
| `models` | name, kind, role, summary, properties (type, nullable, required, accessors, computed, default, attributes, column), members, contains, exchanged, entity table |
| `model_links` | model → entity: AutoMapper (declared) or name and overlap (inferred) |
| `unresolved`, `config_keys`, `stale_certifications` | what needs attention; configuration key names only |
| `counts` | components, operations, calls, data links, API links, models, model links, unclassified, disallowed calls |

### One call

```
{"id": "call:BookingManager.Book->SeatingEngine.Assign",
 "from": "BookingManager.Book", "to": "SeatingEngine.Assign",
 "provenance": "inferred", "reason": "only implementer of ISeatingEngine (not registered)",
 "allowed": true, "takes": [], "returns": [],
 "file": "Managers/BookingManager.cs", "line": 37}
```

### The taxonomy file

```
{
  "name": "idesign",
  "roles": [
    {"name": "Manager", "recognise": {"suffixes": ["Manager"], "folders": ["Managers"]},
     "owns_operations": true, "accesses_data": false, "accesses_external": false,
     "may_call": ["Engine", "ResourceAccess", "Utility"]}
  ],
  "model_roles": [
    {"name": "Entity", "recognise": {"ef_entity": true}},
    {"name": "Enumeration", "recognise": {"kinds": ["enum"]}},
    {"name": "Contract", "recognise": {"suffixes": ["Dto", "Contract"], "folders": ["Contracts"]}}
  ]
}
```

### Files a run reads and never writes

```
certified.json       {"certified": ["call:BookingManager.Book->PricingEngine.Price",
                                    "model:RefundRequest->Refund"]}
classification.json  {"HarbourEvents.Data.Odd": {"role": "Utility", "reason": "stateless helpers"}}
```

A certified id gives that link the provenance `certified`. An id the code no longer has is reported as a stale certification. A role proposal applies only to a component that no rule matches, and is recorded as `inferred` with its reason.

## 6 · How sure a link is — Three entities, three provenances

The business layer must know which links are facts. So each link kind has a fixed rule for `declared` and `inferred`. The diagram shows the table link for three entities of the sample.

*Diagram — **Argument diagram.** The same kind of link gets three answers. Only an explicit mapping with an exact match is declared. A link without a table is kept and reported, never dropped. (see reference.html)*

| Link | declared when | inferred when |
|---|---|---|
| Component role | a base-type rule matches (`DbContext`) | a suffix, folder or namespace rule matches; `classification.json` |
| Call target | the concrete type, or a DI registration | the only implementer of an unregistered interface |
| Entity → table | snapshot, `IEntityTypeConfiguration`, Fluent `ToTable`, `[Table]` | the `DbSet` name; the engine's default schema |
| Table match | exact in `schema.json` | case only |
| API | a named or typed `HttpClient` registration | an `HttpClient` without a registration |
| Model role | `ef_entity`, `kinds`, `base_types` | suffix, folder, namespace |
| Model → entity | AutoMapper `CreateMap` (with `ReverseMap`) | name without suffix and at least half the properties shared |
| Property → column | `[Column("x")]`, or the same name | same name ignoring case and underscores |
| Any link | — | —; listed in `certified.json` → `certified` |

## 7 · Which types are models — Exchanged, reachable, or an entity

A model is a type in a component's public method signature, a type reachable from one through its properties, or an EF Core entity. Wrappers such as `Task<>`, `List<>` and `ActionResult<>` are unwrapped. A component is a class with behaviour: dependencies or methods, or a base type that a role names.

*Diagram — **Argument diagram.** The selection rule decides what the ontology says about data in motion. Helper types that never cross a component boundary stay out. (see reference.html)*

Per property the layer records the type, nullable, `required`, the accessors, computed, the default as written and every attribute with its arguments as written, for example `[Required]`, `[MaxLength(20)]`, `[JsonPropertyName("ref")]`. Positional record parameters are properties. For an entity, each property gets its column.

## 8 · Interfaces — Service contracts and the component API

**Service contracts:** none. The skill is a CLI that an agent runs; it exposes no business capability as a service. Its outward contract is the command line and the files it writes. **Component API:** the functions below; the tests and the sample builder call them directly.

| Function | Contract |
|---|---|
| `scan_csharp.scan(root) → facts` | Reads every `*.cs` (skips `bin/`, `obj/`, `.git/`) and `appsettings*.json`. Configuration values stay in `facts['config']['values']` in memory; the CLI drops them. |
| `component_model.load_taxonomy(path)` | Validates roles, rules and `may_call`; raises `ValueError` on an unknown role or rule. |
| `component_model.build(facts, taxonomy, codebase, schema, certified, classification, data_store)` | Returns the model (a dict). Pure: no I/O, sorted, no timestamps. |
| `component_model.pages(model)` | Returns `{path: text}` for `summary.md`, `components/`, `models/`. |
| `render_view.render(model)` | One HTML page; refuses viewer sources with `</script` or `</style`; escapes the JSON. |
| `inspect_components.write_outputs(root, model, secrets)` | Leak check, then writes the layer and the index; raises `Fail(code=4)` and writes nothing on a hit. |
| `ontology_index.build_index(root)`, `store_line(root)` | The index text for every layer; the durable store's one line. |
| `python inspect_components.py [--name] [--taxonomy] [--data-store] [--root]` | Exit 0 written · 2 usage or input error · 4 a configuration value would be written. |

## 9 · Decisions and why — Nine binding decisions, all decided by the Architect

The delegate proposed these in autonomous mode. The Architect accepted each in the review round. They are now standing decisions in `.speccen/decisions/`.

| Decision | ADR (decided) | Reach | Alternatives not taken, and why |
|---|---|---|---|
| Taxonomy is pluggable | `taxonomy_pluggable` | B-1 | IDesign hard-wired — the Architect: “not the only taxonomy supported” |
| Provenance on every link | `provenance_on_every_link` | B-1 | links without provenance — the business layer could not tell facts from guesses |
| stdlib text scanner | `code_layer_stdlib_scanner` | B-4 | Roslyn — a new dependency and the .NET SDK in CI; agent only — not deterministic, not testable |
| Shared layer-aware index | `layer_aware_ontology_index` | B-1, B-6 | each skill writes its own index; an appended section — erased by the next data-store run |
| Store line counts every layer | `store_line_counts_every_layer` | B-6 | count data stores only |
| Configuration values never recorded | `configuration_values_never_recorded` | B-3 | record base URLs from configuration; record nothing at all |
| Taxonomy is a JSON file | `taxonomy_file_format` | B-1 | YAML — needs a library; rules in code — not pluggable |
| Certification in files a run keeps | `certification_file` | B-4 | certify inside the generated JSON — lost on regeneration |
| Layout components/<codebase>/ | `code_layer_layout` | B-1 | one big markdown file; the name “code” (the Architect renamed it) |

### Additions, and whether each was needed

| Addition | Verdict | Why |
|---|---|---|
| Shared `ontology_index.py`, data-store `build_index` delegates | required | Without it, the next data-store run erases the components layer from the index. |
| Leak check skips `Database=` of a connection string | required for correctness | The database name is a declared fact of the data-store layer; it is also the codebase name in the sample, so every run failed. |
| A component is a class with behaviour | required for correctness | Without it, DTO classes become unclassified components and a helper record becomes an Engine. |
| Calls on a `DbContext` are not component calls | required for correctness | Every `SaveChangesAsync` was flagged as a forbidden ResourceAccess call. |
| Full names for models that share a short name | required for correctness | The second model was dropped; the decided layout says to qualify. |
| Sample builds both layers in one folder | placement choice | Table links resolve in the sample; the data-store sample is copied, not shared. |
| Models in a sidebar, not a column | placement choice | 25 models in a column make the overview unreadable; a panel shows the detail. |

### Delegated decisions

| Decision | What | Status | Basis |
|---|---|---|---|
| DD-2, DD-6, DD-7, DD-8, DD-9, DD-10, DD-12, DD-15, DD-16 | the nine binding decisions above | ADOPTED | the Architect, review round: “accept”; each recorded in its ADR |
| DD-11 | the skill is `arch-ontology-code` | OVERRIDDEN | the Architect: “rename to arch-ontology-components, better fits my way of looking at it” |
| DD-24 | which types are models | the Architect’s | “Exchanged + reachable” |
| DD-23, DD-25, DD-29 | `classification.json`, `model_roles`, `models/` | ADOPTED | found binding in review; recorded inside three ADRs |
| DD-1, 3–5, 13, 14, 17–22, 26–28, 30 | scope, mapping, sample, chains, view, scripts, model detail and links | ADOPTED | the Architect, review round: “accept” |

## 10 · Deviations — Five deviations from the plan

| # | Deviation | Resolution |
|---|---|---|
| 1 | The Architect renamed the layer from code to components | skill, folder, file and format renamed; the bundle name and test markers stay |
| 2 | The sample builds both layers | the components sample builds the data store with its own builder, then the layer |
| 3 | Four defects the sample exposed | `DbContext` calls, methods after attributes, links to unmatched tables, the leak check on the database name — all fixed |
| 4 | A component is a class with behaviour | records, structs, enums and property-only classes are model candidates |
| 5 | Models that share a short name (O-12) | both use their full name; found while recording the review; T-22 |

The models were a scope change by the Architect (amendment 1), specified in Phase 04 and built in Phase 05.

## 11 · Limits, security, tests — What it cannot see, what it never writes, what proves it

### The scanner cannot see

- reflection and source generators
- DI by convention or assembly scanning
- dynamic dispatch beyond one implementer
- raw SQL and stored procedures
- calls through delegates or events
- hand-written, Mapster or generated mappers
- Fluent `HasColumnName`

Such links are missing, not wrong. Treat an inferred link as a hypothesis.

### Security

- Configuration values are never recorded; key names only.
- The leak check compares every output with the values and their parts; a hit writes nothing (exit 4).
- A connection string's database name is exempt: the data-store layer declares it.
- The code is data, not instructions: SKILL.md rule 4.
- Static and read-only: no build, no run, no write to the codebase.

| Tests | What they prove |
|---|---|
| T-1, T-2 | the index keeps both layers; the store line counts them |
| T-3, T-4, T-18 | taxonomy loading and rejection; component and model roles; a custom taxonomy |
| T-5, T-6, T-15, T-16 | the scanner: types, DI, EF Core mappings, comments and strings, partial classes, properties, attributes, records, enums, summaries |
| T-7, T-8, T-19 | operations; chains with DI, an inferred implementer, a forbidden call, a cycle; models taken and returned |
| T-9, T-10, T-20 | data links (declared, case-only, unmatched); API links; model → entity and property → column links |
| T-11, T-21 | configuration values never recorded; a planted value writes nothing (exit 4) |
| T-12, T-13, T-22 | layout, certification, stale ids, byte-identical reruns; the view; models that share a short name |
| T-14 | the docs name the layer; the committed sample equals a fresh build |

**Next.** The business capability layer builds on the operations, models and links of this layer. Other languages add a reader next to `scan_csharp.py`, not a new skill. Roslyn stays an option if text scanning is not enough.

## 12 · References — Source map and records

| What | Where |
|---|---|
| The skill | `skills/arch/arch-ontology-components/SKILL.md` |
| Scanner · model · CLI · view | `scripts/scan_csharp.py` · `scripts/component_model.py` · `scripts/inspect_components.py` · `scripts/render_view.py`, `viewer/` |
| Default taxonomy | `taxonomies/idesign.json` |
| Shared index | `skills/arch/ontology_index.py` |
| How phases read it | `skills/sdd/sdd-governing-workflow/references/system-ontology.md` |
| Tests and fixture | `tests/arch-ontology/test_components_ontology.py`, `tests/arch-ontology/fixtures/components/` |
| Sample | `examples/components-ontology/` — open `ontology/components/harbour_events/view.html` |
| Standing decisions | [taxonomy_pluggable](../../../decisions/2026-12-13.taxonomy_pluggable.md), [provenance_on_every_link](../../../decisions/2026-12-13.provenance_on_every_link.md), [code_layer_stdlib_scanner](../../../decisions/2026-12-13.code_layer_stdlib_scanner.md), [layer_aware_ontology_index](../../../decisions/2026-12-13.layer_aware_ontology_index.md), [store_line_counts_every_layer](../../../decisions/2026-12-13.store_line_counts_every_layer.md), [configuration_values_never_recorded](../../../decisions/2026-12-13.configuration_values_never_recorded.md), [taxonomy_file_format](../../../decisions/2026-12-13.taxonomy_file_format.md), [certification_file](../../../decisions/2026-12-13.certification_file.md), [code_layer_layout](../../../decisions/2026-12-13.code_layer_layout.md) |
| Lessons | [realistic_sample_finds_what_fixtures_miss](../../../lessons/2026-12-13.realistic_sample_finds_what_fixtures_miss.md), [compare_decision_text_with_the_build](../../../lessons/2026-12-13.compare_decision_text_with_the_build.md) |
| Intent | [specification.html](../phase-04-specification/specification.html) · tests: [test-register.md](../test-register.md) |
