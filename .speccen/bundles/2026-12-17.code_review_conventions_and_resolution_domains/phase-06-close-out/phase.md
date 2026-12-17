---
type: Phase
phase: "06 — Close-out"
status: COMPLETE
description: Close-out of the five-domain code review — audience seeds, binding check, mechanical graduation, graduation proposal left pending
---

<a id="phase-top"></a>
# Phase 06 — Close-out

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| — | no `.speccen/extensions/close-out/` | n/a |

<a id="documentation"></a>
## Documentation

- Checklist: every item of the Implementation Plan is ticked (`phase-04-specification/phase.md`, 0 unticked); none skipped.
- Audience seeds: [doc-executive.md](./doc-executive.md), [doc-business.md](./doc-business.md), [doc-technical.md](./doc-technical.md); each links its Phase 04 intent seed.
- Test register: `test_register.py sync <bundle> --write --final` → `ok`, exit 0, 0 divergences.

<a id="binding-check"></a>
## Binding check

Binding decisions: 15 · ADRs: 7 (decided 0, pending 7)

| ADR | Binding decisions |
|---|---|
| [resolution_domain_replaces_plan_conformance](../adrs/2026-12-17.resolution_domain_replaces_plan_conformance.md) | DD-1, DD-6, DD-15 |
| [recon_reads_issue_and_pr_text](../adrs/2026-12-17.recon_reads_issue_and_pr_text.md) | DD-2, DD-9 |
| [convention_rule_sources](../adrs/2026-12-17.convention_rule_sources.md) | DD-3, DD-11 |
| [conventions_gate](../adrs/2026-12-17.conventions_gate.md) | DD-4, DD-8, DD-10 |
| [review_units_run_concurrently](../adrs/2026-12-17.review_units_run_concurrently.md) | DD-5, DD-13 |
| [resolution_json_record](../adrs/2026-12-17.resolution_json_record.md) | DD-7 |
| [inferred_rule_record](../adrs/2026-12-17.inferred_rule_record.md) | DD-3, DD-16, DD-18 |

Every binding decision has its ADR. Local: DD-12, DD-14, DD-17, DD-19, DD-20, DD-21.

<a id="graduation"></a>
## Graduation

- Path 1 (overrides): none — no bundle ADR overrides a project-level decision.
- Mechanical: feature node `.speccen/features/2026-12-17.code_review_conventions_and_resolution_domains/` with `specification.html` + `.md` and `test-register.md`; store `index.md` and `timeline.md` updated. `produced: []` until the Architect decides the proposal.

<a id="graduation-proposal"></a>
## Graduation Proposal

Pending — the Architect decides (autonomous mode writes nothing discretionary to `.speccen/`).

| # | Candidate | Kind | Proposed | Evidence |
|---|---|---|---|---|
| 1 | ADR resolution_domain_replaces_plan_conformance | decision | promote, if the review decides the ADR — binding (B-1) | T-4, T-5, T-17 green; `canonical_fp` in V-30 / V-31 |
| 2 | ADR recon_reads_issue_and_pr_text | decision | promote, if the review decides the ADR — binding (B-1, B-4) | T-6, T-14 green; INTENT.md sources 5 – 6 |
| 3 | ADR convention_rule_sources | decision | promote, if the review decides the ADR — binding (B-1) | T-1 green; T-15 decoy CD-1 (CI-enforced) not reported |
| 4 | ADR conventions_gate | decision | promote, if the review decides the ADR — binding (B-1) | T-2 green; T-15 3 of 3 |
| 5 | ADR review_units_run_concurrently | decision | promote, if the review decides the ADR — binding (B-2) | T-12 green; evals ran 7 reviewers at the same time |
| 6 | ADR resolution_json_record | decision | promote, if the review decides the ADR — binding (B-1) | T-7 – T-11 green; three eval runs validate |
| 7 | ADR inferred_rule_record | decision | promote, if the review decides the ADR — binding (B-1) | T-3 green; T-15 C-3 confirmed at low with `pattern` |
| 8 | L-1 severity-only disagreement forces `needs_validation` | lesson | keep local — it asks for a rule change, which is a later decision | T-16 F-3 (low / high / medium) |
| 9 | L-2 Resolution anchors overlap on error-path acceptance items | lesson | keep local — same reason | T-16 F-3 |
| 10 | L-3 one cause from two intent items (Deviation 2) | lesson | promote — it applies to every per-item review | T-16 and T-17 merges, DD-21 |

<a id="outcome"></a>
## Outcome

Close-out complete. Review round pending: 7 binding ADRs, 21 delegated decisions (DD-4, DD-6, DD-7, DD-21 material and unconfirmed), the graduation proposal.

<a id="open-items"></a>
## Open Items

- The review round (Architect).
- Review lead time is not measured.
