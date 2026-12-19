---
id: 2026-12-19.run_modes
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-19T09:35:19Z
updated: 2026-12-19T10:23:30Z
date: 2026-12-19T09:35:19Z
touches: [governing-workflow, configuration, gate-test, interview, retrospective, code-review, readme]
produced: [2026-12-19.guided_exit_from_phase_01, 2026-12-19.guided_phase_01_gate_test, 2026-12-19.mode_parameter_at_bundle_creation, 2026-12-19.repairs_retrospective_key_added_now, 2026-12-19.v6_upgrade_rewrites_project_file_only, 2026-12-19.v5_bundle_files_mapped_with_kept_stops, 2026-12-19.per_phase_setup_dropped, 2026-12-19.invalid_repairs_values_count_lowest, 2026-12-19.delegated_reference_files_renamed, 2026-12-19.decisions_file_type_renamed, 2026-12-19.repairs_gate_budget, 2026-12-19.bulk_rename_rewrites_negative_assertions, 2026-12-19.verifier_claim_without_glob]
specification: ./specification.html
reference: ./reference.html
tests: ./test-register.md
---

# run modes

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | One word per run replaces `mode` + `stops`: `interactive` (was gated), `guided` (Phase 01 left by its gate test), `supervised` (was autonomous + ask), `autonomous` (was autonomous + proceed); `--mode` on `speccen:start`; config version 6 with a top-level `repairs:` block (`gate`, `tests`, `retrospective`) and no per-phase `mode`/`stops`/`fixes`; a version-6 upgrade that rewrites the project file and maps older bundle and local files when read (`v5-stops`); delegated-mode references renamed; `decisions.md` |
| **Outcome** | 13 planned tests green at level light; all suites and the guardrail check pass (lock 247 → 256); 1 local deviation decided under delegation |
| **Decided** | review round 2026-12-19: 10 ADRs decided as proposed, 16 delegated decisions adopted; 11 decisions (one supersedes the two fix-budget entries) and 2 lessons graduated; G-13 kept local |
| **Touches** | governing-workflow, configuration, gate-test, interview, retrospective, code-review, readme |
| **Origin bundle** | bundles/2026-12-19.run_modes (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Specification** | [specification.html](./specification.html) — intent |
| **Reference** | [reference.html](./reference.html) — outcome |
| **Produced** | [2026-12-19.guided_exit_from_phase_01](../../decisions/2026-12-19.guided_exit_from_phase_01.md) — In guided mode, Phase 01 keeps its closing question; the "yes" and the gate test start Phase 02 |
| **Produced** | [2026-12-19.guided_phase_01_gate_test](../../decisions/2026-12-19.guided_phase_01_gate_test.md) — In guided mode, the delegated gate test checks Phase 01 in place of the go signal |
| **Produced** | [2026-12-19.mode_parameter_at_bundle_creation](../../decisions/2026-12-19.mode_parameter_at_bundle_creation.md) — speccen:start --mode applies only when a bundle is created |
| **Produced** | [2026-12-19.repairs_retrospective_key_added_now](../../decisions/2026-12-19.repairs_retrospective_key_added_now.md) — repairs.retrospective exists from version 6, for factory only |
| **Produced** | [2026-12-19.v6_upgrade_rewrites_project_file_only](../../decisions/2026-12-19.v6_upgrade_rewrites_project_file_only.md) — The version-6 upgrade rewrites only the project file; other config files are mapped when read |
| **Produced** | [2026-12-19.v5_bundle_files_mapped_with_kept_stops](../../decisions/2026-12-19.v5_bundle_files_mapped_with_kept_stops.md) — Bundle files carry version: 6; older bundle files are mapped with the project's kept v5-stops |
| **Produced** | [2026-12-19.per_phase_setup_dropped](../../decisions/2026-12-19.per_phase_setup_dropped.md) — No per-phase mode: the setup "you own the specification and the accept" is dropped |
| **Produced** | [2026-12-19.invalid_repairs_values_count_lowest](../../decisions/2026-12-19.invalid_repairs_values_count_lowest.md) — An invalid repairs value counts as its lowest: gate 1, tests 1, retrospective 0 |
| **Produced** | [2026-12-19.delegated_reference_files_renamed](../../decisions/2026-12-19.delegated_reference_files_renamed.md) — The delegated-mode references are delegated-execution.md and references/delegated.md |
| **Produced** | [2026-12-19.decisions_file_type_renamed](../../decisions/2026-12-19.decisions_file_type_renamed.md) — The bundle decision record is decisions.md, type Decisions |
| **Produced** | [2026-12-19.repairs_gate_budget](../../decisions/2026-12-19.repairs_gate_budget.md) — The gate repair budget is repairs.gate: 1–10, default 5, an invalid value counts as 1 |
| **Produced** | [2026-12-19.bulk_rename_rewrites_negative_assertions](../../lessons/2026-12-19.bulk_rename_rewrites_negative_assertions.md) — A bulk path rename with sed also rewrites a test's negative assertion |
| **Produced** | [2026-12-19.verifier_claim_without_glob](../../lessons/2026-12-19.verifier_claim_without_glob.md) — A gate-check claim must not depend on a shell glob that can match nothing |
| **Tests** | [test-register.md](./test-register.md) — every test, its class and its runs |
