---
type: Phase
phase: "03 — Compliance & Review"
status: COMPLETE
description: Iteration 1 — standing ADRs compliant (repairs.gate keeps the fix-budget rules); open items O-2 … O-7 settled under delegation; 9 binding placeholder ADRs; Definition of Ready met
---

<a id="phase-top"></a>
# run modes — Compliance & Review

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="adrs"></a>
## ADRs in scope

| ADR | Tier | Status | Decision | Compliance |
|---|---|---|---|---|
| [2026-12-19.delegated_reference_files_renamed](../adrs/2026-12-19.delegated_reference_files_renamed.md#decision) | bundle | PENDING | Are the autonomous reference files renamed for delegated modes? | pending decision |
| [2026-12-19.guided_exit_from_phase_01](../adrs/2026-12-19.guided_exit_from_phase_01.md#decision) | bundle | PENDING | In guided mode, how is Phase 01 left? | pending decision |
| [2026-12-19.guided_phase_01_gate_test](../adrs/2026-12-19.guided_phase_01_gate_test.md#decision) | bundle | PENDING | In guided mode, which check replaces the go signal at 01 → 02? | pending decision |
| [2026-12-19.invalid_repairs_values_count_lowest](../adrs/2026-12-19.invalid_repairs_values_count_lowest.md#decision) | bundle | PENDING | What does an invalid repairs value count as? | pending decision |
| [2026-12-19.mode_parameter_at_bundle_creation](../adrs/2026-12-19.mode_parameter_at_bundle_creation.md#decision) | bundle | PENDING | When does speccen:start --mode apply? | pending decision |
| [2026-12-19.per_phase_setup_dropped](../adrs/2026-12-19.per_phase_setup_dropped.md#decision) | bundle | PENDING | Is the per-phase setup "you own the specification and the accept" dropped? | pending decision |
| [2026-12-19.repairs_retrospective_key_added_now](../adrs/2026-12-19.repairs_retrospective_key_added_now.md#decision) | bundle | PENDING | Is repairs.retrospective added in version 6? | pending decision |
| [2026-12-19.v5_bundle_files_mapped_with_kept_stops](../adrs/2026-12-19.v5_bundle_files_mapped_with_kept_stops.md#decision) | bundle | PENDING | How is a v5 bundle config file told apart and mapped? | pending decision |
| [2026-12-19.v6_upgrade_rewrites_project_file_only](../adrs/2026-12-19.v6_upgrade_rewrites_project_file_only.md#decision) | bundle | PENDING | Which config files does the version-6 migration rewrite? | pending decision |
| `.speccen/decisions/2026-11-05.self_check_interview_structure.md` | standing | DECIDED | The gate-test self-check has a fifth check: interview structure | compliant |
| `.speccen/decisions/2026-11-11.fix_budget_ceiling_10.md` | standing | DECIDED | The fix budget is at most 10 fix attempts; an invalid value counts as 1 | compliant |
| `.speccen/decisions/2026-11-11.fix_progress_by_breaches.md` | standing | DECIDED | A gate test makes no progress when a breach comes back or more rows fail — not when fewer rows fail | compliant |
| `.speccen/decisions/2026-11-12.fix_budget_default_5.md` | standing | DECIDED | The fix budget defaults to 5 fix attempts; absence and the upgrade both mean 5 | compliant |
| `.speccen/decisions/2026-11-15.labels_travel_inside_subjects.md` | standing | DECIDED | Labels stay and travel inside a `[number \| text]` subject — never a bare label | compliant |
| `.speccen/decisions/2026-11-15.record_repair_is_not_a_stop.md` | standing | DECIDED | A fix that only repairs how a decision is recorded is not a stop | compliant |

All bundle ADRs are binding placeholders written by the delegate (`reach: binding`): they hold a proposed
answer, no decision, do not block the Definition of Ready, and go to the Architect in the review round.

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied as | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="compliance"></a>
## Compliance Iterations

### Iteration 1 — 2026-12-19

**Bundle ADRs at entry:** none by the Architect. The binding decisions of Phase 01
([DD-1 … DD-4](../phase-01-feature-analysis/phase.md#binding-decisions)) got their binding placeholders
at the start of this phase; Phase 02 listed none.

**Standing (Tier-2) ADRs — enforcement.**

| Standing ADR | What it fixes | This change | Result |
|---|---|---|---|
| `fix_budget_ceiling_10` | `fixes` takes `1`–`10`; invalid counts as `1` | `repairs.gate` takes `1`–`10`; invalid counts as `1` ([DD-10](../delegated-decisions.md#dd-10)) | compliant — the rule is kept; only the key's name changes, as the Architect asked ("yes repairs", log.md 10:05) |
| `fix_budget_default_5` | default `5`; absence and the upgrade both mean `5` | `repairs.gate` default `5`; v6 maps `fixes: n` to `repairs.gate: n`; absence means `5` | compliant |
| `fix_progress_by_breaches` | when a gate repair makes no progress | unchanged; applies to the gate repair loop under its new budget name | compliant |
| `record_repair_is_not_a_stop` | a record repair is not a stop | unchanged | compliant |
| `self_check_interview_structure` | the fifth self-check | unchanged; also runs for `guided`'s Phase 01 gate test ([DD-2](../delegated-decisions.md#dd-2)) | compliant |
| `labels_travel_inside_subjects` | subjects `[number \| text]` | unchanged; new one-line reports (mapping, ignored `--mode`) name items with subjects | compliant |

No divergence from a standing ADR, so no scoped override. When the standing fix-budget entries are next
touched (Phase 06 graduation), their wording names `fixes`; graduating a superseding entry that names
`repairs.gate` is a graduation candidate, not a compliance gap.

**Conflicts.** None: no ADR conflicts with another ADR or with the brief.

<a id="domain"></a>
### Deepened understanding

**The four modes on the two branches** (Phase 02 key observation), per touch point:

| Touch point | `interactive` | `guided` | `supervised` | `autonomous` |
|---|---|---|---|---|
| Phase 01 interview | Architect | Architect | delegate | delegate |
| Leaving Phase 01 | go signal | closing "yes" + gate test ([DD-1](../delegated-decisions.md#dd-1), [DD-2](../delegated-decisions.md#dd-2)) | gate test | gate test |
| Phases 02 – 05 decisions and exits | Architect, go signal | Architect, go signal | delegate, gate test | delegate, gate test |
| Open material decision (stop condition 1) | Architect answers | Architect answers | stop | proposal, `MATERIAL — unconfirmed` |
| Hard stops (2 – 8) | Architect answers | Architect answers | stop | stop |
| Phase 06 | Architect | Architect | delegate, review round | delegate, review round |
| 07 / 08 | on request | on request | on request | on request |
| Records | `log.md`; `decisions.md` only if a decision is delegated (none) | `log.md`; Phase 01 gate check | `decisions.md` | `decisions.md` |

So in the skills: every `gated` branch reads "`interactive` or `guided`" (the Architect decides); every
`autonomous` branch reads "a delegated mode" (`supervised` or `autonomous`); stop condition 1 and
**Proceeding on a proposal** key on the mode instead of `stops`; Phase 01 gets a `guided` exit.

**Session Start.** The Mode question offers four options — exactly the `AskUserQuestion` limit — with
the project's default first, marked `(Recommended)`; `factory` is never offered. `--mode <value>` skips
the question at bundle creation ([DD-3](../delegated-decisions.md#dd-3)); an unknown value (including
`factory` until #63) is refused in one line and the question is asked.

**Migration design** (from [DD-5](../delegated-decisions.md#dd-5), [DD-6](../delegated-decisions.md#dd-6)):

```
Step 0, project file version 5 ──▶ rewrite to version 6:
   mode  := map(mode, effective top-level stops)        gated→interactive; autonomous+ask→supervised;
                                                       autonomous+proceed→autonomous
   v5-stops := old top-level stops (or `ask` if none)  kept, read only for unversioned bundle files
   repairs.gate := fixes (or 5);  repairs.tests := 2;  repairs.retrospective := 2
   remove stops, fixes, per-phase mode/stops/fixes     one line per removed per-phase key with its value
   version := 6                                         one line per rewrite (Step 0)

Reading a bundle or local file:
   has `version: 6`? ──yes──▶ read as v6
        │no
        ▼
   map its mode with: its own stops, else the project's v5-stops, else `ask`   (reported once per session)
   its fixes → repairs.gate; per-phase mode/stops/fixes ignored, reported once
```

Bundle files are written with `version: 6` from now on. A project file that cannot be read is not
upgraded and makes the bundle `interactive` (fail-safe, renamed).

**Rename scope** ([DD-7](../delegated-decisions.md#dd-7)): mode values only; descriptive "gated workflow"
text keeps its words. **Reference files** ([DD-11](../delegated-decisions.md#dd-11)):
`autonomous-execution.md` → `delegated-execution.md`, each `references/autonomous.md` →
`references/delegated.md`; the guardrail lock is updated deliberately (`--update`), and the tests'
path constants follow.

**Collateral restated copies to change together** (Phase 02 Coding Patterns): README config block and
setups ([DD-8](../delegated-decisions.md#dd-8)), ARCHITECTURE "Configuration — the workflow mode",
plugin metadata keywords, worker agent text, code-review Resolution INTENT row naming
`delegated-decisions.md`.

**Prototypes:** none — no material choice with two viable approaches that evidence would decide
(`phases.compliance-review.prototypes` is `0`, project config).

<a id="interview"></a>
## Interview

Mode: `autonomous` (bundle config); `stops: proceed` (project config). The delegate answered from the
basis — the Architect's words in `log.md` 10:05, the brief, the project conventions confirmed in Phase 02,
and the standing ADRs.

**Round 1**

| # | Question | depends on | proposed | answer |
|---|---|---|---|---|
| 03/1 | Does the migration rewrite bundle and local config files, or map them when read? ([O-2](../phase-02-code-analysis/phase.md#o-2)) | — | binding (B-1) — record as ADR: rewrite the project file only; map bundle and local files when read | delegate: as proposed — basis: `SKILL.md:581-583` ownership rule; brief §2.3 — [DD-5](../delegated-decisions.md#dd-5) — ADR [v6_upgrade_rewrites_project_file_only](../adrs/2026-12-19.v6_upgrade_rewrites_project_file_only.md) |
| 03/2 | How does a reader tell a v5 bundle config file from a v6 one, and map it correctly? ([O-3](../phase-02-code-analysis/phase.md#o-3)) | 03/1 | binding (B-1) — record as ADR: `version: 6` in new bundle files; the upgrade keeps `v5-stops:` | delegate: as proposed — basis: brief §2.3; Phase 02 Data Model — [DD-6](../delegated-decisions.md#dd-6) (`MATERIAL — unconfirmed`) — ADR [v5_bundle_files_mapped_with_kept_stops](../adrs/2026-12-19.v5_bundle_files_mapped_with_kept_stops.md) |
| 03/3 | Does renaming `gated` reach the audit and code skills and the plugin metadata? ([O-4](../phase-02-code-analysis/phase.md#o-4)) | — | mode values only; descriptive "gated workflow" stays; keywords updated | delegate: as proposed — basis: log.md 10:05 "yes, interactive and guided"; Phase 02 inventory — [DD-7](../delegated-decisions.md#dd-7) |
| 03/4 | Is losing the README setup "the delegate analyses; you own the specification and the accept" accepted? ([O-6](../phase-02-code-analysis/phase.md#o-6)) | — | binding (B-5) — record as ADR: yes, no replacement | delegate: yes — basis: log.md 10:05 "we do no longer need per phase mode overrides, I think"; "4: one per flow/run" — [DD-8](../delegated-decisions.md#dd-8) — ADR [per_phase_setup_dropped](../adrs/2026-12-19.per_phase_setup_dropped.md) |
| 03/5 | Does `repairs.tests` also cover the Phase 03 iteration cap? ([O-7](../phase-02-code-analysis/phase.md#o-7)) | — | no; the cap stays two | delegate: no — basis: brief §2.2 — [DD-9](../delegated-decisions.md#dd-9) |
| 03/6 | What does an invalid `repairs` value count as? | — | binding (B-1) — record as ADR: the lowest (1, 1, 0) | delegate: as proposed — basis: standing ADR `fix_budget_ceiling_10`; fail-safe — [DD-10](../delegated-decisions.md#dd-10) — ADR [invalid_repairs_values_count_lowest](../adrs/2026-12-19.invalid_repairs_values_count_lowest.md) |
| 03/7 | Are the autonomous reference files renamed for delegated modes? | — | binding (B-1) — record as ADR: yes | delegate: yes — basis: brief §2.1 (collective term) — [DD-11](../delegated-decisions.md#dd-11) — ADR [delegated_reference_files_renamed](../adrs/2026-12-19.delegated_reference_files_renamed.md) |

No question went to a stop round (`stops: proceed`; condition 1 only — no hard stop arose).

<a id="dor"></a>
## Definition of Ready

| Criterion | Met | Evidence |
|---|---|---|
| Every ADR has a compliance response — a binding placeholder gets its response when decided | yes | all 9 bundle ADRs are binding placeholders (`reach: binding`, `PENDING`) |
| All open questions from Phases 01 and 02 resolved or escalated | yes | O-1 settled (Phase 02); O-2, O-3, O-4, O-6, O-7 → 03/1 … 03/5; O-5 carried to Phase 04 |
| Project Conventions Confirmation exists | yes | [Phase 02 → conventions](../phase-02-code-analysis/phase.md#conventions) |
| Domain understanding sufficient for a phase-structured plan | yes | Deepened understanding: touch-point table, migration design, rename scope, collateral copies |
| No unresolved ambiguity | yes | each design point above has a DD; the two `MATERIAL — unconfirmed` (DD-1, DD-6) go to the review round |
| Phase 01 open items for 02/03 resolved; kind confirmed | yes | H-2 confirmed → DD-5; H-3 → DD-6; H-4 → DD-7; H-1 / O-5 carried to Phase 04; kind **feature** confirmed |
| Prototypes recorded | n/a | none run |
| The Architect or its delegate signalled readiness | yes | readiness decided under delegation (autonomous), this table |

<a id="open-items"></a>
## Open Items

<a id="o-5"></a>
- **O-5 — Acceptance** ([H-1](../phase-01-feature-analysis/phase.md#h-1)) — carried to Phase 04.

No other open item. All bundle ADRs are binding placeholders for the review round; none blocks.

<a id="outcome"></a>
## Outcome

Definition of Ready satisfied. All criteria met. Ready for Phase 04 upon approval by the Architect or
its delegate. The standing fix-budget decisions carry over to `repairs.gate` unchanged; the migration
rewrites only the project file and maps older bundle and local files when read, with `version: 6` in new
bundle files and the project's old `stops` kept as `v5-stops:`.
