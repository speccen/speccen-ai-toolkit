---
type: Index
---

# Chesterton fence and dependency policy — Analysis Bundle

## Architecture Decision Records

| ADR | Date | Status | Description |
|---|---|---|---|
| [2026-12-19.decision_touches_adr_test](./adrs/2026-12-19.decision_touches_adr_test.md) | 2026-12-19 | PENDING | A decision touches a decided ADR when it decides its subject, does what its consequences name, or changes what it names |
| [2026-12-19.dependency_policy_evaluation_order](./adrs/2026-12-19.dependency_policy_evaluation_order.md) | 2026-12-19 | PENDING | Policy order: no active rule refuses; deny refuses; allow admits subject to pin and max_new_per_run; else every active rule must pass |
| [2026-12-19.dependency_policy_generated_when_missing](./adrs/2026-12-19.dependency_policy_generated_when_missing.md) | 2026-12-19 | PENDING | Session Start Step 0 generates .speccen/dependency-policy.yaml whenever it is missing, whatever the config version |
| [2026-12-19.dependency_policy_keeps_config_version](./adrs/2026-12-19.dependency_policy_keeps_config_version.md) | 2026-12-19 | PENDING | speccen-config.yaml stays at version 6; the policy file has its own version 1 |
| [2026-12-19.dependency_policy_set_by_project_file_only](./adrs/2026-12-19.dependency_policy_set_by_project_file_only.md) | 2026-12-19 | PENDING | Only the committed project file .speccen/dependency-policy.yaml sets the policy; no bundle or local layer |
| [2026-12-19.fence_and_policy_procedures_in_references](./adrs/2026-12-19.fence_and_policy_procedures_in_references.md) | 2026-12-19 | PENDING | Fence and policy rules in SKILL.md; procedures in references/fence-check.md and references/dependency-policy.md |
| [2026-12-19.fence_outcome_names_map_to_store_edges](./adrs/2026-12-19.fence_outcome_names_map_to_store_edges.md) | 2026-12-19 | PENDING | Fence outcomes use comply, bypass and override; bypass is recorded with the overrides edge, override with supersedes |
| [2026-12-19.fence_question_is_a_fence_record](./adrs/2026-12-19.fence_question_is_a_fence_record.md) | 2026-12-19 | PENDING | A fence question is the FR record with outcome stop, put in the stop round; never a placeholder ADR |
| [2026-12-19.fence_records_numbered_fr_in_decisions_file](./adrs/2026-12-19.fence_records_numbered_fr_in_decisions_file.md) | 2026-12-19 | PENDING | Fence records are FR-<n> entries under |
| [2026-12-19.fences_are_decided_adrs_and_active_decisions](./adrs/2026-12-19.fences_are_decided_adrs_and_active_decisions.md) | 2026-12-19 | PENDING | Fences are every DECIDED bundle ADR and every active durable decision; never PENDING, never superseded |
| [2026-12-19.gate_self_check_eighth_item_fences](./adrs/2026-12-19.gate_self_check_eighth_item_fences.md) | 2026-12-19 | PENDING | The gate self-check's eighth item, Fences, re-checks every new decision and placeholder ADR against the fences |
| [2026-12-19.new_dependency_means_new_direct_package](./adrs/2026-12-19.new_dependency_means_new_direct_package.md) | 2026-12-19 | PENDING | A new dependency is a package first referenced directly; version changes and transitive packages are not counted |
| [2026-12-19.newer_adr_wins_only_with_recorded_relation](./adrs/2026-12-19.newer_adr_wins_only_with_recorded_relation.md) | 2026-12-19 | PENDING | A newer decided ADR wins only through a recorded Supersedes row or scoped override; otherwise it is a fence crossing |
| [2026-12-19.quoted_why_comes_from_why_or_context](./adrs/2026-12-19.quoted_why_comes_from_why_or_context.md) | 2026-12-19 | PENDING | A fence record quotes a durable decision's Why row or a bundle ADR's Context row; no new ADR row |
| [2026-12-19.superseded_adr_marked_by_appended_section](./adrs/2026-12-19.superseded_adr_marked_by_appended_section.md) | 2026-12-19 | PENDING | An overridden bundle ADR gets an appended Superseded block; its frontmatter is never edited |
| [2026-12-19.unchecked_policy_rule_is_not_met](./adrs/2026-12-19.unchecked_policy_rule_is_not_met.md) | 2026-12-19 | PENDING | A policy rule the delegate cannot check counts as not met; the dependency is refused and the run stops |

## Bundle Control

| File | Type | Description |
|---|---|---|
| [STATE](./STATE.md) | State | Live workflow state |
| [log](./log.md) | Log | Prompt log & transition history |
| [decisions](./decisions.md) | Decisions | Decisions taken under delegation — review, adopt or override |
| [speccen-config](./speccen-config.yaml) | Config | Bundle overrides of the project configuration |

## Phases

### Phase 01 — Feature Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | Protect decided ADRs with a Chesterton fence check, add ADR precedence rules, and let a committed dependency policy say which dependencies the delegate may add |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Feature understood — ADR precedence, a Chesterton fence record in every mode, and a committed fail-safe dependency policy for the delegate |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | Where the ADR precedence, the fence check and the dependency policy land in the skills — the seams exist; the brief's terms collide with the store's edge names |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | Every part of the request has a seam in the skills; the brief's bypass/override collide with the store's override/supersession names |

### Phase 03 — Compliance & Review

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-03-compliance-review/phase.md) | Phase | COMPLETE | Ready for Specification — no Architect ADR to process; 16 binding placeholders (DD-1 … DD-16); no standing decision crossed; all Phase 01–02 open items settled or carried to Phase 04 |
| [summary](./phase-03-compliance-review/summary.md) | Summary | COMPLETE | Definition of Ready satisfied — 16 binding placeholders for the review round, no standing decision crossed, open items settled or carried to Phase 04 |

## Files

| File | Description |
|---|---|
| [gh-62-chesterton-fence-and-dependency-policy.md](./files/gh-62-chesterton-fence-and-dependency-policy.md) | GitHub issue |
