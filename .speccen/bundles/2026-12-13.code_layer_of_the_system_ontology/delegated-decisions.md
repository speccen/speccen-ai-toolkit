---
type: DelegatedDecisions
description: Decisions taken under delegation in autonomous mode — review, adopt or override
---

# code layer of the system ontology — Delegated Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — The request is a feature

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 11:32 UTC |
| **Question** | Is this a feature — a new skill? |
| **Interview question** | `01/1` |
| **Decision** | Feature. — decided under delegation (autonomous). |
| **Basis** | session-start answer "feature" |
| **Alternatives** | idea |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/13) |

<a id="dd-2"></a>
## DD-2 — The component taxonomy is pluggable

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 11:32 UTC |
| **Question** | Is the taxonomy pluggable, with IDesign as the default example and never hard-wired? |
| **Interview question** | `01/2` |
| **Decision** | Yes: a taxonomy is an input; IDesign (Manager, Engine, ResourceAccess) is the default example. — decided under delegation (autonomous). |
| **Basis** | log.md: "inspired by Löwy, but not the only taxonomy supported ofcourse, just mentioned as a line of thinking;" |
| **Alternatives** | IDesign hard-wired |
| **Materiality** | not material — the Architect's words decide it |
| **Reach** | binding (B-1 — later layers and skills must not assume one taxonomy) |
| **ADR** | [2026-12-13.taxonomy_pluggable](./adrs/2026-12-13.taxonomy_pluggable.md) (binding placeholder, written in Phase 03) |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/1) — ADR [2026-12-13.taxonomy_pluggable](./adrs/2026-12-13.taxonomy_pluggable.md), recorded on the same answer |

<a id="dd-3"></a>
## DD-3 — .NET and EF Core only, in this bundle

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 11:32 UTC |
| **Question** | Is .NET with EF Core the only stack in this bundle? |
| **Interview question** | `01/3` |
| **Decision** | Yes. — decided under delegation (autonomous). |
| **Basis** | log.md: "start with .NET and EF Core" |
| **Alternatives** | several stacks at once |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/14) |

<a id="dd-4"></a>
## DD-4 — The business layer is a later bundle

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 11:32 UTC |
| **Question** | Is the business capability layer out of this bundle? |
| **Interview question** | `01/4` |
| **Decision** | Yes. — decided under delegation (autonomous). |
| **Basis** | carried proposal ("the business layer follows as its own bundle"), answered "inferred and certified; start with .NET and EF Core" |
| **Alternatives** | both layers in one bundle |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/15) |

<a id="dd-5"></a>
## DD-5 — Read-only and static

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 11:32 UTC |
| **Question** | Is the skill read-only and static — it never builds or runs the target code? |
| **Interview question** | `01/5` |
| **Decision** | Yes. — decided under delegation (autonomous). |
| **Basis** | `arch-ontology-data-store` rule 4 "Read-only and metadata only"; governing Invariant 15 |
| **Alternatives** | build the solution to analyse it |
| **Materiality** | not material |
| **Reach** | local — follows an existing rule |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/16) |

<a id="dd-6"></a>
## DD-6 — Evidence and provenance on every link

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS |
| **When** | 2026-12-13 11:32 UTC |
| **Question** | Does every link carry `file:line` evidence and a provenance label `declared` / `inferred` / `certified`? |
| **Interview question** | `01/6` |
| **Decision** | Yes. — decided under delegation (autonomous). |
| **Basis** | carried proposal, answered "inferred and certified"; data-store rule 5 "Facts only" |
| **Alternatives** | links without provenance |
| **Materiality** | not material |
| **Reach** | binding (B-1 — the business layer and later layers keep the same provenance model) |
| **ADR** | [2026-12-13.provenance_on_every_link](./adrs/2026-12-13.provenance_on_every_link.md) (binding placeholder, written in Phase 03) |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/2) — ADR [2026-12-13.provenance_on_every_link](./adrs/2026-12-13.provenance_on_every_link.md), recorded on the same answer |

<a id="dd-7"></a>
## DD-7 — Extract with a stdlib scanner; the agent only classifies the rest

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 11:50 UTC |
| **Question** | How are C# facts extracted? |
| **Interview question** | `03/1` |
| **Decision** | A standard-library Python scanner reads the C# source as text (no build): namespaces, classes, interfaces, base types, constructor-injected dependencies, calls on injected fields, DI registrations, `DbContext`/`DbSet<T>`, `ToTable`/`[Table]`/model snapshot, `AddHttpClient`/`HttpClient`. Each fact it finds is `declared` with `file:line`. The agent classifies only what the scanner leaves unresolved, and records it as `inferred` with its reason. — decided under delegation (autonomous). |
| **Basis** | no new dependency (stop condition 3; data-store rule 7; CI has no .NET SDK — Phase 02 K-7); `arch-data-probe` already has the agent read code (Phase 02); tests must be deterministic and stdlib (Phase 02 test conventions) |
| **Alternatives** | Roslyn (needs the .NET SDK and a NuGet package — a new dependency); the agent alone (not deterministic, not testable) |
| **Materiality** | MATERIAL — unconfirmed (taken under `stops: proceed`) |
| **Reach** | binding (B-4 — a C# text scanner is a mechanism the codebase did not have) |
| **ADR** | [2026-12-13.code_layer_stdlib_scanner](./adrs/2026-12-13.code_layer_stdlib_scanner.md) |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/3) — ADR [2026-12-13.code_layer_stdlib_scanner](./adrs/2026-12-13.code_layer_stdlib_scanner.md), recorded on the same answer |

<a id="dd-8"></a>
## DD-8 — A layer-aware ontology index, built from every layer

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 11:50 UTC |
| **Question** | How does the ontology index list more than one layer, and who builds it? |
| **Interview question** | `03/2` |
| **Decision** | `build_index` moves to a shared module `skills/arch/ontology_index.py`, which both skills load by path. It lists every layer it finds — `data-stores/*/schema.json` and `code/*/code.json` — in fixed sections (Data stores, Code), and its intro says every link states its provenance (`declared` / `inferred` / `certified`) instead of "nothing here is inferred". — decided under delegation (autonomous). |
| **Basis** | Phase 02 evolution gap (indicator 2: `build_index` rebuilds the index with data stores only; `ontology_files.py:339`); DD-6 (provenance) |
| **Alternatives** | each skill writes its own index file; the code skill appends a section (erased by the next data-store run) |
| **Materiality** | MATERIAL — unconfirmed (taken under `stops: proceed`) |
| **Reach** | binding (B-1 — every later layer, the business layer included, registers through this module; B-6 — changes the data-store skill's index convention) |
| **ADR** | [2026-12-13.layer_aware_ontology_index](./adrs/2026-12-13.layer_aware_ontology_index.md) |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/4) — ADR [2026-12-13.layer_aware_ontology_index](./adrs/2026-12-13.layer_aware_ontology_index.md), recorded on the same answer |

<a id="dd-9"></a>
## DD-9 — The store's System ontology line counts every layer

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 11:50 UTC |
| **Question** | What does the durable store's System ontology line count? |
| **Interview question** | `03/3` |
| **Decision** | `- [System ontology](./architecture/ontology/index.md) — <N> data store(s), <M> codebase(s)`, omitting a part that is zero; `durable-store.md` is updated to match. — decided under delegation (autonomous). |
| **Basis** | Phase 02 (`durable-store.md:149–150` counts data stores only); DD-8 |
| **Alternatives** | keep counting data stores only |
| **Materiality** | not material |
| **Reach** | binding (B-6 — extends the durable-store navigation convention) |
| **ADR** | [2026-12-13.store_line_counts_every_layer](./adrs/2026-12-13.store_line_counts_every_layer.md) |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/5) — ADR [2026-12-13.store_line_counts_every_layer](./adrs/2026-12-13.store_line_counts_every_layer.md), recorded on the same answer |

<a id="dd-10"></a>
## DD-10 — Configuration values are never recorded

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 11:50 UTC |
| **Question** | What may the code layer record from configuration (`appsettings*.json`, user secrets, environment)? |
| **Interview question** | `03/4` |
| **Decision** | Key names only (for example `PaymentApi:BaseUrl`); never a value. A base address written as a literal in code is recorded as its scheme and host only. Every output file is checked, before anything is written, against the configuration values the scanner saw, like the data-store leak check. — decided under delegation (autonomous). |
| **Basis** | `.github/SECURITY.md` (secrets in scope); data-store rule 2 and the leak check (`inspect_datastore.py:679–684`) |
| **Alternatives** | record base URLs from configuration; record nothing about configuration |
| **Materiality** | MATERIAL — unconfirmed (taken under `stops: proceed`) |
| **Reach** | binding (B-3 — a data-safety rule for every later code reader) |
| **ADR** | [2026-12-13.configuration_values_never_recorded](./adrs/2026-12-13.configuration_values_never_recorded.md) |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/6) — ADR [2026-12-13.configuration_values_never_recorded](./adrs/2026-12-13.configuration_values_never_recorded.md), recorded on the same answer |

<a id="dd-11"></a>
## DD-11 — The skill is arch-ontology-code

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 11:50 UTC |
| **Question** | What is the new skill called? |
| **Interview question** | `03/11` |
| **Decision** | `arch-ontology-code` (`/speccen:arch-ontology-code`), in `skills/arch/arch-ontology-code/`. — decided under delegation (autonomous). |
| **Basis** | the `arch-ontology-*` family (Invariant 15 names it) |
| **Alternatives** | `arch-ontology-dotnet` (too narrow once other stacks come) |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | OVERRIDDEN BY ARCHITECT |

<a id="dd-12"></a>
| **Architect** | Architect, 2026-12-13 12:51: "rename to arch-ontology-components, better fits my way of looking at it" — skill `arch-ontology-components`; scripts `inspect_components.py`, `component_model.py` |


## DD-12 — The taxonomy is a JSON file; IDesign ships as the default

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 11:50 UTC |
| **Question** | What is the taxonomy file's format, and how is a component recognised? |
| **Interview question** | `03/5` |
| **Decision** | A JSON file: `name`, and `roles[]` each with `name`, `recognise` (any of: class-name suffixes, namespace segments, folder names, base types or interfaces), `owns_operations`, `accesses_data`, `accesses_external`, and `may_call` (role names). Rules are tried in file order; the first match wins; no match is role `unclassified`. `taxonomies/idesign.json` (Client, Manager, Engine, ResourceAccess, Utility) is the default; the person may pass another file. — decided under delegation (autonomous). |
| **Basis** | DD-2 (pluggable); DD-7 (the scanner applies it); stdlib JSON (no YAML library) |
| **Alternatives** | YAML (needs a library); rules in code (not pluggable) |
| **Materiality** | MATERIAL — unconfirmed (taken under `stops: proceed`) |
| **Reach** | binding (B-1 — every taxonomy, and the business layer, use this format) |
| **ADR** | [2026-12-13.taxonomy_file_format](./adrs/2026-12-13.taxonomy_file_format.md) |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/7) — ADR [2026-12-13.taxonomy_file_format](./adrs/2026-12-13.taxonomy_file_format.md), recorded on the same answer |

<a id="dd-13"></a>
## DD-13 — Entity → table from EF Core's own mapping; convention is inferred

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 11:50 UTC |
| **Question** | How are entities mapped to tables and joined to `schema.json`? |
| **Interview question** | `03/6` |
| **Decision** | Explicit mapping is `declared`: the model snapshot's `ToTable`, then Fluent `ToTable` (incl. `IEntityTypeConfiguration<T>`), then `[Table]`; schema from the call, else `HasDefaultSchema`, else the data store's default (`dbo`/`public`). With no explicit mapping, the `DbSet` property name is the table, `inferred`. The join to `schema.json` is exact on schema and table; a case-insensitive match is `inferred`; no match is reported as unmatched. — decided under delegation (autonomous). |
| **Basis** | EF Core mapping precedence; Phase 02 Data Model; `schema_json_stays_source` (join to `schema.json`) |
| **Alternatives** | join on names alone |
| **Materiality** | not material |
| **Reach** | local — follows EF Core's rules |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/17) |

<a id="dd-14"></a>
## DD-14 — External APIs from HttpClient registrations and use

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 11:50 UTC |
| **Question** | How are external API calls recognised? |
| **Interview question** | `03/7` |
| **Decision** | `AddHttpClient<T>()` / `AddHttpClient("name")` registrations and `HttpClient` / `IHttpClientFactory` use in a component are `declared` external access; the API is named by the typed client or the client name, plus the host when a literal base address exists (DD-10). Other SDK clients (for example `BlobServiceClient`) are `inferred` only when the taxonomy role says `accesses_external`. — decided under delegation (autonomous). |
| **Basis** | DD-7, DD-10; Phase 02 Data Model (DI and `HttpClient` facts) |
| **Alternatives** | any `new HttpClient()` only |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/18) |

<a id="dd-15"></a>
## DD-15 — Certification lives in certified.json, which a regeneration keeps

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 11:50 UTC |
| **Question** | How does the Architect certify a link, and how does it survive a regeneration? |
| **Interview question** | `03/8` |
| **Decision** | Each link has a stable id (`<kind>:<from>-><to>`). The Architect lists certified ids in `certified.json` next to `code.json`; the skill never writes that file, re-applies it on every run (the link's provenance becomes `certified`), and reports certified ids that no longer exist as stale. — decided under delegation (autonomous). |
| **Basis** | DD-6; data-store rule 6 (generated files are never edited by hand) |
| **Alternatives** | certify inside `code.json` (lost on regeneration) |
| **Materiality** | not material |
| **Reach** | binding (B-4 — a person-owned file inside the generated ontology is new; the business layer will certify the same way) |
| **ADR** | [2026-12-13.certification_file](./adrs/2026-12-13.certification_file.md) |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/8) — ADR [2026-12-13.certification_file](./adrs/2026-12-13.certification_file.md), recorded on the same answer |

<a id="dd-16"></a>
## DD-16 — Layout: `ontology/code/<codebase>/`

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 11:50 UTC |
| **Question** | Where and in which files is the code layer written? |
| **Interview question** | `03/9` |
| **Decision** | `.speccen/architecture/ontology/code/<codebase_snake_case>/`: `code.json` (source of truth, format `speccen.ontology.code/1`), `summary.md` (roles, operations, unmatched links), `components/<Name>.md` (one page per component: role, operations, calls in and out, data and API links with provenance and `file:line`), `view.html`, and the person's optional `certified.json`. — decided under delegation (autonomous). |
| **Basis** | the data-store layout (Phase 02); DD-8; DD-11 |
| **Alternatives** | one big markdown file |
| **Materiality** | MATERIAL — unconfirmed (taken under `stops: proceed`) |
| **Reach** | binding (B-1 — the business layer reads `code.json` and the component pages) |
| **ADR** | [2026-12-13.code_layer_layout](./adrs/2026-12-13.code_layer_layout.md) |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/9) — ADR [2026-12-13.code_layer_layout](./adrs/2026-12-13.code_layer_layout.md), recorded on the same answer |

<a id="dd-17"></a>
| **Architect** | Architect, 2026-12-13 12:51: "rename to arch-ontology-components, better fits my way of looking at it" — layer folder `ontology/components/<codebase>/`, `components.json` (format `speccen.ontology.components/1`); the rest unchanged |


## DD-17 — An invented .NET sample joined to the harbour_events data store

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 11:50 UTC |
| **Question** | What sample codebase do the tests use? |
| **Interview question** | `03/10` |
| **Decision** | An invented C# solution under `examples/code-ontology/` (source files only, never built), laid out by IDesign, with a `DbContext`, configurations and a model snapshot that map to the `harbour_events` sample tables, one typed `HttpClient`, and deliberate edge cases (an unclassified class, an unmatched table, a convention-only entity). `make_sample.py` writes its ontology; a test checks it is current. — decided under delegation (autonomous). |
| **Basis** | Phase 02 test conventions (the `harbour_events` sample and its test); lesson `2026-12-13.scenario_example_values_come_from_the_fixture` |
| **Alternatives** | a real open-source solution (licence, size) |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/19) |

<a id="dd-18"></a>
## DD-18 — Call chains through injected dependencies

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 11:50 UTC |
| **Question** | How is an operation's call chain built? |
| **Interview question** | `03/12` |
| **Decision** | From each operation, follow calls on injected fields; an interface resolves to its implementation through a DI registration (`declared`) or, without one, the single class implementing it (`inferred`). A call the taxonomy's `may_call` does not allow is kept and flagged. Cycles stop at the first repeat. — decided under delegation (autonomous). |
| **Basis** | DD-7, DD-12 |
| **Alternatives** | only direct calls |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/20) |

<a id="dd-19"></a>
## DD-19 — A self-contained view.html, like the data-store view

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW |
| **When** | 2026-12-13 11:50 UTC |
| **Question** | What does the browsable view of the code layer show, and how is it built? |
| **Interview question** | `03/13` |
| **Decision** | One self-contained `view.html` per codebase, built like the data-store view (a modular `viewer/` folder inlined with the data, data set as text only): columns by taxonomy role, then tables and external APIs; click an operation to trace its chain down to tables and APIs; line style by provenance (declared solid, inferred dashed, certified marked); search; tables link to the data store's `view.html#t=<schema>.<table>` when it exists. — decided under delegation (autonomous). |
| **Basis** | log.md: "this ontology should also be vieuwable, just like the data store ontology view is"; Phase 02 (`render_view.py` pattern) |
| **Alternatives** | reuse the data-store viewer as is (it draws tables, not call chains) |
| **Materiality** | not material |
| **Reach** | local |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/21) |

<a id="dd-20"></a>
## DD-20 — The shared index module's place

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION |
| **When** | 2026-12-13 12:05 UTC |
| **Question** | Where does the shared index module live, and how is it loaded? |
| **Interview question** | `04/1` |
| **Decision** | `skills/arch/ontology_index.py`, loaded by an explicit relative path from both skills. — decided under delegation (autonomous). |
| **Basis** | DD-8; Phase 03 noticed-2 (`load_sibling` loads only from the script's own folder) |
| **Alternatives** | a copy in each skill |
| **Materiality** | not material |
| **Reach** | local — places a Phase 03 decision |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/22) |


<a id="dd-21"></a>
## DD-21 — Three scripts, like the data-store skill

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION |
| **When** | 2026-12-13 12:05 UTC |
| **Question** | How are the new skill's scripts split? |
| **Interview question** | `04/2` |
| **Decision** | `scan_csharp.py` (facts), `code_model.py` (model and pages), `inspect_code.py` (CLI and writing), `render_view.py` (view). — decided under delegation (autonomous). |
| **Basis** | the data-store split (Phase 02) |
| **Alternatives** | one script |
| **Materiality** | not material |
| **Reach** | local — places a Phase 03 decision |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/23) |


<a id="dd-22"></a>
## DD-22 — A small fixture for edges, the sample end to end

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION |
| **When** | 2026-12-13 12:05 UTC |
| **Question** | Which C# sources do the tests use? |
| **Interview question** | `04/3` |
| **Decision** | `tests/arch-ontology/fixtures/code/` for edge cases; `examples/code-ontology/` for the end-to-end and "sample is current" checks. — decided under delegation (autonomous). |
| **Basis** | DD-17; Phase 02 test conventions |
| **Alternatives** | the sample only |
| **Materiality** | not material |
| **Reach** | local — places a Phase 03 decision |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/24) |


<a id="dd-23"></a>
## DD-23 — The agent's classifications go into classification.json

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION |
| **When** | 2026-12-13 12:05 UTC |
| **Question** | Where does the agent record its classification of unresolved components? |
| **Interview question** | `04/4` |
| **Decision** | `classification.json` next to `code.json`: one role and a reason per type; the next run applies it as `inferred`. — decided under delegation (autonomous). |
| **Basis** | DD-7; DD-6 |
| **Alternatives** | edit `code.json` (lost on regeneration) |
| **Materiality** | not material |
| **Reach** | binding (B-4) — found in the review round (06/10) |
| **ADR** | [2026-12-13.certification_file](./adrs/2026-12-13.certification_file.md) |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/10) — recorded into ADR [2026-12-13.certification_file](./adrs/2026-12-13.certification_file.md) |

<a id="dd-24"></a>
## DD-24 — Which types are models

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION (amendment 1) |
| **When** | 2026-12-13 13:05 UTC |
| **Question** | Which types does the layer record as models? |
| **Decision** | Every codebase type in a component's public method signature (parameters and return type, with `Task<>`, `ValueTask<>`, `IEnumerable<>`, `List<>`, `ActionResult<>`, arrays and `?` unwrapped), every type reachable from those through properties, and every EF Core entity. Components, interfaces, `DbContext`s, configurations and migrations are never models. — decided under delegation (autonomous) and by the Architect. |
| **Basis** | Architect 13:05: "Exchanged + reachable" |
| **Alternatives** | only signature types; every class |
| **Materiality** | not material |
| **Reach** | local — within the components layer's format (DD-16's binding placeholder covers the layout) |
| **ADR** | none — local |
| **Status** | ARCHITECT-DECIDED |


<a id="dd-25"></a>
## DD-25 — Model roles in the taxonomy file

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION (amendment 1) |
| **When** | 2026-12-13 13:05 UTC |
| **Question** | How are models classified? |
| **Decision** | An optional `model_roles` list in the taxonomy file, same rule kinds as component roles plus `ef_entity` and `kinds`; first match wins; `ef_entity` and `base_types` are `declared`, the rest `inferred`. Default (IDesign file): Entity, Request, Response, Contract, Enumeration. — decided under delegation (autonomous). |
| **Basis** | DD-2, DD-12 (one pluggable file); IDesign names no model roles, so the default uses neutral names |
| **Alternatives** | a fixed list in code |
| **Materiality** | not material |
| **Reach** | binding (B-1) — found in the review round (06/11) |
| **ADR** | [2026-12-13.taxonomy_file_format](./adrs/2026-12-13.taxonomy_file_format.md) |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/11) — recorded into ADR [2026-12-13.taxonomy_file_format](./adrs/2026-12-13.taxonomy_file_format.md) |


<a id="dd-26"></a>
## DD-26 — What a model records

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION (amendment 1) |
| **When** | 2026-12-13 13:05 UTC |
| **Question** | What is recorded per model and property? |
| **Decision** | Model: name, namespace, kind, base types, generic parameters, XML `<summary>`, `file:line`. Property: name, type, nullable, `required`, accessors (`get`/`set`/`init`), computed (`=>`), default initializer text, attributes with their argument text, `file:line`; positional record parameters are properties. Enum: members and explicit values. All `declared`. — decided under delegation (autonomous) and by the Architect. |
| **Basis** | Architect 13:05: "with the models' properties, attributes, ... in detail" |
| **Alternatives** | names and types only |
| **Materiality** | not material |
| **Reach** | local — within the components layer's format (DD-16's binding placeholder covers the layout) |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/25) |


<a id="dd-27"></a>
## DD-27 — Model ↔ entity and property ↔ column links

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION (amendment 1) |
| **When** | 2026-12-13 13:05 UTC |
| **Question** | How are models linked to entities and columns? |
| **Decision** | AutoMapper `CreateMap<A, B>()` between a model and an entity → `declared` (with `ReverseMap`). Else a model whose name without a suffix (`Dto`, `Request`, `Response`, `Model`, `Contract`, `ViewModel`, `Command`, `Result`) equals an entity's and shares at least half its property names → `inferred`, with the overlap as reason. Entity property → column: `[Column("x")]` → `declared`; a name equal after removing case and underscores → `inferred`; navigation properties are not columns. — decided under delegation (autonomous). |
| **Basis** | DD-6, DD-13 |
| **Alternatives** | no model ↔ entity link |
| **Materiality** | not material |
| **Reach** | local — within the components layer's format (DD-16's binding placeholder covers the layout) |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/26) |


<a id="dd-28"></a>
## DD-28 — Exchanges on operations and calls

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION (amendment 1) |
| **When** | 2026-12-13 13:05 UTC |
| **Question** | How is "exchanged between components" recorded? |
| **Decision** | Each operation and call lists the models it takes and returns (from the target method's signature); each model lists where it is taken and returned. — decided under delegation (autonomous). |
| **Basis** | DD-18 (chains via DI) |
| **Alternatives** | a separate exchange list |
| **Materiality** | not material |
| **Reach** | local — within the components layer's format (DD-16's binding placeholder covers the layout) |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/27) |


<a id="dd-29"></a>
## DD-29 — Model pages and counts

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION (amendment 1) |
| **When** | 2026-12-13 13:05 UTC |
| **Question** | Where are models written? |
| **Decision** | `models/<Name>.md` (namespace-qualified when two models share a name) next to `components/`; `models` and `model_links` in `components.json`; a Models section in `summary.md`; a Models count in the ontology index. — decided under delegation (autonomous). |
| **Basis** | DD-16 |
| **Alternatives** | models inside component pages |
| **Materiality** | not material |
| **Reach** | binding (B-1) — found in the review round (06/12) |
| **ADR** | [2026-12-13.code_layer_layout](./adrs/2026-12-13.code_layer_layout.md) |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/12) — recorded into ADR [2026-12-13.code_layer_layout](./adrs/2026-12-13.code_layer_layout.md) |


<a id="dd-30"></a>
## DD-30 — Models in the view

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION (amendment 1) |
| **When** | 2026-12-13 13:05 UTC |
| **Question** | How does `view.html` show models? |
| **Decision** | No extra column: a Models group in the sidebar; a model's details panel (properties with attributes, entity and table, where exchanged) and the components that exchange it highlighted; an operation's panel lists the models it takes and returns. — decided under delegation (autonomous). |
| **Basis** | DD-19 (readable on large codebases) |
| **Alternatives** | a model column |
| **Materiality** | not material |
| **Reach** | local — within the components layer's format (DD-16's binding placeholder covers the layout) |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, review round 2026-12-13: "accept" (06/28) |

