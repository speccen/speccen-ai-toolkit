---
id: 2026-12-19.chesterton_fence_and_dependency_policy
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-19T12:31:18Z
updated: 2026-12-19T13:19:44Z
date: 2026-12-19T12:31:18Z
touches: [governing-workflow, gate-test, interview, retrospective, readme]
produced: [2026-12-19.decision_touches_adr_test, 2026-12-19.dependency_policy_evaluation_order, 2026-12-19.dependency_policy_generated_when_missing, 2026-12-19.dependency_policy_keeps_config_version, 2026-12-19.dependency_policy_set_by_project_file_only, 2026-12-19.fence_and_policy_procedures_in_references, 2026-12-19.fence_outcome_names_map_to_store_edges, 2026-12-19.fence_question_is_a_fence_record, 2026-12-19.fence_records_numbered_fr_in_decisions_file, 2026-12-19.fences_are_decided_adrs_and_active_decisions, 2026-12-19.gate_self_check_eighth_item_fences, 2026-12-19.graduation_fence_check_blocks_contradicting_promotion, 2026-12-19.interactive_fence_crossing_is_an_interview_question, 2026-12-19.invariants_1_and_12_extended, 2026-12-19.new_dependency_means_new_direct_package, 2026-12-19.newer_adr_wins_only_with_recorded_relation, 2026-12-19.policy_verdict_shown_as_guidance, 2026-12-19.quoted_why_comes_from_why_or_context, 2026-12-19.superseded_adr_marked_by_appended_section, 2026-12-19.unchecked_policy_rule_is_not_met, 2026-12-19.search_restated_rules_in_every_word_form, 2026-12-19.exhaustive_text_scan_reads_paragraphs, 2026-12-19.no_line_starts_with_bold_in_checked_text]
specification: ./specification.html
reference: ./reference.html
tests: ./test-register.md
---

# Chesterton fence and dependency policy

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | ADR precedence (an ADR beats the brief; a newer decided ADR beats an older one only through a recorded bypass or override; a pending ADR never beats a decided one); a fence record `FR-<n>` in `decisions.md`, in every mode, for every decision that touches a decided ADR, with outcomes per mode (comply, bypass = scoped override, override = supersession; the delegate never bypasses or overrides; a fence question stops a delegated run); self-check item 8 **Fences**; a committed, fail-safe `.speccen/dependency-policy.yaml` generated at Session Start and read by the delegate before it adds a dependency |
| **Outcome** | 17 planned tests green at level light; all suites and the guardrail check pass (lock 256 → 278); 2 local deviations decided under delegation |
| **Decided** | review round 2026-12-19 ("accept"): 20 ADRs decided as proposed, 24 delegated decisions adopted; 20 decisions and 3 lessons graduated |
| **Touches** | governing-workflow, gate-test, interview, retrospective, readme |
| **Origin bundle** | bundles/2026-12-19.chesterton_fence_and_dependency_policy (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Specification** | [specification.html](./specification.html) — intent |
| **Reference** | [reference.html](./reference.html) — outcome |
| **Builds on** | [2026-12-19.run_modes](../2026-12-19.run_modes/node.md) — part 1 of the run-modes redesign |
| **Produced** | [2026-12-19.decision_touches_adr_test](../../decisions/2026-12-19.decision_touches_adr_test.md) — A decision touches a decided ADR when it is about what the ADR decides, names or forbids |
| **Produced** | [2026-12-19.dependency_policy_evaluation_order](../../decisions/2026-12-19.dependency_policy_evaluation_order.md) — Policy order: deny, then allow, then every active rule must pass |
| **Produced** | [2026-12-19.dependency_policy_generated_when_missing](../../decisions/2026-12-19.dependency_policy_generated_when_missing.md) — The dependency policy file is generated at session start whenever it is missing |
| **Produced** | [2026-12-19.dependency_policy_keeps_config_version](../../decisions/2026-12-19.dependency_policy_keeps_config_version.md) — The dependency policy does not raise the config version |
| **Produced** | [2026-12-19.dependency_policy_set_by_project_file_only](../../decisions/2026-12-19.dependency_policy_set_by_project_file_only.md) — Only the committed project file sets the dependency policy |
| **Produced** | [2026-12-19.fence_and_policy_procedures_in_references](../../decisions/2026-12-19.fence_and_policy_procedures_in_references.md) — Fence rules stay in SKILL.md; the fence and policy procedures live in two new references |
| **Produced** | [2026-12-19.fence_outcome_names_map_to_store_edges](../../decisions/2026-12-19.fence_outcome_names_map_to_store_edges.md) — The fence outcomes keep the brief's words; the store keeps its edge names |
| **Produced** | [2026-12-19.fence_question_is_a_fence_record](../../decisions/2026-12-19.fence_question_is_a_fence_record.md) — A fence question is the fence record with outcome stop, put in the stop round |
| **Produced** | [2026-12-19.fence_records_numbered_fr_in_decisions_file](../../decisions/2026-12-19.fence_records_numbered_fr_in_decisions_file.md) — Fence records are FR-<n> entries in decisions.md, in every mode |
| **Produced** | [2026-12-19.fences_are_decided_adrs_and_active_decisions](../../decisions/2026-12-19.fences_are_decided_adrs_and_active_decisions.md) — Fences are the decided ADRs of the bundle and the active decisions of the durable store |
| **Produced** | [2026-12-19.gate_self_check_eighth_item_fences](../../decisions/2026-12-19.gate_self_check_eighth_item_fences.md) — The gate self-check gets an eighth item: fences |
| **Produced** | [2026-12-19.graduation_fence_check_blocks_contradicting_promotion](../../decisions/2026-12-19.graduation_fence_check_blocks_contradicting_promotion.md) — Close-out runs the fence check on every graduation candidate |
| **Produced** | [2026-12-19.interactive_fence_crossing_is_an_interview_question](../../decisions/2026-12-19.interactive_fence_crossing_is_an_interview_question.md) — In interactive and guided, a crossing is an interview question; the AI writes the fence record |
| **Produced** | [2026-12-19.invariants_1_and_12_extended](../../decisions/2026-12-19.invariants_1_and_12_extended.md) — Invariants 1 and 12 name the fence record, the policy file and the delegate's limits |
| **Produced** | [2026-12-19.new_dependency_means_new_direct_package](../../decisions/2026-12-19.new_dependency_means_new_direct_package.md) — A new dependency is a package the project did not reference before, added directly |
| **Produced** | [2026-12-19.newer_adr_wins_only_with_recorded_relation](../../decisions/2026-12-19.newer_adr_wins_only_with_recorded_relation.md) — A newer decided ADR beats an older one only through a recorded bypass or override |
| **Produced** | [2026-12-19.policy_verdict_shown_as_guidance](../../decisions/2026-12-19.policy_verdict_shown_as_guidance.md) — In interactive and guided, a dependency question shows the policy's verdict per rule |
| **Produced** | [2026-12-19.quoted_why_comes_from_why_or_context](../../decisions/2026-12-19.quoted_why_comes_from_why_or_context.md) — The quoted Why is a durable decision's Why row or a bundle ADR's Context row |
| **Produced** | [2026-12-19.superseded_adr_marked_by_appended_section](../../decisions/2026-12-19.superseded_adr_marked_by_appended_section.md) — An overridden bundle ADR is marked superseded by an appended section, never by an edit |
| **Produced** | [2026-12-19.unchecked_policy_rule_is_not_met](../../decisions/2026-12-19.unchecked_policy_rule_is_not_met.md) — A policy rule the delegate cannot check counts as not met |
| **Produced** | [2026-12-19.search_restated_rules_in_every_word_form](../../lessons/2026-12-19.search_restated_rules_in_every_word_form.md) — Search for a restated rule in every word form |
| **Produced** | [2026-12-19.exhaustive_text_scan_reads_paragraphs](../../lessons/2026-12-19.exhaustive_text_scan_reads_paragraphs.md) — An exhaustive text scan reads folded paragraphs and skips the text that defines the term |
| **Produced** | [2026-12-19.no_line_starts_with_bold_in_checked_text](../../lessons/2026-12-19.no_line_starts_with_bold_in_checked_text.md) — Do not wrap checked text so that a line starts with `**` |
| **Tests** | [test-register.md](./test-register.md) — every test, its class and its runs |
