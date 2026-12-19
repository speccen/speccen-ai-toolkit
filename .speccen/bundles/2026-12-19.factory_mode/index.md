---
type: Index
---

# Factory mode — Analysis Bundle

## Bundle Control

| File | Type | Description |
|---|---|---|
| [STATE](./STATE.md) | State | Live workflow state |
| [log](./log.md) | Log | Prompt log & transition history |
| [decisions](./decisions.md) | Decisions | Decisions taken under delegation — review, adopt or override |
| [speccen-config](./speccen-config.yaml) | Config | Bundle overrides of the project configuration |

## Phases

### Phase 01 — Feature Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | A factory mode that runs phases 01–08 unattended, turns every stop into decide, end unfinished or out of scope, adds retrospective repair, and ends with a draft PR |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Feature understood — factory mode runs 01–08 unattended, resolves every stop without waiting, adds retrospective repair and ends with a draft PR |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | IN PROGRESS | Code analysis of the command, the governing skill and the phase skills a factory mode changes |
| [summary](./phase-02-code-analysis/summary.md) | Summary | IN PROGRESS | Code analysis in progress |

## Files

| File | Description |
|---|---|
| [gh-63-factory-mode.md](./files/gh-63-factory-mode.md) | The brief — GitHub issue #63, copied at session start |
