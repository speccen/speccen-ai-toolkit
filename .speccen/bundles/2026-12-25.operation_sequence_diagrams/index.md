---
type: Index
---

# Operation sequence diagrams — Analysis Bundle

## Architecture Decision Records

| ADR | Date | Status | Description |
|---|---|---|---|
| [2026-12-25.configuration_values_left_out](./adrs/2026-12-25.configuration_values_left_out.md) | 2026-12-25 | PENDING | A configuration value in a fact is replaced by a fixed word, and the check of the outputs stays |
| [2026-12-25.flow_shows_calls_without_a_record](./adrs/2026-12-25.flow_shows_calls_without_a_record.md) | 2026-12-25 | PENDING | The diagram shows a call through a lazy field and a call inside another class, without a call record |
| [2026-12-25.layer_files_have_lf](./adrs/2026-12-25.layer_files_have_lf.md) | 2026-12-25 | PENDING | The commands write each file of a layer with LF, on each computer |
| [2026-12-25.operation_flow_facts](./adrs/2026-12-25.operation_flow_facts.md) | 2026-12-25 | PENDING | Where the steps, the conditions and the stops of an operation are kept |

## Bundle Control

| File | Type | Description |
|---|---|---|
| [STATE](./STATE.md) | State | Live workflow state |
| [log](./log.md) | Log | Prompt log & transition history |
| [decisions](./decisions.md) | Decisions | Delegated decisions and fence records — review, adopt or override |
| [test-register](./test-register.md) | TestRegister | Every planned test, its class and its runs |
| [speccen-config](./speccen-config.yaml) | Config | Bundle overrides of the project configuration |
| [pr-description](./pr-description.md) | PullRequest | Operation sequence diagrams — finished; the scan draws each operation, and the last two reviews approve the change |

## Phases

### Phase 01 — Feature Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | The behaviour view shows a generated sequence diagram for each operation, and a codebase with configuration values can be scanned |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Feature — a generated sequence diagram for each operation, and a scan that leaves configuration values out; four hypotheses to Phase 02 |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | The scanner has most facts of a diagram, the model keeps few of them; two writing styles hide calls from every operation |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | The facts exist for the most part; calls through lazy fields and through other classes are missed |

### Phase 03 — Compliance & Review

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-03-compliance-review/phase.md) | Phase | COMPLETE | Six decisions, four of them binding placeholders; one standing decision is bypassed for the diagram that the Architect asked for |
| [summary](./phase-03-compliance-review/summary.md) | Summary | COMPLETE | Six decisions, four binding placeholders, one bypass on the request of the Architect; ready for the specification |

### Phase 04 — Specification

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-04-specification/phase.md) | Phase | COMPLETE | Four-phase plan — tests, facts, model and configuration values, view with examples and documents; 8 requirements, 17 proof-1 tests at level standard, three retrospective repairs |
| [summary](./phase-04-specification/summary.md) | Summary | COMPLETE | Four-phase plan, 8 requirements, 8 proof-1 tests at level standard; no new placeholder |
| [doc-executive](./phase-04-specification/doc-executive.md) | Doc (executive) | COMPLETE | Intent — people see how an operation works from a diagram that the toolkit makes |
| [doc-business](./phase-04-specification/doc-business.md) | Doc (business) | COMPLETE | Intent — read the steps of an operation in a diagram, with its rules |
| [specification.html](./phase-04-specification/specification.html) | HTML | — | — |
| [specification](./phase-04-specification/specification.md) | Phase | COMPLETE | The complete specification — a sequence diagram for each operation, 8 requirements |

### Phase 05 — Implementation

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-05-implementation/phase.md) | Phase | COMPLETE | Sequence diagrams generated for each operation; configuration values left out; four local deviations |
| [summary](./phase-05-implementation/summary.md) | Summary | COMPLETE | The diagrams are built; 17 planned tests green, each seen red first; four local deviations |

### Phase 06 — Close-out

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-06-close-out/phase.md) | Phase | COMPLETE | Working notes of the close-out, the binding check and the graduation proposal |
| [summary](./phase-06-close-out/summary.md) | Summary | COMPLETE | A generated sequence diagram for each operation; 4 ADRs and the graduation proposal wait for the Architect |
| [doc-executive](./phase-06-close-out/doc-executive.md) | Doc (executive) | COMPLETE | The toolkit draws how each operation of a system works |
| [doc-business](./phase-06-close-out/doc-business.md) | Doc (business) | COMPLETE | See how an operation works, step by step |
| [doc-technical](./phase-06-close-out/doc-technical.md) | Doc (technical) | COMPLETE | Sequence diagrams — flow facts, model, drawing, configuration values, line endings |

### Phase 07 — Retrospective

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-07-retrospective/phase.md) | Phase | COMPLETE | Five reviews, three repairs; approved, with no HIGH finding open |
| [summary](./phase-07-retrospective/summary.md) | Summary | COMPLETE | Approved in iterations 4 and 5; no HIGH finding is open |
| [retrospective-1](./phase-07-retrospective/retrospective-1.md) | Retrospective | COMPLETE | Iteration 1 — 3 high, 4 medium, 4 low; the order at a stop, calls that disappear, and a value with a quote |
| [retrospective-2](./phase-07-retrospective/retrospective-2.md) | Retrospective | COMPLETE | Iteration 2 — 2 high, 2 medium, 2 low; overrides and inherited calls in an expression |
| [retrospective-3](./phase-07-retrospective/retrospective-3.md) | Retrospective | COMPLETE | Iteration 3 — 2 high, 1 medium, 1 info; an inherited field, and a call after a LINQ word |
| [retrospective-4](./phase-07-retrospective/retrospective-4.md) | Retrospective | COMPLETE | Iteration 4 — approved; 1 medium, 3 low, 1 info |
| [retrospective-5](./phase-07-retrospective/retrospective-5.md) | Retrospective | COMPLETE | Iteration 5 — approved; 2 medium, 3 low, on the small repair after iteration 4 |

### Phase 08 — Reference

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-08-reference/phase.md) | Phase | COMPLETE | Working notes of the technical reference |
| [summary](./phase-08-reference/summary.md) | Summary | COMPLETE | Technical reference with four diagrams, the decisions with their status, and the known limits |
| [reference.html](./phase-08-reference/reference.html) | HTML | — | — |
| [reference](./phase-08-reference/reference.md) | Reference | COMPLETE | Technical reference of the generated sequence diagrams in the behaviour layer, with their limits |

## Files

- [brief-operation-sequence-diagrams.md](./files/brief-operation-sequence-diagrams.md)
