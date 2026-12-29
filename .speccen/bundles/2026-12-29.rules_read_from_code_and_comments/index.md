---
type: Index
---

# Rules read from code and comments — Analysis Bundle

## Bundle Control

| File | Type | Description |
|---|---|---|
| [STATE](./STATE.md) | State | Live workflow state |
| [log](./log.md) | Log | Prompt log & transition history |
| [decisions](./decisions.md) | Decisions | Delegated decisions and fence records — review, adopt or override |
| [speccen-config](./speccen-config.yaml) | Config | Bundle overrides of the project configuration |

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

## Files

| File |
|---|
| [brief-rules-reading.md](./files/brief-rules-reading.md) |
