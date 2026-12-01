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
| [test-register](./test-register.md) | TestRegister | 30 planned tests (30 proof-1); 0 open divergences |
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

### Phase 04 — Specification

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-04-specification/phase.md) | Phase | COMPLETE | Seven-phase plan — seams and failing tests, review_tool.py, fixture tool and fixtures, four domain packages, the SKILL.md engine rewrite, retrospective/worker/docs/CI, then validation by unit tests, mutants and fixture evals; 18 requirements, 30 proof-1 tests |
| [summary](./phase-04-specification/summary.md) | Summary | COMPLETE | Plan approved under delegation — 7 plan phases, 18 requirements, 30 proof-1 tests (4 fixture evals, bar ≥ 2 of 3 found, 0 false confirmed); specification assembled and rendered |
| [doc-executive](./phase-04-specification/doc-executive.md) | Doc (executive) | COMPLETE | Intent — code reviews give findings that a second agent checks, with a clear record of what the review covered |
| [doc-business](./phase-04-specification/doc-business.md) | Doc (business) | COMPLETE | Intent — a reviewer selects review areas, gets checked findings and a coverage statement, sets the assessment, and files issues only after a confirmation |
| [specification.html](./phase-04-specification/specification.html) | Specification | COMPLETE | Intent specification — code-review becomes a static review engine with selectable domains, verified findings in validated JSON records and a derived report; stage 1 builds Security, Plan conformance, Testing and Reliability |
| [specification](./phase-04-specification/specification.md) | Specification | COMPLETE | Reduced Markdown projection of specification.html |

### Phase 05 — Implementation

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-05-implementation/phase.md) | Phase | COMPLETE | Engine, four domain packages, tools and 30 tests delivered and green; 4 fixture evals meet the bar; T-19/T-20 mutant checks waived by the Architect |
| [summary](./phase-05-implementation/summary.md) | Summary | COMPLETE | Engine, four domain packages, tools and 30 tests delivered; all green; 4 fixture evals meet the bar; T-19/T-20 mutant checks waived by the Architect |

### Phase 06 — Close-out

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-06-close-out/phase.md) | Phase | COMPLETE | Close-out working notes — checklist verified, three outcome seeds written, feature node and attachments graduated, review round done (G-1, G-2 promoted) |
| [summary](./phase-06-close-out/summary.md) | Summary | COMPLETE | code-review is a domain review engine with four verified domains; all four fixture evals meet the bar; review round done |
| [doc-executive](./phase-06-close-out/doc-executive.md) | Doc (executive) | COMPLETE | Outcome — code reviews give findings that a second agent checks, with a clear record of what each review covered; all four review areas meet their quality bar |
| [doc-business](./phase-06-close-out/doc-business.md) | Doc (business) | COMPLETE | Outcome — a reviewer selects review areas, gets findings that a second agent checked, sees what the review covered, sets the assessment, and files issues only after a confirmation |
| [doc-technical](./phase-06-close-out/doc-technical.md) | Doc (technical) | COMPLETE | code-review rewritten as a domain review engine — Recon, isolated reviewers, coverage critic, fresh verifiers, validated JSON records, derived report — with four domain packages and fixture evals |

### Phase 08 — Reference

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-08-reference/phase.md) | Phase | COMPLETE | Reference pass working notes — scope, depth descent, diagram verification |
| [summary](./phase-08-reference/summary.md) | Summary | COMPLETE | Layered technical reference for code-review-rigor, approved by the Architect and copied into the feature node |
| [reference.html](./phase-08-reference/reference.html) | Reference | COMPLETE | Layered technical reference for code-review-rigor — C4 descent from context to one review run, the record data model, the reasons for the design, and the test and eval evidence |
| [reference](./phase-08-reference/reference.md) | Reference | COMPLETE | Layered technical reference for code-review-rigor — C4 descent from context to one review run, the record data model, the reasons for the design, and the test and eval evidence |

## Files

| File |
|---|
| [HANDOFF.md](./files/HANDOFF.md) |
