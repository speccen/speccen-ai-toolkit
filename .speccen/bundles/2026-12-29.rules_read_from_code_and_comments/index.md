---
type: Index
---

# Rules read from code and comments — Analysis Bundle

## Architecture Decision Records

| ADR | Date | Status | Description |
|---|---|---|---|
| [2026-12-29.anchors_of_read_rules](./adrs/2026-12-29.anchors_of_read_rules.md) | 2026-12-29 | PENDING | A read rule has the anchor r= with a hash of its text, a difference has d= with its key |
| [2026-12-29.configuration_value_of_an_agent_is_refused](./adrs/2026-12-29.configuration_value_of_an_agent_is_refused.md) | 2026-12-29 | PENDING | A configuration value in the text of an agent is refused, and not replaced |
| [2026-12-29.format_of_read_rules](./adrs/2026-12-29.format_of_read_rules.md) | 2026-12-29 | PENDING | Rules that an agent reads have a format of their own, speccen.ontology.rules-reading/1 |
| [2026-12-29.how_a_proof_finds_its_line](./adrs/2026-12-29.how_a_proof_finds_its_line.md) | 2026-12-29 | PENDING | How a proof finds its line: the nearest hit from an anchor, exact paths, one space for white space |

## Bundle Control

| File | Type | Description |
|---|---|---|
| [STATE](./STATE.md) | State | Live workflow state |
| [log](./log.md) | Log | Prompt log & transition history |
| [decisions](./decisions.md) | Decisions | Delegated decisions and fence records — review, adopt or override |
| [test-register](./test-register.md) | TestRegister | Every planned test, its class and its runs |
| [speccen-config](./speccen-config.yaml) | Config | Bundle overrides of the project configuration |
| [pr-description](./pr-description.md) | PullRequest | Rules read from code and comments, finished; 2 exceptions to older decisions and 4 pending ADRs wait for the Architect |

## Phases

### Phase 01 — Feature Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | An agent writes the business rules and the code-comment differences of a codebase; a script checks each proof and makes the pages |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Feature — rules and differences read by an agent, proved by a script; four hypotheses to Phase 02 |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | The shared modules take a new layer with small additions; the search data and the configuration check need one extension each |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | The shared modules take a new layer with small additions; one standing decision needs a recorded exception |

### Phase 03 — Compliance & Review

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-03-compliance-review/phase.md) | Phase | COMPLETE | Seven decisions, three binding placeholders; two standing decisions get a recorded exception that the brief of the Architect asks for |
| [summary](./phase-03-compliance-review/summary.md) | Summary | COMPLETE | Seven decisions, three binding placeholders, two exceptions that the brief asks for; ready for the specification |

### Phase 04 — Specification

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-04-specification/phase.md) | Phase | COMPLETE | Five-phase plan — tests, proof, layer, index and start page, skill and example; 8 requirements, 8 proof-1 tests at level standard |
| [summary](./phase-04-specification/summary.md) | Summary | COMPLETE | Five-phase plan, 8 requirements, 8 proof-1 tests at level standard; no new placeholder |
| [doc-executive](./phase-04-specification/doc-executive.md) | Doc (executive) | COMPLETE | Intent — the rules of an old system in plain English, with a proof for each rule |
| [doc-business](./phase-04-specification/doc-business.md) | Doc (business) | COMPLETE | Intent — search a rule in plain English and open the code that proves it |
| [specification.html](./phase-04-specification/specification.html) | HTML | — | — |
| [specification](./phase-04-specification/specification.md) | Phase | COMPLETE | The complete specification — rules in plain English with a checked proof, 8 requirements |

### Phase 05 — Implementation

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-05-implementation/phase.md) | Phase | COMPLETE | The rules layer with its proof module, pages, start page list, skill and example; T-1 to T-8 are green |
| [summary](./phase-05-implementation/summary.md) | Summary | COMPLETE | The rules layer is built; 8 of 8 proof-1 tests green, 1 deviation in a test of another layer |

### Phase 06 — Close-out

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-06-close-out/phase.md) | Phase | COMPLETE | Three audience documents; 4 binding decisions with pending ADRs; graduation proposal waits for the Architect |
| [summary](./phase-06-close-out/summary.md) | Summary | COMPLETE | Rules in plain English with a proof, and the differences between comments and code, are a layer of the ontology |
| [doc-executive](./phase-06-close-out/doc-executive.md) | Doc (executive) | COMPLETE | The rules of an old system in plain English, with a proof for each rule |
| [doc-business](./phase-06-close-out/doc-business.md) | Doc (business) | COMPLETE | A reader finds a business rule with normal words and opens the code that proves it |
| [doc-technical](./phase-06-close-out/doc-technical.md) | Doc (technical) | COMPLETE | A new layer with one shared module, two scripts and a skill; seven known limits |

### Phase 07 — Retrospective

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-07-retrospective/phase.md) | Phase | COMPLETE | Iteration 1 of the review — no CRITICAL or HIGH finding, 2 MEDIUM, 4 LOW, 1 INFO |
| [summary](./phase-07-retrospective/summary.md) | Summary | COMPLETE | Iteration 1 — approved, no HIGH or CRITICAL finding; the recommendation is to stop |
| [retrospective-1](./phase-07-retrospective/retrospective-1.md) | Retrospective | COMPLETE | Iteration 1 — 0 critical, 0 high, 2 medium, 4 low, 1 info; the recommendation is to stop |

### Phase 08 — Reference

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-08-reference/phase.md) | Phase | COMPLETE | One technical reference with four diagrams |
| [summary](./phase-08-reference/summary.md) | Summary | COMPLETE | Technical reference of the rules layer, with four diagrams |
| [reference.html](./phase-08-reference/reference.html) | HTML | — | — |
| [reference](./phase-08-reference/reference.md) | Reference | COMPLETE | Technical reference of the rules layer of the system ontology: rules an agent reads from code and comments, with checked proofs |

## Files

| File |
|---|
| [brief-rules-reading.md](./files/brief-rules-reading.md) |
