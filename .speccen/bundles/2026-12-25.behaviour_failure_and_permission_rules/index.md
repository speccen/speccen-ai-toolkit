---
type: Index
---

# Behaviour failure and permission rules — Analysis Bundle

## Architecture Decision Records

| ADR | Date | Status | Description |
|---|---|---|---|
| [2026-12-25.authorization_attributes_as_permission](./adrs/2026-12-25.authorization_attributes_as_permission.md) | 2026-12-25 | PENDING | Authorize states user.IsAuthenticated or a role test with the outcome NotAuthorized; AllowAnonymous is allow Anyone; a policy has a gap |
| [2026-12-25.failure_rules_from_certain_forms](./adrs/2026-12-25.failure_rules_from_certain_forms.md) | 2026-12-25 | PENDING | A failure rule comes only from a closed list of code forms; a second way to handle the same call gets a hash of the handling |
| [2026-12-25.fault_result_types](./adrs/2026-12-25.fault_result_types.md) | 2026-12-25 | PENDING | A return type holds a fault when its declaration has a known member, or when the code tests one on it |

## Bundle Control

| File | Type | Description |
|---|---|---|
| [STATE](./STATE.md) | State | Live workflow state |
| [log](./log.md) | Log | Prompt log & transition history |
| [decisions](./decisions.md) | Decisions | Delegated decisions and fence records — review, adopt or override |
| [test-register](./test-register.md) | TestRegister | Every planned test, its class and its runs |
| [speccen-config](./speccen-config.yaml) | Config | Bundle overrides of the project configuration |
| [pr-description](./pr-description.md) | PullRequest | Behaviour failure and permission rules — finished; 3 ADRs, 11 delegated decisions and the graduation proposal wait for the review round |

## Phases

### Phase 01 — Feature Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | The behaviour scan finds failure and permission rules, and lists ignored faults and operations without authorization under Needs attention |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Feature — detection of failure and permission rules, and two lists under Needs attention; three hypotheses to Phase 02 |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | The facts are available in the call records and the scanner; the scan misses calls written with this., which must be corrected first |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | The change fits the structure; calls written with this. are missed today and must be corrected first |

### Phase 03 — Compliance & Review

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-03-compliance-review/phase.md) | Phase | COMPLETE | Three binding placeholders (result types, certain forms, authorization attributes); eleven standing decisions complied with; Definition of Ready met |
| [summary](./phase-03-compliance-review/summary.md) | Summary | COMPLETE | Five decisions answered (three binding, as placeholders); no standing decision crossed; ready for the specification |

### Phase 04 — Specification

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-04-specification/phase.md) | Phase | COMPLETE | Four-phase plan — seams and tests, scanner, model and texts, pages with sample and documents; 9 requirements, 9 proof-1 tests at level standard; repair 1 adds two regression tests |
| [summary](./phase-04-specification/summary.md) | Summary | COMPLETE | Four-phase plan, 9 requirements, 9 proof-1 tests at level standard; no new placeholder |
| [doc-executive](./phase-04-specification/doc-executive.md) | Doc (executive) | COMPLETE | Intent — the toolkit shows failures that nobody handles and operations that are open by mistake |
| [doc-business](./phase-04-specification/doc-business.md) | Doc (business) | COMPLETE | Intent — see what an operation does when a step fails, and who can start it |
| [specification.html](./phase-04-specification/specification.html) | HTML | — | — |
| [specification](./phase-04-specification/specification.md) | Phase | COMPLETE | The complete specification — failure and permission rules in the behaviour layer, 9 requirements |

### Phase 05 — Implementation

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-05-implementation/phase.md) | Phase | COMPLETE | Failure and permission rules built as planned; one deviation: four older expectations changed |
| [summary](./phase-05-implementation/summary.md) | Summary | COMPLETE | Both kinds of rule are built; 9 planned tests green, each seen red first; one local deviation |

### Phase 06 — Close-out

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-06-close-out/phase.md) | Phase | COMPLETE | Working notes of the close-out, the binding check and the graduation proposal |
| [summary](./phase-06-close-out/summary.md) | Summary | COMPLETE | Two more kinds of rule in the behaviour layer; 3 ADRs and the graduation proposal wait for the Architect |
| [doc-executive](./phase-06-close-out/doc-executive.md) | Doc (executive) | COMPLETE | The toolkit shows which failures nobody handles and which operations have no authorization |
| [doc-business](./phase-06-close-out/doc-business.md) | Doc (business) | COMPLETE | See what happens when a step fails, and who can start an operation |
| [doc-technical](./phase-06-close-out/doc-technical.md) | Doc (technical) | COMPLETE | Failure and permission rules in the behaviour layer — scanner facts, rules, texts, pages |

### Phase 07 — Retrospective

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-07-retrospective/phase.md) | Phase | COMPLETE | Two reviews of the whole change, each in a fresh context |
| [summary](./phase-07-retrospective/summary.md) | Summary | COMPLETE | Approved in iteration 2; two repairs hold; two high defects of older code wait for the Architect |
| [retrospective-1](./phase-07-retrospective/retrospective-1.md) | Retrospective | COMPLETE | Iteration 1 — 3 high, 4 medium, 2 low; overloads and second implementations are the weak point |
| [retrospective-2](./phase-07-retrospective/retrospective-2.md) | Retrospective | COMPLETE | Iteration 2 — approved; both repairs hold; nothing high in scope; one high in older code |

### Phase 08 — Reference

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-08-reference/phase.md) | Phase | COMPLETE | Working notes of the technical reference |
| [summary](./phase-08-reference/summary.md) | Summary | COMPLETE | Technical reference with four diagrams, the decisions with their status, and the known limits |
| [reference.html](./phase-08-reference/reference.html) | HTML | — | — |
| [reference](./phase-08-reference/reference.md) | Reference | COMPLETE | Technical reference of the failure and permission rules in the behaviour layer, with their limits |

## Files

- [brief-behaviour-failure-permission.md](./files/brief-behaviour-failure-permission.md)
