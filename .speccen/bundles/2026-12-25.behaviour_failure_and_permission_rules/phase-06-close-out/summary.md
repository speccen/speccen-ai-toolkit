---
type: Summary
phase: "06 — Close-out"
status: COMPLETE
phase_file: ./phase.md
description: Two more kinds of rule in the behaviour layer; 3 ADRs decided; 3 decisions and 2 lessons in the durable store
---

# Phase 06 Summary — Close-out

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---


**Work completed:** the behaviour layer finds `failure` and `permission` rules, and lists ignored faults and missing authorization.

**Outcome:** 11 planned tests pass; the earlier rules of the sample did not change; two reviews → [reviews](../phase-07-retrospective/summary.md)

**Audience documents (expansion seeds — not for verbatim external sharing):**
- Executive → [doc-executive.md](./doc-executive.md)
- Business → [doc-business.md](./doc-business.md)
- Technical → [doc-technical.md](./doc-technical.md)

**Deviations:** 1, local → [detail](../phase-05-implementation/phase.md#deviations)

**Delegated decisions:** 11 → [decisions.md](../decisions.md)

**Binding decisions:** 3 · ADRs: 3 (decided 3, pending 0): `fault_result_types`, `failure_rules_from_certain_forms`, `authorization_attributes_as_permission`

**Graduation proposal:** decided — 06/1 to 06/5 promoted → [detail](./phase.md#graduation-proposal)

**Graduated to durable store:** 3 decisions, 2 lessons; also the feature node, the specification and the test register → [.speccen/](../../../index.md)

## Delegate gate check

This check is of the end of the factory run, before the review round.

Self-check: done — 0 corrections.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions | pass | no `.speccen/extensions/close-out/` | n/a — self-check |
| 2 | Plan items ticked | pass | [plan](../phase-04-specification/phase.md#implementation-plan) and repair 1 | n/a — bundle-internal |
| 3 | Three audience documents, fixed headings, STE style | pass | the three documents | n/a — self-check |
| 4 | Known limits are stated | pass | business and technical documents; the skill | n/a — bundle-internal |
| 5 | Binding check | pass | 3 decisions, 3 placeholder ADRs, all `PENDING` | n/a — self-check |
| 6 | Graduation and fences | pass | nothing promoted; no candidate contradicts an active decision | n/a — bundle-internal |
| 7 | Feature node, index and timeline | pass | [node](../../../features/2026-12-25.behaviour_failure_and_permission_rules/node.md) | n/a — bundle-internal |
| 8 | Test register | pass | `sync --final`: `ok`; copied to the feature folder | n/a — self-check |
| 9 | No code changed | pass | `git diff ae76773 -- skills tests examples` is empty | n/a — self-check |
