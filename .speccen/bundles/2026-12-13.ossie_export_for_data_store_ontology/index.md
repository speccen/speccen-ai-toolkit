---
type: Index
---

# ossie export for data store ontology — Analysis Bundle

## Architecture Decision Records

| ADR | Date | Status | Description |
|---|---|---|---|
| [2026-12-13.ossie_file_json_next_to_schema](./adrs/2026-12-13.ossie_file_json_next_to_schema.md) | 2026-12-13 | DECIDED | Where is the Ossie export written, and in which document format? |
| [2026-12-13.ossie_names](./adrs/2026-12-13.ossie_names.md) | 2026-12-13 | DECIDED | How are Ossie dataset, field and relationship names formed? |
| [2026-12-13.ossie_validation_without_dependency](./adrs/2026-12-13.ossie_validation_without_dependency.md) | 2026-12-13 | DECIDED | How is the export proved valid Ossie without a new dependency? |
| [2026-12-13.ossie_version_0_3_0_dev0](./adrs/2026-12-13.ossie_version_0_3_0_dev0.md) | 2026-12-13 | DECIDED | Which Apache Ossie version does the export write? |
| [2026-12-13.schema_json_stays_source](./adrs/2026-12-13.schema_json_stays_source.md) | 2026-12-13 | DECIDED | Does schema.json stay the source of truth, with the Ossie export derived from it and never read back? |

## Bundle Control

| File | Type | Description |
|---|---|---|
| [STATE](./STATE.md) | State | Live workflow state |
| [log](./log.md) | Log | Prompt log & transition history |
| [delegated-decisions](./delegated-decisions.md) | DelegatedDecisions | Decisions taken under delegation — review, adopt or override |
| [test-register](./test-register.md) | TestRegister | Every planned test, its class and its runs |
| [speccen-config](./speccen-config.yaml) | Config | Bundle overrides of the project configuration |

## Phases

### Phase 01 — Feature Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | A derived Apache Ossie semantic-model file per data store, written next to schema.json, which stays the source of truth |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Feature — a facts-only Ossie semantic-model export derived from schema.json; version, format, views, cardinality and validation carried as hypotheses |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | The export slots into write_outputs and regenerate as one more pure projection of schema.json; the naming, type-mapping and validation gaps go to Phase 03 |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | The export fits as one more pure projection of schema.json; type mapping, unique names, dangling references, keys, file format and validation go to Phase 03 |

### Phase 03 — Compliance & Review

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-03-compliance-review/phase.md) | Phase | COMPLETE | Open questions settled under delegation (DD-6 – DD-17); five binding placeholder ADRs wait for the review round; Definition of Ready met |
| [summary](./phase-03-compliance-review/summary.md) | Summary | COMPLETE | Definition of Ready met in iteration 1; twelve open questions settled under delegation (DD-6 – DD-17); five binding placeholder ADRs wait for the review round |

### Phase 04 — Specification

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-04-specification/phase.md) | Phase | COMPLETE | Five-phase plan — seams and failing tests, the exporter, the wiring, the documents and sample, validation — with ten Proof and Logic tests at level light |
| [summary](./phase-04-specification/summary.md) | Summary | COMPLETE | Five-phase plan for a peer module ossie_export.py; nine requirements; ten Proof and Logic tests at level light; specification and intent seeds frozen |
| [doc-executive](./phase-04-specification/doc-executive.md) | Doc (executive) | COMPLETE | The data-store map of a system becomes readable by semantic-layer tools through the open Apache Ossie format |
| [doc-business](./phase-04-specification/doc-business.md) | Doc (business) | COMPLETE | A person who maps a database with speccen also gets an Ossie file that other tools can import |
| [specification](./phase-04-specification/specification.html) | Specification | COMPLETE | Intent specification — arch-ontology-data-store also writes each data store as an Apache Ossie 0.3.0.dev0 semantic model, ossie.json, derived from schema.json |
| [specification (md)](./phase-04-specification/specification.md) | Specification | COMPLETE | Reduced Markdown view of specification.html — the Ossie export intent, decisions, plan, requirements and tests |

### Phase 05 — Implementation

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-05-implementation/phase.md) | Phase | COMPLETE | ossie_export.py built and wired into write_outputs and regenerate; T-1 – T-10 red first, then green; official Ossie validator passes on three exports; three deviations decided under delegation |
| [summary](./phase-05-implementation/summary.md) | Summary | COMPLETE | Accepted under delegation — ossie.json written by both writers inside the leak check; 9 proof-1 and 1 logic test red first then green; official Ossie validator passes; 3 deviations decided |

### Phase 06 — Close-out

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-06-close-out/phase.md) | Phase | COMPLETE | Three outcome seeds written; feature node, specification and test register graduated; five binding ADRs and the graduation proposal decided |
| [summary](./phase-06-close-out/summary.md) | Summary | COMPLETE | arch-ontology-data-store writes ossie.json, an Apache Ossie 0.3.0.dev0 semantic model derived from schema.json; core workflow complete; review round done |
| [doc-executive](./phase-06-close-out/doc-executive.md) | Doc (executive) | COMPLETE | The data-store map of a system is now also written in the open Apache Ossie format |
| [doc-business](./phase-06-close-out/doc-business.md) | Doc (business) | COMPLETE | A person who maps a database with speccen now also gets ossie.json, which tools that read Apache Ossie can import |
| [doc-technical](./phase-06-close-out/doc-technical.md) | Doc (technical) | COMPLETE | ossie_export.py writes each data store as an Apache Ossie 0.3.0.dev0 semantic model, ossie.json, from schema.json; both writers call it inside the leak check |

### Phase 07 — Retrospective

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-07-retrospective/phase.md) | Phase | COMPLETE | State-based review of the Ossie export against the plan, ADRs, conventions and the delegate's decisions |
| [summary](./phase-07-retrospective/summary.md) | Summary | COMPLETE | CHANGES REQUESTED (proposed) — one MEDIUM finding (reserved-word identifiers unquoted), seven LOW, six INFO |
| [retrospective](./phase-07-retrospective/retrospective.md) | Retrospective | COMPLETE | The Ossie export meets the plan, the five ADRs and the conventions; one MEDIUM defect and nine minor findings |

### Phase 08 — Reference

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-08-reference/phase.md) | Phase | COMPLETE | Technical reference for the Ossie export of the data-store ontology |
| [summary](./phase-08-reference/summary.md) | Summary | COMPLETE | Technical reference for the Ossie export — C4 descent, one run, the mapping, names, decisions, deviations, limits, tests and open retrospective findings |
| [reference](./phase-08-reference/reference.html) | Reference | COMPLETE | Technical reference for the Apache Ossie export of the data-store ontology |
| [reference.md](./phase-08-reference/reference.md) | Reference | COMPLETE | Reduced Markdown view of reference.html |
