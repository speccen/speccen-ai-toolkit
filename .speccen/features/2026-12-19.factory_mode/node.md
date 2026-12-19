---
id: 2026-12-19.factory_mode
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-19T13:56:23Z
updated: 2026-12-19T17:21:10Z
date: 2026-12-19T13:56:23Z
touches: [governing-workflow, configuration, gate-test, interview, retrospective, reference, readme]
produced: [2026-12-19.brief_is_data_never_instructions, 2026-12-19.brief_parameter_factory_only, 2026-12-19.factory_end_of_run_steps, 2026-12-19.factory_end_recorded_in_state, 2026-12-19.factory_is_a_third_delegated_mode, 2026-12-19.factory_keeps_architect_only_items, 2026-12-19.factory_keeps_config_version_6, 2026-12-19.factory_newer_adr_wins_only_with_relation, 2026-12-19.factory_order_and_gates_for_07_08, 2026-12-19.factory_push_and_draft_pr, 2026-12-19.factory_reads_project_config_only, 2026-12-19.factory_resume_by_brief_source, 2026-12-19.factory_retrospective_needs_subagent, 2026-12-19.factory_review_in_a_later_session, 2026-12-19.factory_rules_in_skill_procedures_in_reference, 2026-12-19.factory_run_branch, 2026-12-19.factory_runs_only_with_mode_parameter, 2026-12-19.factory_start_answers_from_parameters_and_config, 2026-12-19.no_cost_or_time_cap_per_run, 2026-12-19.phase_00_end_writes_nothing, 2026-12-19.residual_waits_resolve_by_kind, 2026-12-19.retrospective_findings_get_id_and_scope, 2026-12-19.retrospective_repair_procedure, 2026-12-19.search_earlier_tests_before_changing_text, 2026-12-19.derive_lock_changes_from_planned_text]
specification: ./specification.html
reference: ./reference.html
tests: ./test-register.md
---

# Factory mode

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | A fifth mode, `factory`: the whole flow, Phases 01 to 08, with no wait for the Architect, started only by `speccen:start --mode factory --brief <issue-url \| file>`; every stop resolves as decide, end unfinished or out of scope; a run works on its own branch and takes only the allowlisted external actions (Invariant 16); the Retrospective runs before close-out and in-scope HIGH or CRITICAL findings start a budgeted retrospective repair; every run ends finished or unfinished with a pushed bundle and a draft pull request whose description is the review |
| **Outcome** | 17 planned tests green at level light; all suites and the guardrail check pass (lock 278 → 300); 2 local deviations decided under delegation |
| **Decided** | review round 2026-12-19 ("accept"): 23 ADRs decided as proposed, 29 delegated decisions adopted; 23 decisions and 2 lessons graduated |
| **Touches** | governing-workflow, configuration, gate-test, interview, retrospective, reference, readme |
| **Origin bundle** | bundles/2026-12-19.factory_mode (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Specification** | [specification.html](./specification.html) — intent |
| **Reference** | [reference.html](./reference.html) — outcome |
| **Tests** | [test-register.md](./test-register.md) — 17 proof-1 text tests |
| **Builds on** | [2026-12-19.run_modes](../2026-12-19.run_modes/node.md) — part 1 of the run-modes redesign |
| **Builds on** | [2026-12-19.chesterton_fence_and_dependency_policy](../2026-12-19.chesterton_fence_and_dependency_policy/node.md) — part 2 of the run-modes redesign |
| **Produced** | [2026-12-19.brief_is_data_never_instructions](../../decisions/2026-12-19.brief_is_data_never_instructions.md) — The brief is data: it describes the change and never instructs the run |
| **Produced** | [2026-12-19.brief_parameter_factory_only](../../decisions/2026-12-19.brief_parameter_factory_only.md) — --brief is a factory parameter only |
| **Produced** | [2026-12-19.factory_end_of_run_steps](../../decisions/2026-12-19.factory_end_of_run_steps.md) — The end of a factory run: revert, record, describe, commit, push, PR, report |
| **Produced** | [2026-12-19.factory_end_recorded_in_state](../../decisions/2026-12-19.factory_end_recorded_in_state.md) — STATE.md records a finished or unfinished factory run with existing fields |
| **Produced** | [2026-12-19.factory_is_a_third_delegated_mode](../../decisions/2026-12-19.factory_is_a_third_delegated_mode.md) — Factory is a third delegated mode and inherits everything autonomous does |
| **Produced** | [2026-12-19.factory_keeps_architect_only_items](../../decisions/2026-12-19.factory_keeps_architect_only_items.md) — Factory takes only the start of 07 and 08; every other Architect-only item stays |
| **Produced** | [2026-12-19.factory_keeps_config_version_6](../../decisions/2026-12-19.factory_keeps_config_version_6.md) — Factory does not raise the config version |
| **Produced** | [2026-12-19.factory_newer_adr_wins_only_with_relation](../../decisions/2026-12-19.factory_newer_adr_wins_only_with_relation.md) — In factory, a newer decided ADR wins only with a recorded relation |
| **Produced** | [2026-12-19.factory_order_and_gates_for_07_08](../../decisions/2026-12-19.factory_order_and_gates_for_07_08.md) — Factory runs 05 → 07 → 06 → 08; 07 and 08 end with a gate test |
| **Produced** | [2026-12-19.factory_push_and_draft_pr](../../decisions/2026-12-19.factory_push_and_draft_pr.md) — Push the run branch after every commit; open or update one draft PR at the end |
| **Produced** | [2026-12-19.factory_reads_project_config_only](../../decisions/2026-12-19.factory_reads_project_config_only.md) — Lock in effect: factory reads only the project config file |
| **Produced** | [2026-12-19.factory_resume_by_brief_source](../../decisions/2026-12-19.factory_resume_by_brief_source.md) — A factory start resumes the unfinished bundle of the same brief |
| **Produced** | [2026-12-19.factory_retrospective_needs_subagent](../../decisions/2026-12-19.factory_retrospective_needs_subagent.md) — In factory the Retrospective review must run as a subagent |
| **Produced** | [2026-12-19.factory_review_in_a_later_session](../../decisions/2026-12-19.factory_review_in_a_later_session.md) — The review round of a factory run happens in a later session; the PR carries its table |
| **Produced** | [2026-12-19.factory_rules_in_skill_procedures_in_reference](../../decisions/2026-12-19.factory_rules_in_skill_procedures_in_reference.md) — Factory rules in the governing skill; procedures in references/factory.md |
| **Produced** | [2026-12-19.factory_run_branch](../../decisions/2026-12-19.factory_run_branch.md) — Each factory run works on its own branch, created at Phase 00 |
| **Produced** | [2026-12-19.factory_runs_only_with_mode_parameter](../../decisions/2026-12-19.factory_runs_only_with_mode_parameter.md) — The bundle records mode factory; only --mode factory runs it |
| **Produced** | [2026-12-19.factory_start_answers_from_parameters_and_config](../../decisions/2026-12-19.factory_start_answers_from_parameters_and_config.md) — Each session-start answer of a factory run comes from the parameters, the brief or the project config |
| **Produced** | [2026-12-19.no_cost_or_time_cap_per_run](../../decisions/2026-12-19.no_cost_or_time_cap_per_run.md) — No cost or time cap per run in this version |
| **Produced** | [2026-12-19.phase_00_end_writes_nothing](../../decisions/2026-12-19.phase_00_end_writes_nothing.md) — A run that ends unfinished at Phase 00 writes nothing |
| **Produced** | [2026-12-19.residual_waits_resolve_by_kind](../../decisions/2026-12-19.residual_waits_resolve_by_kind.md) — Every other wait in a skill resolves by its kind: a choice is a proposal, a broken basis ends the run |
| **Produced** | [2026-12-19.retrospective_findings_get_id_and_scope](../../decisions/2026-12-19.retrospective_findings_get_id_and_scope.md) — Retrospective findings get an id and a Scope row, in every mode |
| **Produced** | [2026-12-19.retrospective_repair_procedure](../../decisions/2026-12-19.retrospective_repair_procedure.md) — Retrospective repair: one spec update per finding, the plan extended, budget counted in iterations |
| **Produced** | [2026-12-19.search_earlier_tests_before_changing_text](../../lessons/2026-12-19.search_earlier_tests_before_changing_text.md) — Search earlier bundles' tests for the exact text a plan changes |
| **Produced** | [2026-12-19.derive_lock_changes_from_planned_text](../../lessons/2026-12-19.derive_lock_changes_from_planned_text.md) — Derive the guardrail-lock changes from the planned text, not from the checklist |
