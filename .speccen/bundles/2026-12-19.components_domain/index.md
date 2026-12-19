---
type: Index
---

# Components domain — Analysis Bundle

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
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | A shared business-rule model for the system ontology and the arch-ontology-components-domain skill that inventories the internal state rules of a .NET / EF Core codebase for agents |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Feature scoped — a shared rule model plus arch-ontology-components-domain for six kinds of internal state rule; 6 hypotheses for Phase 02, 3 binding decisions for Phase 03 |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | How the ontology skills read C#, what they record about state today, where a domain skill and a shared rule model would attach, and which readers must learn about them |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | Nothing in the ontology sees state today; state in a realistic codebase is a string code whose value set is data and whose value is decided one component up — 7 open items for Phase 03 |
