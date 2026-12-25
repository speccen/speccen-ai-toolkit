---
type: Phase
phase: "03 — Compliance & Review"
status: COMPLETE
description: Seven binding placeholders (modules, dsl or dsl_gap, state statements, new kinds, own CEL checker, missing values, conversion without a guess); twelve standing decisions complied with; Definition of Ready met
---

<a id="phase-top"></a>
# Rule DSL column — Compliance & Review

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="adrs"></a>
## ADRs in scope

| ADR | Tier | Status | Decision | Compliance |
|---|---|---|---|---|
| [2026-12-24.rule_dsl_modules](../adrs/2026-12-24.rule_dsl_modules.md#decision) | bundle | PENDING | The grammar and checker of the rule DSL live in skills/arch/rule_dsl.py, the writer in rule_dsl_text.py, the reference in rule-dsl.md | pending decision |
| [2026-12-24.dsl_or_dsl_gap](../adrs/2026-12-24.dsl_or_dsl_gap.md#decision) | bundle | PENDING | A generated rule has either `dsl` (the text) or `dsl_gap` (why there is none); both keys are optional in the format | pending decision |
| [2026-12-24.statements_for_state_kinds](../adrs/2026-12-24.statements_for_state_kinds.md#decision) | bundle | PENDING | Four additive statements — states, show, index and depends on — write the lifecycle, visibility and state-dependent kinds | pending decision |
| [2026-12-24.five_new_rule_kinds](../adrs/2026-12-24.five_new_rule_kinds.md#decision) | bundle | PENDING | Failure, transaction and permission join the integration family; limit and correction form the calculation family; ids come from what a rule governs | pending decision |
| [2026-12-24.own_cel_checker](../adrs/2026-12-24.own_cel_checker.md#decision) | bundle | PENDING | Conditions are checked by an own standard-library parser for a part of CEL, tested against recorded verdicts of the official parser | pending decision |
| [2026-12-24.missing_values_in_the_dsl](../adrs/2026-12-24.missing_values_in_the_dsl.md#decision) | bundle | PENDING | A text from a SQL check says `unknown: skip`; a text from C# has no unknown line and the reference states the difference | pending decision |
| [2026-12-24.conversion_never_guesses](../adrs/2026-12-24.conversion_never_guesses.md#decision) | bundle | PENDING | A closed list of C# and SQL forms becomes CEL; every other form leaves the rule without a text and names the form | pending decision |
| `.speccen/decisions/2026-12-13.code_layer_stdlib_scanner.md` | standing | DECIDED | C# facts come from a standard-library text scanner; the agent classifies only the rest | compliant |
| `.speccen/decisions/2026-12-13.configuration_values_never_recorded.md` | standing | DECIDED | Configuration values are never recorded — key names only, with a leak check | compliant |
| `.speccen/decisions/2026-12-13.ossie_validation_without_dependency.md` | standing | DECIDED | Validate the Ossie export with a vendored schema, not a new dependency | compliant |
| `.speccen/decisions/2026-12-14.format_changes_stay_additive.md` | standing | DECIDED | Changes to components.json and the taxonomy file stay additive | compliant |
| `.speccen/decisions/2026-12-19.domain_view_rendered_in_python.md` | standing | DECIDED | The domain view is a static page rendered in Python, with no JavaScript viewer | compliant |
| `.speccen/decisions/2026-12-19.fixed_rule_kinds_additive.md` | standing | DECIDED | Fixed rule kinds, changed only additively | compliant |
| `.speccen/decisions/2026-12-19.rule_id_and_record_format.md` | standing | DECIDED | Rule ids come from what a rule governs; every rule is one record in `speccen.ontology.rules/1` | compliant |
| `.speccen/decisions/2026-12-19.shared_rule_model_module.md` | standing | DECIDED | The shared rule model is `skills/arch/rule_model.py` plus `skills/arch/rule-model.md` | compliant |
| `.speccen/decisions/2026-12-20.generated_ste_explanation.md` | standing | DECIDED | Every rule gets a generated STE explanation from its facts; agent statements are STE too | compliant |
| `.speccen/decisions/2026-12-20.integration_rule_ids.md` | standing | DECIDED | Integration rule ids per kind | compliant |
| `.speccen/decisions/2026-12-20.request_validation_is_reject.md` | standing | DECIDED | Request validation at an operation's entry is `reject`; conditions on an entity stay domain `invariant` | compliant |
| `.speccen/decisions/2026-12-20.view_links_to_the_owning_layer.md` | standing | DECIDED | A layer's view links to the view of the layer that owns a fact and does not draw it again | compliant |

<a id="compliance"></a>
## Compliance Iterations

**Iteration 1.** There is no bundle ADR of the Architect. Twelve standing decisions touch this change; no decision crosses
one ([FR-1 to FR-12](../decisions.md#fr-1)). No conflict with the brief.

How each kind is written (O-5):

| Kind | Form |
|---|---|
| lifecycle | `states Order.Status: OrderStatus.Draft, OrderStatus.Placed` |
| transition | `on Component.Method`, the guards as `require … else throw X` or `when …`, then `set Order.Status = OrderStatus.Placed` |
| invariant | database: `every Entity:` with `require … else stop`; code: `on Component.Method` with `require … else throw X` |
| side-effect | default: `on Entity.insert`, `when !has(Entity.column)`, `set …`; hook: `on Entity.save` or `on Entity.delete`, `set …` |
| visibility | `show Entity where …` or `index name covers Entity where …` |
| state-dependent | `on Component.Method`, `depends on Order.Status: …` |
| reaction | `on Component.Method`, `when Order.Status == …`, `publish Event` |

A property of an enum type is written with its type (`OrderStatus.Draft`), as the conditions in the code are. Then a script can
compare the two layers. A `call` without parentheses means that the rule does not record the arguments.

<a id="prototypes"></a>
## Prototypes

None: `phases.compliance-review.prototypes` is `0`.

<a id="open-items"></a>
## Open Items

None. O-3 to O-7 are answered in the interview. The kind of request is confirmed: feature.

<a id="interview"></a>
## Interview

**Round 1**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 03/1 | Where do the grammar, the checker and the writer of the DSL live? | — | binding — record as ADR: two shared modules next to `rule_model.py`, loaded by path: `skills/arch/rule_dsl.py` (grammar and checker) and `skills/arch/rule_dsl_text.py` (facts of a rule to a text). The grammar is described in `skills/arch/rule-dsl.md` | delegate: as proposed — basis: `2026-12-19.shared_rule_model_module`; brief, "What to deliver" 3 — [DD-3](../decisions.md#dd-3) — ADR [2026-12-24.rule_dsl_modules](../adrs/2026-12-24.rule_dsl_modules.md) |
| 03/2 | How does a record show a rule that cannot be written in the DSL? | — | binding — record as ADR: two optional keys. `dsl` is the text. `dsl_gap` is one STE sentence that says why there is no text. A generated rule has exactly one of the two; an older file with neither stays valid. `dsl` holds the recovered rule only, so an intended rule can get its own key later | delegate: as proposed — basis: brief, "What to deliver" 2 and "Decisions already taken"; `2026-12-14.format_changes_stay_additive` — [DD-4](../decisions.md#dd-4) — ADR [2026-12-24.dsl_or_dsl_gap](../adrs/2026-12-24.dsl_or_dsl_gap.md) |
| 03/3 | How are lifecycle, visibility and state-dependent rules written? | — | binding — record as ADR: four additive statements: `states P: a, b [held in table]`, `show Entity where condition`, `index name covers Entity where condition` and `depends on P [: a, b]`. The other state kinds use the statements of the brief with the events `Entity.insert`, `Entity.update`, `Entity.delete` and `Entity.save` | delegate: as proposed — basis: brief: "If one does not fit, extend the grammar additively and record the decision" — [DD-5](../decisions.md#dd-5) — ADR [2026-12-24.statements_for_state_kinds](../adrs/2026-12-24.statements_for_state_kinds.md) |
| 03/4 | Which ids and which facts do failure, transaction, permission, limit and correction have? | — | binding — record as ADR: ids: `failure:<From>-><To>@<fault or exception>[#<hash of the types>]`, `transaction:<From>#<hash of the calls>`, `permission:<Operation>[#<hash of the condition>]` or `permission:<A>-><B>`, `limit:<Subject>[@<name>]#<hash of the condition>`, `correction:<Subject>[@<name>]#<hash of the condition>`. The facts are listed for each kind in `rule-model.md` | delegate: as proposed — basis: `2026-12-19.rule_id_and_record_format`, `2026-12-20.integration_rule_ids`; brief, "What to deliver" 1 — [DD-6](../decisions.md#dd-6) — ADR [2026-12-24.five_new_rule_kinds](../adrs/2026-12-24.five_new_rule_kinds.md) |
| 03/5 | How is a CEL condition checked without a dependency? | — | binding — record as ADR: an own parser in `rule_dsl.py` for the part of CEL that rules need. A form outside that part is refused with a message. The recorded verdicts of the official parser are a test fixture. A range `a <= x <= b` is refused | delegate: as proposed — basis: brief, "Limits"; `2026-12-13.ossie_validation_without_dependency`; `.speccen/dependency-policy.yaml` (no active rule) — [DD-7](../decisions.md#dd-7) — ADR [2026-12-24.own_cel_checker](../adrs/2026-12-24.own_cel_checker.md) |

**Round 2**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 03/6 | How does a text say what occurs when a value is missing? | 03/3 | binding — record as ADR: a text from a SQL check ends with `unknown: skip` when a column in it can be missing, because the database then accepts the row. A text from C# has no such line, and `rule-dsl.md` states the difference | delegate: as proposed — basis: brief, convention 8; [Phase 02, condition forms](../phase-02-code-analysis/phase.md#code-analysis) — [DD-8](../decisions.md#dd-8) — ADR [2026-12-24.missing_values_in_the_dsl](../adrs/2026-12-24.missing_values_in_the_dsl.md) |
| 03/7 | What happens to a C# or SQL form that has no certain CEL form? | 03/2, 03/5 | binding — record as ADR: a closed list of forms is converted. Any other form gives `dsl_gap` with the form in the sentence. Names stay as the code writes them. A condition that ends an operation is written as `require !(…) else …`, and only `!x`, `==` and `!=` are turned around, because the inverse of `>` is not certain for every type | delegate: as proposed — basis: brief: "Never guess and never drop the rule silently"; convention 7 — [DD-9](../decisions.md#dd-9) — ADR [2026-12-24.conversion_never_guesses](../adrs/2026-12-24.conversion_never_guesses.md) |
| 03/8 | Where do the two columns appear in the views? | 03/2 | in the rule tables of both views: the column "Simplified Technical English" holds the explanation and the statement, the next column "DSL" holds the text or the reason. Below 900 px the cells go below each other. The operation cards keep the explanation and link to the rule | delegate: as proposed — basis: brief, "What to deliver" 4; the row markup in `test_domain_ontology.py`; `2026-12-19.domain_view_rendered_in_python` — [DD-10](../decisions.md#dd-10) |
| 03/9 | How is a sequence rule for an event written, when sending and handling are two rules? | 03/3 | the text is the handling rule, `on Event` and `call Handler`; a comment line names the method that publishes the event | delegate: as proposed — basis: brief, convention 4 — [DD-11](../decisions.md#dd-11) |
| 03/10 | How do the markdown pages show a text of several lines? | 03/2 | as a fenced block. Entity pages: one block at each rule. Operation pages and summaries: one block for each group, with the rule id as a comment line above each text | delegate: as proposed — basis: brief, "What to deliver" 4; a table cell cannot hold indented lines — [DD-12](../decisions.md#dd-12) |

<a id="extensions"></a>
## Extensions

| Extension | Requirement | Status | Evidence |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="outcome"></a>
## Outcome

Definition of Ready satisfied. All criteria met. Ready for Phase 04 upon approval by the Architect or its delegate.

| Criterion | Evidence |
|---|---|
| Every ADR has a compliance response, or is a binding placeholder | 7 binding placeholders, all `PENDING` |
| Open questions resolved | O-1, O-2 in Phase 02; O-3 to O-7 in the interview |
| Conventions confirmed | [Phase 02](../phase-02-code-analysis/phase.md#conventions) |
| Domain understanding sufficient | the table of forms above covers all 12 kinds; 03/4 covers the new ones |
| No ambiguity left | 03/7 gives every unknown form the same result |
| Phase 01 items resolved, kind confirmed | feature |
| Prototypes | none run |
| Fence records | FR-1 to FR-12 |
| Readiness signalled | this gate test, basis: the brief and the standing decisions |
