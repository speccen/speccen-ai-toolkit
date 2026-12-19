---
type: Phase
phase: "03 — Compliance & Review"
status: COMPLETE
description: Ready for Specification — no Architect ADR to process; 16 binding placeholders (DD-1 … DD-16); no standing decision crossed; all Phase 01–02 open items settled or carried to Phase 04
---

<a id="phase-top"></a>
# Chesterton fence and dependency policy — Compliance & Review

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="adrs"></a>
## ADRs in scope

| ADR | Tier | Status | Decision | Compliance |
|---|---|---|---|---|
| [2026-12-19.fences_are_decided_adrs_and_active_decisions](../adrs/2026-12-19.fences_are_decided_adrs_and_active_decisions.md#decision) | bundle | PENDING | Fences are every DECIDED bundle ADR and every active durable decision; never PENDING, never superseded | pending decision |
| [2026-12-19.dependency_policy_generated_when_missing](../adrs/2026-12-19.dependency_policy_generated_when_missing.md#decision) | bundle | PENDING | Session Start Step 0 generates .speccen/dependency-policy.yaml whenever it is missing, whatever the config version | pending decision |
| [2026-12-19.dependency_policy_set_by_project_file_only](../adrs/2026-12-19.dependency_policy_set_by_project_file_only.md#decision) | bundle | PENDING | Only the committed project file .speccen/dependency-policy.yaml sets the policy; no bundle or local layer | pending decision |
| [2026-12-19.unchecked_policy_rule_is_not_met](../adrs/2026-12-19.unchecked_policy_rule_is_not_met.md#decision) | bundle | PENDING | A policy rule the delegate cannot check counts as not met; the dependency is refused and the run stops | pending decision |
| [2026-12-19.fence_outcome_names_map_to_store_edges](../adrs/2026-12-19.fence_outcome_names_map_to_store_edges.md#decision) | bundle | PENDING | Fence outcomes use comply, bypass and override; bypass is recorded with the overrides edge, override with supersedes | pending decision |
| [2026-12-19.quoted_why_comes_from_why_or_context](../adrs/2026-12-19.quoted_why_comes_from_why_or_context.md#decision) | bundle | PENDING | A fence record quotes a durable decision's Why row or a bundle ADR's Context row; no new ADR row | pending decision |
| [2026-12-19.superseded_adr_marked_by_appended_section](../adrs/2026-12-19.superseded_adr_marked_by_appended_section.md#decision) | bundle | PENDING | An overridden bundle ADR gets an appended Superseded block; its frontmatter is never edited | pending decision |
| [2026-12-19.fence_records_numbered_fr_in_decisions_file](../adrs/2026-12-19.fence_records_numbered_fr_in_decisions_file.md#decision) | bundle | PENDING | Fence records are FR-<n> entries under ## Fence records in decisions.md, created in any mode | pending decision |
| [2026-12-19.dependency_policy_keeps_config_version](../adrs/2026-12-19.dependency_policy_keeps_config_version.md#decision) | bundle | PENDING | speccen-config.yaml stays at version 6; the policy file has its own version 1 | pending decision |
| [2026-12-19.decision_touches_adr_test](../adrs/2026-12-19.decision_touches_adr_test.md#decision) | bundle | PENDING | A decision touches a decided ADR when it decides its subject, does what its consequences name, or changes what it names | pending decision |
| [2026-12-19.fence_and_policy_procedures_in_references](../adrs/2026-12-19.fence_and_policy_procedures_in_references.md#decision) | bundle | PENDING | Fence and policy rules in SKILL.md; procedures in references/fence-check.md and references/dependency-policy.md | pending decision |
| [2026-12-19.dependency_policy_evaluation_order](../adrs/2026-12-19.dependency_policy_evaluation_order.md#decision) | bundle | PENDING | Policy order: no active rule refuses; deny refuses; allow admits subject to pin and max_new_per_run; else every active rule must pass | pending decision |
| [2026-12-19.new_dependency_means_new_direct_package](../adrs/2026-12-19.new_dependency_means_new_direct_package.md#decision) | bundle | PENDING | A new dependency is a package first referenced directly; version changes and transitive packages are not counted | pending decision |
| [2026-12-19.gate_self_check_eighth_item_fences](../adrs/2026-12-19.gate_self_check_eighth_item_fences.md#decision) | bundle | PENDING | The gate self-check's eighth item, Fences, re-checks every new decision and placeholder ADR against the fences | pending decision |
| [2026-12-19.fence_question_is_a_fence_record](../adrs/2026-12-19.fence_question_is_a_fence_record.md#decision) | bundle | PENDING | A fence question is the FR record with outcome stop, put in the stop round; never a placeholder ADR | pending decision |
| [2026-12-19.newer_adr_wins_only_with_recorded_relation](../adrs/2026-12-19.newer_adr_wins_only_with_recorded_relation.md#decision) | bundle | PENDING | A newer decided ADR wins only through a recorded Supersedes row or scoped override; otherwise it is a fence crossing | pending decision |
| `.speccen/decisions/2026-11-05.self_check_interview_structure.md` | standing | DECIDED | The gate-test self-check has a fifth check: interview structure | compliant |
| `.speccen/decisions/2026-11-11.fix_progress_by_breaches.md` | standing | DECIDED | A gate test makes no progress when a breach comes back or more rows fail — not when fewer rows fail | compliant |
| `.speccen/decisions/2026-11-15.labels_travel_inside_subjects.md` | standing | DECIDED | Labels stay and travel inside a `[number \| text]` subject — never a bare label | compliant |
| `.speccen/decisions/2026-11-15.record_repair_is_not_a_stop.md` | standing | DECIDED | A fix that only repairs how a decision is recorded is not a stop | compliant |
| `.speccen/decisions/2026-12-13.ossie_validation_without_dependency.md` | standing | DECIDED | Validate the Ossie export with a vendored schema, not a new dependency | compliant |
| `.speccen/decisions/2026-12-19.decisions_file_type_renamed.md` | standing | DECIDED | The bundle decision record is decisions.md, type Decisions | compliant |
| `.speccen/decisions/2026-12-19.delegated_reference_files_renamed.md` | standing | DECIDED | The delegated-mode references are delegated-execution.md and references/delegated.md | compliant |
| `.speccen/decisions/2026-12-19.v6_upgrade_rewrites_project_file_only.md` | standing | DECIDED | The version-6 upgrade rewrites only the project file; other config files are mapped when read | compliant |

All 16 bundle ADRs are binding placeholders written under delegation (autonomous); none blocks
the gate, and each waits for the review round (governing skill → Binding decisions). The
standing column's **Decision** is each entry's title, because durable entries carry no
`description`.

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied as | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="compliance"></a>
## Compliance Iterations

### Iteration 1 — 2026-12-19

**Architect ADRs.** None: `adrs/` held no file at phase entry, and the Architect added none.

**Binding decisions from Phases 01 and 02.** DD-1 … DD-4 ([Phase 01](../phase-01-feature-analysis/phase.md#binding-decisions); Phase 02 added none) got their binding placeholders at phase start. The interview below added DD-5 … DD-16, each binding, each with its placeholder written in the same step.

**Standing (Tier-2) ADRs — the fence check run by hand.** The fence check this feature adds
does not exist yet, so it is run here as the analysis, on every standing decision the change
touches (touch test as proposed in [DD-10](../decisions.md#dd-10)). The **Why** is quoted from
each entry. No decision of this bundle crosses one.

| Standing decision | Why it stands (quoted) | What touches it | Crosses? |
|---|---|---|---|
| `2026-12-19.decisions_file_type_renamed` | "`delegated-decisions.md` becomes `decisions.md` (brief §2.4). Reach: B-1 — the index generator and later skills read the type." | [DD-8](../decisions.md#dd-8): fence records in `decisions.md` in every mode | no — `type: Decisions` and the file name stay; only the description and who creates it change |
| `2026-12-19.v6_upgrade_rewrites_project_file_only` | "Upgrades v1–v5 only added keys; the bundle file is the Architect's after creation and local files are personal." | [DD-2](../decisions.md#dd-2): Step 0 generates the policy file | no — the policy file is created when missing; no bundle or local config file is written or rewritten |
| `2026-12-13.ossie_validation_without_dependency` | "The CI job installs nothing, and a new dependency needs the Architect's approval; the vendored schema ties the tests to the exact spec version the export writes." | brief §2.3, [DD-3](../decisions.md#dd-3), [DD-12](../decisions.md#dd-12): the delegate adds an allowed dependency | no — the policy is written only by the Architect in a committed file ([DD-3](../decisions.md#dd-3)), so an allowed dependency is approved by the Architect in advance; as generated, the policy allows nothing |
| `2026-11-15.labels_travel_inside_subjects` | "The labels make every decision traceable across the log, the delegated decisions and the Retrospective; the Architect could not answer a stop round written in bare labels" | [DD-15](../decisions.md#dd-15): fence questions in the stop round | no — the fence question carries the subject `[FR-<n> \| …]` |
| `2026-11-15.record_repair_is_not_a_stop` | "Under `autonomous` + `stops: proceed` the run stopped on questions whose proposed answer was a plain \"yes\" — record repairs with nothing for the Architect to decide." | [DD-14](../decisions.md#dd-14): a fence failure needing an ADR change is stop condition 5 | no — a fence re-check repair that only fixes a record stays a record repair; one that would change an ADR is already a stop |
| `2026-11-11.fix_progress_by_breaches` | "A later verifier run re-checks a different set of rows, so a row count does not compare two runs." | [DD-14](../decisions.md#dd-14): the eighth self-check item | no — the progress rule is unchanged |
| `2026-11-05.self_check_interview_structure` | "In the origin bundle the Phase 01 verifier runs failed on interview structure" | [DD-14](../decisions.md#dd-14): numbering of self-check items | no — the fifth check stays; Fences is added as the eighth |
| `2026-12-19.delegated_reference_files_renamed` | "`autonomous` becomes one of three delegated modes, but `autonomous-execution.md` and each `references/autonomous.md` govern all of them." | brief §4 cites the old names (Phase 02 Known Issues) | no — the change edits the renamed files |

**Open items resolved.**

| Item | Resolution |
|---|---|
| [O-2 \| The source of the quoted "Why" for a bundle ADR](../phase-01-feature-analysis/phase.md#o-2) | [DD-6](../decisions.md#dd-6) — Why row or Context row; H-2 confirmed |
| [O-3 \| Marking an older ADR superseded under Invariant 4](../phase-01-feature-analysis/phase.md#o-3) | [DD-7](../decisions.md#dd-7) — appended `## Superseded` block; H-3 confirmed (`MATERIAL — unconfirmed`) |
| [O-4 \| Numbering of fence records](../phase-01-feature-analysis/phase.md#o-4) | [DD-8](../decisions.md#dd-8) — `FR-<n>` in `decisions.md`, any mode; H-4 settled |
| [O-5 \| The config version](../phase-01-feature-analysis/phase.md#o-5) | [DD-9](../decisions.md#dd-9) — stays 6; H-5 confirmed |
| [O-6 \| What "touches a decided ADR" means](../phase-01-feature-analysis/phase.md#o-6) | [DD-10](../decisions.md#dd-10) — three-part test, "when unsure, record"; H-6 widened by part (c) (`MATERIAL — unconfirmed`) |
| [O-9 \| Names for bypass and override](../phase-02-code-analysis/phase.md#o-9) | [DD-5](../decisions.md#dd-5) — brief's words for outcomes, store edges unchanged |
| [O-10 \| The first fence: ossie_validation_without_dependency](../phase-02-code-analysis/phase.md#o-10) | does not cross — table above |
| [O-11 \| Where the fence rules live](../phase-02-code-analysis/phase.md#o-11) | [DD-11](../decisions.md#dd-11) — rules in `SKILL.md`, procedures in two references |
| [O-8 \| Acceptance](../phase-01-feature-analysis/phase.md#o-8) | carried to Phase 04 |
| Kind of request | confirmed: **feature** — it adds a record type, rules and a file; no existing behaviour is kept unchanged as a goal |

**Analysis updates (this phase's record — earlier phase files are not edited, Invariant 1).**
The brief left four rules without a definition the skills can state; the interview settled them:
when a dependency is "new" ([DD-13](../decisions.md#dd-13)), how the policy's rules combine
([DD-12](../decisions.md#dd-12)), where the gate re-check sits ([DD-14](../decisions.md#dd-14)),
and how "newer beats older" meets Phase 03's Tier-2 rule ([DD-16](../decisions.md#dd-16)).

### The target model, as settled (input for Phase 04)

```
                     ┌──────────────────────────────────────┐
                     │ a decision, plan item, scenario,     │
                     │ deviation or graduation (Ph 03–06)   │
                     └──────────────────┬───────────────────┘
                                        ▼
                     ┌──────────────────────────────────────┐
                     │ touches a fence? (DD-1 set, DD-10)   │
                     └──────┬──────────────────────┬────────┘
                          no│                      │yes → FR-<n> (DD-8), Why quoted (DD-6)
                            ▼                      ▼
                     ┌────────────┐   ┌─────────────────────────────┐
                     │ carry on   │   │ crosses it?                 │
                     └────────────┘   └──────┬───────────────┬──────┘
                                           no│               │yes
                                             ▼               ▼
                                 ┌──────────────────┐ ┌───────────────────────────┐
                                 │ FR: does not     │ │ mode?                     │
                                 │ cross; carry on  │ └──────┬─────────────┬──────┘
                                 └──────────────────┘ interactive /       │ supervised /
                                                       guided              │ autonomous
                                                         ▼                 ▼
                                    ┌───────────────────────────┐ ┌──────────────────────────────┐
                                    │ Architect: comply (if one │ │ compliant answer exists?     │
                                    │ exists), bypass (scoped   │ └──────┬───────────────┬───────┘
                                    │ override) or override     │      yes│               │no
                                    │ (supersede, DD-5, DD-7)   │        ▼               ▼
                                    └───────────────────────────┘ ┌─────────────┐ ┌─────────────────────┐
                                                                  │ comply; FR  │ │ STOP: fence question│
                                                                  │ records it  │ │ = the FR (DD-15)    │
                                                                  └─────────────┘ └─────────────────────┘
        every gate test: self-check item 8 "Fences" (DD-14) · Phase 07 audits crossings afterwards

   new dependency (DD-13) → interactive/guided: Architect decides, policy shown as guidance
                          → supervised/autonomous: policy (DD-3) in order (DD-12; unchecked rule = not met, DD-4)
                                allowed → binding DD + placeholder ADR · refused → STOP (cond 3)
```

<a id="interview"></a>
## Interview

**Round 1** — answered under delegation (autonomous), log.md 11:41. Frontier: every question
whose prerequisites are settled.

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 03/1 | Which names does the change use for the scoped exception and the supersession? | — | binding (B-1) — record as ADR: brief's words for the outcomes; store edges unchanged; mapping stated | delegate: as proposed — basis: brief §2.2; `durable-store-entries.md:149-150` — [DD-5](../decisions.md#dd-5) — ADR 2026-12-19.fence_outcome_names_map_to_store_edges |
| 03/2 | What text does a fence record quote as "why it stands" for a bundle ADR? | — | binding (B-1) — record as ADR: durable Why row; bundle Context row; `no reason recorded` otherwise | delegate: as proposed — basis: brief §2.2; P02-2 — [DD-6](../decisions.md#dd-6) — ADR 2026-12-19.quoted_why_comes_from_why_or_context |
| 03/3 | How is an older bundle ADR marked superseded without editing it? | — | binding (B-1, B-6) — record as ADR: appended `## Superseded` block; new ADR's **Supersedes** row | delegate: as proposed, `MATERIAL — unconfirmed` — basis: brief §2.2; Invariant 4; P02-3 — [DD-7](../decisions.md#dd-7) — ADR 2026-12-19.superseded_adr_marked_by_appended_section |
| 03/4 | How are fence records numbered and shaped in `decisions.md`? | — | binding (B-1) — record as ADR: `FR-<n>` under `## Fence records`, any mode | delegate: as proposed — basis: brief §2.2; decisions_file_type_renamed — [DD-8](../decisions.md#dd-8) — ADR 2026-12-19.fence_records_numbered_fr_in_decisions_file |
| 03/6 | Does adding the policy file raise the config version? | — | binding (B-1) — record as ADR: no; the policy has `version: 1` | delegate: as proposed — basis: P02-10 — [DD-9](../decisions.md#dd-9) — ADR 2026-12-19.dependency_policy_keeps_config_version |
| 03/7 | When does a decision "touch" a decided ADR? | — | binding (B-1) — record as ADR: same subject, named consequence, or named file/key/rule; when unsure, record | delegate: as proposed, `MATERIAL — unconfirmed` — basis: brief §2.2; reach rule's "when not sure" — [DD-10](../decisions.md#dd-10) — ADR 2026-12-19.decision_touches_adr_test |
| 03/8 | Where do the new rules and procedures live? | — | binding (B-1) — record as ADR: rules in `SKILL.md`; procedures in `references/fence-check.md` and `references/dependency-policy.md` | delegate: as proposed — basis: Reference files; guardrail check — [DD-11](../decisions.md#dd-11) — ADR 2026-12-19.fence_and_policy_procedures_in_references |
| 03/9 | How do the policy's rules combine for one new dependency? | — | binding (B-1) — record as ADR: none active → refuse; deny; allow (still `pin`, `max_new_per_run`); else all active rules | delegate: as proposed, `MATERIAL — unconfirmed` — basis: brief §2.3 draft comments — [DD-12](../decisions.md#dd-12) — ADR 2026-12-19.dependency_policy_evaluation_order |
| 03/10 | What counts as a "new dependency"? | — | binding (B-1) — record as ADR: a package first referenced directly; not version changes, not transitive | delegate: as proposed, `MATERIAL — unconfirmed` — basis: brief §1, §2.3 ("new direct dependencies") — [DD-13](../decisions.md#dd-13) — ADR 2026-12-19.new_dependency_means_new_direct_package |
| 03/11 | How does every gate test re-check new decisions and placeholders against the fences? | — | binding (B-1) — record as ADR: an eighth self-check item, **Fences** | delegate: as proposed — basis: brief §2.2; P02-12 — [DD-14](../decisions.md#dd-14) — ADR 2026-12-19.gate_self_check_eighth_item_fences |

**Round 2** — answered under delegation (autonomous), log.md 11:41. Freed by 03/1 and 03/4.

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 03/5 | Where does the fence question of a delegated stop live? | 03/4 | binding (B-1) — record as ADR: the `FR-<n>` itself, outcome `stop — fence question`, in the stop round | delegate: as proposed — basis: brief §2.2; DD-8 — [DD-15](../decisions.md#dd-15) — ADR 2026-12-19.fence_question_is_a_fence_record |
| 03/12 | How do "the newer decided ADR beats an older one" and Phase 03's "only through a recorded scoped override" hold together? | 03/1 | binding (B-1, B-6) — record as ADR: newer wins only with a recorded Supersedes row or scoped override | delegate: as proposed, `MATERIAL — unconfirmed` — basis: brief §2.1, §2.2; `sdd-compliance-review/SKILL.md:82-97` — [DD-16](../decisions.md#dd-16) — ADR 2026-12-19.newer_adr_wins_only_with_recorded_relation |

No question was parked. No question met a hard stop: no ADR conflicts with another ADR or with
the brief (standing-ADR table above), no dependency is needed, and no action is irreversible.

<a id="dor"></a>
## Definition of Ready

| Criterion | Met | Evidence |
|---|---|---|
| Every ADR file has a compliance response — a binding placeholder gets it when decided | yes | all 16 ADRs are binding placeholders (`reach: binding`, `status: PENDING`) — [ADR table](#adrs) |
| All open questions from Phases 01 and 02 resolved or escalated | yes | [Open items resolved](#compliance); O-8 carried to Phase 04 |
| Project Conventions Confirmation exists and is complete | yes | [Phase 02 conventions](../phase-02-code-analysis/phase.md#conventions) |
| Domain understanding sufficient for a phase-structured plan | yes | [target model](#compliance); seams in [Phase 02](../phase-02-code-analysis/phase.md#code-analysis) |
| No unresolved ambiguity that could mislead the plan | yes | the four undefined rules of the brief settled (DD-12, DD-13, DD-14, DD-16); six `MATERIAL — unconfirmed` answers are recorded proposals the plan follows, for the review round |
| Open items for Phases 02 and 03 resolved; kind confirmed | yes | O-1 … O-7, O-9 … O-11 resolved; kind **feature** |
| Prototypes: choice recorded, outcomes set | n/a | no prototype run (`prototypes: 0`; no choice needed spike evidence) |
| The Architect or its delegate has signalled readiness | yes | readiness decided under delegation (autonomous) on the evidence in this table |

Definition of Ready satisfied. All criteria met. Ready for Phase 04 upon approval by the Architect or its delegate.

<a id="open-items"></a>
## Open Items

- [O-8 \| Acceptance](../phase-01-feature-analysis/phase.md#o-8) — *Settles in:* Phase 04.
- **For Phase 04 (from the gate verifier):** a fence record quotes the **whole** Why or Context row, not its opening — the hand-run table above quotes openings only (summary noticed-1).
- **For the review round** (not blocking): the 16 binding placeholder ADRs, among them six
  `MATERIAL — unconfirmed` answers — [DD-3 \| Only the committed project file sets the dependency policy](../decisions.md#dd-3),
  [DD-7 \| An overridden bundle ADR is marked superseded by an appended section](../decisions.md#dd-7),
  [DD-10 \| A decision touches a decided ADR when it is about what the ADR decides, names or forbids](../decisions.md#dd-10),
  [DD-12 \| Policy order: deny, then allow, then every active rule must pass](../decisions.md#dd-12),
  [DD-13 \| A new dependency is a package the project did not reference before](../decisions.md#dd-13),
  [DD-16 \| A newer decided ADR beats an older one only through a recorded bypass or override](../decisions.md#dd-16).

<a id="outcome"></a>
## Outcome

Ready for Specification. No Architect ADR needed processing; the change crosses no standing
decision. Twelve interview questions settled the open items and the brief's undefined rules —
names, the quoted Why, superseding by an appended block, `FR-<n>` records in any mode, the touch
test, placement, the policy's evaluation order and scope, the eighth self-check item, the fence
question and the precedence reconciliation — each a binding placeholder for the review round.
