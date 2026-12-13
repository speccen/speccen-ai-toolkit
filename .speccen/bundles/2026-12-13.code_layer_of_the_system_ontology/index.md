---
type: Index
---

# code layer of the system ontology — Analysis Bundle

## Architecture Decision Records

| ADR | Date | Status | Description |
|---|---|---|---|
| [2026-12-13.certification_file](./adrs/2026-12-13.certification_file.md) | 2026-12-13 | DECIDED | How does the Architect certify a link, and how does it survive a regeneration? |
| [2026-12-13.code_layer_layout](./adrs/2026-12-13.code_layer_layout.md) | 2026-12-13 | DECIDED | Where and in which files is the code layer written? |
| [2026-12-13.code_layer_stdlib_scanner](./adrs/2026-12-13.code_layer_stdlib_scanner.md) | 2026-12-13 | DECIDED | How are C# facts extracted? |
| [2026-12-13.configuration_values_never_recorded](./adrs/2026-12-13.configuration_values_never_recorded.md) | 2026-12-13 | DECIDED | What may the code layer record from configuration (`appsettings*.json`, user secrets, environment)? |
| [2026-12-13.layer_aware_ontology_index](./adrs/2026-12-13.layer_aware_ontology_index.md) | 2026-12-13 | DECIDED | How does the ontology index list more than one layer, and who builds it? |
| [2026-12-13.provenance_on_every_link](./adrs/2026-12-13.provenance_on_every_link.md) | 2026-12-13 | DECIDED | Does every link carry file:line evidence and a declared / inferred / certified label? |
| [2026-12-13.store_line_counts_every_layer](./adrs/2026-12-13.store_line_counts_every_layer.md) | 2026-12-13 | DECIDED | What does the durable store's System ontology line count? |
| [2026-12-13.taxonomy_file_format](./adrs/2026-12-13.taxonomy_file_format.md) | 2026-12-13 | DECIDED | What is the taxonomy file's format, and how is a component recognised? |
| [2026-12-13.taxonomy_pluggable](./adrs/2026-12-13.taxonomy_pluggable.md) | 2026-12-13 | DECIDED | Is the component taxonomy pluggable, with IDesign as the default example? |

## Bundle Control

| File | Type | Description |
|---|---|---|
| [STATE](./STATE.md) | State | Live workflow state |
| [log](./log.md) | Log | Prompt log & transition history |
| [delegated-decisions](./delegated-decisions.md) | DelegatedDecisions | Decisions taken under delegation — review, adopt or override |
| [speccen-config](./speccen-config.yaml) | Config | Bundle overrides of the project configuration |

## Phases

### Phase 01 — Feature Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | A new arch-ontology skill maps a .NET / EF Core codebase by a pluggable component taxonomy — operations, call chains and links to tables and external APIs — as the middle layer between data store and business ontology |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Feature — a read-only skill maps .NET / EF Core code by a pluggable taxonomy into operations, call chains and data/API links with evidence and provenance; method, format and layout carried as hypotheses |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | The code layer can follow the data-store skill's pattern, but the ontology index and the store's System ontology line know only data stores; extraction needs a choice between stdlib heuristics, the agent, and Roslyn |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | The code layer can follow the data-store pattern, but the ontology index is single-layer; extraction method, index, secrets and a viewer go to Phase 03 |
| [doc-evolution-gap](./phase-02-code-analysis/doc-evolution-gap.md) | Doc (executive) | AWAITING ARCHITECT REVIEW | The system ontology can hold only one layer today; a second layer needs a shared, layer-aware index first |

### Phase 03 — Compliance & Review

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-03-compliance-review/phase.md) | Phase | COMPLETE | Thirteen open questions settled under delegation (DD-7 – DD-19), incl. the viewer; nine binding placeholder ADRs wait for the review round; Definition of Ready met |
| [summary](./phase-03-compliance-review/summary.md) | Summary | COMPLETE | Definition of Ready met in iteration 1; thirteen questions settled under delegation (DD-7 – DD-19); nine binding placeholder ADRs wait for the review round |

### Phase 04 — Specification

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-04-specification/phase.md) | Phase | COMPLETE | Seven-phase plan for arch-ontology-code — shared index, scanner and taxonomy, model and pages, viewer, docs and sample — with fourteen requirements and fifteen tests at level light |
| [summary](./phase-04-specification/summary.md) | Summary | COMPLETE | Seven-phase plan for arch-ontology-code; fourteen requirements; fifteen tests at level light; specification and intent seeds frozen |
| [doc-executive](./phase-04-specification/doc-executive.md) | Doc (executive) | COMPLETE | speccen maps which code realises each business operation and which data and external services it uses |
| [doc-business](./phase-04-specification/doc-business.md) | Doc (business) | COMPLETE | An architect maps a .NET system's operations to the data and services they use, and confirms the links |
| [specification](./phase-04-specification/specification.html) | Specification | COMPLETE | Intent specification — arch-ontology-code maps a .NET / EF Core codebase by a pluggable taxonomy into operations, call chains and links to tables and external APIs, with provenance and a browsable view |
| [specification (md)](./phase-04-specification/specification.md) | Specification | COMPLETE | Reduced Markdown view of specification.html — the code layer's intent, decisions, plan, requirements and tests |

### Phase 05 — Implementation

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-05-implementation/phase.md) | Phase | COMPLETE | The components layer implemented — shared index, scanner, taxonomy, model, pages, view, skill, docs and sample; fifteen tests green; three deviations |
| [summary](./phase-05-implementation/summary.md) | Summary | COMPLETE | arch-ontology-components implemented; T-1 – T-15 green; renamed from code to components by the Architect |

### Phase 06 — Close-out

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-06-close-out/phase.md) | Phase | COMPLETE | Review round done (nine ADRs decided, DD-1 – DD-30 adopted), O-12 fixed, three audience seeds written; 9 decisions and 2 lessons graduated |
| [summary](./phase-06-close-out/summary.md) | Summary | COMPLETE | arch-ontology-components delivered and merged; nine binding ADRs decided; 9 decisions and 2 lessons graduated |
| [doc-executive](./phase-06-close-out/doc-executive.md) | Doc (executive) | COMPLETE | speccen now maps which code runs each business operation, which data it exchanges and which tables and services it uses |
| [doc-business](./phase-06-close-out/doc-business.md) | Doc (business) | COMPLETE | An architect maps a .NET system's operations to the components, models, tables and services they use, and confirms the links |
| [doc-technical](./phase-06-close-out/doc-technical.md) | Doc (technical) | COMPLETE | New skill arch-ontology-components and a shared layer-aware ontology index |

### Phase 08 — Reference

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-08-reference/phase.md) | Phase | COMPLETE | Technical reference for the components layer of the system ontology — C4 descent, one run, formats, provenance, decisions, limits and tests |
| [summary](./phase-08-reference/summary.md) | Summary | COMPLETE | Technical reference for arch-ontology-components and the shared ontology index |
| [reference](./phase-08-reference/reference.html) | Reference | COMPLETE | The components layer: from C# source to operations, models and tables |
| [reference (md)](./phase-08-reference/reference.md) | Reference | COMPLETE | Reduced Markdown view of reference.html |
