---
type: Index
---

# Rule DSL column — Analysis Bundle

## Architecture Decision Records

| ADR | Date | Status | Description |
|---|---|---|---|
| [2026-12-24.conversion_never_guesses](./adrs/2026-12-24.conversion_never_guesses.md) | 2026-12-24 | DECIDED | A closed list of C# and SQL forms becomes CEL; every other form leaves the rule without a text and names the form |
| [2026-12-24.dsl_or_dsl_gap](./adrs/2026-12-24.dsl_or_dsl_gap.md) | 2026-12-24 | DECIDED | A generated rule has either `dsl` (the text) or `dsl_gap` (why there is none); both keys are optional in the format |
| [2026-12-24.facts_that_keep_a_text_exact](./adrs/2026-12-24.facts_that_keep_a_text_exact.md) | 2026-12-24 | DECIDED | Additive facts (earlier, chained, filter, falls_through, shared_with) keep a DSL text exact; without them the rule has a gap |
| [2026-12-24.five_new_rule_kinds](./adrs/2026-12-24.five_new_rule_kinds.md) | 2026-12-24 | DECIDED | Failure, transaction and permission join the integration family; limit and correction form the calculation family; ids come from what a rule governs |
| [2026-12-24.grammar_details_of_the_rule_dsl](./adrs/2026-12-24.grammar_details_of_the_rule_dsl.md) | 2026-12-24 | DECIDED | One trigger on the first line, two places for a handler, throw without a name, bare names in every and index, and a list of functions |
| [2026-12-24.missing_values_in_the_dsl](./adrs/2026-12-24.missing_values_in_the_dsl.md) | 2026-12-24 | DECIDED | A text from a SQL check says `unknown: skip`; a text from C# has no unknown line and the reference states the difference |
| [2026-12-24.own_cel_checker](./adrs/2026-12-24.own_cel_checker.md) | 2026-12-24 | DECIDED | Conditions are checked by an own standard-library parser for a part of CEL, tested against recorded verdicts of the official parser |
| [2026-12-24.rule_dsl_modules](./adrs/2026-12-24.rule_dsl_modules.md) | 2026-12-24 | DECIDED | The grammar and checker of the rule DSL live in skills/arch/rule_dsl.py, the writer in rule_dsl_text.py, the reference in rule-dsl.md |
| [2026-12-24.statements_for_state_kinds](./adrs/2026-12-24.statements_for_state_kinds.md) | 2026-12-24 | DECIDED | Four additive statements — states, show, index and depends on — write the lifecycle, visibility and state-dependent kinds |

## Bundle Control

| File | Type | Description |
|---|---|---|
| [STATE](./STATE.md) | State | Live workflow state |
| [log](./log.md) | Log | Prompt log & transition history |
| [decisions](./decisions.md) | Decisions | Delegated decisions and fence records — review, adopt or override |
| [test-register](./test-register.md) | TestRegister | Every planned test, its class and its runs |
| [speccen-config](./speccen-config.yaml) | Config | Bundle overrides of the project configuration |
| [pr-description](./pr-description.md) | PullRequest | Rule DSL column — finished; the seventh review approved it with 3 medium and 4 low findings; 8 material decisions and 9 ADRs wait for the Architect |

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

### Phase 04 — Specification

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-04-specification/phase.md) | Phase | COMPLETE | Six-phase plan — model and seams, checker, writer, layers, views and pages, examples and documents; 12 requirements; 19 proof-1 and 1 proof-2 tests, all with a mutant check |
| [summary](./phase-04-specification/summary.md) | Summary | COMPLETE | Six-phase plan, 12 requirements with 22 scenarios, 20 tests at level full; two binding placeholders raised |
| [doc-executive](./phase-04-specification/doc-executive.md) | Doc (executive) | COMPLETE | Intent — every business rule has a formal text that a script can check |
| [doc-business](./phase-04-specification/doc-business.md) | Doc (business) | COMPLETE | Intent — read a business rule as a sentence and as a formal text, next to each other |
| [specification.html](./phase-04-specification/specification.html) | ? (HTML) | — | — |
| [specification](./phase-04-specification/specification.md) | Phase | COMPLETE | The complete specification — a formal text next to the STE sentence of every rule, five new kinds, 12 requirements |

### Phase 05 — Implementation

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-05-implementation/phase.md) | Phase | COMPLETE | The rule DSL column built as planned, with one deviation that makes the texts more exact |
| [summary](./phase-05-implementation/summary.md) | Summary | COMPLETE | The rule DSL column is built; 54 tests green, each seen red first and each mutant killed; five local deviations; eight retrospective repairs |

### Phase 06 — Close-out

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-06-close-out/phase.md) | Phase | COMPLETE | Working notes of the close-out, the binding check and the graduation proposal |
| [summary](./phase-06-close-out/summary.md) | Summary | COMPLETE | Each rule of both layers has a formal text or a reason why not; 9 ADRs decided; 9 decisions and 2 lessons in the durable store |
| [doc-executive](./phase-06-close-out/doc-executive.md) | Doc (executive) | COMPLETE | Business rules from code and database now have a formal text that a script can check |
| [doc-business](./phase-06-close-out/doc-business.md) | Doc (business) | COMPLETE | Read a business rule as a sentence and as a formal text, next to each other |
| [doc-technical](./phase-06-close-out/doc-technical.md) | Doc (technical) | COMPLETE | The rule DSL column — a checker, a writer and a reader of C# statements; two columns in both rule layers |

### Phase 07 — Retrospective

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-07-retrospective/phase.md) | Phase | COMPLETE | Review of the whole change in a fresh context |
| [summary](./phase-07-retrospective/summary.md) | Summary | COMPLETE | Iteration 8 — approved; F-7.1 to F-7.7 are corrected and no in-scope finding came back; no critical or high finding; 3 medium and 4 low new findings in scope |
| [retrospective-1](./phase-07-retrospective/retrospective-1.md) | Retrospective | COMPLETE | Iteration 1 — 7 high, 8 medium and 4 low findings; ordinary code can still give a DSL text that differs from the code |
| [retrospective-2](./phase-07-retrospective/retrospective-2.md) | Retrospective | COMPLETE | Iteration 2 — all 19 findings of iteration 1 are corrected; 5 high, 4 medium and 8 low new findings, in other parts of the facts |
| [retrospective-3](./phase-07-retrospective/retrospective-3.md) | Retrospective | COMPLETE | Iteration 3 — one form of F-1.6 is still there (high); all findings of iteration 2 are corrected or decided; 3 medium, 6 low and 1 info new findings |
| [retrospective-4](./phase-07-retrospective/retrospective-4.md) | Retrospective | COMPLETE | Iteration 4 — F-3.1 is corrected; one part of F-1.10 is still there and gives a wrong text in a save hook (high); 2 medium and 1 low new findings |
| [retrospective-5](./phase-07-retrospective/retrospective-5.md) | Retrospective | COMPLETE | Iteration 5 — all in-scope findings of iterations 1 to 4 are corrected; a loop over a list from an index with a point stops the scan (high, there since repair 2); 1 medium, 3 low, 1 info |
| [retrospective-6](./phase-07-retrospective/retrospective-6.md) | Retrospective | COMPLETE | Iteration 6 — all in-scope findings of iterations 1 to 5 are corrected; a method with `=>` and a lambda with statements stops the scan (high, there since repair 4); 1 low and 1 info in scope, 1 medium and 1 low out of scope |
| [retrospective-7](./phase-07-retrospective/retrospective-7.md) | Retrospective | COMPLETE | Iteration 7 — all in-scope findings of iterations 1 to 6 are corrected and none came back; no critical or high finding; 3 medium and 4 low findings in scope, in less usual forms of code |
| [retrospective-8](./phase-07-retrospective/retrospective-8.md) | Retrospective | COMPLETE | Iteration 8 — F-7.1 to F-7.7 are corrected and no in-scope finding came back; no critical or high finding; 3 medium and 4 low findings in scope, one of them about texts that repair 7 took away |

### Phase 08 — Reference

| File | Type | Status | Description |
|---|---|---|---|
| [phase](./phase-08-reference/phase.md) | Phase | COMPLETE | Working notes of the technical reference |
| [summary](./phase-08-reference/summary.md) | Summary | COMPLETE | Technical reference with six diagrams, the reasons, the eight reviews and the known limits; a reduced markdown form |
| [reference.html](./phase-08-reference/reference.html) | ? (HTML) | — | — |
| [reference](./phase-08-reference/reference.md) | Reference | COMPLETE | Technical reference of the rule DSL column: a formal text next to the STE sentence of each business rule, with its limits |

## Files

| File |
|---|
| [brief-rule-dsl.md](./files/brief-rule-dsl.md) |
