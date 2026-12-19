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
- Binding decisions: 20 · ADRs: 20 (decided 20, pending 0). Every binding DD (DD-1 … DD-19, DD-21) has its placeholder ADR; DD-20, DD-22, DD-23, DD-24 are local.
- Path 1 (overrides): none — no bundle ADR overrides a standing decision ([Phase 03 standing-ADR table](../phase-03-compliance-review/phase.md#compliance)).
- Fence check on the candidates (by hand; the check is new in this feature): no candidate contradicts an active durable decision.
- Feature node: `.speccen/features/2026-12-19.chesterton_fence_and_dependency_policy/node.md` (`produced: []` until the review round decides); specification and test register copied, their links pointed into the bundle; store `index.md` and `timeline.md` updated.
- Test register: `sync --write --final` → `ok`, exit 0.

<a id="graduation-proposal"></a>
## Graduation Proposal

Decided in the review round (06/25 – 06/47, "accept", log.md 14:09): all 23 candidates promoted — 20 decisions and 3 lessons written to `.speccen/`.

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

<a id="review-round"></a>
## Review round

**Round 1** — put to the Architect, log.md ("review round"). Closing question: "Record these decisions into their ADRs? — yes / not yet".

**Answer:** Architect: "accept" (log.md 14:09) — taken as "yes" to every proposed answer (06/1 – 06/47) and to the closing question. 20 ADRs scribed DECIDED with their compliance responses; DD-1 … DD-24 ADOPTED; G-1 … G-23 promoted.

| # | Question | Why it matters | Proposed |
|---|---|---|---|
| 06/1 | [ADR dependency_policy_set_by_project_file_only \| Can only the committed project file set the dependency policy (no bundle or personal layer)?](../adrs/2026-12-19.dependency_policy_set_by_project_file_only.md#decision) | binding (B-1, B-3); settles [DD-3](../decisions.md#dd-3) | yes — MATERIAL, unconfirmed |
| 06/2 | [ADR superseded_adr_marked_by_appended_section \| Is an overridden bundle ADR marked superseded by an appended `## Superseded` block, never by an edit?](../adrs/2026-12-19.superseded_adr_marked_by_appended_section.md#decision) | binding (B-1, B-6); settles [DD-7](../decisions.md#dd-7) | yes — MATERIAL, unconfirmed |
| 06/3 | [ADR decision_touches_adr_test \| Does a decision touch an ADR when it decides its subject, does what its Consequences name, or changes a file, key or rule it names — and when unsure?](../adrs/2026-12-19.decision_touches_adr_test.md#decision) | binding (B-1); settles [DD-10](../decisions.md#dd-10) | yes — MATERIAL, unconfirmed |
| 06/4 | [ADR dependency_policy_evaluation_order \| Is the policy order: no active rule → refuse; deny → refuse; allow → admit (still `pin`, `max_new_per_run`); else every active rule must pass?](../adrs/2026-12-19.dependency_policy_evaluation_order.md#decision) | binding (B-1); settles [DD-12](../decisions.md#dd-12) | yes — MATERIAL, unconfirmed |
| 06/5 | [ADR new_dependency_means_new_direct_package \| Is a new dependency a package first referenced directly (not version changes, not transitive)?](../adrs/2026-12-19.new_dependency_means_new_direct_package.md#decision) | binding (B-1); settles [DD-13](../decisions.md#dd-13) | yes — MATERIAL, unconfirmed |
| 06/6 | [ADR newer_adr_wins_only_with_recorded_relation \| Does a newer decided ADR win only through a recorded Supersedes row or scoped override?](../adrs/2026-12-19.newer_adr_wins_only_with_recorded_relation.md#decision) | binding (B-1, B-6); settles [DD-16](../decisions.md#dd-16) | yes — MATERIAL, unconfirmed |
| 06/7 | [ADR fences_are_decided_adrs_and_active_decisions \| Are the fences every DECIDED bundle ADR and every active store decision (never PENDING, never superseded)?](../adrs/2026-12-19.fences_are_decided_adrs_and_active_decisions.md#decision) | binding (B-1); settles [DD-1](../decisions.md#dd-1) | yes |
| 06/8 | [ADR dependency_policy_generated_when_missing \| Does Step 0 generate the policy file whenever it is missing, whatever the config version?](../adrs/2026-12-19.dependency_policy_generated_when_missing.md#decision) | binding (B-1); settles [DD-2](../decisions.md#dd-2) | yes |
| 06/9 | [ADR unchecked_policy_rule_is_not_met \| Does a policy rule the delegate cannot check count as not met (refuse and stop)?](../adrs/2026-12-19.unchecked_policy_rule_is_not_met.md#decision) | binding (B-1); settles [DD-4](../decisions.md#dd-4) | yes |
| 06/10 | [ADR fence_outcome_names_map_to_store_edges \| Do the outcomes use comply / bypass / override, with bypass on the `overrides` edge and override on `supersedes`?](../adrs/2026-12-19.fence_outcome_names_map_to_store_edges.md#decision) | binding (B-1); settles [DD-5](../decisions.md#dd-5) | yes |
| 06/11 | [ADR quoted_why_comes_from_why_or_context \| Does a fence record quote the whole Why row (store) or Context row (bundle ADR), with no new ADR row?](../adrs/2026-12-19.quoted_why_comes_from_why_or_context.md#decision) | binding (B-1); settles [DD-6](../decisions.md#dd-6) | yes |
| 06/12 | [ADR fence_records_numbered_fr_in_decisions_file \| Are fence records `FR-<n>` under `## Fence records` in `decisions.md`, in every mode?](../adrs/2026-12-19.fence_records_numbered_fr_in_decisions_file.md#decision) | binding (B-1); settles [DD-8](../decisions.md#dd-8) | yes |
| 06/13 | [ADR dependency_policy_keeps_config_version \| Does the config stay at version 6, with the policy carrying its own `version: 1`?](../adrs/2026-12-19.dependency_policy_keeps_config_version.md#decision) | binding (B-1); settles [DD-9](../decisions.md#dd-9) | yes |
| 06/14 | [ADR fence_and_policy_procedures_in_references \| Do the rules stay in SKILL.md, with procedures in `fence-check.md` and `dependency-policy.md`?](../adrs/2026-12-19.fence_and_policy_procedures_in_references.md#decision) | binding (B-1); settles [DD-11](../decisions.md#dd-11) | yes |
| 06/15 | [ADR gate_self_check_eighth_item_fences \| Is the gate re-check an eighth self-check item, Fences?](../adrs/2026-12-19.gate_self_check_eighth_item_fences.md#decision) | binding (B-1); settles [DD-14](../decisions.md#dd-14) | yes |
| 06/16 | [ADR fence_question_is_a_fence_record \| Is the fence question the FR record itself (outcome `stop — fence question`), never a placeholder ADR?](../adrs/2026-12-19.fence_question_is_a_fence_record.md#decision) | binding (B-1); settles [DD-15](../decisions.md#dd-15) | yes |
| 06/17 | [ADR interactive_fence_crossing_is_an_interview_question \| In interactive and guided, is a crossing an interview question `[FR-<n> \| keep the fence or move it?]`, recorded by the AI?](../adrs/2026-12-19.interactive_fence_crossing_is_an_interview_question.md#decision) | binding (B-1); settles [DD-17](../decisions.md#dd-17) | yes |
| 06/18 | [ADR policy_verdict_shown_as_guidance \| In interactive and guided, does a dependency question carry one policy verdict line per dependency?](../adrs/2026-12-19.policy_verdict_shown_as_guidance.md#decision) | binding (B-1); settles [DD-18](../decisions.md#dd-18) | yes |
| 06/19 | [ADR graduation_fence_check_blocks_contradicting_promotion \| Does close-out run the fence check on every candidate, so a contradicting one graduates only as a bypass or after an override?](../adrs/2026-12-19.graduation_fence_check_blocks_contradicting_promotion.md#decision) | binding (B-1); settles [DD-19](../decisions.md#dd-19) | yes |
| 06/20 | [ADR invariants_1_and_12_extended \| Do Invariants 1 and 12 and the Architect-only list name the fence records, the policy file and the delegate's limits?](../adrs/2026-12-19.invariants_1_and_12_extended.md#decision) | binding (B-1); settles [DD-21](../decisions.md#dd-21) | yes |
| 06/21 | [DD-20 \| The README describes fences and the policy and holds no copy of the policy template](../decisions.md#dd-20) | local; adopt, override or later | adopt |
| 06/22 | [DD-22 \| The change does not add `tests/sdd-implementation` to CI](../decisions.md#dd-22) | local; adopt, override or later | adopt |
| 06/23 | [DD-23 \| Deviation 1: the Implementation Constraints line names the policy](../decisions.md#dd-23) | local; adopt, override or later | adopt |
| 06/24 | [DD-24 \| Deviation 2: T-12's exhaustive scan reads paragraphs, not lines, and skips the text that defines the policy](../decisions.md#dd-24) | local; adopt, override or later | adopt |
| 06/25 | [G-1 \| promote ADR fences_are_decided_adrs_and_active_decisions](./phase.md#graduation-proposal) | binding — promotion candidate | promote, if 06/7 decides it |
| 06/26 | [G-2 \| promote ADR dependency_policy_generated_when_missing](./phase.md#graduation-proposal) | binding — promotion candidate | promote, if 06/8 decides it |
| 06/27 | [G-3 \| promote ADR dependency_policy_set_by_project_file_only](./phase.md#graduation-proposal) | binding — promotion candidate | promote, if 06/1 decides it |
| 06/28 | [G-4 \| promote ADR unchecked_policy_rule_is_not_met](./phase.md#graduation-proposal) | binding — promotion candidate | promote, if 06/9 decides it |
| 06/29 | [G-5 \| promote ADR fence_outcome_names_map_to_store_edges](./phase.md#graduation-proposal) | binding — promotion candidate | promote, if 06/10 decides it |
| 06/30 | [G-6 \| promote ADR quoted_why_comes_from_why_or_context](./phase.md#graduation-proposal) | binding — promotion candidate | promote, if 06/11 decides it |
| 06/31 | [G-7 \| promote ADR superseded_adr_marked_by_appended_section](./phase.md#graduation-proposal) | binding — promotion candidate | promote, if 06/2 decides it |
| 06/32 | [G-8 \| promote ADR fence_records_numbered_fr_in_decisions_file](./phase.md#graduation-proposal) | binding — promotion candidate | promote, if 06/12 decides it |
| 06/33 | [G-9 \| promote ADR dependency_policy_keeps_config_version](./phase.md#graduation-proposal) | binding — promotion candidate | promote, if 06/13 decides it |
| 06/34 | [G-10 \| promote ADR decision_touches_adr_test](./phase.md#graduation-proposal) | binding — promotion candidate | promote, if 06/3 decides it |
| 06/35 | [G-11 \| promote ADR fence_and_policy_procedures_in_references](./phase.md#graduation-proposal) | binding — promotion candidate | promote, if 06/14 decides it |
| 06/36 | [G-12 \| promote ADR dependency_policy_evaluation_order](./phase.md#graduation-proposal) | binding — promotion candidate | promote, if 06/4 decides it |
| 06/37 | [G-13 \| promote ADR new_dependency_means_new_direct_package](./phase.md#graduation-proposal) | binding — promotion candidate | promote, if 06/5 decides it |
| 06/38 | [G-14 \| promote ADR gate_self_check_eighth_item_fences](./phase.md#graduation-proposal) | binding — promotion candidate | promote, if 06/15 decides it |
| 06/39 | [G-15 \| promote ADR fence_question_is_a_fence_record](./phase.md#graduation-proposal) | binding — promotion candidate | promote, if 06/16 decides it |
| 06/40 | [G-16 \| promote ADR newer_adr_wins_only_with_recorded_relation](./phase.md#graduation-proposal) | binding — promotion candidate | promote, if 06/6 decides it |
| 06/41 | [G-17 \| promote ADR interactive_fence_crossing_is_an_interview_question](./phase.md#graduation-proposal) | binding — promotion candidate | promote, if 06/17 decides it |
| 06/42 | [G-18 \| promote ADR policy_verdict_shown_as_guidance](./phase.md#graduation-proposal) | binding — promotion candidate | promote, if 06/18 decides it |
| 06/43 | [G-19 \| promote ADR graduation_fence_check_blocks_contradicting_promotion](./phase.md#graduation-proposal) | binding — promotion candidate | promote, if 06/19 decides it |
| 06/44 | [G-20 \| promote ADR invariants_1_and_12_extended](./phase.md#graduation-proposal) | binding — promotion candidate | promote, if 06/20 decides it |
| 06/45 | [G-21 \| lesson: Search for a restated rule in every word form](./phase.md#graduation-proposal) | Phase 05 deviations / layout fix | promote |
| 06/46 | [G-22 \| lesson: An exhaustive text scan reads folded paragraphs and excludes the text that defines the term](./phase.md#graduation-proposal) | Phase 05 deviations / layout fix | promote |
| 06/47 | [G-23 \| lesson: Do not wrap a sentence so that a line starts with `**`](./phase.md#graduation-proposal) | Phase 05 deviations / layout fix | promote |

<a id="outcome"></a>
## Outcome

The core workflow is complete under delegation. The binding ADRs, the delegated decisions and the graduation proposal wait for the review round.

<a id="open-items"></a>
## Open Items

- none — the review round is decided.
