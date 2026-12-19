---
type: Phase
phase: "06 — Close-out"
status: COMPLETE
description: Close-out under delegation — three outcome seeds, feature node with specification and test register, graduation proposal pending
---

<a id="phase-top"></a>
# Chesterton fence and dependency policy — Close-out

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied as | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="documentation"></a>
## Documentation

- Checklist: all 42 plan items ticked; none skipped ([Phase 04 plan](../phase-04-specification/phase.md#implementation-plan)).
- Outcome seeds: [doc-executive.md](./doc-executive.md), [doc-business.md](./doc-business.md), [doc-technical.md](./doc-technical.md) — each links its Phase 04 intent seed where one exists.
- Binding decisions: 20 · ADRs: 20 (decided 0, pending 20). Every binding DD (DD-1 … DD-19, DD-21) has its placeholder ADR; DD-20, DD-22, DD-23, DD-24 are local.
- Path 1 (overrides): none — no bundle ADR overrides a standing decision ([Phase 03 standing-ADR table](../phase-03-compliance-review/phase.md#compliance)).
- Fence check on the candidates (by hand; the check is new in this feature): no candidate contradicts an active durable decision.
- Feature node: `.speccen/features/2026-12-19.chesterton_fence_and_dependency_policy/node.md` (`produced: []` until the review round decides); specification and test register copied, their links pointed into the bundle; store `index.md` and `timeline.md` updated.
- Test register: `sync --write --final` → `ok`, exit 0.

<a id="graduation-proposal"></a>
## Graduation Proposal

Pending — the Architect decides each candidate in the review round. Nothing discretionary was written to `.speccen/`.

| # | Candidate | Evidence | Proposed |
|---|---|---|---|
| G-1 | [ADR 2026-12-19.fences_are_decided_adrs_and_active_decisions](../adrs/2026-12-19.fences_are_decided_adrs_and_active_decisions.md#decision) — Fences are every DECIDED bundle ADR and every active durable decision; never PENDING, never superseded | binding (B-1); DD-1 | promote, if the review decides ADR 2026-12-19.fences_are_decided_adrs_and_active_decisions |
| G-2 | [ADR 2026-12-19.dependency_policy_generated_when_missing](../adrs/2026-12-19.dependency_policy_generated_when_missing.md#decision) — Session Start Step 0 generates .speccen/dependency-policy.yaml whenever it is missing, whatever the config version | binding (B-1); DD-2 | promote, if the review decides ADR 2026-12-19.dependency_policy_generated_when_missing |
| G-3 | [ADR 2026-12-19.dependency_policy_set_by_project_file_only](../adrs/2026-12-19.dependency_policy_set_by_project_file_only.md#decision) — Only the committed project file .speccen/dependency-policy.yaml sets the policy; no bundle or local layer | binding (B-1, B-3); DD-3 | promote, if the review decides ADR 2026-12-19.dependency_policy_set_by_project_file_only |
| G-4 | [ADR 2026-12-19.unchecked_policy_rule_is_not_met](../adrs/2026-12-19.unchecked_policy_rule_is_not_met.md#decision) — A policy rule the delegate cannot check counts as not met; the dependency is refused and the run stops | binding (B-1); DD-4 | promote, if the review decides ADR 2026-12-19.unchecked_policy_rule_is_not_met |
| G-5 | [ADR 2026-12-19.fence_outcome_names_map_to_store_edges](../adrs/2026-12-19.fence_outcome_names_map_to_store_edges.md#decision) — Fence outcomes use comply, bypass and override; bypass is recorded with the overrides edge, override with supersedes | binding (B-1); DD-5 | promote, if the review decides ADR 2026-12-19.fence_outcome_names_map_to_store_edges |
| G-6 | [ADR 2026-12-19.quoted_why_comes_from_why_or_context](../adrs/2026-12-19.quoted_why_comes_from_why_or_context.md#decision) — A fence record quotes a durable decision's Why row or a bundle ADR's Context row; no new ADR row | binding (B-1); DD-6 | promote, if the review decides ADR 2026-12-19.quoted_why_comes_from_why_or_context |
| G-7 | [ADR 2026-12-19.superseded_adr_marked_by_appended_section](../adrs/2026-12-19.superseded_adr_marked_by_appended_section.md#decision) — An overridden bundle ADR gets an appended Superseded block; its frontmatter is never edited | binding (B-1, B-6); DD-7 | promote, if the review decides ADR 2026-12-19.superseded_adr_marked_by_appended_section |
| G-8 | [ADR 2026-12-19.fence_records_numbered_fr_in_decisions_file](../adrs/2026-12-19.fence_records_numbered_fr_in_decisions_file.md#decision) — Fence records are FR-<n> entries under ## Fence records in decisions.md, created in any mode | binding (B-1); DD-8 | promote, if the review decides ADR 2026-12-19.fence_records_numbered_fr_in_decisions_file |
| G-9 | [ADR 2026-12-19.dependency_policy_keeps_config_version](../adrs/2026-12-19.dependency_policy_keeps_config_version.md#decision) — speccen-config.yaml stays at version 6; the policy file has its own version 1 | binding (B-1); DD-9 | promote, if the review decides ADR 2026-12-19.dependency_policy_keeps_config_version |
| G-10 | [ADR 2026-12-19.decision_touches_adr_test](../adrs/2026-12-19.decision_touches_adr_test.md#decision) — A decision touches a decided ADR when it decides its subject, does what its consequences name, or changes what it names | binding (B-1); DD-10 | promote, if the review decides ADR 2026-12-19.decision_touches_adr_test |
| G-11 | [ADR 2026-12-19.fence_and_policy_procedures_in_references](../adrs/2026-12-19.fence_and_policy_procedures_in_references.md#decision) — Fence and policy rules in SKILL.md; procedures in references/fence-check.md and references/dependency-policy.md | binding (B-1); DD-11 | promote, if the review decides ADR 2026-12-19.fence_and_policy_procedures_in_references |
| G-12 | [ADR 2026-12-19.dependency_policy_evaluation_order](../adrs/2026-12-19.dependency_policy_evaluation_order.md#decision) — Policy order: no active rule refuses; deny refuses; allow admits subject to pin and max_new_per_run; else every active rule must pass | binding (B-1); DD-12 | promote, if the review decides ADR 2026-12-19.dependency_policy_evaluation_order |
| G-13 | [ADR 2026-12-19.new_dependency_means_new_direct_package](../adrs/2026-12-19.new_dependency_means_new_direct_package.md#decision) — A new dependency is a package first referenced directly; version changes and transitive packages are not counted | binding (B-1); DD-13 | promote, if the review decides ADR 2026-12-19.new_dependency_means_new_direct_package |
| G-14 | [ADR 2026-12-19.gate_self_check_eighth_item_fences](../adrs/2026-12-19.gate_self_check_eighth_item_fences.md#decision) — The gate self-check's eighth item, Fences, re-checks every new decision and placeholder ADR against the fences | binding (B-1); DD-14 | promote, if the review decides ADR 2026-12-19.gate_self_check_eighth_item_fences |
| G-15 | [ADR 2026-12-19.fence_question_is_a_fence_record](../adrs/2026-12-19.fence_question_is_a_fence_record.md#decision) — A fence question is the FR record with outcome stop, put in the stop round; never a placeholder ADR | binding (B-1); DD-15 | promote, if the review decides ADR 2026-12-19.fence_question_is_a_fence_record |
| G-16 | [ADR 2026-12-19.newer_adr_wins_only_with_recorded_relation](../adrs/2026-12-19.newer_adr_wins_only_with_recorded_relation.md#decision) — A newer decided ADR wins only through a recorded Supersedes row or scoped override; otherwise it is a fence crossing | binding (B-1, B-6); DD-16 | promote, if the review decides ADR 2026-12-19.newer_adr_wins_only_with_recorded_relation |
| G-17 | [ADR 2026-12-19.interactive_fence_crossing_is_an_interview_question](../adrs/2026-12-19.interactive_fence_crossing_is_an_interview_question.md#decision) — In interactive and guided a crossing is an interview question [FR-<n> \| keep the fence or move it?]; the AI writes the record | binding (B-1); DD-17 | promote, if the review decides ADR 2026-12-19.interactive_fence_crossing_is_an_interview_question |
| G-18 | [ADR 2026-12-19.policy_verdict_shown_as_guidance](../adrs/2026-12-19.policy_verdict_shown_as_guidance.md#decision) — A dependency question in interactive and guided carries one policy verdict line per new dependency; the Architect decides | binding (B-1); DD-18 | promote, if the review decides ADR 2026-12-19.policy_verdict_shown_as_guidance |
| G-19 | [ADR 2026-12-19.graduation_fence_check_blocks_contradicting_promotion](../adrs/2026-12-19.graduation_fence_check_blocks_contradicting_promotion.md#decision) — Close-out runs the fence check on every graduation candidate; a contradicting candidate graduates only as a bypass or after an override | binding (B-1); DD-19 | promote, if the review decides ADR 2026-12-19.graduation_fence_check_blocks_contradicting_promotion |
| G-20 | [ADR 2026-12-19.invariants_1_and_12_extended](../adrs/2026-12-19.invariants_1_and_12_extended.md#decision) — Invariant 1 allows fence records in any mode and the policy file once; Invariant 12 forbids the delegate to bypass, override or widen | binding (B-1); DD-21 | promote, if the review decides ADR 2026-12-19.invariants_1_and_12_extended |
| G-21 | Search for a restated rule in every word form | Phase 02 searched "new dependency"; the plural "No new dependencies" in the Implementation Constraints escaped it ([Deviation 1](../phase-05-implementation/phase.md#deviation-1)) | promote — lesson |
| G-22 | An exhaustive text scan reads folded paragraphs and excludes the text that defines the term | T-12's line scan failed on the planned Dependency policy text and on wrapped sentences ([Deviation 2](../phase-05-implementation/phase.md#deviation-2)); extends lesson run_error_checks_on_planned_text | promote — lesson |
| G-23 | Do not wrap a sentence so that a line starts with `**` | the tests' `fold` helper treats such a line as a list line and does not join it (Phase 05 implementation summary, text layout fix) | promote — lesson |

<a id="outcome"></a>
## Outcome

The core workflow is complete under delegation. The binding ADRs, the delegated decisions and the graduation proposal wait for the review round.

<a id="open-items"></a>
## Open Items

- The review round: 20 binding placeholder ADRs, 24 delegated decisions (6 `MATERIAL — unconfirmed`), 23 graduation candidates.
