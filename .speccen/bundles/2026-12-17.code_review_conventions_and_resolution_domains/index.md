---
type: Index
---

# code-review conventions and resolution domains — Analysis Bundle

## Architecture Decision Records

| ADR | Date | Status | Description |
|---|---|---|---|
| [2026-12-17.convention_rule_sources](./adrs/2026-12-17.convention_rule_sources.md) | 2026-12-17 | DECIDED | Convention rules come from written sources and from cited patterns; inferred-rule findings are capped at low; linters are read, never run |
| [2026-12-17.conventions_gate](./adrs/2026-12-17.conventions_gate.md) | 2026-12-17 | DECIDED | A Conventions finding is a quoted rule plus the breaching lines; its consequence is the cost the rule prevents; severity anchors high/medium/low/info |
| [2026-12-17.inferred_rule_record](./adrs/2026-12-17.inferred_rule_record.md) | 2026-12-17 | DECIDED | An inferred rule needs two cited sibling files; its records carry reference.kind pattern, and validate caps them at low |
| [2026-12-17.recon_reads_issue_and_pr_text](./adrs/2026-12-17.recon_reads_issue_and_pr_text.md) | 2026-12-17 | DECIDED | Recon reads the PR description and referenced issues read-only with gh, as data, in a fixed source order |
| [2026-12-17.resolution_domain_replaces_plan_conformance](./adrs/2026-12-17.resolution_domain_replaces_plan_conformance.md) | 2026-12-17 | DECIDED | Plan conformance is widened into a Resolution domain with the id resolution; earlier fingerprints map across |
| [2026-12-17.resolution_json_record](./adrs/2026-12-17.resolution_json_record.md) | 2026-12-17 | DECIDED | A new validated run file resolution.json holds the intent sources and one item per intent with a status, rendered as a Resolution section |
| [2026-12-17.review_units_run_concurrently](./adrs/2026-12-17.review_units_run_concurrently.md) | 2026-12-17 | DECIDED | Reviewers, verifiers and record checkers of one step are launched at the same time; steps stay in order |

## Bundle Control

| File | Type | Description |
|---|---|---|
| [STATE](./STATE.md) | State | Live workflow state |
| [log](./log.md) | Log | Prompt log & transition history |
| [delegated-decisions](./delegated-decisions.md) | DelegatedDecisions | Decisions taken under delegation — review, adopt or override |
| [test-register](./test-register.md) | TestRegister | Every planned test, its class and its runs |
| [speccen-config](./speccen-config.yaml) | Config | Bundle overrides of the project configuration |

## Phases

### Phase 01 — Feature Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | Add a Conventions domain and widen Plan conformance into a Resolution domain in the code-review skill, run as parallel sub-agents |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Feature understood — Conventions domain plus Plan conformance widened to Resolution, run as parallel sub-agents |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | code-review is a pluggable domain engine; new domains slot in, but concurrency is unstated and the record schema has no place for a Resolution table |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | Pluggable engine; three gaps to close — unstated concurrency, no home for the Resolution table, and a gate that blocks consequence-free findings |

### Phase 03 — Compliance & Review

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-03-compliance-review/phase.md) | Phase | COMPLETE | All open items settled under delegation; 6 binding placeholder ADRs wait for the review round; ready for Specification |
| [summary](./phase-03-compliance-review/summary.md) | Summary | COMPLETE | Definition of Ready met; 10 interview answers under delegation; 6 binding placeholder ADRs pending the review round |

### Phase 04 — Specification

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-04-specification/phase.md) | Phase | COMPLETE | Seven-phase plan — rename to Resolution, widen it with intent sources and resolution.json, add Conventions, state concurrency, fixtures and docs; 18 tests at level light |
| [summary](./phase-04-specification/summary.md) | Summary | COMPLETE | Seven-phase plan, 12 requirements, 18 Proof tests at level light; specification and intent seeds frozen |
| [doc-executive](./phase-04-specification/doc-executive.md) | Doc (executive) | COMPLETE | Code reviews will also check the team's conventions and whether a change does what its ticket asks |
| [doc-business](./phase-04-specification/doc-business.md) | Doc (business) | COMPLETE | A reviewer gets a per-ticket table — resolved, partly, not, or unknown — and convention findings that quote the rule |
| [specification](./phase-04-specification/specification.md) | Specification | COMPLETE | Intent specification — code-review gains a Conventions domain and a Resolution domain that replaces Plan conformance, with concurrent review units |

### Phase 05 — Implementation

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-05-implementation/phase.md) | Phase | COMPLETE | Executing the seven-phase plan for the Conventions and Resolution domains |
| [summary](./phase-05-implementation/summary.md) | Summary | COMPLETE | Five-domain code review delivered — Conventions added, Resolution replaces Plan conformance, concurrent units; 18 tests green, 3 evals 3 of 3 |

### Phase 06 — Close-out

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-06-close-out/phase.md) | Phase | COMPLETE | Close-out of the five-domain code review — audience seeds, binding check, mechanical graduation, graduation proposal left pending |
| [summary](./phase-06-close-out/summary.md) | Summary | COMPLETE | Five-domain code review delivered; 18 tests green, 3 evals 3 of 3; review round done — 7 ADRs decided, 8 entries graduated |
| [doc-executive](./phase-06-close-out/doc-executive.md) | Doc (executive) | COMPLETE | Code reviews now also check the team's conventions and whether a change does what its ticket asks |
| [doc-business](./phase-06-close-out/doc-business.md) | Doc (business) | COMPLETE | A reviewer gets a per-item ticket table — resolved, partly, not, or unknown — and convention findings that quote the rule |
| [doc-technical](./phase-06-close-out/doc-technical.md) | Doc (technical) | COMPLETE | Conventions domain, Resolution domain replacing Plan conformance, resolution.json (V-40 – V-47), pattern cap (V-28), concurrent units; 59 tests, 3 evals 3 of 3 |

### Phase 08 — Reference

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-08-reference/phase.md) | Phase | COMPLETE | Layered technical reference for the five-domain code review (Conventions, Resolution, concurrent units) |
| [summary](./phase-08-reference/summary.md) | Summary | COMPLETE | Layered reference for the five-domain code review — C4 descent, records and validator, decisions and why, tests and evals |
| [reference](./phase-08-reference/reference.md) | Reference | COMPLETE | Layered technical reference for the five-domain code review — C4 descent to one run with concurrent units, the Conventions and Resolution domains, resolution.json and V-28 / V-40 – V-47, the reasons, and the test and eval evidence |

## Files

- [eval-coupon_fix-review.md](./files/eval-coupon_fix-review.md)
- [eval-order_api-review.md](./files/eval-order_api-review.md)
- [eval-order_intake-review.md](./files/eval-order_intake-review.md)
