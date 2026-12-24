---
type: Index
---

# Rule DSL column — Analysis Bundle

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
| [phase](./phase-01-feature-analysis/phase.md) | Phase | COMPLETE | Every business rule of the system ontology gets a generated DSL text (own statements, CEL conditions) next to its STE sentence, with five new rule kinds, a checker, a two-column rule card and regenerated examples |
| [summary](./phase-01-feature-analysis/summary.md) | Summary | COMPLETE | Feature — a generated and checked DSL text for each rule next to its STE sentence, five new kinds, two-column cards, regenerated examples; three hypotheses to Phase 02 |

### Phase 02 — Code Analysis

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-02-code-analysis/phase.md) | Phase | COMPLETE | Both rule layers generate the STE explanation in one place after all facts are known, so the DSL text fits there; conditions are C# or SQL text of a small set of forms; two tests pin whole rule records and one pins the row markup |
| [summary](./phase-02-code-analysis/summary.md) | Summary | COMPLETE | One place in each layer generates the STE text, so the DSL text fits there; three state kinds need an additive statement; method calls and missing values are decisions for Phase 03 |

## Files

| File |
|---|
| [brief-rule-dsl.md](./files/brief-rule-dsl.md) |
