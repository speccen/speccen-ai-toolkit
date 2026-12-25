---
id: 2026-12-24.rule_dsl_column
kind: feature
work-kind: feature
status: active
evidence: confirmed
created: 2026-12-25T06:28:16Z
updated: 2026-12-25T11:41:01Z
date: 2026-12-25T06:28:16Z
touches: [system-ontology, arch-ontology-components-domain, arch-ontology-components-behaviour, arch-ontology-components, governing-workflow, readme]
produced: [2026-12-24.rule_dsl_modules, 2026-12-24.dsl_or_dsl_gap, 2026-12-24.statements_for_state_kinds, 2026-12-24.five_new_rule_kinds, 2026-12-24.own_cel_checker, 2026-12-24.missing_values_in_the_dsl, 2026-12-24.conversion_never_guesses, 2026-12-24.facts_that_keep_a_text_exact, 2026-12-24.grammar_details_of_the_rule_dsl, 2026-12-24.list_the_certain_forms, 2026-12-24.keep_certainty_next_to_the_fact]
builds-on: [2026-12-19.components_domain, 2026-12-20.components_behaviour, 2026-12-20.behaviour_ontology_navigation]
specification: ./specification.html
tests: ./test-register.md
reference: ./reference.html
---

# Rule DSL column

[Index](../../index.md)

---

|     | Info |
| --- | --- |
| **What** | Each rule of the domain layer and the behaviour layer has a second text next to its STE sentence: a text in the rule DSL with conditions in a part of CEL, or a sentence that says why there is none. The rule model has five new kinds: `failure`, `transaction`, `permission`, `limit` and `correction`; the scanners do not find them yet |
| **Outcome** | 54 tests green, 257 mutants killed; 38 of the 40 example rules have a text. Eight reviews: the last one found no critical or high finding, and all findings that needed work are corrected. A text can still be wrong: the scanner is not a compiler |
| **Decided** | review round 2026-12-25 ("yes to all"): 9 ADRs decided as proposed, 44 delegated decisions adopted; 9 decisions and 2 lessons graduated, 1 lesson kept local |
| **Touches** | system-ontology, arch-ontology-components-domain, arch-ontology-components-behaviour, arch-ontology-components, governing-workflow, readme |
| **Origin bundle** | bundles/2026-12-24.rule_dsl_column (disposable; this node is the durable residue) |

| Related | |
| --- | --- |
| **Specification** | [specification.html](./specification.html) — intent |
| **Reference** | [reference.html](./reference.html) — outcome |
| **Tests** | [test-register.md](./test-register.md) — every test, its class and its runs |
| **Builds on** | [2026-12-19.components_domain](../2026-12-19.components_domain/node.md) — the shared rule model and the domain layer |
| **Builds on** | [2026-12-20.components_behaviour](../2026-12-20.components_behaviour/node.md) — the behaviour layer and its operation pages |
| **Builds on** | [2026-12-20.behaviour_ontology_navigation](../2026-12-20.behaviour_ontology_navigation/node.md) — the views that show the two columns |
| **Produced** | [2026-12-24.rule_dsl_modules](../../decisions/2026-12-24.rule_dsl_modules.md) — The grammar and checker of the rule DSL live in skills/arch/rule_dsl.py, the writer in rule_dsl_text.py, the reference in rule-dsl.md |
| **Produced** | [2026-12-24.dsl_or_dsl_gap](../../decisions/2026-12-24.dsl_or_dsl_gap.md) — A generated rule has either `dsl` (the text) or `dsl_gap` (why there is none); both keys are optional in the format |
| **Produced** | [2026-12-24.statements_for_state_kinds](../../decisions/2026-12-24.statements_for_state_kinds.md) — Four additive statements — states, show, index and depends on — write the lifecycle, visibility and state-dependent kinds |
| **Produced** | [2026-12-24.five_new_rule_kinds](../../decisions/2026-12-24.five_new_rule_kinds.md) — Failure, transaction and permission join the integration family; limit and correction form the calculation family; ids come from what a rule governs |
| **Produced** | [2026-12-24.own_cel_checker](../../decisions/2026-12-24.own_cel_checker.md) — Conditions are checked by an own standard-library parser for a part of CEL, tested against recorded verdicts of the official parser |
| **Produced** | [2026-12-24.missing_values_in_the_dsl](../../decisions/2026-12-24.missing_values_in_the_dsl.md) — A text from a SQL check says `unknown: skip`; a text from C# has no unknown line and the reference states the difference |
| **Produced** | [2026-12-24.conversion_never_guesses](../../decisions/2026-12-24.conversion_never_guesses.md) — A closed list of C# and SQL forms becomes CEL; every other form leaves the rule without a text and names the form |
| **Produced** | [2026-12-24.facts_that_keep_a_text_exact](../../decisions/2026-12-24.facts_that_keep_a_text_exact.md) — Additive facts (earlier, chained, filter, falls_through, shared_with) keep a DSL text exact; without them the rule has a gap |
| **Produced** | [2026-12-24.grammar_details_of_the_rule_dsl](../../decisions/2026-12-24.grammar_details_of_the_rule_dsl.md) — One trigger on the first line, two places for a handler, throw without a name, bare names in every and index, and a list of functions |
| **Produced** | [2026-12-24.list_the_certain_forms](../../lessons/2026-12-24.list_the_certain_forms.md) — A list of uncertain forms is never complete: list the certain forms and refuse all others |
| **Produced** | [2026-12-24.keep_certainty_next_to_the_fact](../../lessons/2026-12-24.keep_certainty_next_to_the_fact.md) — Keep how certain a fact is next to the fact |
