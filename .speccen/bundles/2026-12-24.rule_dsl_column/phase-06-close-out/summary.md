---
type: Summary
phase: "06 — Close-out"
status: COMPLETE
phase_file: ./phase.md
description: Each rule of both layers has a formal text or a reason why not; 9 ADRs and the graduation proposal wait for the Architect
---

# Phase 06 Summary — Close-out

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** the rule model has five new kinds, and each rule of the domain and behaviour layers has a DSL text next to its STE sentence.

**Outcome:** 38 of the 40 example rules have a text, the other 2 say why not; 46 tests pass and 184 mutants are killed. Six less usual forms of C# still give a text that is not exact → [review 7](../phase-07-retrospective/retrospective-7.md)

**Audience documents (expansion seeds — not for verbatim external sharing):**
- Executive → [doc-executive.md](./doc-executive.md)
- Business → [doc-business.md](./doc-business.md)
- Technical → [doc-technical.md](./doc-technical.md)

**Deviations:** 5, all local → [detail](../phase-05-implementation/phase.md#deviations)

**Delegated decisions:** 51 → [decisions.md](../decisions.md)

**Binding decisions:** 9 · ADRs: 9 (decided 9, pending 0) → [ADRs](../index.md)

**Graduation proposal:** decided — 06/1 to 06/11 promoted, 06/12 kept local → [detail](./phase.md#graduation-proposal)

**Graduated to durable store:** 9 decisions, 2 lessons; also the feature node, the specification and the test register → [.speccen/](../../../index.md)

## Delegate gate check

Self-check: done — 0 corrections.

| # | Item | Result | Evidence | Verified |
|---|---|---|---|---|
| 1 | Extensions | pass | no `.speccen/extensions/close-out/` | n/a — self-check |
| 2 | Plan items ticked | pass | [plan](../phase-04-specification/phase.md#implementation-plan) and the six repairs: no open item | n/a — bundle-internal |
| 3 | Three audience documents, fixed headings, STE style | pass | [technical](./doc-technical.md), [business](./doc-business.md), [executive](./doc-executive.md); no sentence is longer than 25 words | n/a — self-check |
| 4 | No figure for cost | pass | [executive](./doc-executive.md) → Scope Note | n/a — bundle-internal |
| 5 | Known wrong forms are stated | pass | all three documents, and the feature node | n/a — bundle-internal |
| 6 | Deviations linked | pass | [technical](./doc-technical.md), 5 of 5 | n/a — bundle-internal |
| 7 | Binding check | pass | 9 decisions, 9 placeholder ADRs, all `PENDING` | n/a — self-check |
| 8 | Graduation | pass | nothing promoted; the proposal is pending → [phase](./phase.md#graduation-proposal) | n/a — bundle-internal |
| 9 | Fences | pass | no candidate contradicts an active decision | n/a — bundle-internal |
| 10 | Feature node, index and timeline | pass | [node](../../../features/2026-12-24.rule_dsl_column/node.md) | n/a — bundle-internal |
| 11 | Test register | pass | `sync --final`: `ok`, exit 0; copied to the feature folder | n/a — self-check |
| 12 | No code changed | pass | `git diff 072ed15 -- skills tests examples` is empty | n/a — self-check |
