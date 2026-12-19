---
type: Summary
phase: "03 — Compliance & Review"
status: COMPLETE
phase_file: ./phase.md
description: Definition of Ready met in iteration 1 — standing ADRs compliant, open items settled under delegation, 9 binding placeholder ADRs for the review round
---

# Phase 03 Summary — Compliance & Review

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** Iteration 1. Binding placeholders written for DD-1 … DD-4 (Phase 01); six standing ADRs checked (all compliant, no override); one interview round of 7 questions answered under delegation (DD-5 … DD-11); migration design, mode-to-branch table and rename scope worked out.

**Outcome:** Definition of Ready satisfied → [full detail](./phase.md#compliance)

**ADRs in scope:** 15 (9 bundle, 6 standing) → [table](./phase.md#adrs)
**Binding ADRs:** 9 raised (DD-1 … DD-4 from Phase 01; DD-5, DD-6, DD-8, DD-10, DD-11 in this phase) — decided 0 / pending 9 → [table](./phase.md#adrs)
**Open items carried forward:** [O-5 \| Acceptance](./phase.md#o-5) (Phase 04) → [detail](./phase.md#open-items)

**Delegated decisions:** 7 in this phase (11 in the bundle) → [delegated-decisions.md](../delegated-decisions.md) — including [DD-6 \| Bundle files carry `version: 6`; v5 bundle files are mapped with the project's kept v5 `stops`](../delegated-decisions.md#dd-6) (`MATERIAL — unconfirmed`).

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 2 corrections (DD-9 and DD-11 basis quotes from the brief rewritten so that only exact brief text is in quotation marks).

| item | result | evidence | verified |
|---|---|---|---|
| 1 Extensions table complete | pass | no `.speccen/extensions/`; [phase.md#extensions](./phase.md#extensions) | n/a — bundle-internal |
| 2 Every ADR file has a compliance response (binding placeholders when decided) | pass | all 9 bundle ADRs are binding placeholders, `PENDING`, `reach: binding` | n/a — bundle-internal |
| 3 All open questions resolved or escalated | pass | [phase.md#interview](./phase.md#interview) 03/1 … 03/5 settle O-2, O-3, O-4, O-6, O-7; O-5 carried | n/a — bundle-internal |
| 4 Affected phase files updated | pass | Phase 01 hypotheses H-2 … H-4 settled by DD-5 … DD-7 (cross-referenced in DoR); no earlier phase content contradicted | n/a — bundle-internal |
| 5 Domain understanding deepened where needed | pass | [phase.md#domain](./phase.md#domain) — touch-point table, Session Start, migration design | confirmed (run 1) |
| 6 ADR table first, current | pass | [phase.md#adrs](./phase.md#adrs) — 9 bundle + 6 standing, each with compliance | confirmed (run 1) |
| 7 Definition of Ready evaluated, all eight criteria | pass | [phase.md#dor](./phase.md#dor) | n/a — bundle-internal |
| 8 Prototypes recorded | n/a | none run; prototypes budget 0 | confirmed (run 1) |
| 9 Every binding decision of 01–03 has its ADR, linked both ways | pass | DD-1 … DD-6, DD-8, DD-10, DD-11 ↔ the 9 ADR files (**Delegated decision** row and DD **ADR** row); DD-7, DD-9 local | n/a — bundle-internal |
| 10 Summary written, links back | pass | this file | n/a — bundle-internal |
| 11 index.md lists every file | pass | index.md regenerated after this summary (9 ADRs, Phase 03 files) | n/a — bundle-internal |
| 12 No `PENDING` non-binding placeholder blocks | pass | none written | n/a — bundle-internal |
| 13 No conflict ADR vs ADR or ADR vs brief | pass | Compliance Iterations → Conflicts: none | n/a — bundle-internal |
| 14 No parked "later" question | pass | round 1 has none | n/a — bundle-internal |
| 15 Quotes match log.md and the brief | pass | every quoted Architect line found in log.md; brief quotes found in files/gh-61-run-modes.md | n/a — bundle-internal |
| noticed-1 | the ownership passage also says the project file is written at Step 0 only to add missing keys | not relevant as a fault — it is the premise DD-5 changes for the v6 upgrade (phase.md → Migration design) | SKILL.md:581 | — |

Claims
- K-1 (row 5) · the bundle file is written once, then changed only by the Architect · `sed -n 581,583p skills/sdd/sdd-governing-workflow/SKILL.md` · that rule → slip — the rule also allows the AI when the Architect asks for that exact change; citation in DD-5 corrected
- K-2 (row 5) · a structured question takes 2–4 options · `grep -n '2–4 options each' skills/sdd/sdd-governing-workflow/SKILL.md` · one hit in Structured questions → confirmed (SKILL.md:224)
- K-3 (row 6) · the standing ADR sets `fixes` 1–10 with invalid counting as 1 · `sed -n 12p .speccen/decisions/2026-11-11.fix_budget_ceiling_10.md` · "# The fix budget is at most 10 fix attempts; an invalid value counts as 1" → confirmed
- K-4 (row 6) · the standing ADR sets default 5, absence and upgrade both 5 · `grep -n 'absence and the upgrade both mean 5' .speccen/decisions/2026-11-12.fix_budget_default_5.md` · at least one hit → confirmed
- K-5 (row 8) · the project config sets Phase 03 prototypes to 0 · `grep -n -A6 'compliance-review:' .speccen/speccen-config.yaml` · `prototypes: 0` → confirmed (line 53)
