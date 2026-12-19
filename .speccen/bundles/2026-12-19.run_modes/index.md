---
type: Index
---

# run modes — Analysis Bundle

## Bundle Control

| File | Type | Description |
|---|---|---|
| [STATE](./STATE.md) | State | Live workflow state |
| [log](./log.md) | Log | Prompt log & transition history |
| [delegated-decisions](./delegated-decisions.md) | DelegatedDecisions | Decisions taken under delegation — review, adopt or override |
| [speccen-config](./speccen-config.yaml) | Config | Bundle overrides of the project configuration |

## Phases

### Phase 01 — Feature Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | Replace mode + stops with one word per run (interactive, guided, supervised, autonomous), add --mode, config v6 with repairs:, rename the decisions file |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Feature understood — one word per run (interactive, guided, supervised, autonomous), --mode, config v6 with repairs:, decisions file renamed |

## Files

| File | Description |
|---|---|
| [gh-61-run-modes.md](./files/gh-61-run-modes.md) | The brief — GitHub issue #61 |
