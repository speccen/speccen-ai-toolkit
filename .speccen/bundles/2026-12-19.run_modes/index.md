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

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | Mode vocabulary spans 49 files; behaviour already splits in two branches (Architect decides / delegate decides), so the four modes map onto it — the change is config, vocabulary, one new 01 → 02 path and a migration that breaks today's upgrade rule |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | The four modes map onto today's two behaviour branches; the cost is width (49 files) and a migration that must break today's add-only upgrade rule |

## Files

| File | Description |
|---|---|
| [gh-61-run-modes.md](./files/gh-61-run-modes.md) | The brief — GitHub issue #61 |
