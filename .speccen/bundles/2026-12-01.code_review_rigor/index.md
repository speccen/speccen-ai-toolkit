---
type: Index
---

# code-review-rigor — Analysis Bundle

## Bundle Control

| File | Type | Description |
|---|---|---|
| [STATE](./STATE.md) | State | Live workflow state |
| [log](./log.md) | Log | Prompt log & transition history |
| [delegated-decisions](./delegated-decisions.md) | DelegatedDecisions | Decisions taken under delegation in autonomous mode — review, adopt or override |
| [speccen-config](./speccen-config.yaml) | Config | Bundle overrides of the project configuration |

## Phases

### Phase 01 — Feature Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | Stage 1 of raising speccen code-review to Cloudflare security-audit rigor — a static review engine with selectable domains (Security, Plan conformance, Testing, Reliability), verified findings, a schema and validator, plus the 12 cleanup fixes |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Stage 1 scope settled (engine, four domains, fixtures, 12 cleanup fixes); Phase 02 confirms cleanup findings and conventions, Phase 03 decides rubric reuse, fixtures, schema and fallback |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | code-review is a 546-line single-file checklist skill; all 12 cleanup findings hold at a06c19f; nothing invokes it; Cloudflare's material is copyable but its validators are Node and its companions assume bounded local execution; the repo has no unit-test suite for scripts |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | All 12 cleanup findings hold; nothing invokes code-review; Cloudflare class material is copyable with an engine rule, its Node validators are rewritten in Python; no test suite exists for shipped scripts |

### Phase 03 — Compliance & Review

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-03-compliance-review/phase.md) | Phase | COMPLETE | No bundle ADRs; two standing ADRs apply and are complied with; P03-1 – P03-10 settled in three interview rounds (DD-9 – DD-27, three MATERIAL — unconfirmed); Definition of Ready met in iteration 1 |
| [summary](./phase-03-compliance-review/summary.md) | Summary | COMPLETE | Definition of Ready met in iteration 1 — engine design fixed by DD-9 – DD-27 (three MATERIAL — unconfirmed); two standing ADRs complied with; O-3 carried to Phase 04 |

## Files

| File |
|---|
| [HANDOFF.md](./files/HANDOFF.md) |
