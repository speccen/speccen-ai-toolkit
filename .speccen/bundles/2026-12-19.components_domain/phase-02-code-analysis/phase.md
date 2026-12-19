---
type: Phase
phase: "02 — Code Analysis"
status: COMPLETE
description: How the ontology skills read C#, what they record about state today, where a domain skill and a shared rule model would attach, and which readers must learn about them
---

<a id="phase-top"></a>
# Components domain — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| none — `.speccen/extensions/code-analysis/` does not exist | — | — |

<a id="code-analysis"></a>
## Code Analysis

### Durable store and system ontology read

- **Standing decisions that bind this feature** (`.speccen/decisions/`):
  - `2026-12-13.code_layer_stdlib_scanner`: C# facts come from a standard-library text scanner, the agent classifies only the rest, and there is no Roslyn.
  - `2026-12-13.certification_file`: stable ids; `certified.json` belongs to the person and `classification.json` holds the agent's proposals; the skill never writes either file.
  - `2026-12-13.provenance_on_every_link`: "Later layers keep the same model."
  - `2026-12-13.layer_aware_ontology_index`: one `ontology_index.py` builds the index for every layer.
  - `2026-12-13.taxonomy_pluggable`: no skill hard-wires IDesign role names.
  - `2026-12-13.configuration_values_never_recorded`.
  - `2026-12-14.format_changes_stay_additive` and `2026-12-13.additive_components_format`.
  - `2026-12-16.chain_for_every_contract_method` and `2026-12-16.method_chains_key`.

  Each of these is a fence for Phase 03.
- **Lessons:**
  - `2026-12-13.realistic_sample_finds_what_fixtures_miss`: build a realistic sample with the skill's own code early.
  - `2026-12-14.viewer_or_taxonomy_change_makes_the_sample_stale`: a test checks that the committed sample output is current.
  - `2026-12-13.check_a_generated_sample_for_empty_collections`.
- **System ontology of this repository:** none. `.speccen/architecture/ontology/` does not exist here. The worked examples live under `examples/data-store-ontology/ontology/` and `examples/components-ontology/ontology/` (codebase and data store `harbour_events`), and they serve as the evidence.

### Architecture Overview

`skills/arch/` holds three skills and one shared module. The plugin manifest loads them by folder:
`.claude-plugin/plugin.json:28` → `"./skills/arch/"`. A new folder under `skills/arch/` therefore
becomes a skill without a manifest change.

```
skills/arch/
├── ontology_index.py                 shared: builds ontology/index.md from every layer (140 lines)
├── arch-ontology-data-store/         catalog → data-stores/<db>/ (schema.json, ossie.json, pages, view)
├── arch-ontology-components/         C# text → components/<codebase>/ (components.json, pages, view)
│   ├── SKILL.md                      271 lines
│   ├── scripts/scan_csharp.py        659 lines — the text scanner (facts)
│   ├── scripts/component_model.py    874 lines — facts + taxonomy + schema.json → model, pages
│   ├── scripts/inspect_components.py 185 lines — entry point, leak check, writing
│   ├── scripts/render_view.py         70 lines — inlines viewer/ into view.html
│   ├── taxonomies/idesign.json
│   └── viewer/                       app.js, core.js, draw.js, layout.js, minimap.js, model.js, …
└── arch-data-probe/                  ontology → hypotheses → aggregate-only queries
```

- **Position:** the components layer is the middle layer. It joins its data links to the data
  store through `data-stores/<name>/schema.json`
  (`skills/arch/arch-ontology-components/scripts/inspect_components.py`, `--data-store`), and
  every layer rewrites `index.md` through `ontology_index.build_index`
  (`inspect_components.py`, `write_layer`).
- **Layers known to the index:** exactly two, hard-coded. `ontology_index.py:17-18`
  (`DATA_STORE_FORMAT`, `COMPONENTS_FORMAT`), `_data_store_section` and `_components_section`;
  `store_line` counts only `data-stores/*/schema.json` and `components/*/components.json`.
  A third layer needs a new format constant, a section and a count there.
- **Lifecycle:** the person invokes a skill, which runs a script. The script reads its input
  (source text or catalog) plus the person's `certified.json` and `classification.json`,
  builds a model, writes every file, and rewrites the index. Nothing runs in the background,
  and no workflow phase writes the ontology (Invariant 15).

### Behavioural Analysis

The component closest to the new skill is the components pipeline. The domain skill will read
its output and the same source.

**Primary execution flow** of `inspect_components.py main()`:

```
        ┌───────────────────────────────────────────┐
        │ inspect_components.py <source> [--name …]  │
        └─────────────────────┬─────────────────────┘
                              ▼
                   ┌─────────────────────┐
                   │ exactly 1 positional │──no──► usage, exit 2
                   │ argument?            │
                   └──────────┬──────────┘
                           yes│
                              ▼
                   ┌─────────────────────┐
                   │ source is a folder? │──no──► Fail, exit 2
                   └──────────┬──────────┘
                           yes│
                              ▼
                   ┌─────────────────────┐
                   │ load_taxonomy(...)  │──error──► Fail "taxonomy:", exit 2
                   └──────────┬──────────┘
                              ▼
                   ┌──────────────────────────────┐
                   │ --data-store given?           │
                   └───┬───────────────────────┬──┘
                    yes│                       │no
                       ▼                       ▼
         ┌──────────────────────┐   ┌──────────────────────────┐
         │ read its schema.json │   │ exactly one data store?  │
         │ missing → exit 2     │   │ yes → use it; no → none  │
         └──────────┬───────────┘   └────────────┬─────────────┘
                    └──────────────┬─────────────┘
                                   ▼
                   ┌──────────────────────────────┐
                   │ read certified.json,          │──bad JSON──► exit 2
                   │ classification.json (optional)│
                   └──────────────┬───────────────┘
                                  ▼
                   ┌──────────────────────────────┐
                   │ scan_csharp.scan(source)      │
                   │ any C# types?                 │──no──► Fail, exit 2
                   └──────────────┬───────────────┘
                               yes│
                                  ▼
                   ┌──────────────────────────────┐
                   │ component_model.build(...)    │
                   └──────────────┬───────────────┘
                                  ▼
                   ┌──────────────────────────────┐
                   │ render json + pages + view;   │
                   │ any output holds a config     │──yes──► Fail, exit 4 (nothing written)
                   │ value fragment?               │
                   └──────────────┬───────────────┘
                                no│
                                  ▼
                   ┌──────────────────────────────┐
                   │ delete stale pages; write     │
                   │ files; rebuild index.md       │
                   └──────────────┬───────────────┘
                                  ▼
                   ┌──────────────────────────────┐
                   │ print counts, files, store    │
                   │ line; exit 0                  │
                   └──────────────────────────────┘
```

Every branch matches a conditional in `inspect_components.py`'s `main` and `write_layer`.

**What the scanner reads from a method body today**
(`skills/arch/arch-ontology-components/scripts/scan_csharp.py`):

- `mask(text)` (`:60`) produces two copies of every file with the same offsets: one with
  comments blanked (`code`), and one with comments and literal contents blanked (`structure`).
  `match_brace`, `match_paren` and `depth_map` (`:124-158`) find bodies.
- `_members` (`:277`) finds every method at depth 1 with its body `span`. `scan()` uses the span
  only to collect **calls** (`_calls`, `:453`, receiver + member + line), and then **drops
  it**: `span = meth.pop("span")` in the loop near the end of `scan()`.
- So the facts contain **no assignments, no conditions, no `throw`, no `switch`, and no
  return values**: nothing about state. A status write such as
  `booking!.StatusCode = "cancelled";`
  (`examples/components-ontology/src/Access/BookingAccess.cs:38`) is invisible to the
  components layer.
- **EF Core configuration read today** (`_ef`, `:496`): only `HasDefaultSchema`, `ToTable`
  (fluent, configuration class, snapshot) and `[Table]`. Not read: `HasQueryFilter`,
  `IsRequired`, `HasMaxLength`, `HasCheckConstraint`/`ToTable(t => t.HasCheckConstraint…)`,
  `HasDefaultValue(Sql)`, `HasComputedColumnSql`, `HasConversion`, `IsConcurrencyToken`/
  `IsRowVersion`, `ValueGeneratedOn…`, `HasColumnName` (the last is named as a gap in
  `SKILL.md` → What it cannot see).
- **Not read either:** `SaveChanges`/`SaveChangesAsync` overrides, `ISaveChangesInterceptor`/
  `SaveChangesInterceptor`, domain events (`INotification`/`INotificationHandler<T>` or
  hand-written ones), and property setters with logic. Searching `skills/arch` for these names
  finds one line: `component_model.py:388`, where a trailing comment on a `continue` statement explains that `SaveChanges`,
  `Database` and `Set<T>()` calls on the context are skipped as component calls. No code
  detects any of these constructs.
- **What is recorded per property**: type, nullable, `required`, accessors, computed, default
  initializer, attributes with their argument text (`_properties`, `:392`). `[Required]` and
  `[MaxLength]` already arrive as attribute facts.

### Data Model

**`components.json`** (format `speccen.ontology.components/1`). Its top-level keys, from the
sample:

```
format, codebase, source, taxonomy, taxonomy_description, data_store, engine, roles, may_call,
role_styles, counts, model_roles, components, models, model_links, calls, chains, method_chains,
data_links, api_links, unresolved, config_keys, stale_certifications
```

- `source` is the source folder's **name** only (`"src"` in the sample), not a path. A second
  skill cannot find the source from `components.json` alone.
- There is **no timestamp** anywhere, by design: `SKILL.md` rule 7, "No file has a timestamp,
  so unchanged code gives identical files".
- `models[]` holds every entity with its properties (attributes, defaults), its enum members
  and its table and columns. `method_chains` is keyed `<Component>.<Method>`, and each entry
  lists the methods reached plus the tables and APIs at the end.
- Ids are stable strings (`call:`, `data:`, `api:`, `model:`, `role:`), which is the pattern
  for rule ids.

**`schema.json`** (format `speccen.ontology.data-store/1`, `SKILL.md` → What the script records)
already holds the database side of state rules:

- per column: default, identity, computed expression;
- check constraints (name, expression, enforced);
- unique constraints;
- indexes with a **filter**;
- foreign keys with their actions.

Triggers are **not** recorded, and table data is never read.

**How state looks in the realistic sample** (`examples/components-ontology/src`, 24 `.cs` files):

| Fact | Where |
|---|---|
| State is a **string code** on the entity, not an enum | `Data/Entities.cs:12` `Booking.StatusCode`; `:25` `Event.StatusCode` |
| The **state set is data**: lookup tables referenced by a foreign key | `examples/data-store-ontology/make_sample.py:101` `events.event.status_code → events.event_status(code)`; `:125` `booking.booking.status_code → booking.booking_status(code)` |
| A transition is a **literal written in ResourceAccess** | `Access/BookingAccess.cs:38` `booking!.StatusCode = "cancelled";` |
| The **value is decided in a Manager** and passed down as an argument | `Managers/EventManager.cs:26` `Publish(long eventId) => _events.SetStatus(eventId, "published")` → `Access/EventAccess.cs:33` `ev!.StatusCode = status;` |
| A **visibility rule lives in an index filter** | `make_sample.py:103` `event_upcoming_idx … filter ((status_code)::text = 'published'::text)` |
| The **contract uses an enum** that the entity does not | `Contracts/BookingContracts.cs:20` `BookingStatus Status … = BookingStatus.Pending`; `:39` `enum BookingStatus` |

**Cardinalities:**
- Sample: 17 components, 9 operations, 29 calls, 25 models, 15 data links, 2 entities with a
  state code, 2 lookup tables, 3 status writes.
- Fixture `tests/arch-ontology/fixtures/components/src`: 1 enum `BookingStatus`
  (`Contracts/BookingContracts.cs:36`), no state writes, no filters, no interceptors.

### Coding Patterns & Style

- **Script per skill, standard library only, no install**, and `python3 -I` in CI
  (`.github/workflows/arch-ontology.yml`). Modules load each other by path with
  `importlib.util.spec_from_file_location` (`inspect_components.py` `_load`), including the
  shared `../ontology_index.py`.
- **Facts vs. classification:** the scanner emits only what a pattern states with certainty
  (`scan_csharp.py` docstring: "a fact it reports is `declared` at its `file:line`"). Rules and
  conventions in `component_model.py` add `inferred` facts with a reason, and the agent adds
  `inferred` proposals through `classification.json`.
- **Deterministic output:** sorted inputs, no timestamps. Stale pages are deleted on rewrite
  (`write_layer`).
- **Leak check before writing:** every output is checked for configuration-value fragments,
  and the run exits 4 with nothing written.
- **Error handling:** a `Fail(message, code)` exception with exit codes 0 / 2 / 4, and the
  message goes to stderr.
- **Pages:** YAML frontmatter (`type`, `kind`, `description`, plus `id`, `role` and `codebase`
  on a component page), one page per element, and a summary with "Needs attention"
  (`component_model.py:708`).
- **Naming:** `snake_case` scripts, `inspect_<layer>.py` as the entry point, and
  `make_sample.py` per example.
- **SKILL.md structure:** "Rules that hold in every step", numbered steps, an exit-code table,
  "The ontology on disk", "What the script records", and "What it cannot see".

**Test conventions:**
- `unittest` only, run as `python -I -m unittest discover -s tests/arch-ontology`
  (`tests/arch-ontology/test_components_ontology.py:3`). 98 tests, all green at the start of
  this phase.
- One test file per skill (`test_arch_ontology.py`, `test_components_ontology.py`,
  `test_data_probe.py`, `test_ossie_export.py`). Classes are grouped by concern (`ScannerTests`,
  `ModelTests`, `OutputTests`, `ContractTests`, …), and safety-net classes are named
  `…SafetyNet`.
- Fixtures are invented C# folders under `tests/arch-ontology/fixtures/`, plus a test that
  checks the committed sample output under `examples/` is current.
- Viewer logic is tested with `node` and skipped when it is not on `PATH`
  (`@unittest.skipUnless(shutil.which("node"), …)`).
- CI: `.github/workflows/arch-ontology.yml` runs on changes to `skills/arch/**`,
  `skills/sdd/sdd-governing-workflow/**`, `tests/arch-ontology/**` and both `examples/` folders,
  and runs `node --check` on each viewer's `.js`. A new viewer folder or a new example folder
  must be added to that workflow's paths and its `node --check` loop.

### Performance Characteristics

- The scanner is regex- and brace-based, about O(total source size) per pattern family. Each
  method body is scanned once for calls. A state pass over the same bodies adds one more linear
  pass per family (assignments, throws, conditions). Nothing is quadratic in the number of
  files.
- `component_model.build` computes chains per operation and per contract method (`_chain`,
  depth-first with a visited set). Linking every state write to the operations that reach it
  (DD-5) means inverting `method_chains` once (method → operations), which is
  O(sum of chain lengths).
- No I/O beyond reading the source and writing the outputs, and no network.

### Relationship to Similar Components

| Component | Reads | Writes | Relevance |
|---|---|---|---|
| `arch-ontology-data-store` | the database catalog (metadata only) | `data-stores/<db>/` | holds checks, defaults, computed columns and filtered indexes: the database's enforcement points |
| `arch-ontology-components` | C# text, `schema.json` | `components/<codebase>/` | the anchor: components, operations, `method_chains`, models, entities → tables/columns |
| `arch-data-probe` | the ontology, plus code filters | `.speccen/diagnostics/` | Step 2 already notes "each filter with its file and line" from the code by hand (`skills/arch/arch-data-probe/SKILL.md`, Step 2), which is the manual version of a hidden-visibility rule |
| `ontology_index.py` | each layer's `.json` | `index.md`, store line | must learn a third layer |
| `code-review` | changed code, bundle, decisions | review records | reads **no** ontology today: `grep -rn ontolog skills/code/code-review` finds nothing. Recon step 3 (`skills/code/code-review/references/RECON.md`, "Find the intent") is where standing references are gathered |

**Places that name the ontology skills, and must change when a skill is added**
(`grep -rln arch-ontology-components`):
- `README.md` (System ontology section), `ARCHITECTURE.md`;
- `skills/arch/ontology_index.py` (docstring + intro);
- `skills/sdd/sdd-governing-workflow/SKILL.md` (**System Ontology** section),
  `references/system-ontology.md` (what it is, reading order, can/cannot establish, citing,
  stale reporting), `references/durable-store.md` (the System ontology line);
- `scripts/guardrails.lock` (line `REF An arch-ontology-* skill (arch-ontology-data-store, arch-ontology-components) upserts this line …`);
- `.github/workflows/arch-ontology.yml`;
- `examples/README.md` and each example's `make_sample.py` and `ontology/`.

Changing a locked line in `references/durable-store.md` needs the matching
`scripts/guardrails.lock` update, which `.github/workflows/guardrails.yml` checks with
`scripts/check_guardrails.py`.

### Template Structure

Not applicable: no document template is involved.

### Known Issues & Code Commentary

- `grep -rn "TODO\|FIXME\|HACK" skills/arch` finds nothing.
- `SKILL.md` → What it cannot see (verbatim): "reflection, source generators, DI by convention or
  scanning (Scrutor), dynamic dispatch beyond one implementer, raw SQL and stored procedures,
  calls through delegates or events, mappings written by hand or by Mapster or a
  source-generated mapper, and Fluent `HasColumnName`." Events are among them, so reactions
  through events are invisible to the components layer's calls today.
- `examples/components-ontology/src/Data/Entities.cs` (verbatim comment): "// No mapping and no
  snapshot entry: the table name comes from the DbSet name by convention (inferred)."

<a id="conventions"></a>
## Project Conventions Confirmation

No `.claude/*.md` files are present: `.claude/` exists and is empty. There is no root
`CLAUDE.md`.

#### `.github/SECURITY.md`
**Read:** ✓  
**CRITICAL/MANDATORY Rules:** "Please do not report security vulnerabilities through public GitHub issues, discussions, or pull requests."  
**Architecture Boundaries:** N/A  
**Technology Constraints:** N/A  
**Naming Conventions:** calendar-based versions (`YY.MDD.N`)  
**Critical Workflows:** private vulnerability reporting through the Security tab  
**Hard Constraints:** "Security fixes are applied to the latest release only."

#### `.github/workflows/*.yml` (no `.md`; read because CI is the enforced convention)
**Read:** ✓  
**CRITICAL/MANDATORY Rules:** N/A  
**Architecture Boundaries:** N/A  
**Technology Constraints:** `python -I -m unittest discover -s tests/arch-ontology`; Python `3.x`; `node --check` on viewer JS  
**Naming Conventions:** N/A  
**Critical Workflows:** `guardrails.yml` runs `python scripts/check_guardrails.py` on changes to `skills/sdd/sdd-governing-workflow/**`, `scripts/check_guardrails.py` and `scripts/guardrails.lock`; `arch-ontology.yml` runs on the paths listed above; `bump-version.yml` bumps the version on main  
**Hard Constraints:** a new viewer or example folder must be added to `arch-ontology.yml`

#### `ARCHITECTURE.md` (repository root; project convention document)
**Read:** ✓  
**CRITICAL/MANDATORY Rules:** "The AI never self-initiates a phase transition, never modifies code before the implementation phase, and never refers to itself as the author of any artifact."  
**Architecture Boundaries:** skills are the tool, the bundle is disposable, and the durable store is permanent; the governing skill is "the single source of truth for all conventions"  
**Technology Constraints:** N/A  
**Naming Conventions:** skills under `skills/<family>/<skill>/SKILL.md`, procedures in `references/`  
**Critical Workflows:** described per phase  
**Hard Constraints:** "Every rule stays resident in SKILL.md; procedures needed only at a specific moment live in its references/ folder"

Standing conventions from the durable store (fences for Phase 03) are listed under
[Durable store and system ontology read](#code-analysis).

<a id="outcome"></a>
## Executive Summary

**Dominant finding:** nothing in the ontology toolchain sees state today. The C# scanner
finds method bodies and uses them only for calls, and then drops the body span
(`scan_csharp.py`, `scan()`). EF Core configuration is read only for table mapping. Every
state rule therefore needs new facts from the source text: status writes, guards and throws
around them, EF fluent rules (`HasQueryFilter`, check constraints, conversions, defaults,
concurrency), save interceptors and overrides, and events. The parts needed to read them
already exist: masking, brace matching and body spans.

**Root cause:** the components layer was scoped to structure (components, calls, models,
tables), by its own rule 5: "Do not add business meaning; that belongs to the business layer."

**Key insight:** in a realistic codebase, state is a **string code** whose **set of values is
data** in a lookup table. The ontology never reads table data. A **transition's value is
often decided one component up** from where it is written (`EventManager.Publish` →
`EventAccess.SetStatus(id, "published")`). A lifecycle can therefore be rebuilt only from:
- literals in the code;
- enum members;
- the values that database check constraints and index filters declare;
- the foreign key to the lookup table, recorded as "the state set is held as data in
  `<table>`".

Linking a transition to its operation needs one level of argument tracing across a call. The
shared rule model has to represent such partial knowledge honestly.

<a id="open-items"></a>
## Open Items

| # | Item | Phase |
|---|---|---|
| O-3 | [O-3 \| Where does the shared rule model live, and in what form?] Evidence: `skills/arch/` shares code only through `ontology_index.py`, loaded by path. Options: a shared module plus a reference under `skills/arch/`, or inside the domain skill. | 03 |
| O-4 | [O-4 \| Is state detection configurable like the taxonomy?] Evidence: state is a `string StatusCode` in the sample, so enum-only detection would miss it. | 03 |
| O-5 | [O-5 \| What exactly does done mean?] | 04 |
| O-6 | [O-6 \| How does a lifecycle represent a state set held as data?] The ontology never reads rows (`arch-ontology-data-store`, metadata only). Proposal: states known from literals, enum members and declared check or filter values, plus a fact that the full set lives in the lookup table that the foreign key names. This is a lasting limit that users will see (B-5). | 03 |
| O-7 | [O-7 \| Does the domain scanner extend `scan_csharp.py` additively or run its own pass?] `scan()` drops body spans, and statement facts would add new keys to the scan facts. Both options fit `2026-12-13.code_layer_stdlib_scanner`. | 03 |
| O-8 | [O-8 \| How far is a transition value traced across calls?] The value is decided in the Manager and written in ResourceAccess (`EventManager.cs:26` → `EventAccess.cs:33`). Proposal: one call level, a literal argument bound to the written parameter, `declared`; anything further is `inferred` or left out. | 03 |
| O-9 | [O-9 \| Are database triggers in scope?] `schema.json` does not record triggers, and changing `arch-ontology-data-store` is out of scope (Phase 01 Scope). Proposal: out of scope, listed under "what it cannot see". | 03 |

H-1 to H-6 are now settled as facts or moved to these open items:
- **H-1:** confirmed. The scanner pattern fits and its parts are reusable, but it reads no statements yet.
- **H-2:** confirmed. Use the same files and id pattern, in the domain layer's own folder.
- **H-3:** refined. Enum-only detection is not enough → O-4.
- **H-4:** confirmed. The index has a fixed, per-layer structure that needs one more section.
- **H-5:** → O-3.
- **H-6:** partly refuted. `code-review` reads no ontology today, so the change there is new.

O-1 and O-2 are settled. O-1: see Behavioural Analysis. O-2: the fixture has no state rules,
so a new fixture with lifecycles, filters, interceptors and events is needed, and the sample
`harbour_events` gains state code for the realistic run.

<a id="binding-decisions-for-phase-03"></a>
## Binding decisions for Phase 03

None from this phase. [DD-6](../decisions.md#dd-6) is local.
