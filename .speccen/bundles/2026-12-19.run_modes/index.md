---
type: Index
---

# run modes — Analysis Bundle

## Architecture Decision Records

| ADR | Date | Status | Description |
|---|---|---|---|
| [2026-12-19.decisions_file_type_renamed](./adrs/2026-12-19.decisions_file_type_renamed.md) | 2026-12-19 | DECIDED | Does the renamed decisions file change its type to Decisions? |
| [2026-12-19.delegated_reference_files_renamed](./adrs/2026-12-19.delegated_reference_files_renamed.md) | 2026-12-19 | DECIDED | Are the autonomous reference files renamed for delegated modes? |
| [2026-12-19.guided_exit_from_phase_01](./adrs/2026-12-19.guided_exit_from_phase_01.md) | 2026-12-19 | DECIDED | In guided mode, how is Phase 01 left? |
| [2026-12-19.guided_phase_01_gate_test](./adrs/2026-12-19.guided_phase_01_gate_test.md) | 2026-12-19 | DECIDED | In guided mode, which check replaces the go signal at 01 → 02? |
| [2026-12-19.invalid_repairs_values_count_lowest](./adrs/2026-12-19.invalid_repairs_values_count_lowest.md) | 2026-12-19 | DECIDED | What does an invalid repairs value count as? |
| [2026-12-19.mode_parameter_at_bundle_creation](./adrs/2026-12-19.mode_parameter_at_bundle_creation.md) | 2026-12-19 | DECIDED | When does speccen:start --mode apply? |
| [2026-12-19.per_phase_setup_dropped](./adrs/2026-12-19.per_phase_setup_dropped.md) | 2026-12-19 | DECIDED | Is the per-phase setup "you own the specification and the accept" dropped? |
| [2026-12-19.repairs_retrospective_key_added_now](./adrs/2026-12-19.repairs_retrospective_key_added_now.md) | 2026-12-19 | DECIDED | Is repairs.retrospective added in version 6? |
| [2026-12-19.v5_bundle_files_mapped_with_kept_stops](./adrs/2026-12-19.v5_bundle_files_mapped_with_kept_stops.md) | 2026-12-19 | DECIDED | How is a v5 bundle config file told apart and mapped? |
| [2026-12-19.v6_upgrade_rewrites_project_file_only](./adrs/2026-12-19.v6_upgrade_rewrites_project_file_only.md) | 2026-12-19 | DECIDED | Which config files does the version-6 migration rewrite? |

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
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | Replace mode + stops with one word per run (interactive, guided, supervised, autonomous), add --mode, config v6 with repairs:, rename the decisions file |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Feature understood — one word per run (interactive, guided, supervised, autonomous), --mode, config v6 with repairs:, decisions file renamed |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | Mode vocabulary spans 49 files; behaviour already splits in two branches (Architect decides / delegate decides), so the four modes map onto it — the change is config, vocabulary, one new 01 → 02 path and a migration that breaks today's upgrade rule |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | The four modes map onto today's two behaviour branches; the cost is width (49 files) and a migration that must break today's add-only upgrade rule |

### Phase 03 — Compliance & Review

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-03-compliance-review/phase.md) | Phase | COMPLETE | Iteration 1 — standing ADRs compliant (repairs.gate keeps the fix-budget rules); open items O-2 … O-7 settled under delegation; 9 binding placeholder ADRs; Definition of Ready met |
| [summary](./phase-03-compliance-review/summary.md) | Summary | COMPLETE | Definition of Ready met in iteration 1 — standing ADRs compliant, open items settled under delegation, 9 binding placeholder ADRs for the review round |

### Phase 04 — Specification

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-04-specification/phase.md) | Phase | COMPLETE | Six implementation phases — failing text tests first, then governing skill and references, phase skills, the decisions-file rename, docs and the start command, lock and validation; 13 planned tests at level light |
| [summary](./phase-04-specification/summary.md) | Summary | COMPLETE | Plan approved under delegation — six phases, test-first; 12 requirements, 13 text tests at level light; one binding ADR raised |
| [doc-executive](./phase-04-specification/doc-executive.md) | Doc (executive) | COMPLETE | One word per run tells speccen how much the Architect is present |
| [doc-business](./phase-04-specification/doc-business.md) | Doc (business) | COMPLETE | The Architect chooses one mode per run; speccen asks less or more from that choice |
| [specification](./phase-04-specification/specification.md) | Specification | COMPLETE | Intent specification — one word per run (interactive, guided, supervised, autonomous), --mode, config version 6 with repairs, a migration that maps old values |

### Phase 05 — Implementation

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-05-implementation/phase.md) | Phase | COMPLETE | Run modes implemented in six plan phases; 13 of 13 planned tests green; all suites and the guardrail check pass; one local deviation |
| [summary](./phase-05-implementation/summary.md) | Summary | COMPLETE | Accepted under delegation — run modes implemented; 13/13 planned tests green, register clean, all suites and the guardrail check pass |

### Phase 06 — Close-out

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-06-close-out/phase.md) | Phase | COMPLETE | Close-out under delegation — three outcome documents, feature node with specification and test register; review round done, 13 entries graduated |
| [summary](./phase-06-close-out/summary.md) | Summary | COMPLETE | Run modes closed out — one word per run, --mode, config version 6 with repairs; review round done, 13 entries graduated |
| [doc-executive](./phase-06-close-out/doc-executive.md) | Doc (executive) | COMPLETE | One word per run now tells speccen how much the Architect is present |
| [doc-business](./phase-06-close-out/doc-business.md) | Doc (business) | COMPLETE | The Architect chooses one mode per run; speccen asks less or more from that choice |
| [doc-technical](./phase-06-close-out/doc-technical.md) | Doc (technical) | COMPLETE | One top-level mode (interactive, guided, supervised, autonomous), config version 6 with repairs, a value-rewriting upgrade, delegated-mode references and decisions.md |

### Phase 08 — Reference

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-08-reference/phase.md) | Phase | COMPLETE | Reference for the run-modes machinery — C4 descent, config and migration, decisions and why, testing and guardrails |
| [summary](./phase-08-reference/summary.md) | Summary | COMPLETE | Reference for the run-modes machinery — C4 descent, config and migration, decisions and why, testing and guardrails |
| [reference](./phase-08-reference/reference.md) | Reference | COMPLETE | Reference for the run-modes machinery — C4 descent, config and migration, decisions and why, testing and guardrails |

## Files

| File | Description |
|---|---|
| [gh-61-run-modes.md](./files/gh-61-run-modes.md) | The brief — GitHub issue #61 |
