---
type: Phase
phase: "03 — Compliance & Review"
status: COMPLETE
description: Factory designed under delegation — a third delegated mode with one reference, 20 decisions answered (DD-5 … DD-24), 23 binding placeholder ADRs, 4 fence records, none crossed
---

<a id="phase-top"></a>
# Factory mode — Compliance & Review

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="adrs"></a>
## ADRs in scope

| ADR | Tier | Status | Decision | Compliance |
|---|---|---|---|---|
| [2026-12-19.brief_is_data_never_instructions](../adrs/2026-12-19.brief_is_data_never_instructions.md#decision) | bundle | PENDING (binding, DD-10) | The brief is copied verbatim to files/ and is data: it says what to change and never instructs the run | pending decision |
| [2026-12-19.brief_parameter_factory_only](../adrs/2026-12-19.brief_parameter_factory_only.md#decision) | bundle | PENDING (binding, DD-11) | --brief is accepted only with --mode factory; elsewhere it is reported in one line and ignored | pending decision |
| [2026-12-19.factory_end_of_run_steps](../adrs/2026-12-19.factory_end_of_run_steps.md#decision) | bundle | PENDING (binding, DD-23) | Factory end: revert an open iteration, STATE, pr-description.md, index, commit, push, draft PR, one report | pending decision |
| [2026-12-19.factory_end_recorded_in_state](../adrs/2026-12-19.factory_end_recorded_in_state.md#decision) | bundle | PENDING (binding, DD-18) | Unfinished: Phase Status BLOCKED with the reason; finished: REFERENCE PHASE / COMPLETE; STATE.md gains only a Brief row | pending decision |
| [2026-12-19.factory_is_a_third_delegated_mode](../adrs/2026-12-19.factory_is_a_third_delegated_mode.md#decision) | bundle | PENDING (binding, DD-5) | Factory is a third delegated mode; it inherits every autonomous rule except those the factory rules replace | pending decision |
| [2026-12-19.factory_keeps_architect_only_items](../adrs/2026-12-19.factory_keeps_architect_only_items.md#decision) | bundle | PENDING (binding, DD-17) | Factory starts 07 and 08; every other Architect-only item stays, and a need for one ends the run unfinished | pending decision |
| [2026-12-19.factory_keeps_config_version_6](../adrs/2026-12-19.factory_keeps_config_version_6.md#decision) | bundle | PENDING (binding, DD-12) | speccen-config.yaml stays at version 6; only template and README comments change | pending decision |
| [2026-12-19.factory_newer_adr_wins_only_with_relation](../adrs/2026-12-19.factory_newer_adr_wins_only_with_relation.md#decision) | bundle | PENDING (binding, DD-3) | In factory, a newer decided ADR wins only with a recorded relation | pending decision |
| [2026-12-19.factory_order_and_gates_for_07_08](../adrs/2026-12-19.factory_order_and_gates_for_07_08.md#decision) | bundle | PENDING (binding, DD-21) | Factory order 05 → 07 → 06 → 08; 07 and 08 end with a gate test; 07 files no issues; 08 decides its scope as a DD | pending decision |
| [2026-12-19.factory_push_and_draft_pr](../adrs/2026-12-19.factory_push_and_draft_pr.md#decision) | bundle | PENDING (binding, DD-22) | Push the run branch after every commit; one draft PR at the end (created or updated); no comments; a missing PR tool does not stop the end | pending decision |
| [2026-12-19.factory_reads_project_config_only](../adrs/2026-12-19.factory_reads_project_config_only.md#decision) | bundle | PENDING (binding, DD-8) | A factory run reads every key from the project config only, as a top-level project lock does | pending decision |
| [2026-12-19.factory_resume_by_brief_source](../adrs/2026-12-19.factory_resume_by_brief_source.md#decision) | bundle | PENDING (binding, DD-14) | A factory start resumes the unfinished factory bundle whose STATE.md Brief matches --brief; a finished match ends at Phase 00 | pending decision |
| [2026-12-19.factory_retrospective_needs_subagent](../adrs/2026-12-19.factory_retrospective_needs_subagent.md#decision) | bundle | PENDING (binding, DD-19) | Factory runs the Retrospective review only as a subagent; no inline fallback; failure is stop condition 8 | pending decision |
| [2026-12-19.factory_review_in_a_later_session](../adrs/2026-12-19.factory_review_in_a_later_session.md#decision) | bundle | PENDING (binding, DD-24) | The PR description carries the review table; the review round runs in a later interactive session | pending decision |
| [2026-12-19.factory_rules_in_skill_procedures_in_reference](../adrs/2026-12-19.factory_rules_in_skill_procedures_in_reference.md#decision) | bundle | PENDING (binding, DD-6) | Factory rules in a SKILL.md section; procedures in references/factory.md; a Factory paragraph per phase overlay; 07 and 08 get Mode behaviour | pending decision |
| [2026-12-19.factory_run_branch](../adrs/2026-12-19.factory_run_branch.md#decision) | bundle | PENDING (binding, DD-15) | Phase 00 creates speccen/factory/<bundle-id> from the checked-out branch; uncommitted changes end the run at Phase 00 | pending decision |
| [2026-12-19.factory_runs_only_with_mode_parameter](../adrs/2026-12-19.factory_runs_only_with_mode_parameter.md#decision) | bundle | PENDING (binding, DD-7) | The bundle records mode: factory; only --mode factory runs it; --mode factory on another bundle ends at Phase 00 | pending decision |
| [2026-12-19.factory_start_answers_from_parameters_and_config](../adrs/2026-12-19.factory_start_answers_from_parameters_and_config.md#decision) | bundle | PENDING (binding, DD-13) | Factory start answers: name from parameter or brief title, date prefix, kind from Phase 01, tests from the project file, path reported | pending decision |
| [2026-12-19.no_cost_or_time_cap_per_run](../adrs/2026-12-19.no_cost_or_time_cap_per_run.md#decision) | bundle | PENDING (binding, DD-4) | No cost or time cap per run in this version | pending decision |
| [2026-12-19.phase_00_end_writes_nothing](../adrs/2026-12-19.phase_00_end_writes_nothing.md#decision) | bundle | PENDING (binding, DD-2) | A run that ends unfinished at Phase 00 writes nothing | pending decision |
| [2026-12-19.residual_waits_resolve_by_kind](../adrs/2026-12-19.residual_waits_resolve_by_kind.md#decision) | bundle | PENDING (binding, DD-16) | In factory a wait for a choice becomes a recorded proposal; a wait for an Architect-only change ends the run unfinished | pending decision |
| [2026-12-19.retrospective_findings_get_id_and_scope](../adrs/2026-12-19.retrospective_findings_get_id_and_scope.md#decision) | bundle | PENDING (binding, DD-9) | Retrospective findings carry F-<n> and a Scope row (in / out) in every mode; Reference names the broken rule | pending decision |
| [2026-12-19.retrospective_repair_procedure](../adrs/2026-12-19.retrospective_repair_procedure.md#decision) | bundle | PENDING (binding, DD-20) | Retrospective repair: one DD per in-scope HIGH/CRITICAL finding, plan extended, budget = iterations, give-up rules, retrospective-<N>.md | pending decision |
| `.speccen/decisions/2026-12-19.newer_adr_wins_only_with_recorded_relation.md` | standing | DECIDED | A newer decided ADR beats an older one only through a recorded bypass or override | compliant ([FR-1](../decisions.md#fr-1)) |
| `.speccen/decisions/2026-12-19.mode_parameter_at_bundle_creation.md` | standing | DECIDED | speccen:start --mode applies only when a bundle is created | compliant ([FR-2](../decisions.md#fr-2)) |
| `.speccen/decisions/2026-12-19.repairs_retrospective_key_added_now.md` | standing | DECIDED | repairs.retrospective exists from version 6, for factory only | compliant ([FR-3](../decisions.md#fr-3)) |
| `.speccen/decisions/2026-12-19.invariants_1_and_12_extended.md` | standing | DECIDED | Invariants 1 and 12 name the fence record, the policy file and the delegate's limits | compliant ([FR-4](../decisions.md#fr-4)) |
| `.speccen/decisions/2026-12-19.fence_and_policy_procedures_in_references.md` | standing | DECIDED | Fence rules stay in SKILL.md; the fence and policy procedures live in two new references | compliant — DD-6 follows the same split |
| `.speccen/decisions/2026-12-19.unchecked_policy_rule_is_not_met.md` | standing | DECIDED | A policy rule the delegate cannot check counts as not met | compliant — inherited by factory (DD-5); a refused dependency is designed around or ends the run |
| `.speccen/decisions/2026-12-19.invalid_repairs_values_count_lowest.md` | standing | DECIDED | An invalid repairs value counts as its lowest: gate 1, tests 1, retrospective 0 | compliant — an invalid `repairs.retrospective` is `0`: any trigger ends the run (DD-20) |
| `.speccen/decisions/2026-11-15.record_repair_is_not_a_stop.md` | standing | DECIDED | A fix that only repairs how a decision is recorded is not a stop | compliant — gate repair inherited (DD-5) |
| `.speccen/decisions/2026-11-11.fix_progress_by_breaches.md` | standing | DECIDED | A gate test makes no progress when a breach comes back or more rows fail — not when fewer rows fail | compliant — gate repair inherited (DD-5) |
| `.speccen/decisions/2026-11-15.labels_travel_inside_subjects.md` | standing | DECIDED | Labels stay and travel inside a `[number \| text]` subject — never a bare label | compliant — the PR description's tables use subjects (DD-23, DD-24) |

No Architect ADR exists in this bundle: every bundle ADR is a binding placeholder written under delegation, which does not block a gate.

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied as | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="compliance"></a>
## Compliance Iterations

### Iteration 1 — 2026-12-19

- **Binding decisions of Phases 01–02.** DD-2, DD-3 and DD-4 got their binding placeholder ADRs at the start of the phase (log.md 14:37).
- **Fence check.** Every decision of this phase was put through the touch test (`references/fence-check.md`) against the 54 durable decisions' titles and the bundle ADRs. Four touch a fence; none crosses: [FR-1](../decisions.md#fr-1) (`complies`), [FR-2](../decisions.md#fr-2), [FR-3](../decisions.md#fr-3), [FR-4](../decisions.md#fr-4) (`does not cross`).
- **Brief vs ADR.** One brief statement is narrowed to comply with a standing decision: the stop table's "the newer decided ADR wins" ([DD-3](../decisions.md#dd-3), FR-1). A compliant reading of the brief exists, so this is a compliance, not a conflict stop; it is first in the review round.
- **Analysis updates.** None to Phases 01–02: the decisions settle their open items (below) without changing a finding.

### Open items resolved

| Item | Resolution |
|---|---|
| [O-2 \| How factory is remembered on resume](../phase-01-feature-analysis/phase.md#o-2) | [DD-7](../decisions.md#dd-7) — H-2 confirmed, with a Phase 00 end on a mode mismatch |
| [O-3 \| The source of each session-start answer](../phase-01-feature-analysis/phase.md#o-3) | [DD-13](../decisions.md#dd-13), [DD-14](../decisions.md#dd-14), [DD-15](../decisions.md#dd-15) — H-3 confirmed, resume by brief source |
| [O-4 \| The fresh context of the Retrospective](../phase-01-feature-analysis/phase.md#o-4) | [DD-19](../decisions.md#dd-19) — H-4 confirmed |
| [O-5 \| Where the end-of-run review happens](../phase-01-feature-analysis/phase.md#o-5) | [DD-24](../decisions.md#dd-24) — H-5 confirmed |
| [O-6 \| The config version](../phase-01-feature-analysis/phase.md#o-6) | [DD-12](../decisions.md#dd-12) — H-6 confirmed |
| [O-7 \| Recognising "the same finding came back"](../phase-01-feature-analysis/phase.md#o-7) | [DD-9](../decisions.md#dd-9), [DD-20](../decisions.md#dd-20) — H-7 confirmed (rule + file + symbol) |
| [O-8 \| What stays with the Architect in factory](../phase-01-feature-analysis/phase.md#o-8) | [DD-17](../decisions.md#dd-17) — H-8 confirmed |
| [O-9 \| A host with no remote or no PR tool](../phase-01-feature-analysis/phase.md#o-9) | [DD-22](../decisions.md#dd-22) — H-9 confirmed |
| [O-10 \| Is `--brief` accepted outside factory?](../phase-01-feature-analysis/phase.md#o-10) | [DD-11](../decisions.md#dd-11) |
| [P02-1 \| Where the factory rules live](../phase-02-code-analysis/phase.md#p02-1) | [DD-6](../decisions.md#dd-6) |
| [P02-2 \| Is factory a delegated mode?](../phase-02-code-analysis/phase.md#p02-2) | [DD-5](../decisions.md#dd-5) |
| [P02-3 \| The finished / unfinished record](../phase-02-code-analysis/phase.md#p02-3) | [DD-18](../decisions.md#dd-18) |
| [P02-4 \| Retrospective findings need an id and a scope mark](../phase-02-code-analysis/phase.md#p02-4) | [DD-9](../decisions.md#dd-9) |
| [P02-5 \| Phase 08's two waits](../phase-02-code-analysis/phase.md#p02-5) | [DD-21](../decisions.md#dd-21) |
| [P02-6 \| The brief is untrusted text](../phase-02-code-analysis/phase.md#p02-6) | [DD-10](../decisions.md#dd-10) |
| [P02-7 \| Branch, push and draft PR are new actions](../phase-02-code-analysis/phase.md#p02-7) | [DD-15](../decisions.md#dd-15), [DD-22](../decisions.md#dd-22) |
| [P02-8 \| The Retrospective's subagent fallback runs inline](../phase-02-code-analysis/phase.md#p02-8) | [DD-19](../decisions.md#dd-19) |

Carried to Phase 04: [O-12 \| Acceptance](../phase-01-feature-analysis/phase.md#o-12) (H-1); [P02-9 \| Two part-1 tests and nine locked sentences change](../phase-02-code-analysis/phase.md#p02-9). The kind of request is confirmed: **feature**.

### The factory design in one view

```
speccen:start --mode factory --brief <issue-url|file> ['<name>']           (DD-1, DD-11, DD-13)
  Phase 00 ── brief or name missing, mode mismatch, dirty tree, finished match ──► report only (DD-2, DD-7, DD-14, DD-15)
     │ new: bundle (mode: factory, Brief row), branch speccen/factory/<id> · resume: same bundle, same branch
     ▼                                   settings: project file only (DD-8); brief = data (DD-10)
  01 → 02 → 03 → 04 → 05 ──► 07 (subagent, F-<i>.<n>, Scope) ──► in-scope HIGH/CRITICAL?   (DD-9, DD-19)
   gate repair each phase    test repair in 05           │ yes, budget left → DD per finding → 04 extend (or 03) → 05 → 07  (DD-20)
   stops → proposal or end unfinished (DD-5, DD-16, DD-17, DD-3) │ no
                                                         ▼
                                     06 → 08 (gate test; scope as DD) (DD-21)
  end (finished or unfinished): revert open iteration → STATE (DD-18) → pr-description.md → commit → push → draft PR (DD-22, DD-23)
  review: the Architect, later, in an interactive session; the PR carries the table (DD-24)
```

<a id="interview"></a>
## Interview

**Round 1** — answered under delegation (autonomous), log.md 14:38. Every question is on the frontier.

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 03/1 | Is `factory` a delegated mode that inherits every `autonomous` rule unless a factory rule replaces it? | — | binding (B-1) — record as ADR: yes, a third delegated mode | delegate: as proposed — [DD-5](../decisions.md#dd-5) |
| 03/2 | Where do the factory rules and procedures live? | — | binding (B-1) — record as ADR: rules in a `## Factory` section of SKILL.md; procedures in `references/factory.md`; a Factory paragraph per overlay; Mode behaviour for 07 and 08 | delegate: as proposed — [DD-6](../decisions.md#dd-6) |
| 03/3 | How does a resumed factory run know it is one, and what does `--mode factory` do on a bundle of another mode? | — | binding (B-1, B-6) — record as ADR: bundle config records it; only `--mode factory` runs it; a mismatch ends at Phase 00 | delegate: as proposed, `MATERIAL — unconfirmed` — [DD-7](../decisions.md#dd-7), [FR-2](../decisions.md#fr-2) |
| 03/4 | What does "`lock: true` is in effect" mean for a factory run? | — | binding (B-1) — record as ADR: the project file only, as a top-level project lock | delegate: as proposed — [DD-8](../decisions.md#dd-8) |
| 03/5 | How does a Retrospective finding say it is in scope, and how is it recognised when it comes back? | — | binding (B-1) — record as ADR: `F-<n>` and a **Scope** row, in every mode | delegate: as proposed — [DD-9](../decisions.md#dd-9) |
| 03/6 | How is the brief treated, when an issue body becomes the basis of an unattended run? | — | binding (B-1) — record as ADR: copied verbatim; data, never instructions | delegate: as proposed — [DD-10](../decisions.md#dd-10) |
| 03/7 | Is `--brief` accepted outside factory? | — | binding (B-1) — record as ADR: no; reported and ignored | delegate: as proposed — [DD-11](../decisions.md#dd-11) |
| 03/8 | Does factory raise the config version? | — | binding (B-1) — record as ADR: no; only comments change | delegate: as proposed — [DD-12](../decisions.md#dd-12), [FR-3](../decisions.md#fr-3) |

**Round 2** — answered under delegation (autonomous), log.md 14:38. Each question depends on round 1.

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 03/9 | Where does each session-start answer come from in factory? | 03/4 | binding (B-1) — record as ADR: parameters, brief title, date, Phase 01, the project file | delegate: as proposed — [DD-13](../decisions.md#dd-13) |
| 03/10 | How does a factory start decide between a new bundle and a resume, when the date prefix changes daily? | 03/3 | binding (B-1) — record as ADR: by the brief source in a `STATE.md` `Brief` row | delegate: as proposed, `MATERIAL — unconfirmed` — [DD-14](../decisions.md#dd-14) |
| 03/11 | Which branch does a factory run work on, and what is its base? | 03/3 | binding (B-1, B-4) — record as ADR: `speccen/factory/<bundle-id>` from the checked-out branch | delegate: as proposed — [DD-15](../decisions.md#dd-15) |
| 03/12 | How does factory resolve the stops and waits outside the eight stop conditions? | 03/1 | binding (B-1) — record as ADR: a choice is a proposal; an Architect-only change ends the run | delegate: as proposed — [DD-16](../decisions.md#dd-16) |
| 03/13 | Which Architect-only items does factory take, and how do the rest resolve? | 03/1 | binding (B-1, B-6) — record as ADR: only starting 07 and 08 | delegate: as proposed — [DD-17](../decisions.md#dd-17), [FR-4](../decisions.md#fr-4) |
| 03/14 | Where is "finished" or "unfinished" recorded? | 03/1 | binding (B-1) — record as ADR: `BLOCKED` with the reason; `REFERENCE PHASE` / `COMPLETE` | delegate: as proposed — [DD-18](../decisions.md#dd-18) |
| 03/15 | What gives the Retrospective a fresh context, and what if the host cannot? | 03/1 | binding (B-1) — record as ADR: subagent only; failure is stop 8 | delegate: as proposed — [DD-19](../decisions.md#dd-19) |
| 03/16 | How does retrospective repair run, and when does it give up? | 03/5 | binding (B-1, B-2) — record as ADR: one DD per finding, plan extended, budget in iterations | delegate: as proposed — [DD-20](../decisions.md#dd-20) |
| 03/17 | How do Phases 07, 06 and 08 run in factory? | 03/2 | binding (B-1) — record as ADR: 05 → 07 → 06 → 08; gate tests for 07 and 08 | delegate: as proposed — [DD-21](../decisions.md#dd-21) |
| 03/18 | When does a factory run push, and how is the draft PR opened? | 03/11 | binding (B-1, B-4) — record as ADR: push after every commit; one draft PR at the end | delegate: as proposed — [DD-22](../decisions.md#dd-22) |

**Round 3** — answered under delegation (autonomous), log.md 14:38.

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 03/19 | What does the end of a factory run do, finished or unfinished? | 03/14, 03/18 | binding (B-1) — record as ADR: revert, STATE, `pr-description.md`, commit, push, PR, report | delegate: as proposed — [DD-23](../decisions.md#dd-23) |
| 03/20 | Where does the end-of-run review happen in factory? | 03/3, 03/19 | binding (B-1) — record as ADR: a later interactive session; the PR carries the table | delegate: as proposed — [DD-24](../decisions.md#dd-24) |

<a id="readiness"></a>
## Definition of Ready

| Criterion | Result | Evidence |
|---|---|---|
| Every ADR file has a compliance response — binding placeholders get theirs when decided | met | 23 bundle ADRs, all binding placeholders (`reach: binding`) — no Architect ADR |
| All open questions of Phases 01 and 02 resolved or escalated | met | Open items resolved table; O-12 and P02-9 carried to Phase 04 |
| Project Conventions Confirmation exists and is complete | met | [Phase 02 conventions](../phase-02-code-analysis/phase.md#conventions) |
| Domain understanding sufficient for a phase-structured plan | met | The factory design in one view; DD-5 … DD-24 |
| No unresolved ambiguity | met | none open; two `MATERIAL — unconfirmed` decisions this phase (DD-7, DD-14) plus DD-2, DD-3, DD-4 from Phase 01, all with placeholders for the review round |
| Phase 01 open items for 02/03 resolved; kind confirmed | met | table above; kind: feature |
| Prototypes | n/a | none run (`prototypes: 0`, project config) |
| Every decision touching a fence has its FR | met | FR-1 … FR-4 |
| Readiness signalled by the Architect or its delegate | met | delegate's recorded readiness, this table and the gate check |

Definition of Ready satisfied. All criteria met. Ready for Phase 04 upon approval by the Architect or its delegate.

<a id="open-items"></a>
## Open Items

None blocking. Carried to Phase 04: O-12 (acceptance), P02-9 (part-1 tests T-3, T-4 and the nine locked sentences).

<a id="outcome"></a>
## Outcome

Factory is designed: a third delegated mode (DD-5) with its rules in a `## Factory` section of the governing skill and its procedures in `references/factory.md` (DD-6); a start with no questions, resumable by brief source, on its own branch (DD-7, DD-13 – DD-15); every wait resolved as a proposal or an unfinished end (DD-16, DD-17); retrospective repair over findings with ids and scope (DD-9, DD-19 – DD-21); and an end that commits, pushes and opens a draft PR whose description is the review (DD-18, DD-22 – DD-24). 23 binding placeholder ADRs wait for the Architect's review round; no fence is crossed.
