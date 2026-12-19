---
type: Index
---

# Chesterton fence and dependency policy — Analysis Bundle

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
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | Protect decided ADRs with a Chesterton fence check, add ADR precedence rules, and let a committed dependency policy say which dependencies the delegate may add |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Feature understood — ADR precedence, a Chesterton fence record in every mode, and a committed fail-safe dependency policy for the delegate |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | Where the ADR precedence, the fence check and the dependency policy land in the skills — the seams exist; the brief's terms collide with the store's edge names |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | Every part of the request has a seam in the skills; the brief's bypass/override collide with the store's override/supersession names |

## Files

| File | Description |
|---|---|
| [gh-62-chesterton-fence-and-dependency-policy.md](./files/gh-62-chesterton-fence-and-dependency-policy.md) | GitHub issue #62 — Chesterton fence for decided ADRs, ADR precedence, and a dependency policy (part 2 of 3), copied verbatim as the request brief |
