---
type: Summary
phase: "03 — Compliance & Review"
status: COMPLETE
phase_file: ./phase.md
description: Definition of Ready satisfied — 16 binding placeholders for the review round, no standing decision crossed, open items settled or carried to Phase 04
---

# Phase 03 Summary — Compliance & Review

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** Iteration 1: binding placeholders for DD-1 … DD-4; the standing decisions the change touches checked by hand against their quoted Why (8, none crossed); two interview rounds (12 questions) answered under delegation → DD-5 … DD-16, each binding with its placeholder ADR.

**Outcome:** Definition of Ready satisfied → [full detail](./phase.md#compliance) · [DoR](./phase.md#dor)

**ADRs in scope:** 24 (16 bundle, 8 standing) → [table](./phase.md#adrs)
**Binding ADRs:** 16 raised (DD-1 … DD-4 from Phase 01, DD-5 … DD-16 here) — decided 0, pending 16 → [table](./phase.md#adrs)
**Open items carried forward:** [O-8 \| Acceptance](../phase-01-feature-analysis/phase.md#o-8) (Phase 04); for the review round, six `MATERIAL — unconfirmed` answers: [DD-3 \| Only the committed project file sets the dependency policy](../decisions.md#dd-3), [DD-7 \| An overridden bundle ADR is marked superseded by an appended section](../decisions.md#dd-7), [DD-10 \| A decision touches a decided ADR when it is about what the ADR decides, names or forbids](../decisions.md#dd-10), [DD-12 \| Policy order: deny, then allow, then every active rule must pass](../decisions.md#dd-12), [DD-13 \| A new dependency is a package the project did not reference before](../decisions.md#dd-13), [DD-16 \| A newer decided ADR beats an older one only through a recorded bypass or override](../decisions.md#dd-16) → [detail](./phase.md#open-items)

**Delegated decisions:** 16 → [decisions.md](../decisions.md) (12 in this phase).

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 3 corrections (two unescaped `|` in table cells of DD-7 and DD-15 and their ADRs; the DD-4 link in ADR `dependency_policy_evaluation_order` pointed at a bundle-root anchor).

| item | result | evidence | verified |
|---|---|---|---|
| Extensions table complete | pass | no `.speccen/extensions/` (Phase 01 K-5); [phase.md#extensions](./phase.md#extensions) | n/a — bundle-internal |
| Every ADR file has a compliance response (binding placeholders when decided) | pass | 16 of 16 files in `adrs/` carry `status: PENDING` and `reach: binding` | n/a — bundle-internal |
| All open questions resolved or escalated | pass | [Open items resolved](./phase.md#compliance): O-2 … O-6, O-9 … O-11 → DD-5 … DD-11 or analysis; O-8 → Phase 04 | n/a — bundle-internal |
| Affected phase files updated to ADR constraints | pass | no Architect ADR; answers recorded in this phase's file (earlier phase files are not edited, Invariant 1) | n/a — bundle-internal |
| Domain understanding deepened where needed | pass | [target model](./phase.md#compliance) and the four rules the brief left undefined (DD-12, DD-13, DD-14, DD-16), resting on skill facts (K-9, K-10, K-11, K-12) | confirmed (run 1) |
| `phase.md` opens with the ADR table, current | pass | [phase.md#adrs](./phase.md#adrs) — first section; 16 bundle rows (descriptions verbatim) + 8 standing | n/a — bundle-internal |
| Definition of Ready evaluated on all eight criteria | pass | [phase.md#dor](./phase.md#dor) — 8 rows | n/a — bundle-internal |
| Prototypes | n/a | none run; `prototypes: 0` | n/a — bundle-internal |
| Every binding decision of Phases 01–03 has its binding ADR, linked both ways | pass | DD-1 … DD-16 **ADR** rows link `adrs/`; each ADR's **Delegated decision** row links back | n/a — bundle-internal |
| Standing decisions checked; none crossed | pass | [standing-ADR table](./phase.md#compliance): 8 entries with their Why quoted (K-1 … K-8) | confirmed (run 1) |
| No hard stop | pass | no ADR against ADR or brief; no dependency; no irreversible action ([Interview](./phase.md#interview), last paragraph) | n/a — bundle-internal |
| Two-iteration limit | pass | one iteration | n/a — bundle-internal |
| Summary written, links back | pass | links `./phase.md#compliance`, `#dor`, `#adrs`, `#open-items` | n/a — bundle-internal |
| index.md lists every file | pass | regenerated after this summary: 16 ADRs, Phase 03 files | n/a — bundle-internal |
| Interview structure: frontier only, one decision per question | pass | round 1 holds the ten questions with no prerequisite; 03/5 and 03/12 wait for 03/4 and 03/1 (round 2) | n/a — bundle-internal |
| Subjects on items put to the Architect | pass | open items and MATERIAL list carry `[DD-<n> \| …]` subjects | n/a — bundle-internal |
| Reach: every decision has one; binding ADRs linked | pass | DD-5 … DD-16 **Reach** rows; all binding | n/a — bundle-internal |
| Quotes match their source | pass | brief quotes in DD-5 … DD-16 checked against the brief; standing Why quotes rest on K-1 … K-8 | confirmed (run 1) |
| No parked "later" question | pass | none parked | n/a — bundle-internal |
| noticed-1 | K-2, K-3, K-8: each **Why** row continues past the quoted start ("Reach: B-1 — …", "Decided by the Architect in the review round …") | not relevant, because the hand-run table quotes the part that states the reason; carried to Phase 04 as a rule for the feature: a fence record quotes the whole row | K-2, K-3, K-8 | — |

Claims
- K-1 (rows 10, 18) · `.speccen/decisions/2026-12-13.ossie_validation_without_dependency.md` **Why** row holds "The CI job installs nothing, and a new dependency needs the Architect's approval; the vendored schema ties the tests to the exact spec version the export writes." · `grep -n "Why" <file>` · verbatim → confirmed
- K-2 (rows 10, 18) · `.speccen/decisions/2026-12-19.v6_upgrade_rewrites_project_file_only.md` **Why** row starts "Upgrades v1–v5 only added keys; the bundle file is the Architect's after creation and local files are personal." · `grep -n "Why"` · verbatim → confirmed
- K-3 (rows 10, 18) · `.speccen/decisions/2026-12-19.decisions_file_type_renamed.md` **Why** row starts "`delegated-decisions.md` becomes `decisions.md` (brief §2.4). Reach: B-1 — the index generator and later skills read the type." · `grep -n "Why"` · verbatim → confirmed
- K-4 (rows 10, 18) · `.speccen/decisions/2026-11-15.labels_travel_inside_subjects.md` **Why** row starts "The labels make every decision traceable across the log, the delegated decisions and the Retrospective; the Architect could not answer a stop round written in bare labels" · `grep -n "Why"` · verbatim → confirmed
- K-5 (rows 10, 18) · `.speccen/decisions/2026-11-15.record_repair_is_not_a_stop.md` **Why** row: "Under `autonomous` + `stops: proceed` the run stopped on questions whose proposed answer was a plain "yes" — record repairs with nothing for the Architect to decide." · `grep -n "Why"` · verbatim → confirmed
- K-6 (rows 10, 18) · `.speccen/decisions/2026-11-11.fix_progress_by_breaches.md` **Why** row starts "A later verifier run re-checks a different set of rows, so a row count does not compare two runs." · `grep -n "Why"` · verbatim → confirmed
- K-7 (rows 10, 18) · `.speccen/decisions/2026-11-05.self_check_interview_structure.md` **Why** row starts "In the origin bundle the Phase 01 verifier runs failed on interview structure" · `grep -n "Why"` · verbatim → confirmed
- K-8 (rows 10, 18) · `.speccen/decisions/2026-12-19.delegated_reference_files_renamed.md` **Why** row starts "`autonomous` becomes one of three delegated modes, but `autonomous-execution.md` and each `references/autonomous.md` govern all of them." · `grep -n "Why"` · verbatim → confirmed
- K-9 (row 5, DD-16) · `skills/sdd/sdd-compliance-review/SKILL.md:82-84` holds "Precedence: a Tier-2 ADR governs by default. A bundle (Tier-1) ADR may diverge from a Tier-2 one **only** through an explicit, recorded **scoped override**." · `sed -n 82,84p` · present → confirmed
- K-10 (row 5, DD-11) · `skills/sdd/sdd-governing-workflow/SKILL.md:25` starts "This skill keeps every rule resident." · `sed -n 25p` · present → confirmed
- K-11 (row 5, DD-9) · `skills/sdd/sdd-governing-workflow/references/config-upgrade.md:123` starts "When the template gains a key, its `version` goes up by one" · `sed -n 123p` · present → confirmed
- K-12 (row 5, DD-14) · the self-check in `skills/sdd/sdd-governing-workflow/references/delegated-execution.md:92-107` has exactly seven numbered checks, the seventh **Reach** · `sed -n 92,107p <file> \| grep -cE '^  [0-9]\.'` · 7 → confirmed
