---
type: Phase
phase: "02 — Code Analysis"
status: COMPLETE
description: The code layer can follow the data-store skill's pattern, but the ontology index and the store's System ontology line know only data stores; extraction needs a choice between stdlib heuristics, the agent, and Roslyn
---

<a id="phase-top"></a>
# code layer of the system ontology — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| none | — | `.speccen/extensions/` does not exist |

<a id="code-analysis"></a>
## Code Analysis

### Orientation

- The repository has no .NET code: the "codebase under analysis" for this feature is speccen's
  own `arch-*` skills, which the new skill joins, and the ontology machinery it must share.
- **Peers:** `skills/arch/arch-ontology-data-store/` (SKILL.md, `scripts/inspect_datastore.py`,
  `ontology_files.py`, `render_view.py`, `ossie_export.py`, `viewer/`) and
  `skills/arch/arch-data-probe/` (SKILL.md, `scripts/probe.py`, `references/PLAN.md`).
- **Governing wiring:** governing `SKILL.md` → "System Ontology" and Invariant 15;
  `references/system-ontology.md` (how phases read the ontology); `references/durable-store.md`
  → "The System ontology section".
- **Durable store:** standing decisions `2026-12-13.schema_json_stays_source` (B-1: later layers
  read `schema.json`, not `ossie.json`), `2026-12-13.ossie_names` (dataset names
  `<schema>_<table>`); lessons `2026-12-13.validate_third_party_format_with_vendored_schema` and
  `2026-12-13.scenario_example_values_come_from_the_fixture` apply to this work.
- **System ontology:** none in this repository; `examples/data-store-ontology/` is the sample.
- **Host facts:** the .NET SDK 10.0.203 is installed on this machine
  (`/usr/local/share/dotnet/dotnet`); the CI workflow `arch-ontology.yml` installs no SDK and runs
  `python -I -m unittest` only.

### Architecture Overview — how an ontology layer is built today

```
person ─► /speccen:arch-ontology-data-store ─► inspect_datastore.py (catalog, read-only)
                                                 │
                                                 ▼  schema.json (source of truth)
                         ┌────────────────────────┼───────────────────────────┐
                         ▼                        ▼                           ▼
                 ontology_files.py         render_view.py              ossie_export.py
                 summary/tables/*.md        view.html                   ossie.json
                 + build_index(ontology)  ──► ontology/index.md  (rebuilt whole, data stores only)
                         │
                         ▼
        Step 3 of SKILL.md: upsert one line in .speccen/index.md
        "- [System ontology](./architecture/ontology/index.md) — <N> data store(s)"
```

`arch-data-probe` reads the same ontology plus code: "search the code read-only for the data
access behind the screen or endpoint the person names, to find its filters" (`arch-data-probe/SKILL.md:40–42`),
noting "each filter with its file and line" (`:83–84`). That reading is done by the agent, not a
script; the script (`probe.py`) only builds SQL from declared names.

### Behavioural Analysis — the index, the shared seam

`ontology_files.build_index(ontology_root)` (`ontology_files.py:358`) rebuilds
`ontology/index.md` **from scratch** on every data-store run and every `regenerate`:

```
        ┌──────────────────────────────┐
        │ build_index(ontology_root)   │
        └──────────────┬───────────────┘
                       ▼
        ┌──────────────────────────────┐
        │ for data-stores/*/schema.json│
        └──────┬───────────────┬───────┘
     unreadable│ or wrong fmt  │ ok
               ▼               ▼
        ┌────────────┐  ┌────────────────────┐
        │ skip       │  │ add (folder, doc)  │
        └────────────┘  └─────────┬──────────┘
                                  ▼
               ┌──────────────────────────────────┐
               │ "# System ontology", INDEX_INTRO,│
               │ "## Data stores" + one row each  │
               │ (or "None yet.")                 │
               └──────────────────────────────────┘
```

- Nothing else is written into `index.md`. A second layer that adds a section would be erased
  by the next data-store run, and a code-layer run that rebuilt the index its own way would
  erase the data stores.
- `INDEX_INTRO` (`ontology_files.py:337`) says "Each layer is plain files derived from a source
  of truth; nothing here is inferred." — the code layer will carry `inferred` links, so this
  sentence must change.
- `system-ontology.md:13` says "Today it has one layer, the data stores"; its reading order and
  "What it can and cannot establish" cover data stores only.
- `durable-store.md:149–150` → "The System ontology section": "`<N>` is the number of folders in
  `architecture/ontology/data-stores/` that hold a `schema.json`" — the store line counts data
  stores only.

### Data Model

What the code layer joins to, and what it must hold:

| Source | Join key | Notes |
|---|---|---|
| `schema.json` table | `schema`, `name` (exact case); database `database` | `schema_json_stays_source`: later layers read `schema.json` |
| `ossie.json` dataset | `<schema>_<table>` (with `_2` on case repeats) | for the later business layer's Ossie mapping documents |

EF Core facts in a C# codebase (domain knowledge, to be confirmed against a sample in Phase 03):
`DbContext` subclasses with `DbSet<T>` properties; `OnModelCreating` with
`modelBuilder.Entity<T>().ToTable("t", "s")` and `HasDefaultSchema("s")`;
`IEntityTypeConfiguration<T>` classes with `builder.ToTable(...)`; `[Table("t", Schema = "s")]`
attributes; the migrations' `<Context>ModelSnapshot.cs`, which states `b.ToTable("t", "s")` for
every entity explicitly. Dependency injection in `Program.cs` / `Startup.cs`
(`AddScoped<IX, X>()`, `AddDbContext<C>()`, `AddHttpClient<T>()`), constructor injection, and
`HttpClient` / `IHttpClientFactory` use for external APIs. Configuration (`appsettings*.json`)
holds base URLs and often secrets.

Cardinalities to expect: tens to hundreds of components, a few `DbContext`s, tens to hundreds of
entities; the sample data store has 24 tables.

### Coding Patterns & Style

- Standard library only; drivers or tools loaded on demand and never installed without asking
  (data-store rule 7).
- Deterministic output, no timestamps; a JSON source of truth per unit, markdown pages derived from
  it, one page per item for selective loading, a self-describing `index.md`.
- Facts only, with provenance implicit today ("declared" = from the catalog); `arch-data-probe`
  separates facts, hypotheses and conclusions explicitly (rule 6).
- Secrets: the data-store skill never stores a connection string and checks every output file for
  its values before writing (`inspect_datastore.py:679–684`).
- **Test conventions:** `unittest`, `python -I -m unittest discover -s tests/arch-ontology`;
  modules loaded by path; fixtures under `tests/arch-ontology/fixtures/`; a committed invented
  sample under `examples/` with a test that it is current; text checks on SKILL.md files; CI
  path filter `skills/arch/**`, `tests/arch-ontology/**`, `examples/data-store-ontology/**`.

### Performance Characteristics

A static scan of a C# solution is O(files × size); a few thousand files of source text is
seconds for a script. An agent reading code is the expensive path — selective reading
(per component) matters, as the data-store layer's one-page-per-table design already shows.

### Relationship to Similar Components

| Component | What carries over |
|---|---|
| `arch-ontology-data-store` | the layer pattern: source-of-truth JSON, derived pages, index, regenerate without a source, invented sample, leak check |
| `arch-data-probe` | the agent reads code read-only and cites `file:line`; facts vs hypotheses |
| `ossie_export.py` | a peer projection; the vendored-schema test approach |

### Known Issues & Code Commentary

- `INDEX_INTRO`: "nothing here is inferred" (`ontology_files.py:339`) — conflicts with an
  `inferred` provenance label.
- `system-ontology.md:13`: "Today it has one layer, the data stores".

<a id="conventions"></a>
## Project Conventions Confirmation

#### `.claude/`
**Read:** the folder does not exist.

#### `.github/SECURITY.md`
**Read:** ✓
**Hard Constraints:** in scope: "Instructions or commands that could cause an assistant to run unintended or destructive actions", "Prompt-injection weaknesses in the skills and workflows", "Secrets or credentials committed to the repository" — the code layer reads repository files (an injection surface) and configuration that may hold secrets.

#### `.github/workflows/arch-ontology.yml`
**Read:** ✓ — stdlib unittest, `node --check` on the viewer; path filter above; no SDK.

Binding project rules: Invariant 15 "only the `arch-ontology-*` skills write it"; data-store
rule 4 (read-only), rule 5 (facts only), rule 6 (no timestamps, never edit by hand), rule 7 (never
install without asking); standing decision `2026-12-13.schema_json_stays_source`.

<a id="binding-decisions"></a>
## Binding decisions for Phase 03

None new in this phase. DD-2 and DD-6 are carried from [Phase 01](../phase-01-feature-analysis/phase.md#binding-decisions).

<a id="outcome"></a>
## Executive Summary

- **Dominant finding:** the code layer can follow the data-store layer's pattern, but the shared
  entry point is not shared: `build_index` rebuilds `ontology/index.md` with data stores only,
  `INDEX_INTRO` says nothing is inferred, and the store's System ontology line counts data stores.
  A second layer needs a layer-aware index first.
- **Root cause:** the ontology was built with one layer; the index builder lives inside the
  data-store skill.
- **Key decision for Phase 03:** how C# facts are extracted — a stdlib heuristic script, the
  agent (as `arch-data-probe` does), or Roslyn (the SDK is on this machine but not in CI, and
  Roslyn needs a NuGet package — a new dependency).

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| O-1 | `[O-1 \| Extraction method]` — facts above | Phase 03 |
| O-2 | `[O-2 \| Taxonomy file format]` | Phase 03 |
| O-3 | `[O-3 \| Layout]` — facts: the data-store layout; the index seam | Phase 03 |
| O-4 | `[O-4 \| Entity → table mapping]` — facts: EF Core mapping sources, the model snapshot | Phase 03 |
| O-5 | `[O-5 \| Certification]` | Phase 03 |
| O-6 | `[O-6 \| Test sample]` — facts: the `harbour_events` sample and its test | Phase 03 / 04 |
| O-7 | `[O-7 \| External APIs]` — facts: `AddHttpClient`, `HttpClient`, configuration | Phase 03 |
| O-8 | `[O-8 \| Done]` | Phase 04 |
| O-9 | `[O-9 \| A layer-aware ontology index, owned by whom?]` — new | Phase 03 |
| O-10 | `[O-10 \| Configuration values (base URLs, secrets) — what may be recorded?]` — new | Phase 03 |
| O-11 | `[O-11 \| A browsable view of the code layer, like view.html]` — the Architect: "this ontology should also be vieuwable, just like the data store ontology view is"; facts: `render_view.py` inlines the modular `viewer/` folder with the data into one self-contained page | Phase 03 |
