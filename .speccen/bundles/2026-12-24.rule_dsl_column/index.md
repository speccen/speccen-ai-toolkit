---
type: Index
---

# Rule DSL column — Analysis Bundle

## Architecture Decision Records

| ADR | Date | Status | Description |
|---|---|---|---|
| [2026-12-24.conversion_never_guesses](./adrs/2026-12-24.conversion_never_guesses.md) | 2026-12-24 | PENDING | A closed list of C# and SQL forms becomes CEL; every other form leaves the rule without a text and names the form |
| [2026-12-24.dsl_or_dsl_gap](./adrs/2026-12-24.dsl_or_dsl_gap.md) | 2026-12-24 | PENDING | A generated rule has either `dsl` (the text) or `dsl_gap` (why there is none); both keys are optional in the format |
| [2026-12-24.five_new_rule_kinds](./adrs/2026-12-24.five_new_rule_kinds.md) | 2026-12-24 | PENDING | Failure, transaction and permission join the integration family; limit and correction form the calculation family; ids come from what a rule governs |
| [2026-12-24.missing_values_in_the_dsl](./adrs/2026-12-24.missing_values_in_the_dsl.md) | 2026-12-24 | PENDING | A text from a SQL check says `unknown: skip`; a text from C# has no unknown line and the reference states the difference |
| [2026-12-24.own_cel_checker](./adrs/2026-12-24.own_cel_checker.md) | 2026-12-24 | PENDING | Conditions are checked by an own standard-library parser for a part of CEL, tested against recorded verdicts of the official parser |
| [2026-12-24.rule_dsl_modules](./adrs/2026-12-24.rule_dsl_modules.md) | 2026-12-24 | PENDING | The grammar and checker of the rule DSL live in skills/arch/rule_dsl.py, the writer in rule_dsl_text.py, the reference in rule-dsl.md |
| [2026-12-24.statements_for_state_kinds](./adrs/2026-12-24.statements_for_state_kinds.md) | 2026-12-24 | PENDING | Four additive statements — states, show, index and depends on — write the lifecycle, visibility and state-dependent kinds |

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

### Phase 03 — Compliance & Review

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-03-compliance-review/phase.md) | Phase | COMPLETE | Seven binding placeholders (modules, dsl or dsl_gap, state statements, new kinds, own CEL checker, missing values, conversion without a guess); twelve standing decisions complied with; Definition of Ready met |
| [summary](./phase-03-compliance-review/summary.md) | Summary | COMPLETE | Ten decisions answered (seven binding, as placeholders); twelve standing decisions complied with, none crossed; ready for the specification |

## Files

| File |
|---|
| [brief-rule-dsl.md](./files/brief-rule-dsl.md) |
