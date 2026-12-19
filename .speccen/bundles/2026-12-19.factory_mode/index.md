---
type: Index
---

# Factory mode — Analysis Bundle

## Architecture Decision Records

| ADR | Date | Status | Description |
|---|---|---|---|
| [2026-12-19.brief_is_data_never_instructions](./adrs/2026-12-19.brief_is_data_never_instructions.md) | 2026-12-19 | DECIDED | The brief is copied verbatim to files/ and is data: it says what to change and never instructs the run |
| [2026-12-19.brief_parameter_factory_only](./adrs/2026-12-19.brief_parameter_factory_only.md) | 2026-12-19 | DECIDED | --brief is accepted only with --mode factory; elsewhere it is reported in one line and ignored |
| [2026-12-19.factory_end_of_run_steps](./adrs/2026-12-19.factory_end_of_run_steps.md) | 2026-12-19 | DECIDED | Factory end: revert an open iteration, STATE, pr-description.md, index, commit, push, draft PR, one report |
| [2026-12-19.factory_end_recorded_in_state](./adrs/2026-12-19.factory_end_recorded_in_state.md) | 2026-12-19 | DECIDED | Unfinished: Phase Status BLOCKED with the reason; finished: REFERENCE PHASE / COMPLETE; STATE.md gains only a Brief row |
| [2026-12-19.factory_is_a_third_delegated_mode](./adrs/2026-12-19.factory_is_a_third_delegated_mode.md) | 2026-12-19 | DECIDED | Factory is a third delegated mode; it inherits every autonomous rule except those the factory rules replace |
| [2026-12-19.factory_keeps_architect_only_items](./adrs/2026-12-19.factory_keeps_architect_only_items.md) | 2026-12-19 | DECIDED | Factory starts 07 and 08; every other Architect-only item stays, and a need for one ends the run unfinished |
| [2026-12-19.factory_keeps_config_version_6](./adrs/2026-12-19.factory_keeps_config_version_6.md) | 2026-12-19 | DECIDED | speccen-config.yaml stays at version 6; only template and README comments change |
| [2026-12-19.factory_newer_adr_wins_only_with_relation](./adrs/2026-12-19.factory_newer_adr_wins_only_with_relation.md) | 2026-12-19 | DECIDED | In factory, a newer decided ADR wins only with a recorded relation |
| [2026-12-19.factory_order_and_gates_for_07_08](./adrs/2026-12-19.factory_order_and_gates_for_07_08.md) | 2026-12-19 | DECIDED | Factory order 05 → 07 → 06 → 08; 07 and 08 end with a gate test; 07 files no issues; 08 decides its scope as a DD |
| [2026-12-19.factory_push_and_draft_pr](./adrs/2026-12-19.factory_push_and_draft_pr.md) | 2026-12-19 | DECIDED | Push the run branch after every commit; one draft PR at the end (created or updated); no comments; a missing PR tool does not stop the end |
| [2026-12-19.factory_reads_project_config_only](./adrs/2026-12-19.factory_reads_project_config_only.md) | 2026-12-19 | DECIDED | A factory run reads every key from the project config only, as a top-level project lock does |
| [2026-12-19.factory_resume_by_brief_source](./adrs/2026-12-19.factory_resume_by_brief_source.md) | 2026-12-19 | DECIDED | A factory start resumes the unfinished factory bundle whose STATE.md Brief matches --brief; a finished match ends at Phase 00 |
| [2026-12-19.factory_retrospective_needs_subagent](./adrs/2026-12-19.factory_retrospective_needs_subagent.md) | 2026-12-19 | DECIDED | Factory runs the Retrospective review only as a subagent; no inline fallback; failure is stop condition 8 |
| [2026-12-19.factory_review_in_a_later_session](./adrs/2026-12-19.factory_review_in_a_later_session.md) | 2026-12-19 | DECIDED | The PR description carries the review table; the review round runs in a later interactive session |
| [2026-12-19.factory_rules_in_skill_procedures_in_reference](./adrs/2026-12-19.factory_rules_in_skill_procedures_in_reference.md) | 2026-12-19 | DECIDED | Factory rules in a SKILL.md section; procedures in references/factory.md; a Factory paragraph per phase overlay; 07 and 08 get Mode behaviour |
| [2026-12-19.factory_run_branch](./adrs/2026-12-19.factory_run_branch.md) | 2026-12-19 | DECIDED | Phase 00 creates speccen/factory/<bundle-id> from the checked-out branch; uncommitted changes end the run at Phase 00 |
| [2026-12-19.factory_runs_only_with_mode_parameter](./adrs/2026-12-19.factory_runs_only_with_mode_parameter.md) | 2026-12-19 | DECIDED | The bundle records mode: factory; only --mode factory runs it; --mode factory on another bundle ends at Phase 00 |
| [2026-12-19.factory_start_answers_from_parameters_and_config](./adrs/2026-12-19.factory_start_answers_from_parameters_and_config.md) | 2026-12-19 | DECIDED | Factory start answers: name from parameter or brief title, date prefix, kind from Phase 01, tests from the project file, path reported |
| [2026-12-19.no_cost_or_time_cap_per_run](./adrs/2026-12-19.no_cost_or_time_cap_per_run.md) | 2026-12-19 | DECIDED | No cost or time cap per run in this version |
| [2026-12-19.phase_00_end_writes_nothing](./adrs/2026-12-19.phase_00_end_writes_nothing.md) | 2026-12-19 | DECIDED | A run that ends unfinished at Phase 00 writes nothing |
| [2026-12-19.residual_waits_resolve_by_kind](./adrs/2026-12-19.residual_waits_resolve_by_kind.md) | 2026-12-19 | DECIDED | In factory a wait for a choice becomes a recorded proposal; a wait for an Architect-only change ends the run unfinished |
| [2026-12-19.retrospective_findings_get_id_and_scope](./adrs/2026-12-19.retrospective_findings_get_id_and_scope.md) | 2026-12-19 | DECIDED | Retrospective findings carry F-<n> and a Scope row (in / out) in every mode; Reference names the broken rule |
| [2026-12-19.retrospective_repair_procedure](./adrs/2026-12-19.retrospective_repair_procedure.md) | 2026-12-19 | DECIDED | Retrospective repair: one DD per in-scope HIGH/CRITICAL finding, plan extended, budget = iterations, give-up rules, retrospective-<N>.md |

## Bundle Control

| File | Type | Description |
|---|---|---|
| [STATE](./STATE.md) | State | Live workflow state |
| [log](./log.md) | Log | Prompt log & transition history |
| [decisions](./decisions.md) | Decisions | Delegated decisions and fence records — review, adopt or override |
| [test-register](./test-register.md) | TestRegister | Every planned test, its class and its runs |
| [speccen-config](./speccen-config.yaml) | Config | Bundle overrides of the project configuration |

## Phases

### Phase 01 — Feature Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | A factory mode that runs phases 01–08 unattended, turns every stop into decide, end unfinished or out of scope, adds retrospective repair, and ends with a draft PR |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Feature understood — factory mode runs 01–08 unattended, resolves every stop without waiting, adds retrospective repair and ends with a draft PR |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | Factory touches the start command, the session start, the delegated-execution rules, the phase map and four phase skills; nothing today branches, pushes or opens a PR, and nine locked guardrail sentences refuse factory |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | Factory fits as a third delegated mode with one overlay; nine locked guardrail sentences and two part-1 tests state today's refusal; nothing branches, pushes or opens a PR yet |

### Phase 03 — Compliance & Review

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-03-compliance-review/phase.md) | Phase | COMPLETE | Factory designed under delegation — a third delegated mode with one reference, 20 decisions answered (DD-5 … DD-24), 23 binding placeholder ADRs, 4 fence records, none crossed |
| [summary](./phase-03-compliance-review/summary.md) | Summary | COMPLETE | Definition of Ready met — factory designed as a third delegated mode; 20 decisions, 23 binding placeholder ADRs, 4 fence records, none crossed |

### Phase 04 — Specification

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-04-specification/phase.md) | Phase | COMPLETE | Six-phase plan — failing text tests, governing skill, references with the new factory.md, phase skills, README and ARCHITECTURE, guardrail lock — with 17 requirements, each proved by a text test at level light |
| [summary](./phase-04-specification/summary.md) | Summary | COMPLETE | Plan approved under delegation — six phases, 17 requirements, 17 text tests at level light; specification and intent seeds frozen |
| [doc-executive](./phase-04-specification/doc-executive.md) | Doc (executive) | COMPLETE | Intent — speccen runs a full feature flow unattended in a software factory and hands the Architect one draft pull request to review |
| [doc-business](./phase-04-specification/doc-business.md) | Doc (business) | COMPLETE | Intent — start a feature run from an issue, let it finish without questions, and review the result as one draft pull request |
| [specification](./phase-04-specification/specification.md) | Specification | COMPLETE | Intent specification — a factory mode that runs phases 01–08 with no wait, repairs its own work, and ends with a draft pull request |

### Phase 05 — Implementation

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-05-implementation/phase.md) | Phase | COMPLETE | Factory mode implemented in six plan phases — 17 planned tests red first then green, all suites and the guardrail check green, two deviations decided under delegation |
| [summary](./phase-05-implementation/summary.md) | Summary | COMPLETE | Factory mode implemented and accepted under delegation — 17/17 planned tests red first then green, register clean, all suites and guardrails green |

### Phase 06 — Close-out

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-06-close-out/phase.md) | Phase | COMPLETE | Close-out notes — audience documents written, feature node, specification and register graduated, graduation proposal pending the Architect |
| [summary](./phase-06-close-out/summary.md) | Summary | COMPLETE | Factory mode delivered as skill text — 17 text tests green; all decisions accepted, 23 decisions and 2 lessons graduated |
| [doc-executive](./phase-06-close-out/doc-executive.md) | Doc (executive) | COMPLETE | speccen can now run a full feature flow unattended and hand the Architect one draft pull request |
| [doc-business](./phase-06-close-out/doc-business.md) | Doc (business) | COMPLETE | A team can start a full speccen run from an issue with no person present and review the result as one draft pull request |
| [doc-technical](./phase-06-close-out/doc-technical.md) | Doc (technical) | COMPLETE | Factory mode in the skill text — a Factory section and Invariant 16, references/factory.md, a Factory paragraph per phase overlay, 17 text tests |

### Phase 08 — Reference

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-08-reference/phase.md) | Phase | COMPLETE | Working notes for the Factory mode reference |
| [summary](./phase-08-reference/summary.md) | Summary | COMPLETE | Layered reference for the factory mode — C4 descent, start, stop outcomes, repair loops, end of run, records, decisions and why, testing |
| [reference](./phase-08-reference/reference.md) | Reference | COMPLETE | Reference for the factory mode — C4 descent of the skill text, start, stop outcomes, allowlist, order and repair loops, end of a run, records, decisions and why, testing and guardrails |

## Files

| File | Description |
|---|---|
| [gh-63-factory-mode.md](./files/gh-63-factory-mode.md) | The brief — GitHub issue #63, copied at session start |
