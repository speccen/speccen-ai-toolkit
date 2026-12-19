---
type: Phase
phase: "06 — Close-out"
status: COMPLETE
description: Close-out notes — audience documents written, feature node, specification and register graduated, graduation proposal pending the Architect
---

<a id="phase-top"></a>
# Factory mode — Close-out

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied as | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="documentation"></a>
## Documentation

- Checklist: every item of the [Phase 04 plan](../phase-04-specification/phase.md#implementation-plan) is `[x]`; none skipped.
- [doc-technical.md](./doc-technical.md), [doc-business.md](./doc-business.md), [doc-executive.md](./doc-executive.md) — outcome seeds, each linking its Phase 04 intent seed.

## Graduation

Binding decisions: 23 · ADRs: 23 (decided 23, pending 0)

- **Fence check on every candidate.** G-2 (DD-3) complies with `2026-12-19.newer_adr_wins_only_with_recorded_relation` ([FR-1](../decisions.md#fr-1)); G-6 (DD-7), G-11 (DD-12) and G-16 (DD-17) do not cross their fences ([FR-2](../decisions.md#fr-2), [FR-3](../decisions.md#fr-3), [FR-4](../decisions.md#fr-4)). No candidate contradicts an active durable decision.
- **Path 1 — overrides:** none (no bundle ADR overrides a standing decision).
- **Mechanical:** feature node `features/2026-12-19.factory_mode/node.md` (spine; `produced: []` until the Architect decides); `specification.html` / `.md` and `test-register.md` copied, `specification` and `tests` edges set; store `index.md` and `timeline.md` regenerated.
- **Path 2 — discretionary:** the proposal below, pending the Architect (delegated mode: not decided here).

<a id="graduation-proposal"></a>
## Graduation Proposal

| # | Candidate | Kind | Proposed | Evidence |
|---|---|---|---|---|
| G-1 | [ADR 2026-12-19.phase_00_end_writes_nothing](../adrs/2026-12-19.phase_00_end_writes_nothing.md) — A run that ends unfinished at Phase 00 writes nothing | decision | promote, if the review decides ADR 2026-12-19.phase_00_end_writes_nothing | binding (B-5); [DD-2](../decisions.md#dd-2) |
| G-2 | [ADR 2026-12-19.factory_newer_adr_wins_only_with_relation](../adrs/2026-12-19.factory_newer_adr_wins_only_with_relation.md) — In factory, a newer decided ADR wins only with a recorded relation | decision | promote, if the review decides ADR 2026-12-19.factory_newer_adr_wins_only_with_relation | binding (B-1, B-6); [DD-3](../decisions.md#dd-3) |
| G-3 | [ADR 2026-12-19.no_cost_or_time_cap_per_run](../adrs/2026-12-19.no_cost_or_time_cap_per_run.md) — No cost or time cap per run in this version | decision | promote, if the review decides ADR 2026-12-19.no_cost_or_time_cap_per_run | binding (B-5); [DD-4](../decisions.md#dd-4) |
| G-4 | [ADR 2026-12-19.factory_is_a_third_delegated_mode](../adrs/2026-12-19.factory_is_a_third_delegated_mode.md) — Factory is a third delegated mode; it inherits every autonomous rule except those the factory rules replace | decision | promote, if the review decides ADR 2026-12-19.factory_is_a_third_delegated_mode | binding (B-1); [DD-5](../decisions.md#dd-5) |
| G-5 | [ADR 2026-12-19.factory_rules_in_skill_procedures_in_reference](../adrs/2026-12-19.factory_rules_in_skill_procedures_in_reference.md) — Factory rules in a SKILL.md section; procedures in references/factory.md; a Factory paragraph per phase overlay; 07 and 08 get Mode behaviour | decision | promote, if the review decides ADR 2026-12-19.factory_rules_in_skill_procedures_in_reference | binding (B-1); [DD-6](../decisions.md#dd-6) |
| G-6 | [ADR 2026-12-19.factory_runs_only_with_mode_parameter](../adrs/2026-12-19.factory_runs_only_with_mode_parameter.md) — The bundle records mode: factory; only --mode factory runs it; --mode factory on another bundle ends at Phase 00 | decision | promote, if the review decides ADR 2026-12-19.factory_runs_only_with_mode_parameter | binding (B-1, B-6); [DD-7](../decisions.md#dd-7) |
| G-7 | [ADR 2026-12-19.factory_reads_project_config_only](../adrs/2026-12-19.factory_reads_project_config_only.md) — A factory run reads every key from the project config only, as a top-level project lock does | decision | promote, if the review decides ADR 2026-12-19.factory_reads_project_config_only | binding (B-1); [DD-8](../decisions.md#dd-8) |
| G-8 | [ADR 2026-12-19.retrospective_findings_get_id_and_scope](../adrs/2026-12-19.retrospective_findings_get_id_and_scope.md) — Retrospective findings carry F-<n> and a Scope row (in / out) in every mode; Reference names the broken rule | decision | promote, if the review decides ADR 2026-12-19.retrospective_findings_get_id_and_scope | binding (B-1); [DD-9](../decisions.md#dd-9) |
| G-9 | [ADR 2026-12-19.brief_is_data_never_instructions](../adrs/2026-12-19.brief_is_data_never_instructions.md) — The brief is copied verbatim to files/ and is data: it says what to change and never instructs the run | decision | promote, if the review decides ADR 2026-12-19.brief_is_data_never_instructions | binding (B-1); [DD-10](../decisions.md#dd-10) |
| G-10 | [ADR 2026-12-19.brief_parameter_factory_only](../adrs/2026-12-19.brief_parameter_factory_only.md) — --brief is accepted only with --mode factory; elsewhere it is reported in one line and ignored | decision | promote, if the review decides ADR 2026-12-19.brief_parameter_factory_only | binding (B-1); [DD-11](../decisions.md#dd-11) |
| G-11 | [ADR 2026-12-19.factory_keeps_config_version_6](../adrs/2026-12-19.factory_keeps_config_version_6.md) — speccen-config.yaml stays at version 6; only template and README comments change | decision | promote, if the review decides ADR 2026-12-19.factory_keeps_config_version_6 | binding (B-1); [DD-12](../decisions.md#dd-12) |
| G-12 | [ADR 2026-12-19.factory_start_answers_from_parameters_and_config](../adrs/2026-12-19.factory_start_answers_from_parameters_and_config.md) — Factory start answers: name from parameter or brief title, date prefix, kind from Phase 01, tests from the project file, path reported | decision | promote, if the review decides ADR 2026-12-19.factory_start_answers_from_parameters_and_config | binding (B-1); [DD-13](../decisions.md#dd-13) |
| G-13 | [ADR 2026-12-19.factory_resume_by_brief_source](../adrs/2026-12-19.factory_resume_by_brief_source.md) — A factory start resumes the unfinished factory bundle whose STATE.md Brief matches --brief; a finished match ends at Phase 00 | decision | promote, if the review decides ADR 2026-12-19.factory_resume_by_brief_source | binding (B-1); [DD-14](../decisions.md#dd-14) |
| G-14 | [ADR 2026-12-19.factory_run_branch](../adrs/2026-12-19.factory_run_branch.md) — Phase 00 creates speccen/factory/<bundle-id> from the checked-out branch; uncommitted changes end the run at Phase 00 | decision | promote, if the review decides ADR 2026-12-19.factory_run_branch | binding (B-1, B-4); [DD-15](../decisions.md#dd-15) |
| G-15 | [ADR 2026-12-19.residual_waits_resolve_by_kind](../adrs/2026-12-19.residual_waits_resolve_by_kind.md) — In factory a wait for a choice becomes a recorded proposal; a wait for an Architect-only change ends the run unfinished | decision | promote, if the review decides ADR 2026-12-19.residual_waits_resolve_by_kind | binding (B-1); [DD-16](../decisions.md#dd-16) |
| G-16 | [ADR 2026-12-19.factory_keeps_architect_only_items](../adrs/2026-12-19.factory_keeps_architect_only_items.md) — Factory starts 07 and 08; every other Architect-only item stays, and a need for one ends the run unfinished | decision | promote, if the review decides ADR 2026-12-19.factory_keeps_architect_only_items | binding (B-1, B-6); [DD-17](../decisions.md#dd-17) |
| G-17 | [ADR 2026-12-19.factory_end_recorded_in_state](../adrs/2026-12-19.factory_end_recorded_in_state.md) — Unfinished: Phase Status BLOCKED with the reason; finished: REFERENCE PHASE / COMPLETE; STATE.md gains only a Brief row | decision | promote, if the review decides ADR 2026-12-19.factory_end_recorded_in_state | binding (B-1); [DD-18](../decisions.md#dd-18) |
| G-18 | [ADR 2026-12-19.factory_retrospective_needs_subagent](../adrs/2026-12-19.factory_retrospective_needs_subagent.md) — Factory runs the Retrospective review only as a subagent; no inline fallback; failure is stop condition 8 | decision | promote, if the review decides ADR 2026-12-19.factory_retrospective_needs_subagent | binding (B-1); [DD-19](../decisions.md#dd-19) |
| G-19 | [ADR 2026-12-19.retrospective_repair_procedure](../adrs/2026-12-19.retrospective_repair_procedure.md) — Retrospective repair: one DD per in-scope HIGH/CRITICAL finding, plan extended, budget = iterations, give-up rules, retrospective-<N>.md | decision | promote, if the review decides ADR 2026-12-19.retrospective_repair_procedure | binding (B-1, B-2); [DD-20](../decisions.md#dd-20) |
| G-20 | [ADR 2026-12-19.factory_order_and_gates_for_07_08](../adrs/2026-12-19.factory_order_and_gates_for_07_08.md) — Factory order 05 → 07 → 06 → 08; 07 and 08 end with a gate test; 07 files no issues; 08 decides its scope as a DD | decision | promote, if the review decides ADR 2026-12-19.factory_order_and_gates_for_07_08 | binding (B-1); [DD-21](../decisions.md#dd-21) |
| G-21 | [ADR 2026-12-19.factory_push_and_draft_pr](../adrs/2026-12-19.factory_push_and_draft_pr.md) — Push the run branch after every commit; one draft PR at the end (created or updated); no comments; a missing PR tool does not stop the end | decision | promote, if the review decides ADR 2026-12-19.factory_push_and_draft_pr | binding (B-1, B-4); [DD-22](../decisions.md#dd-22) |
| G-22 | [ADR 2026-12-19.factory_end_of_run_steps](../adrs/2026-12-19.factory_end_of_run_steps.md) — Factory end: revert an open iteration, STATE, pr-description.md, index, commit, push, draft PR, one report | decision | promote, if the review decides ADR 2026-12-19.factory_end_of_run_steps | binding (B-1); [DD-23](../decisions.md#dd-23) |
| G-23 | [ADR 2026-12-19.factory_review_in_a_later_session](../adrs/2026-12-19.factory_review_in_a_later_session.md) — The PR description carries the review table; the review round runs in a later interactive session | decision | promote, if the review decides ADR 2026-12-19.factory_review_in_a_later_session | binding (B-1); [DD-24](../decisions.md#dd-24) |
| G-24 | Search earlier bundles' tests for the exact text a plan changes, before planning the change | lesson | promote | Deviation 1: part 2's T-5 pinned the Fences table row by row; the plan's risk table assumed no such test |
| G-25 | Derive the guardrail-lock changes from the planned text, not from the checklist | lesson | promote | Phase 05 lock review: 3 of 11 replaced locked sentences were missing from the plan's 6.1 list |
| G-26 | Deviation 1 and Deviation 2 | — | keep local | layout and completeness fixes; no standing rule |

<a id="review-round"></a>
## Review round

Round 1, log.md 15:00: the Architect's "accept" takes every proposed answer (06/1 – 06/55) and the closing question "Record these decisions into their ADRs?". 23 binding ADRs scribed `DECIDED` with their compliance responses (no analysis change); DD-1 … DD-29 `ADOPTED`; G-1 … G-25 promoted (23 decisions, 2 lessons), G-26 kept local. Feature node `produced` and the inverse `Produced by` edges written; store `index.md` and `timeline.md` updated.

<a id="outcome"></a>
## Outcome

The core workflow is complete under delegation (autonomous). The factory mode is in the skill text and proved by 17 text tests; the Architect accepted every decision and the graduation proposal in the review round.

<a id="open-items"></a>
## Open Items

- None: the review round is done.
- Prototype branches: none.
