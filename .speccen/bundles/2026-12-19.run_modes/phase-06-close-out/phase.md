---
type: Phase
phase: "06 — Close-out"
status: COMPLETE
description: Close-out under delegation — three outcome documents, feature node with specification and test register; review round done, 13 entries graduated
---

<a id="phase-top"></a>
# run modes — Close-out

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied as | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="documentation"></a>
## Documentation

- Checklist: 54 items in the Implementation Plan, all ticked; none skipped.
- Outcome documents: [doc-executive.md](./doc-executive.md), [doc-business.md](./doc-business.md), [doc-technical.md](./doc-technical.md) — the first two reconcile against the [Phase 04 intent seeds](../phase-04-specification/doc-executive.md) (delivered as intended).
- Binding decisions: 10 · ADRs: 10 (decided 10, pending 0) — DD-1 … DD-6, DD-8, DD-10, DD-11, DD-12, each with its binding placeholder ADR; no binding decision without an ADR.
- Path 1 (overrides): none — no bundle ADR overrides a standing ADR (Phase 03 → Compliance Iterations).
- Feature node: `.speccen/features/2026-12-19.run_modes/node.md` (spine; `produced` lists the 13 graduated entries); specification and test register copied; store `index.md` and `timeline.md` regenerated.
- Test register: regenerated with `--final` at close-out — `ok`, 0 divergences.

<a id="graduation-proposal"></a>
## Graduation Proposal

Decided by the Architect in the review round (log.md 10:53, "yes" to 06/1 … 06/30): G-1 … G-12 and G-14 promoted, G-13 kept local.

| # | Candidate | Kind | Evidence | Proposed |
|---|---|---|---|---|
| G-1 | ADR [2026-12-19.guided_exit_from_phase_01](../adrs/2026-12-19.guided_exit_from_phase_01.md) \| In guided mode, how is Phase 01 left? | decision | binding (B-1) — binds later runs; DD-1 | promote, if the review decides ADR 2026-12-19.guided_exit_from_phase_01 |
| G-2 | ADR [2026-12-19.guided_phase_01_gate_test](../adrs/2026-12-19.guided_phase_01_gate_test.md) \| In guided mode, which check replaces the go signal at 01 → 02? | decision | binding (B-1) — binds later runs; DD-2 | promote, if the review decides ADR 2026-12-19.guided_phase_01_gate_test |
| G-3 | ADR [2026-12-19.mode_parameter_at_bundle_creation](../adrs/2026-12-19.mode_parameter_at_bundle_creation.md) \| When does speccen:start --mode apply? | decision | binding (B-1) — binds later runs; DD-3 | promote, if the review decides ADR 2026-12-19.mode_parameter_at_bundle_creation |
| G-4 | ADR [2026-12-19.repairs_retrospective_key_added_now](../adrs/2026-12-19.repairs_retrospective_key_added_now.md) \| Is repairs.retrospective added in version 6? | decision | binding (B-1) — binds later runs; DD-4 | promote, if the review decides ADR 2026-12-19.repairs_retrospective_key_added_now |
| G-5 | ADR [2026-12-19.v6_upgrade_rewrites_project_file_only](../adrs/2026-12-19.v6_upgrade_rewrites_project_file_only.md) \| Which config files does the version-6 migration rewrite? | decision | binding (B-1) — binds later runs; DD-5 | promote, if the review decides ADR 2026-12-19.v6_upgrade_rewrites_project_file_only |
| G-6 | ADR [2026-12-19.v5_bundle_files_mapped_with_kept_stops](../adrs/2026-12-19.v5_bundle_files_mapped_with_kept_stops.md) \| How is a v5 bundle config file told apart and mapped? | decision | binding (B-1) — binds later runs; DD-6 | promote, if the review decides ADR 2026-12-19.v5_bundle_files_mapped_with_kept_stops |
| G-7 | ADR [2026-12-19.per_phase_setup_dropped](../adrs/2026-12-19.per_phase_setup_dropped.md) \| Is the per-phase setup "you own the specification and the accept" dropped? | decision | binding (B-5) — binds later runs; DD-8 | promote, if the review decides ADR 2026-12-19.per_phase_setup_dropped |
| G-8 | ADR [2026-12-19.invalid_repairs_values_count_lowest](../adrs/2026-12-19.invalid_repairs_values_count_lowest.md) \| What does an invalid repairs value count as? | decision | binding (B-1) — binds later runs; DD-10 | promote, if the review decides ADR 2026-12-19.invalid_repairs_values_count_lowest |
| G-9 | ADR [2026-12-19.delegated_reference_files_renamed](../adrs/2026-12-19.delegated_reference_files_renamed.md) \| Are the autonomous reference files renamed for delegated modes? | decision | binding (B-1) — binds later runs; DD-11 | promote, if the review decides ADR 2026-12-19.delegated_reference_files_renamed |
| G-10 | ADR [2026-12-19.decisions_file_type_renamed](../adrs/2026-12-19.decisions_file_type_renamed.md) \| Does the renamed decisions file change its type to Decisions? | decision | binding (B-1) — binds later runs; DD-12 | promote, if the review decides ADR 2026-12-19.decisions_file_type_renamed |
| G-11 | lesson \| A bulk path rename with sed also rewrites a test's negative assertion | lesson | happened in Phase 05: `assertFalse(… "autonomous-execution.md" …)` became a check on the new file (restored by `git checkout`); applies to every rename | promote |
| G-12 | lesson \| A gate-check claim must not depend on a shell glob that can match nothing | lesson | Phase 05 verifier, K-3: zsh stopped `ls` with "no matches found"; applies to every verifier claim | promote |
| G-13 | lesson \| A scan test fails when its qualifier wraps to the next line | lesson | Phase 05: T-12's stray scan hit two wrapped lines; narrow — one test style | keep local |
| G-14 | decisions `2026-11-11.fix_budget_ceiling_10`, `2026-11-12.fix_budget_default_5` \| supersede to name `repairs.gate` | decision (superseding) | the standing entries name `fixes`, which version 6 removes; their rule is unchanged | promote a superseding entry, if the review decides ADR 2026-12-19.invalid_repairs_values_count_lowest |

<a id="open-items"></a>
## Open Items

- Review round done: 10 ADRs decided as proposed (compliance responses appended), 16 delegated decisions ADOPTED, 13 entries graduated; the two fix-budget entries superseded by `2026-12-19.repairs_gate_budget`.
- `tests/sdd-implementation` is not in CI (DD-15).

<a id="outcome"></a>
## Outcome

The run modes feature is closed out: three outcome seeds, the feature node with its specification and test register, and a completed review: 10 ADRs decided, 16 delegated decisions adopted, 13 entries graduated.
