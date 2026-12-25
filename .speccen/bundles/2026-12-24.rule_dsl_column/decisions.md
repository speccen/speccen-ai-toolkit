---
type: Decisions
description: Delegated decisions and fence records — review, adopt or override
---

# Rule DSL column — Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — When this step is done

|     | Info |
| --- | --- |
| **Phase** | Feature Analysis |
| **When** | 2026-12-24 14:47 UTC |
| **Question** | When is this step done? |
| **Interview question** | `01/1` |
| **Decision** | Decided under delegation (factory): every sample rule has an accepted DSL text or a stated reason, both views show two columns, the examples are regenerated, all suites pass |
| **Basis** | brief, "What to deliver" 2 to 5 |
| **Alternatives** | count only the rules that convert |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-2"></a>
## DD-2 — The new kinds are proven by tests, not by the examples

|     | Info |
| --- | --- |
| **Phase** | Feature Analysis |
| **When** | 2026-12-24 14:47 UTC |
| **Question** | Do the examples need rules of the five new kinds? |
| **Interview question** | `01/2` |
| **Decision** | Decided under delegation (factory): no; the scanners do not find these kinds yet, so tests prove the ids, the texts and the validation |
| **Basis** | brief, "Not in this step" |
| **Alternatives** | hand-written sample rules, which would show output that the skills do not produce |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-3"></a>
## DD-3 — Modules and document for the DSL

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-24 14:51 UTC |
| **Question** | Where do the grammar, the checker and the writer of the DSL live? |
| **Interview question** | `03/1` |
| **Decision** | Decided under delegation (factory): two shared modules next to `rule_model.py`, loaded by path: `skills/arch/rule_dsl.py` (grammar and checker) and `skills/arch/rule_dsl_text.py` (facts of a rule to a text). The grammar is described in `skills/arch/rule-dsl.md` |
| **Basis** | `2026-12-19.shared_rule_model_module`; brief, "What to deliver" 3 |
| **Alternatives** | one module for both; a copy in each skill |
| **Materiality** | not material |
| **Reach** | `binding (B-1)` — B-1: every rule layer must use these modules |
| **ADR** | [2026-12-24.rule_dsl_modules](./adrs/2026-12-24.rule_dsl_modules.md) |
| **Status** | ADOPTED — review round 2026-12-25, question R/2 (log.md 2026-12-25 08:12) |

<a id="dd-4"></a>
## DD-4 — A rule has `dsl` or `dsl_gap`

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-24 14:51 UTC |
| **Question** | How does a record show a rule that cannot be written in the DSL? |
| **Interview question** | `03/2` |
| **Decision** | Decided under delegation (factory): two optional keys. `dsl` is the text. `dsl_gap` is one STE sentence that says why there is no text. A generated rule has exactly one of the two; an older file with neither stays valid. `dsl` holds the recovered rule only, so an intended rule can get its own key later |
| **Basis** | brief, "What to deliver" 2 and "Decisions already taken"; `2026-12-14.format_changes_stay_additive` |
| **Alternatives** | one key that is an object; a line in "Needs attention" only |
| **Materiality** | MATERIAL — unconfirmed |
| **Reach** | `binding (B-1)` — B-1: every reader and later rule skill uses these keys |
| **ADR** | [2026-12-24.dsl_or_dsl_gap](./adrs/2026-12-24.dsl_or_dsl_gap.md) |
| **Status** | ADOPTED — review round 2026-12-25, question R/2, R/3 (log.md 2026-12-25 08:12) |

<a id="dd-5"></a>
## DD-5 — Four statements for the state kinds

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-24 14:51 UTC |
| **Question** | How are lifecycle, visibility and state-dependent rules written? |
| **Interview question** | `03/3` |
| **Decision** | Decided under delegation (factory): four additive statements: `states P: a, b [held in table]`, `show Entity where condition`, `index name covers Entity where condition` and `depends on P [: a, b]`. The other state kinds use the statements of the brief with the events `Entity.insert`, `Entity.update`, `Entity.delete` and `Entity.save` |
| **Basis** | brief: "If one does not fit, extend the grammar additively and record the decision" |
| **Alternatives** | a gap for these three kinds; `require P in [a, b]`, which would claim a check that the code does not do |
| **Materiality** | MATERIAL — unconfirmed |
| **Reach** | `binding (B-1, B-4)` — B-1: later rule layers write these kinds in the same way; B-4: statements that the approved grammar does not have |
| **ADR** | [2026-12-24.statements_for_state_kinds](./adrs/2026-12-24.statements_for_state_kinds.md) |
| **Status** | ADOPTED — review round 2026-12-25, question R/2, R/3 (log.md 2026-12-25 08:12) |

<a id="dd-6"></a>
## DD-6 — Ids and facts of the five new kinds

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-24 14:51 UTC |
| **Question** | Which ids and which facts do failure, transaction, permission, limit and correction have? |
| **Interview question** | `03/4` |
| **Decision** | Decided under delegation (factory): ids: `failure:<From>-><To>@<fault or exception>[#<hash of the types>]`, `transaction:<From>#<hash of the calls>`, `permission:<Operation>[#<hash of the condition>]` or `permission:<A>-><B>`, `limit:<Subject>[@<name>]#<hash of the condition>`, `correction:<Subject>[@<name>]#<hash of the condition>`. The facts are listed for each kind in `rule-model.md` |
| **Basis** | `2026-12-19.rule_id_and_record_format`, `2026-12-20.integration_rule_ids`; brief, "What to deliver" 1 |
| **Alternatives** | sequential ids; ids from file and line |
| **Materiality** | MATERIAL — unconfirmed |
| **Reach** | `binding (B-1, B-6)` — B-1: certifications and later scanners use these ids; B-6: extends `2026-12-19.fixed_rule_kinds_additive` |
| **ADR** | [2026-12-24.five_new_rule_kinds](./adrs/2026-12-24.five_new_rule_kinds.md) |
| **Status** | ADOPTED — review round 2026-12-25, question R/2, R/3 (log.md 2026-12-25 08:12) |

<a id="dd-7"></a>
## DD-7 — Own checker for a part of CEL

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-24 14:51 UTC |
| **Question** | How is a CEL condition checked without a dependency? |
| **Interview question** | `03/5` |
| **Decision** | Decided under delegation (factory): an own parser in `rule_dsl.py` for the part of CEL that rules need. A form outside that part is refused with a message. The recorded verdicts of the official parser are a test fixture. A range `a <= x <= b` is refused |
| **Basis** | brief, "Limits"; `2026-12-13.ossie_validation_without_dependency`; `.speccen/dependency-policy.yaml` (no active rule) |
| **Alternatives** | the official runtime in the tests; no check of conditions |
| **Materiality** | MATERIAL — unconfirmed |
| **Reach** | `binding (B-1, B-4)` — B-1: every DSL text is checked by this parser; B-4: the first expression parser in the toolkit |
| **ADR** | [2026-12-24.own_cel_checker](./adrs/2026-12-24.own_cel_checker.md) |
| **Status** | ADOPTED — review round 2026-12-25, question R/2, R/3 (log.md 2026-12-25 08:12) |

<a id="dd-8"></a>
## DD-8 — Missing values

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-24 14:51 UTC |
| **Question** | How does a text say what occurs when a value is missing? |
| **Interview question** | `03/6` |
| **Decision** | Decided under delegation (factory): a text from a SQL check ends with `unknown: skip` when a column in it can be missing, because the database then accepts the row. A text from C# has no such line, and `rule-dsl.md` states the difference |
| **Basis** | brief, convention 8; [Phase 02, condition forms](../phase-02-code-analysis/phase.md#code-analysis) |
| **Alternatives** | write a `!= null` test in every condition; ignore the difference |
| **Materiality** | MATERIAL — unconfirmed |
| **Reach** | `binding (B-1)` — B-1: every later conversion follows it |
| **ADR** | [2026-12-24.missing_values_in_the_dsl](./adrs/2026-12-24.missing_values_in_the_dsl.md) |
| **Status** | ADOPTED — review round 2026-12-25, question R/2, R/3 (log.md 2026-12-25 08:12) |

<a id="dd-9"></a>
## DD-9 — The conversion never guesses

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-24 14:51 UTC |
| **Question** | What happens to a C# or SQL form that has no certain CEL form? |
| **Interview question** | `03/7` |
| **Decision** | Decided under delegation (factory): a closed list of forms is converted. Any other form gives `dsl_gap` with the form in the sentence. Names stay as the code writes them. A condition that ends an operation is written as `require !(…) else …`, and only `!x`, `==` and `!=` are turned around, because the inverse of `>` is not certain for every type |
| **Basis** | brief: "Never guess and never drop the rule silently"; convention 7 |
| **Alternatives** | convert by the most likely meaning; keep the raw text inside the DSL |
| **Materiality** | MATERIAL — unconfirmed |
| **Reach** | `binding (B-1)` — B-1: later scanners must follow it |
| **ADR** | [2026-12-24.conversion_never_guesses](./adrs/2026-12-24.conversion_never_guesses.md) |
| **Status** | ADOPTED — review round 2026-12-25, question R/2, R/3 (log.md 2026-12-25 08:12) |

<a id="dd-10"></a>
## DD-10 — Two columns inside the rule tables

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-24 14:51 UTC |
| **Question** | Where do the two columns appear in the views? |
| **Interview question** | `03/8` |
| **Decision** | Decided under delegation (factory): in the rule tables of both views: the column "Simplified Technical English" holds the explanation and the statement, the next column "DSL" holds the text or the reason. Below 900 px the cells go below each other. The operation cards keep the explanation and link to the rule |
| **Basis** | brief, "What to deliver" 4; the row markup in `test_domain_ontology.py`; `2026-12-19.domain_view_rendered_in_python` |
| **Alternatives** | a new card layout that replaces the tables |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-11"></a>
## DD-11 — An event chain is written as the handling rule

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-24 14:51 UTC |
| **Question** | How is a sequence rule for an event written, when sending and handling are two rules? |
| **Interview question** | `03/9` |
| **Decision** | Decided under delegation (factory): the text is the handling rule, `on Event` and `call Handler`; a comment line names the method that publishes the event |
| **Basis** | brief, convention 4 |
| **Alternatives** | two texts in one record |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-12"></a>
## DD-12 — DSL text in the markdown pages

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-24 14:51 UTC |
| **Question** | How do the markdown pages show a text of several lines? |
| **Interview question** | `03/10` |
| **Decision** | Decided under delegation (factory): as a fenced block. Entity pages: one block at each rule. Operation pages and summaries: one block for each group, with the rule id as a comment line above each text |
| **Basis** | brief, "What to deliver" 4; a table cell cannot hold indented lines |
| **Alternatives** | `<br>` in a table cell |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | DELEGATED |

## Fence records

<a id="fr-1"></a>
## FR-1 — code layer stdlib scanner

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-24 14:51 UTC |
| **Decision** | [03/5] — [DD-7](#dd-7) |
| **Fence** | `2026-12-13.code_layer_stdlib_scanner` — `scan_csharp.py` reads the C# source as text, without a build. Each fact it finds is `declared` with `file:line`. The agent proposes roles only for what no taxonomy rule matches, in `classification.json`, recorded as `inferred`. Roslyn stays an option for later. |
| **Why it stands** | "No new dependency (stop condition 3; data-store rule 7); CI has no .NET SDK; the tests are deterministic and standard-library only." |
| **Crosses** | no — both modules use the standard library only |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-2"></a>
## FR-2 — configuration values never recorded

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-24 14:51 UTC |
| **Decision** | [03/7] — [DD-9](#dd-9) |
| **Fence** | `2026-12-13.configuration_values_never_recorded` — The components layer records `appsettings*.json` key names, never values; a base address is recorded only as the host of a literal in code. Before writing, every output is checked for configuration values (at least 8 characters, not a plain word, and each `key=value` part of a connection string except `Database` / `Initial Catalog`); a hit writes nothing (exit 4). |
| **Why it stands** | "`.github/SECURITY.md` puts secrets in scope; the data-store skill already has a leak check (rule 2)." |
| **Crosses** | no — the text is built only from facts that the record already holds; no new source is read |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-3"></a>
## FR-3 — ossie validation without dependency

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-24 14:51 UTC |
| **Decision** | [03/5] — [DD-7](#dd-7) |
| **Fence** | `2026-12-13.ossie_validation_without_dependency` — CI checks the export with the standard library against a vendored, pinned copy of Ossie's `ossie-schema.json`; the official validator (which needs `pyyaml`, `jsonschema`) runs only outside the repository, as recorded evidence. |
| **Why it stands** | "The CI job installs nothing, and a new dependency needs the Architect's approval; the vendored schema ties the tests to the exact spec version the export writes." |
| **Crosses** | no — the same method: recorded evidence from the official tool, no dependency |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-4"></a>
## FR-4 — format changes stay additive

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-24 14:51 UTC |
| **Decision** | [03/2] — [DD-4](#dd-4) |
| **Fence** | `2026-12-14.format_changes_stay_additive` — Every change to `components.json` and to the taxonomy file stays additive: no key is removed or changes meaning. |
| **Why it stands** | "Extends `2026-12-13.additive_components_format` to the taxonomy file: an additive change keeps every reader and every existing taxonomy working." |
| **Crosses** | no — two new optional keys; no key changes its meaning |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-5"></a>
## FR-5 — domain view rendered in python

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-24 14:51 UTC |
| **Decision** | [03/8] — [DD-10](#dd-10) |
| **Fence** | `2026-12-19.domain_view_rendered_in_python` — Python renders one self-contained page: per entity an inline SVG state diagram and the rule tables; no JavaScript viewer folder. |
| **Why it stands** | "Phase 04 interview 04/2: agents read the pages; the view is for people; the components layer uses a JavaScript viewer folder. Reach: B-4 — a way of building a view that the ontology did not use before. Decided by the Architect in the review round (question [ADR 2026-12-19.domain_view_rendered_in_python], log.md 22:55), accepting the delegate's proposal (DD-17)." |
| **Crosses** | no — the views stay static pages rendered in Python |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-6"></a>
## FR-6 — fixed rule kinds additive

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-24 14:51 UTC |
| **Decision** | [03/4] — [DD-6](#dd-6) |
| **Fence** | `2026-12-19.fixed_rule_kinds_additive` — Fixed set. State family: lifecycle/transition, cross-field invariant, implicit side effect, hidden visibility, state-dependent behaviour, reaction. Integration family: gate, route, reject, sequence/compensate, derive. A new kind only by an additive version. |
| **Why it stands** | "Phase 01 interview 01/2: both rule skills write one model; a pluggable kind list was the alternative. Reach: B-1 — later rule skills must use the set <br/> B-6 — extends `2026-12-14.format_changes_stay_additive` to the rule model. Decided by the Architect in the review round (question [ADR 2026-12-19.fixed_rule_kinds_additive], log.md 22:55), accepting the delegate's proposal (DD-2)." |
| **Crosses** | no — the fence allows a new kind by an additive version; the format name stays `speccen.ontology.rules/1` because no reader breaks |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-7"></a>
## FR-7 — rule id and record format

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-24 14:51 UTC |
| **Decision** | [03/4] — [DD-6](#dd-6) |
| **Fence** | `2026-12-19.rule_id_and_record_format` — Id `<kind>:<subject>[@<where>][#<8-hex sha1 of the normalised condition>]`, the hash only where a rule has no name; record keys `id`, `family`, `kind`, `statement`, `governs`, `enforced_at`, `provenance`; DD-2's lifecycle/transition written as two record kinds. |
| **Why it stands** | "Phase 04 interview 04/1: certifications, readers and the later behaviour skill refer to rules by id; a re-run must not renumber them. Reach: B-1 — the behaviour skill, certifications and every reader use these ids and this record. Decided by the Architect in the review round (question [ADR 2026-12-19.rule_id_and_record_format], log.md 22:55), accepting the delegate's proposal (DD-16)." |
| **Crosses** | no — the new ids follow the pattern; existing ids do not change |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-8"></a>
## FR-8 — shared rule model module

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-24 14:51 UTC |
| **Decision** | [03/1] — [DD-3](#dd-3) |
| **Fence** | `2026-12-19.shared_rule_model_module` — A shared module `skills/arch/rule_model.py` (format name, families, kinds, rule-id builder, validation), loaded by path like `ontology_index.py`, and its format described in `skills/arch/rule-model.md`, which both rule skills and `references/system-ontology.md` point to. |
| **Why it stands** | "Phase 03 interview 03/1 (O-3): `skills/arch/` shares code only through `ontology_index.py`, loaded by path. Reach: B-1 — the later behaviour skill must use this module and format. Decided by the Architect in the review round (question [ADR 2026-12-19.shared_rule_model_module], log.md 22:55), accepting the delegate's proposal (DD-7)." |
| **Crosses** | no — shared code goes in modules in `skills/arch/`, loaded by path |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-9"></a>
## FR-9 — generated ste explanation

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-24 14:51 UTC |
| **Decision** | [03/8] — [DD-10](#dd-10) |
| **Fence** | `2026-12-20.generated_ste_explanation` — a new optional rule key `explanation`, generated from the rule's facts by one fixed STE template per kind (at most 20 words per sentence outside code spans, no added meaning), shown in the summary, the entity pages and the view; the agent's `statement` stays and is required in STE. |
| **Why it stands** | "Repair 2 (log.md 00:02, 00:05): rules showed only their ids; statements came only from the agent step, which does not always run, and STE was not required. Reach: B-1 — the behaviour skill must explain its rules the same way. Decided by the Architect ("ok also agree with proposals", log.md 00:45), accepting the delegate's proposal (DD-23)." |
| **Crosses** | no — `explanation` and `statement` stay as they are; the DSL text is a third text |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-10"></a>
## FR-10 — integration rule ids

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-24 14:51 UTC |
| **Decision** | [03/4] — [DD-6](#dd-6) |
| **Fence** | `2026-12-20.integration_rule_ids` — In the standing form `<kind>:<subject>[@<where>][#<hash>]`: `gate:<From>-><To>#<hash of the condition>`; `route:<From>#<hash of the condition or switch expression>` (its branches listed in a `branches` key); `reject:<From>#<hash>` for a guard that throws or returns, `reject:<Model>@<Validator>` for a validator, `reject:<Model>.<Property>@<Attribute>` for an attribute; `sequence:<From>@catch#<hash of the catch header>` (keys `protects`, `undoes`) and `sequence:<Event>=><Handler>.<Method>` for an event handler chain; `derive:<From>-><To>.<parameter>`. `<From>` and `<To>` are `<Component>.<Method>`. |
| **Why it stands** | "Phase 03 interview 03/5: Basis: standing decision `2026-12-19.rule_id_and_record_format` (ids from what a rule governs; hash only where a rule has no name); DD-1, DD-8. Alternatives: (a) Sequential ids (break on re-run). (b) Ids from `file:line` (break on any edit). Reach: B-1 — certifications, readers and later layers refer to rules by these ids. Decided by the Architect in the review round (question [R/7 \| ADR 2026-12-20.integration_rule_ids], log.md 08:53), accepting the delegate's proposal (DD-12)." |
| **Crosses** | no — the five existing patterns stay |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-11"></a>
## FR-11 — request validation is reject

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-24 14:51 UTC |
| **Decision** | [03/4] — [DD-6](#dd-6) |
| **Fence** | `2026-12-20.request_validation_is_reject` — Yes. What ends an operation before it calls the next component is `reject`; a condition over an entity's properties that must always hold is the domain skill's `invariant`. |
| **Why it stands** | "Phase 01 interview 01/3: Options: split as proposed; all validation is `reject`; all validation is `invariant`. `rule-model.md`: `reject` "ends the operation"; `invariant` is "a condition over two or more properties (or columns) of one entity that must hold". Reach: B-1 — sets the boundary between the two rule skills <br/> B-6 — extends the standing decision `2026-12-19.state_and_component_side_of_a_rule`. Decided by the Architect in the review round (question [R/3 \| ADR 2026-12-20.request_validation_is_reject], log.md 08:53), accepting the delegate's proposal (DD-3)." |
| **Crosses** | no — `limit` is for values in a calculation; request validation stays `reject` |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-12"></a>
## FR-12 — view links to the owning layer

|     | Info |
| --- | --- |
| **Phase** | Compliance & Review |
| **When** | 2026-12-24 14:51 UTC |
| **Decision** | [03/8] — [DD-10](#dd-10) |
| **Fence** | `2026-12-20.view_links_to_the_owning_layer` — Link. The behaviour view and pages link to the components view (`#o=`, `#c=`, `#m=`) for the call chain, components and models, and draw no chain diagram of their own. One source per fact. |
| **Why it stands** | "Phase 01 interview 01/2. Basis: files/analysis-report.md ("Linking keeps one source and is my recommendation"); the request text given to `/speccen:start` (log.md 09:03). The Architect did not answer the report's question in their own words. Alternatives: (a) embed a small chain diagram in each operation card; (b) both. Reach: B-1 — sets that a layer's view links to the layer that owns a fact instead of drawing it again; later layer views follow it. Decided by the Architect in the review round (question [R/1 \| ADR 2026-12-20.view_links_to_the_owning_layer], log.md 20:01), accepting the delegate's proposal (DD-2)." |
| **Crosses** | no — each view shows only the rules of its own layer |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="dd-13"></a>
## DD-13 — Facts that keep a text exact

|     | Info |
| --- | --- |
| **Phase** | Specification |
| **When** | 2026-12-24 14:58 UTC |
| **Question** | Which facts must a record get so that its DSL text is not wrong? |
| **Interview question** | `04/1` |
| **Decision** | Decided under delegation (factory): additive keys, written only where they apply: `earlier` on a gate (the conditions of the earlier branches), `chained` on a guard of a transition (an `else if`), `filter` on a catch sequence, `falls_through` on a branch of a route and `shared_with` on a gate. No id changes. Where the facts still do not hold the full condition, the rule has `dsl_gap`. A rule that the code holds at several places, while the record keeps the details of one, has `dsl_gap` too |
| **Basis** | DD-9; brief: "Never guess"; `2026-12-14.format_changes_stay_additive` |
| **Alternatives** | leave the facts as they are and accept a text that is wrong; a gap for every gate and catch |
| **Materiality** | MATERIAL — unconfirmed |
| **Reach** | `binding (B-1)` — B-1: later scanners must record these facts |
| **ADR** | [2026-12-24.facts_that_keep_a_text_exact](./adrs/2026-12-24.facts_that_keep_a_text_exact.md) |
| **Status** | ADOPTED — review round 2026-12-25, question R/2, R/3 (log.md 2026-12-25 08:12) |

<a id="dd-14"></a>
## DD-14 — Details of the grammar

|     | Info |
| --- | --- |
| **Phase** | Specification |
| **When** | 2026-12-24 14:58 UTC |
| **Question** | Which details does the grammar need that the brief does not state? |
| **Interview question** | `04/2` |
| **Decision** | Decided under delegation (factory): the first line is `on`, `every`, `states`, `show`, `index`, `allow` or `deny`, and there is one such line. A handler (`on exception`, `on fault`, `always`) in the block of a call belongs to that call; at the level of the calls it applies to all the calls above it. `throw` without a name, in a handler, throws the same exception again; a handler without `throw` stops it. In `every` and `index`, a name without a prefix is a property or a column of the entity. `stored` is the row as the database holds it. A comment starts with `//`. The functions and actions in use are listed in `rule-dsl.md` |
| **Basis** | brief, conventions 1 to 6; DD-5 |
| **Alternatives** | free order of lines; one form of handler only |
| **Materiality** | MATERIAL — unconfirmed |
| **Reach** | `binding (B-1)` — B-1: every DSL text follows them |
| **ADR** | [2026-12-24.grammar_details_of_the_rule_dsl](./adrs/2026-12-24.grammar_details_of_the_rule_dsl.md) |
| **Status** | ADOPTED — review round 2026-12-25, question R/2, R/3 (log.md 2026-12-25 08:12) |

<a id="dd-15"></a>
## DD-15 — STE templates of the new kinds

|     | Info |
| --- | --- |
| **Phase** | Specification |
| **When** | 2026-12-24 14:58 UTC |
| **Question** | Where are the STE templates of the five new kinds? |
| **Interview question** | `04/3` |
| **Decision** | Decided under delegation (factory): in `rule_dsl_text.py`, function `explanation(rule)`. Both layers call it for a kind that they do not write themselves |
| **Basis** | DD-3; `2026-12-19.shared_rule_model_module` |
| **Alternatives** | a copy in each layer |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="dd-16"></a>
## DD-16 — What done means

|     | Info |
| --- | --- |
| **Phase** | Specification |
| **When** | 2026-12-24 14:58 UTC |
| **Question** | Which scenarios define done? |
| **Interview question** | `04/4` |
| **Decision** | Decided under delegation (factory): the scenarios of R-1 to R-12 in the [specification](./phase-04-specification/specification.md) |
| **Basis** | DD-1; brief, "What to deliver" |
| **Alternatives** | — |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="fr-13"></a>
## FR-13 — format changes stay additive (plan)

|     | Info |
| --- | --- |
| **Phase** | Specification |
| **When** | 2026-12-24 14:58 UTC |
| **Decision** | [04/1] — [DD-13](#dd-13) |
| **Fence** | `2026-12-14.format_changes_stay_additive` — Every change to `components.json` and to the taxonomy file stays additive: no key is removed or changes meaning. |
| **Why it stands** | "Extends `2026-12-13.additive_components_format` to the taxonomy file: an additive change keeps every reader and every existing taxonomy working." |
| **Crosses** | no — five optional keys, only where they apply |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-14"></a>
## FR-14 — rule id and record format (plan)

|     | Info |
| --- | --- |
| **Phase** | Specification |
| **When** | 2026-12-24 14:58 UTC |
| **Decision** | [04/1] — [DD-13](#dd-13) |
| **Fence** | `2026-12-19.rule_id_and_record_format` — Id `<kind>:<subject>[@<where>][#<8-hex sha1 of the normalised condition>]`, the hash only where a rule has no name; record keys `id`, `family`, `kind`, `statement`, `governs`, `enforced_at`, `provenance`; DD-2's lifecycle/transition written as two record kinds. |
| **Why it stands** | "Phase 04 interview 04/1: certifications, readers and the later behaviour skill refer to rules by id; a re-run must not renumber them. Reach: B-1 — the behaviour skill, certifications and every reader use these ids and this record. Decided by the Architect in the review round (question [ADR 2026-12-19.rule_id_and_record_format], log.md 22:55), accepting the delegate's proposal (DD-16)." |
| **Crosses** | no — no id changes, because the hashed texts stay the same |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-15"></a>
## FR-15 — code layer stdlib scanner (plan)

|     | Info |
| --- | --- |
| **Phase** | Specification |
| **When** | 2026-12-24 14:58 UTC |
| **Decision** | [04/1] — [DD-13](#dd-13) |
| **Fence** | `2026-12-13.code_layer_stdlib_scanner` — `scan_csharp.py` reads the C# source as text, without a build. Each fact it finds is `declared` with `file:line`. The agent proposes roles only for what no taxonomy rule matches, in `classification.json`, recorded as `inferred`. Roslyn stays an option for later. |
| **Why it stands** | "No new dependency (stop condition 3; data-store rule 7); CI has no .NET SDK; the tests are deterministic and standard-library only." |
| **Crosses** | no — the facts come from the same text scanner |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-16"></a>
## FR-16 — generated ste explanation (plan)

|     | Info |
| --- | --- |
| **Phase** | Specification |
| **When** | 2026-12-24 14:58 UTC |
| **Decision** | [04/3] — [DD-15](#dd-15) |
| **Fence** | `2026-12-20.generated_ste_explanation` — a new optional rule key `explanation`, generated from the rule's facts by one fixed STE template per kind (at most 20 words per sentence outside code spans, no added meaning), shown in the summary, the entity pages and the view; the agent's `statement` stays and is required in STE. |
| **Why it stands** | "Repair 2 (log.md 00:02, 00:05): rules showed only their ids; statements came only from the agent step, which does not always run, and STE was not required. Reach: B-1 — the behaviour skill must explain its rules the same way. Decided by the Architect ("ok also agree with proposals", log.md 00:45), accepting the delegate's proposal (DD-23)." |
| **Crosses** | no — each new kind gets one fixed template in short sentences |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="dd-17"></a>
## DD-17 — The full path to a statement, not only `chained`

|     | Info |
| --- | --- |
| **Phase** | Implementation |
| **When** | 2026-12-24 15:23 UTC |
| **Question** | How does the writer state a write in an `else` or `else if`, after an early return, or in a loop or a catch block? |
| **Interview question** | — (Deviation 1) |
| **Decision** | Decided under delegation (factory): the scanners also collect the full path to a statement (enclosing branches, the branches before them, early exits, loops, catch blocks) and give it to the writer in memory. The text then states the full condition; where the path has a form that the DSL cannot state, the rule has a gap. The records get no key beyond those of DD-13 |
| **Basis** | DD-9, DD-13; brief: "Never guess"; scenario "no wrong text" |
| **Alternatives** | keep the planned gap for every `else` and `else if`; accept a text without the early return, which is wrong |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="fr-17"></a>
## FR-17 — format changes stay additive (deviation 1)

|     | Info |
| --- | --- |
| **Phase** | Implementation |
| **When** | 2026-12-24 15:23 UTC |
| **Decision** | Deviation 1 — [DD-17](#dd-17) |
| **Fence** | `2026-12-14.format_changes_stay_additive` — Every change to `components.json` and to the taxonomy file stays additive: no key is removed or changes meaning. |
| **Why it stands** | "Extends `2026-12-13.additive_components_format` to the taxonomy file: an additive change keeps every reader and every existing taxonomy working." |
| **Crosses** | no — the path stays in memory; the records get only the keys of DD-13 |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-18"></a>
## FR-18 — rule id and record format (deviation 1)

|     | Info |
| --- | --- |
| **Phase** | Implementation |
| **When** | 2026-12-24 15:23 UTC |
| **Decision** | Deviation 1 — [DD-17](#dd-17) |
| **Fence** | `2026-12-19.rule_id_and_record_format` — Id `<kind>:<subject>[@<where>][#<8-hex sha1 of the normalised condition>]`, the hash only where a rule has no name; record keys `id`, `family`, `kind`, `statement`, `governs`, `enforced_at`, `provenance`; DD-2's lifecycle/transition written as two record kinds. |
| **Why it stands** | "Phase 04 interview 04/1: certifications, readers and the later behaviour skill refer to rules by id; a re-run must not renumber them. Reach: B-1 — the behaviour skill, certifications and every reader use these ids and this record. Decided by the Architect in the review round (question [ADR 2026-12-19.rule_id_and_record_format], log.md 22:55), accepting the delegate's proposal (DD-16)." |
| **Crosses** | no — no id changes; the two snapshots of `test_ontology_navigation.py` compare every id and record, and both samples are the same without the two DSL keys |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-19"></a>
## FR-19 — code layer stdlib scanner (deviation 1)

|     | Info |
| --- | --- |
| **Phase** | Implementation |
| **When** | 2026-12-24 15:23 UTC |
| **Decision** | Deviation 1 — [DD-17](#dd-17) |
| **Fence** | `2026-12-13.code_layer_stdlib_scanner` — `scan_csharp.py` reads the C# source as text, without a build. Each fact it finds is `declared` with `file:line`. The agent proposes roles only for what no taxonomy rule matches, in `classification.json`, recorded as `inferred`. Roslyn stays an option for later. |
| **Why it stands** | "No new dependency (stop condition 3; data-store rule 7); CI has no .NET SDK; the tests are deterministic and standard-library only." |
| **Crosses** | no — the same text scanner, standard library only |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="dd-18"></a>
## DD-18 — Read the statements of a method instead of searching for exits

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 1) |
| **When** | 2026-12-24 15:56 UTC |
| **Question** | How does the path of a statement stay right in a `switch`? [F-1.1](./phase-07-retrospective/retrospective-1.md#f-1-1) |
| **Interview question** | — (finding F-1.1) |
| **Decision** | Decided under delegation (factory): a small parser reads the statements of the method body. A text states a condition only when each step from the start of the method to the statement has a known form; every other form gives a gap. A `case` section sees only its own statements. New scenario "path to a statement"; T-21 and T-23 |
| **Basis** | brief: "Never guess"; R-6; [DD-9](#dd-9); [DD-17](#dd-17) |
| **Alternatives** | add more forms to the list of exits, which failed |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-19"></a>
## DD-19 — The path also counts for gates, routes, reactions and derived arguments

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 1) |
| **When** | 2026-12-24 15:56 UTC |
| **Question** | Which conditions before a statement do these kinds state? [F-1.2](./phase-07-retrospective/retrospective-1.md#f-1-2) |
| **Interview question** | — (finding F-1.2) |
| **Decision** | Decided under delegation (factory): the same path as a state change. An early exit that has its own `reject` rule stays out, because that rule states it; for a reaction, an exit that the state change already states stays out. Every other exit is in the text, or the rule has a gap. T-21 |
| **Basis** | brief: "Never guess"; R-6; [DD-9](#dd-9); [DD-17](#dd-17) |
| **Alternatives** | repeat every early exit in every text, which makes each text long and says things two times |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-20"></a>
## DD-20 — A check in a block of a validator is a gap

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 1) |
| **When** | 2026-12-24 15:56 UTC |
| **Question** | What is the text of a `RuleFor` in `When`, `Unless`, `RuleSet` or `if`? [F-1.3](./phase-07-retrospective/retrospective-1.md#f-1-3) |
| **Interview question** | — (finding F-1.3) |
| **Decision** | Decided under delegation (factory): a gap that names the line; only a check that is a statement of the constructor itself is certain. New scenario "checks in a block"; T-22 |
| **Basis** | brief: "Never guess"; R-6; [DD-9](#dd-9); [DD-17](#dd-17) |
| **Alternatives** | convert the condition of `When`; possible later |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-21"></a>
## DD-21 — A `throw` is certain only as the last statement of the catch block

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 1) |
| **When** | 2026-12-24 15:56 UTC |
| **Question** | When does a sequence text say `throw`? [F-1.4](./phase-07-retrospective/retrospective-1.md#f-1-4) |
| **Interview question** | — (finding F-1.4) |
| **Decision** | Decided under delegation (factory): when the parsed catch block ends with it and no statement before it can leave; otherwise a gap. T-22 |
| **Basis** | brief: "Never guess"; R-6; [DD-9](#dd-9); [DD-17](#dd-17) |
| **Alternatives** | a stricter search pattern |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-22"></a>
## DD-22 — A later catch clause is a gap

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 1) |
| **When** | 2026-12-24 15:56 UTC |
| **Question** | What does the text of a second `catch` say? [F-1.5](./phase-07-retrospective/retrospective-1.md#f-1-5) |
| **Interview question** | — (finding F-1.5) |
| **Decision** | Decided under delegation (factory): a gap that names the types that the earlier clauses take first. New scenario "a second catch"; T-22 |
| **Basis** | brief: "Never guess"; R-6; [DD-9](#dd-9); [DD-17](#dd-17) |
| **Alternatives** | write all clauses in one text, which needs a change of the record |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-23"></a>
## DD-23 — A condition inside an expression is a gap

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 1) |
| **When** | 2026-12-24 15:56 UTC |
| **Question** | What if a write or a call depends on `? :`, `??`, `&&` or a `switch` expression? [F-1.6](./phase-07-retrospective/retrospective-1.md#f-1-6) |
| **Interview question** | — (finding F-1.6) |
| **Decision** | Decided under delegation (factory): a gap that names the operator. T-21 |
| **Basis** | brief: "Never guess"; R-6; [DD-9](#dd-9); [DD-17](#dd-17) |
| **Alternatives** | convert these operators; possible later |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-24"></a>
## DD-24 — SQL functions without parentheses are not columns

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 1) |
| **When** | 2026-12-24 15:56 UTC |
| **Question** | What is the text of `CURRENT_DATE` or `CURRENT_USER`? [F-1.7](./phase-07-retrospective/retrospective-1.md#f-1-7) |
| **Interview question** | — (finding F-1.7) |
| **Decision** | Decided under delegation (factory): a gap that names the word, unless it has quotes, because then it is a column. T-24 |
| **Basis** | brief: "Never guess"; R-6; [DD-9](#dd-9); [DD-17](#dd-17) |
| **Alternatives** | add them as functions, with a definition for each |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-25"></a>
## DD-25 — Findings below HIGH that this repair also corrects

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 1) |
| **When** | 2026-12-24 15:56 UTC |
| **Question** | Which findings of MEDIUM and below are corrected in the same repair? |
| **Interview question** | — (finding F-1.8 to F-1.18) |
| **Decision** | Decided under delegation (factory): F-1.8 to F-1.14 and F-1.16 to F-1.18, because they break the same promise or are in the same code; F-1.15 is the new tests. For F-1.19 only the DSL text gets a gap; the record stays, because it is older than this change. `x = y ?? throw …` before a statement becomes a `require` |
| **Basis** | factory rules: only HIGH and CRITICAL start a repair; nothing forbids a correction of the others in it |
| **Alternatives** | leave them for the pull request description |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="fr-20"></a>
## FR-20 — format changes stay additive (repair 1)

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 1) |
| **When** | 2026-12-24 15:56 UTC |
| **Decision** | [DD-18](#dd-18) to [DD-25](#dd-25) |
| **Fence** | `2026-12-14.format_changes_stay_additive` — Every change to `components.json` and to the taxonomy file stays additive: no key is removed or changes meaning. |
| **Why it stands** | "Extends `2026-12-13.additive_components_format` to the taxonomy file: an additive change keeps every reader and every existing taxonomy working." |
| **Crosses** | no — no record key changes; the path stays in memory |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-21"></a>
## FR-21 — code layer stdlib scanner (repair 1)

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 1) |
| **When** | 2026-12-24 15:56 UTC |
| **Decision** | [DD-18](#dd-18) to [DD-25](#dd-25) |
| **Fence** | `2026-12-13.code_layer_stdlib_scanner` — `scan_csharp.py` reads the C# source as text, without a build. Each fact it finds is `declared` with `file:line`. The agent proposes roles only for what no taxonomy rule matches, in `classification.json`, recorded as `inferred`. Roslyn stays an option for later. |
| **Why it stands** | "No new dependency (stop condition 3; data-store rule 7); CI has no .NET SDK; the tests are deterministic and standard-library only." |
| **Crosses** | no — the parser reads text with the standard library; `scan_csharp.py` does not change |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-22"></a>
## FR-22 — configuration values never recorded (repair 1)

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 1) |
| **When** | 2026-12-24 15:56 UTC |
| **Decision** | [DD-18](#dd-18) to [DD-25](#dd-25) |
| **Fence** | `2026-12-13.configuration_values_never_recorded` — The components layer records `appsettings*.json` key names, never values; a base address is recorded only as the host of a literal in code. Before writing, every output is checked for configuration values (at least 8 characters, not a plain word, and each `key=value` part of a connection string except `Database` / `Initial Catalog`); a hit writes nothing (exit 4). |
| **Why it stands** | "`.github/SECURITY.md` puts secrets in scope; the data-store skill already has a leak check (rule 2)." |
| **Crosses** | no — the check of the files becomes stricter: it also finds a value with escaped characters |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="dd-26"></a>
## DD-26 — An `invariant` in code that throws nothing gets a gap

|     | Info |
| --- | --- |
| **Phase** | 05 — Implementation, retrospective repair 1 |
| **When** | 2026-12-24 16:16 UTC |
| **Question** | A write that depends on a condition over two properties also gives an `invariant` record. Which text does it get when nothing is thrown? |
| **Interview question** | none — found by an own check after the repair |
| **Decision** | Decided under delegation (factory): a gap: "The condition controls a part of the method, and the record does not hold that part." The former text ended with `else skip`, and said that the method stops. |
| **Basis** | scenario "no wrong text"; the form table of Phase 03 has only `require … else throw X` for an invariant in code |
| **Alternatives** | put the write into the record: a new record key for one form, and the `transition` text already states the condition |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-27"></a>
## DD-27 — Only a value that is exactly a call is the result of that call

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 2) |
| **When** | 2026-12-24 16:39 UTC |
| **Question** | When does a text say `call name = Component.Operation`? [F-2.1](./phase-07-retrospective/retrospective-2.md#f-2-1) |
| **Interview question** | — (finding F-2.1) |
| **Decision** | Decided under delegation (factory): when the full first value of the local variable is the call, with only `await`, parentheses or `ConfigureAwait` around it, when the method declares the name one time, and when no code changes it later. Every other form gives a gap with its reason. New scenario "a value from a call"; T-26 |
| **Basis** | brief: "Never guess"; R-6; [DD-17](#dd-17) |
| **Alternatives** | write the calculation as `let`, which needs a new fact in the record |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-28"></a>
## DD-28 — A `case` after a `case … when` of the same value is a gap

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 2) |
| **When** | 2026-12-24 16:39 UTC |
| **Question** | What does a section state when an earlier section can take the same value? [F-2.2](./phase-07-retrospective/retrospective-2.md#f-2-2) |
| **Interview question** | — (finding F-2.2) |
| **Decision** | Decided under delegation (factory): a gap that names the line of the earlier section; an earlier `when` with a different constant has no effect. T-27; the random methods of T-23 get `case … when` |
| **Basis** | brief: "Never guess"; R-6; [DD-17](#dd-17) |
| **Alternatives** | negate the earlier condition; possible later |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-29"></a>
## DD-29 — A property that can be missing keeps its `?`

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 2) |
| **When** | 2026-12-24 16:39 UTC |
| **Question** | How does the writer know that `int?` can be missing? [F-2.3](./phase-07-retrospective/retrospective-2.md#f-2-3) |
| **Interview question** | — (finding F-2.3) |
| **Decision** | Decided under delegation (factory): the behaviour layer adds the `?` when the components layer records `nullable`. T-28 goes through the real scanners |
| **Basis** | brief: "Never guess"; R-6; [DD-17](#dd-17); [DD-8](#dd-8) |
| **Alternatives** | give `nullable` as a second fact to the writer |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-30"></a>
## DD-30 — A check has its own path

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 2) |
| **When** | 2026-12-24 16:39 UTC |
| **Question** | Which conditions does the text of an `invariant` state? [F-2.4](./phase-07-retrospective/retrospective-2.md#f-2-4) |
| **Interview question** | — (finding F-2.4) |
| **Decision** | Decided under delegation (factory): the path to the check itself, with the early exits before it. The scanner reads it at the check; it is not derived from the write that the check guards. T-29 |
| **Basis** | brief: "Never guess"; R-6; [DD-17](#dd-17) |
| **Alternatives** | keep the exits in the derived path, which still fails when a write is in another section |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-31"></a>
## DD-31 — A `reaction` needs a state change that is certain

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 2) |
| **When** | 2026-12-24 16:39 UTC |
| **Question** | When does a text connect an event to a state change? [F-2.5](./phase-07-retrospective/retrospective-2.md#f-2-5) |
| **Interview question** | — (finding F-2.5) |
| **Decision** | Decided under delegation (factory): when the change is before the event, when each condition around the change also holds at the event, and when no other write of the same property is between them. Every other pair gives a gap. New scenario "an event after a state change"; T-29 |
| **Basis** | brief: "Never guess"; R-6; [DD-17](#dd-17) |
| **Alternatives** | correct the record: the pairs are older than this change |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-32"></a>
## DD-32 — Findings below HIGH, and own checks, that this repair also corrects

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 2) |
| **When** | 2026-12-24 16:39 UTC |
| **Question** | What is corrected in the same repair? |
| **Interview question** | — (finding F-2.6 to F-2.16, and an own check of every fact that goes to the writer) |
| **Decision** | Decided under delegation (factory): F-2.6 to F-2.8 and F-2.10 to F-2.15. F-2.9 is the new tests. For F-2.16 only the DSL text gets a gap. The own check found more forms with the same cause, and each gets a gap: a `try` with a `try` in it, a `throw` inside a `try` that its own `catch` takes, a `switch` in a `switch` for a state-dependent rule, and a state that the method also compares in a form that the scanner does not read. F-2.17 stays as it is; `rule-dsl.md` says that a text has only the checks of `RuleFor` |
| **Basis** | factory rules: only HIGH and CRITICAL start a repair; nothing forbids a correction of the others in it. This is the last repair, so every form that is not certain gets a gap now |
| **Alternatives** | leave them for the pull request description |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="fr-23"></a>
## FR-23 — format changes stay additive (repair 2)

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 2) |
| **When** | 2026-12-24 16:39 UTC |
| **Decision** | [DD-27](#dd-27) to [DD-32](#dd-32) |
| **Fence** | `2026-12-14.format_changes_stay_additive` — Every change to `components.json` and to the taxonomy file stays additive: no key is removed or changes meaning. |
| **Why it stands** | "Extends `2026-12-13.additive_components_format` to the taxonomy file: an additive change keeps every reader and every existing taxonomy working." |
| **Crosses** | no — no record key changes; the new facts stay in memory |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-24"></a>
## FR-24 — code layer stdlib scanner (repair 2)

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 2) |
| **When** | 2026-12-24 16:39 UTC |
| **Decision** | [DD-27](#dd-27) to [DD-32](#dd-32) |
| **Fence** | `2026-12-13.code_layer_stdlib_scanner` — `scan_csharp.py` reads the C# source as text, without a build. Each fact it finds is `declared` with `file:line`. The agent proposes roles only for what no taxonomy rule matches, in `classification.json`, recorded as `inferred`. Roslyn stays an option for later. |
| **Why it stands** | "No new dependency (stop condition 3; data-store rule 7); CI has no .NET SDK; the tests are deterministic and standard-library only." |
| **Crosses** | no — the standard library only; `scan_csharp.py` does not change |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-25"></a>
## FR-25 — configuration values never recorded (repair 2)

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 2) |
| **When** | 2026-12-24 16:39 UTC |
| **Decision** | [DD-27](#dd-27) to [DD-32](#dd-32) |
| **Fence** | `2026-12-13.configuration_values_never_recorded` — The components layer records `appsettings*.json` key names, never values; a base address is recorded only as the host of a literal in code. Before writing, every output is checked for configuration values (at least 8 characters, not a plain word, and each `key=value` part of a connection string except `Database` / `Initial Catalog`); a hit writes nothing (exit 4). |
| **Why it stands** | "`.github/SECURITY.md` puts secrets in scope; the data-store skill already has a leak check (rule 2)." |
| **Crosses** | no — the check becomes stricter: it uses the escapes of the writer and of JSON |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="dd-33"></a>
## DD-33 — Two more tests and stricter facts, after own searches in repair 2

|     | Info |
| --- | --- |
| **Phase** | Implementation (retrospective repair 2) |
| **When** | 2026-12-24 20:10 UTC |
| **Question** | What happens with the wrong texts that two searches found after the repair code was ready? |
| **Interview question** | — (Deviation 2) |
| **Decision** | Decided under delegation (factory): each one gives a right text or a gap in the same repair, with T-31 (domain layer) and T-32 (behaviour layer) first. A text of the domain layer now needs an object that the method shows to be the entity; a text of the behaviour layer needs a name that is the component. A rule whose entity is only the one entity with that property keeps its record and gets a gap |
| **Basis** | DD-32: this is the last repair, so every form that is not certain gets a gap now; the scenario "no wrong text"; the ADR `conversion_never_guesses` |
| **Alternatives** | report the forms in the pull request description; keep the text for an entity that only the property name shows |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="fr-26"></a>
## FR-26 — format changes stay additive (own searches)

|     | Info |
| --- | --- |
| **Phase** | Implementation (retrospective repair 2) |
| **When** | 2026-12-24 20:10 UTC |
| **Decision** | [DD-33](#dd-33) |
| **Fence** | `2026-12-14.format_changes_stay_additive` — Every change to `components.json` and to the taxonomy file stays additive: no key is removed or changes meaning. |
| **Why it stands** | "Extends `2026-12-13.additive_components_format` to the taxonomy file: an additive change keeps every reader and every existing taxonomy working." |
| **Crosses** | no — no record key changes; the new facts stay in memory |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-27"></a>
## FR-27 — code layer stdlib scanner (own searches)

|     | Info |
| --- | --- |
| **Phase** | Implementation (retrospective repair 2) |
| **When** | 2026-12-24 20:10 UTC |
| **Decision** | [DD-33](#dd-33) |
| **Fence** | `2026-12-13.code_layer_stdlib_scanner` — `scan_csharp.py` reads the C# source as text, without a build. Each fact it finds is `declared` with `file:line`. The agent proposes roles only for what no taxonomy rule matches, in `classification.json`, recorded as `inferred`. Roslyn stays an option for later. |
| **Why it stands** | "No new dependency (stop condition 3; data-store rule 7); CI has no .NET SDK; the tests are deterministic and standard-library only." |
| **Crosses** | no — the standard library only; `scan_csharp.py` does not change |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="dd-34"></a>
## DD-34 — A comma ends a condition only between the arguments of an open bracket

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 3) |
| **When** | 2026-12-24 23:00 UTC |
| **Question** | Which part of an expression can hold a condition that controls the statement? [F-3.1](./phase-07-retrospective/retrospective-3.md#f-3-1) |
| **Interview question** | — (finding F-3.1) |
| **Decision** | Decided under delegation (factory): all the text before the statement at the same level, except what is before a comma that separates two arguments of an open bracket. A comma in type arguments, in a query or between two declarations keeps the text. A form that is not certain gives a gap. New scenario "a condition inside an expression"; T-33, and T-34 with random expressions |
| **Basis** | the Architect's go for this repair; brief: "Never guess"; R-6; [DD-17](#dd-17) |
| **Alternatives** | a list of the commas that do not end a condition: the same kind of list that failed three times |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-35"></a>
## DD-35 — A lambda is certain only for a known list of methods

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 3) |
| **When** | 2026-12-24 23:00 UTC |
| **Question** | When does the code of a lambda always run? [F-3.8](./phase-07-retrospective/retrospective-3.md#f-3-8) |
| **Interview question** | — (finding F-3.8) |
| **Decision** | Decided under delegation (factory): when it is an argument of a method on a closed list, for example `Select`, `ForEach`, `Run` or `ExecuteAsync`. Every other method gives a gap, also a method of the codebase. This turns the list of DD-18 around: it had the names that are not certain. T-33 |
| **Basis** | the Architect's go for this repair; brief: "Never guess"; R-6; [DD-17](#dd-17) |
| **Alternatives** | add the cache methods to the old list |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-36"></a>
## DD-36 — A text between quotes keeps its spaces

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 3) |
| **When** | 2026-12-24 23:00 UTC |
| **Question** | What happens with the white space of a condition? [F-3.3](./phase-07-retrospective/retrospective-3.md#f-3-3) |
| **Interview question** | — (finding F-3.3) |
| **Decision** | Decided under delegation (factory): the scanners make white space shorter only outside quotes. A text with a line break gives a gap. The ids do not change, because an id ignores white space. The leak check also compares without regard to white space. New scenario "white space in a text"; T-35 |
| **Basis** | the Architect's go for this repair; brief: "Never guess"; R-6; [DD-17](#dd-17) |
| **Alternatives** | keep the condition as it is, with all its line breaks |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-37"></a>
## DD-37 — A `route` states each branch in full or has a gap

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 3) |
| **When** | 2026-12-24 23:00 UTC |
| **Question** | What does a `route` say when a branch has a known call and one more call that can use a component? [F-3.4](./phase-07-retrospective/retrospective-3.md#f-3-4) |
| **Interview question** | — (finding F-3.4) |
| **Decision** | Decided under delegation (factory): a gap that names the line. T-36 |
| **Basis** | the Architect's go for this repair; brief: "Never guess"; R-6; [DD-17](#dd-17) |
| **Alternatives** | correct the reference: then a reader cannot see that a call is missing |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-38"></a>
## DD-38 — The head of a statement can leave, and some calls always throw

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 3) |
| **When** | 2026-12-24 23:00 UTC |
| **Question** | What else ends a method, and which times are read one time? [F-3.5](./phase-07-retrospective/retrospective-3.md#f-3-5), [F-3.6](./phase-07-retrospective/retrospective-3.md#f-3-6), [F-3.7](./phase-07-retrospective/retrospective-3.md#f-3-7) |
| **Interview question** | — (finding F-3.5, F-3.6, F-3.7) |
| **Decision** | Decided under delegation (factory): a `throw` in the head of a loop, an `if`, a `switch` or a `using` is an exit; a call of a method with the name `Throw` is one too. In a validator, `Now`, `Today` and `UtcNow` of each type give the gap. T-36 |
| **Basis** | the Architect's go for this repair; brief: "Never guess"; R-6; [DD-17](#dd-17) |
| **Alternatives** | — |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-39"></a>
## DD-39 — The time for a scan

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 3) |
| **When** | 2026-12-24 23:00 UTC |
| **Question** | How long can a method or a comment make a scan? [F-3.2](./phase-07-retrospective/retrospective-3.md#f-3-2), [F-3.9](./phase-07-retrospective/retrospective-3.md#f-3-9) |
| **Interview question** | — (finding F-3.2, F-3.9) |
| **Decision** | Decided under delegation (factory): white space becomes one space before a pattern with many optional spaces reads it, and the facts of a method are calculated one time. New scenario "a long comment"; T-37 for the comment. The time for a long method is measured and recorded, without a test, because a limit in seconds depends on the computer |
| **Basis** | the Architect's go for this repair; brief: "Never guess"; R-6; [DD-17](#dd-17) |
| **Alternatives** | a time limit for each method |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="fr-28"></a>
## FR-28 — format changes stay additive (repair 3)

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 3) |
| **When** | 2026-12-24 23:00 UTC |
| **Decision** | [DD-34](#dd-34) to [DD-39](#dd-39) |
| **Fence** | `2026-12-14.format_changes_stay_additive` — Every change to `components.json` and to the taxonomy file stays additive: no key is removed or changes meaning. |
| **Why it stands** | "Extends `2026-12-13.additive_components_format` to the taxonomy file: an additive change keeps every reader and every existing taxonomy working." |
| **Crosses** | no — no record key changes; a condition can now keep the spaces of a text between quotes |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-29"></a>
## FR-29 — code layer stdlib scanner (repair 3)

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 3) |
| **When** | 2026-12-24 23:00 UTC |
| **Decision** | [DD-34](#dd-34) to [DD-39](#dd-39) |
| **Fence** | `2026-12-13.code_layer_stdlib_scanner` — `scan_csharp.py` reads the C# source as text, without a build. Each fact it finds is `declared` with `file:line`. The agent proposes roles only for what no taxonomy rule matches, in `classification.json`, recorded as `inferred`. Roslyn stays an option for later. |
| **Why it stands** | "No new dependency (stop condition 3; data-store rule 7); CI has no .NET SDK; the tests are deterministic and standard-library only." |
| **Crosses** | no — the standard library only; `scan_csharp.py` does not change |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-30"></a>
## FR-30 — configuration values never recorded (repair 3)

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 3) |
| **When** | 2026-12-24 23:00 UTC |
| **Decision** | [DD-34](#dd-34) to [DD-39](#dd-39) |
| **Fence** | `2026-12-13.configuration_values_never_recorded` — The components layer records `appsettings*.json` key names, never values; a base address is recorded only as the host of a literal in code. Before writing, every output is checked for configuration values (at least 8 characters, not a plain word, and each `key=value` part of a connection string except `Database` / `Initial Catalog`); a hit writes nothing (exit 4). |
| **Why it stands** | "`.github/SECURITY.md` puts secrets in scope; the data-store skill already has a leak check (rule 2)." |
| **Crosses** | no — the check becomes stricter |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-31"></a>
## FR-31 — rule id and record format (repair 3)

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 3) |
| **When** | 2026-12-24 23:00 UTC |
| **Decision** | [DD-34](#dd-34) to [DD-39](#dd-39) |
| **Fence** | `2026-12-19.rule_id_and_record_format` — Id `<kind>:<subject>[@<where>][#<8-hex sha1 of the normalised condition>]`, the hash only where a rule has no name; record keys `id`, `family`, `kind`, `statement`, `governs`, `enforced_at`, `provenance`; DD-2's lifecycle/transition written as two record kinds. |
| **Why it stands** | "Phase 04 interview 04/1: certifications, readers and the later behaviour skill refer to rules by id; a re-run must not renumber them. Reach: B-1 — the behaviour skill, certifications and every reader use these ids and this record. Decided by the Architect in the review round (question [ADR 2026-12-19.rule_id_and_record_format], log.md 22:55), accepting the delegate's proposal (DD-16)." |
| **Crosses** | no — an id ignores white space, so no id changes |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="dd-40"></a>
## DD-40 — Two more scripts change in repair 3

|     | Info |
| --- | --- |
| **Phase** | Implementation (retrospective repair 3) |
| **When** | 2026-12-24 23:45 UTC |
| **Question** | The plan of repair 3 does not name `scan_csharp.py` and `rule_model.py`, and it does not name a comma in type arguments between two arguments of a call. What happens with them? |
| **Interview question** | — (Deviation 3) |
| **Decision** | Decided under delegation (factory): all three get a small change in this repair: `scan_csharp.py` keeps the white space of a text in an attribute or a default value, a rule id shortens the white space of a value in it, and the scanner splits the arguments of a call as the C# language does |
| **Basis** | F-3.3 asks for the white space of each text, and a pattern in an attribute comes from `scan_csharp.py`; FR-31 says that no id changes; F-3.1 for arguments: `Make<int, string>(x)` became two arguments; the scenario "no wrong text" |
| **Alternatives** | a gap for each attribute with two spaces; report the split of the arguments as a known limit |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="fr-32"></a>
## FR-32 — code layer stdlib scanner (repair 3)

|     | Info |
| --- | --- |
| **Phase** | Implementation (retrospective repair 3) |
| **When** | 2026-12-24 23:45 UTC |
| **Decision** | [DD-40](#dd-40) |
| **Fence** | `2026-12-13.code_layer_stdlib_scanner` — `scan_csharp.py` reads the C# source as text, without a build. Each fact it finds is `declared` with `file:line`. The agent proposes roles only for what no taxonomy rule matches, in `classification.json`, recorded as `inferred`. Roslyn stays an option for later. |
| **Why it stands** | "No new dependency (stop condition 3; data-store rule 7); CI has no .NET SDK; the tests are deterministic and standard-library only." |
| **Crosses** | no — `scan_csharp.py` loads one function of `csharp_path.py`, which uses the standard library only |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-33"></a>
## FR-33 — rule id and record format (repair 3, implementation)

|     | Info |
| --- | --- |
| **Phase** | Implementation (retrospective repair 3) |
| **When** | 2026-12-24 23:45 UTC |
| **Decision** | [DD-40](#dd-40) |
| **Fence** | `2026-12-19.rule_id_and_record_format` — Id `<kind>:<subject>[@<where>][#<8-hex sha1 of the normalised condition>]`, the hash only where a rule has no name; record keys `id`, `family`, `kind`, `statement`, `governs`, `enforced_at`, `provenance`; DD-2's lifecycle/transition written as two record kinds. |
| **Why it stands** | "Phase 04 interview 04/1: certifications, readers and the later behaviour skill refer to rules by id; a re-run must not renumber them. Reach: B-1 — the behaviour skill, certifications and every reader use these ids and this record. Decided by the Architect in the review round (question [ADR 2026-12-19.rule_id_and_record_format], log.md 22:55), accepting the delegate's proposal (DD-16)." |
| **Crosses** | no — the id of a value with two spaces is the same as before this repair |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="dd-41"></a>
## DD-41 — A list in a variable has the conditions of its value

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 4) |
| **When** | 2026-12-25 00:28 UTC |
| **Question** | What does a text say about a loop over a list that the method filtered, or filled, before the loop? [F-4.1](./phase-07-retrospective/retrospective-4.md#f-4-1) |
| **Interview question** | — (finding F-4.1) |
| **Decision** | Decided under delegation (factory): a gap, in each kind of rule. The reader follows the variable to each value that the method gives it, and to each call that adds or removes items. A list from another method, a parameter or a property without such a call stays free. `Include` and `OrderBy` with a lambda drop no item. The limit in `rule-dsl.md` then names only a list that another method makes. T-38 |
| **Basis** | the Architect's go to continue; brief: "Never guess"; R-6; [DD-17](#dd-17), [DD-35](#dd-35) |
| **Alternatives** | a gap only in a save hook, and a weaker scenario: the text of the other rules would then be incomplete without a sign for the reader |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-42"></a>
## DD-42 — A save hook has a text only when the code takes every row

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 4) |
| **When** | 2026-12-25 00:28 UTC |
| **Question** | When is `on X.save` true for a write in a save hook? [F-4.1](./phase-07-retrospective/retrospective-4.md#f-4-1) |
| **Interview question** | — (finding F-4.1) |
| **Decision** | Decided under delegation (factory): only when the row comes from `Entries<X>()` or `Entries()` through steps of a closed list that keep every row: `ToList`, `ToArray`, `AsEnumerable`, `OrderBy`, `Reverse` and `Select` of the entity. Each other step, such as `Where`, `Take`, `First` or `Single`, gives a gap. T-39 |
| **Basis** | the Architect's go to continue; brief: "Never guess"; R-6; [DD-17](#dd-17), [DD-35](#dd-35) |
| **Alternatives** | a list of the steps that drop rows: the same kind of list that failed before |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-43"></a>
## DD-43 — A `throw` in an earlier lambda can leave the method

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 4) |
| **When** | 2026-12-25 00:28 UTC |
| **Question** | Does a `throw` in a lambda of an earlier statement count as an exit? [F-4.3](./phase-07-retrospective/retrospective-4.md#f-4-3) |
| **Interview question** | — (finding F-4.3) |
| **Decision** | Decided under delegation (factory): yes: a gap, whatever the method does with the lambda. T-40, and lambdas with a `throw` and filtered lists in the random methods of T-23 |
| **Basis** | the Architect's go to continue; brief: "Never guess"; R-6; [DD-17](#dd-17), [DD-35](#dd-35) |
| **Alternatives** | a gap only for the known methods of DD-35: a method that is not known can run the lambda too |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-44"></a>
## DD-44 — A name in a pattern has white space at one place only

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 4) |
| **When** | 2026-12-25 00:28 UTC |
| **Question** | How does the scan of a chain on many lines stay fast? [F-4.2](./phase-07-retrospective/retrospective-4.md#f-4-2) |
| **Interview question** | — (finding F-4.2) |
| **Decision** | Decided under delegation (factory): the patterns for a chain of names permit white space at one place for each point. T-41 puts line breaks and comments between all parts of a method that uses these patterns |
| **Basis** | the Architect's go to continue; brief: "Never guess"; R-6; [DD-17](#dd-17), [DD-35](#dd-35) |
| **Alternatives** | make the white space short before the search: then the places in the code must be calculated again |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="fr-34"></a>
## FR-34 — format changes stay additive (repair 4)

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 4) |
| **When** | 2026-12-25 00:28 UTC |
| **Decision** | [DD-41](#dd-41) to [DD-44](#dd-44) |
| **Fence** | `2026-12-14.format_changes_stay_additive` — Every change to `components.json` and to the taxonomy file stays additive: no key is removed or changes meaning. |
| **Why it stands** | "Extends `2026-12-13.additive_components_format` to the taxonomy file: an additive change keeps every reader and every existing taxonomy working." |
| **Crosses** | no — no record key changes; the new facts go only to the writer |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-35"></a>
## FR-35 — code layer stdlib scanner (repair 4)

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 4) |
| **When** | 2026-12-25 00:28 UTC |
| **Decision** | [DD-41](#dd-41) to [DD-44](#dd-44) |
| **Fence** | `2026-12-13.code_layer_stdlib_scanner` — `scan_csharp.py` reads the C# source as text, without a build. Each fact it finds is `declared` with `file:line`. The agent proposes roles only for what no taxonomy rule matches, in `classification.json`, recorded as `inferred`. Roslyn stays an option for later. |
| **Why it stands** | "No new dependency (stop condition 3; data-store rule 7); CI has no .NET SDK; the tests are deterministic and standard-library only." |
| **Crosses** | no — the standard library only |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="dd-45"></a>
## DD-45 — A part of an expression is a name only when it is a complete name

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 5) |
| **When** | 2026-12-25 02:30 UTC |
| **Question** | What does the scanner do with a value from an index or a range, such as `orders[customer.Id]`? [F-5.1](./phase-07-retrospective/retrospective-5.md#f-5-1) |
| **Interview question** | — (finding F-5.1) |
| **Decision** | Decided under delegation (factory): it knows no object for it, so the rule has a gap or no entity, and the scan goes on. Each name goes into a search pattern as literal text. T-42 puts many forms of an expression at each place of a method, in both layers |
| **Basis** | the Architect's go to continue; brief: "Never guess"; R-6; [DD-17](#dd-17), [DD-42](#dd-42) |
| **Alternatives** | read the type of the items of a dictionary: a new ability, not a correction |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-46"></a>
## DD-46 — `keepRow` needs a hook that keeps the row in each case

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 5) |
| **When** | 2026-12-25 02:30 UTC |
| **Question** | When may a text say that a deleted row stays in the table? [F-5.2](./phase-07-retrospective/retrospective-5.md#f-5-2) |
| **Interview question** | — (finding F-5.2) |
| **Decision** | Decided under delegation (factory): only when the value of the state is exactly `EntityState.Modified`, and the hook has no other value for a state after it and no `Remove`. Otherwise the rule has the known gap. T-43 |
| **Basis** | the Architect's go to continue; brief: "Never guess"; R-6; [DD-17](#dd-17), [DD-42](#dd-42) |
| **Alternatives** | follow the later statement and its conditions: more code for a rare form |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-47"></a>
## DD-47 — A name of a validator that is also a property of the request has no text

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 5) |
| **When** | 2026-12-25 02:30 UTC |
| **Question** | How does a text show a constant of a validator? [F-5.4](./phase-07-retrospective/retrospective-5.md#f-5-4) |
| **Interview question** | — (finding F-5.4) |
| **Decision** | Decided under delegation (factory): as the code writes it; rule 7 of the reference now names this case. When the request has a property with the same name, the rule has a gap. T-44 |
| **Basis** | the Architect's go to continue; brief: "Never guess"; R-6; [DD-17](#dd-17), [DD-42](#dd-42) |
| **Alternatives** | write the name of the validator before each constant: that is not what the code says, and existing texts change |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="fr-36"></a>
## FR-36 — format changes stay additive (repair 5)

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 5) |
| **When** | 2026-12-25 02:30 UTC |
| **Decision** | [DD-45](#dd-45) to [DD-47](#dd-47) |
| **Fence** | `2026-12-14.format_changes_stay_additive` — Every change to `components.json` and to the taxonomy file stays additive: no key is removed or changes meaning. |
| **Why it stands** | "Extends `2026-12-13.additive_components_format` to the taxonomy file: an additive change keeps every reader and every existing taxonomy working." |
| **Crosses** | no — no record key changes; the new facts go only to the writer |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-37"></a>
## FR-37 — code layer stdlib scanner (repair 5)

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 5) |
| **When** | 2026-12-25 02:30 UTC |
| **Decision** | [DD-45](#dd-45) to [DD-47](#dd-47) |
| **Fence** | `2026-12-13.code_layer_stdlib_scanner` — `scan_csharp.py` reads the C# source as text, without a build. Each fact it finds is `declared` with `file:line`. The agent proposes roles only for what no taxonomy rule matches, in `classification.json`, recorded as `inferred`. Roslyn stays an option for later. |
| **Why it stands** | "No new dependency (stop condition 3; data-store rule 7); CI has no .NET SDK; the tests are deterministic and standard-library only." |
| **Crosses** | no — the standard library only |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="dd-48"></a>
## DD-48 — A kept row is the same row, in the same loop and `try` block

|     | Info |
| --- | --- |
| **Phase** | Implementation (retrospective repair 5) |
| **When** | 2026-12-25 04:07 UTC |
| **Question** | When is a write of `State` the one that keeps the row? [F-5.2](./phase-07-retrospective/retrospective-5.md#f-5-2) |
| **Interview question** | — (check of the gate) |
| **Decision** | Decided under delegation (factory): when it is on the same row as the flag, in no loop or `try` block that is not also around the flag, and when no later statement can give the row another state: another value, `Remove`, a method with `Delete` in its name, `Reload`, an SQL command, or another method that gets the row. The reference says what a text does not show about a called method. The scan of a method with many loops reads only the text before a pattern |
| **Basis** | R-6; [DD-46](#dd-46) |
| **Alternatives** | a limit in the reference: the forms with a related row are ordinary code |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-49"></a>
## DD-49 — A lambda that the text of a method cuts off ends where the text ends

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 6) |
| **When** | 2026-12-25 04:56 UTC |
| **Question** | What does the scanner do with a method with `=>` whose text ends inside a lambda? [F-6.1](./phase-07-retrospective/retrospective-6.md#f-6-1) |
| **Interview question** | — (finding F-6.1) |
| **Decision** | Decided under delegation (factory): it reads the lambda to the end of the text that it has. The rule has a gap: the code is in a lambda, or the scanner cannot read all the statements. The rules for the statements after the first `;` stay missing, as before this change (F-6.3). T-46 puts 32 forms of statements in 39 forms of a member, in both layers |
| **Basis** | the Architect's go to continue; brief: "Never guess"; R-6; [DD-18](#dd-18), [DD-45](#dd-45) |
| **Alternatives** | read such a method to its real end: this gives new rules in all layers, and needs its own change |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="fr-38"></a>
## FR-38 — format changes stay additive (repair 6)

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 6) |
| **When** | 2026-12-25 04:56 UTC |
| **Decision** | [DD-49](#dd-49) |
| **Fence** | `2026-12-14.format_changes_stay_additive` — Every change to `components.json` and to the taxonomy file stays additive: no key is removed or changes meaning. |
| **Why it stands** | "Extends `2026-12-13.additive_components_format` to the taxonomy file: an additive change keeps every reader and every existing taxonomy working." |
| **Crosses** | no — no record key changes; the new facts go only to the writer |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-39"></a>
## FR-39 — code layer stdlib scanner (repair 6)

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 6) |
| **When** | 2026-12-25 04:56 UTC |
| **Decision** | [DD-49](#dd-49) |
| **Fence** | `2026-12-13.code_layer_stdlib_scanner` — `scan_csharp.py` reads the C# source as text, without a build. Each fact it finds is `declared` with `file:line`. The agent proposes roles only for what no taxonomy rule matches, in `classification.json`, recorded as `inferred`. Roslyn stays an option for later. |
| **Why it stands** | "No new dependency (stop condition 3; data-store rule 7); CI has no .NET SDK; the tests are deterministic and standard-library only." |
| **Crosses** | no — the standard library only |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="dd-50"></a>
## DD-50 — The block of a lambda is not the body of a method

|     | Info |
| --- | --- |
| **Phase** | Implementation (retrospective repair 6) |
| **When** | 2026-12-25 06:04 UTC |
| **Question** | What does the scanner do when the first block after a signature is the block of a lambda? |
| **Interview question** | — (T-46 and the check of the gate) |
| **Decision** | Decided under delegation (factory): the components scanner takes the first `{` after a signature with a `where` clause or a call of a base constructor as the start of the body. This block belongs to a lambda when it is in an open argument, such as `: base(delegate { … })`, or after the `=>` of the member. The rule then has a gap. A `=>` in brackets, such as `: base(o => o.Now) { … }`, or in the name of a `#region` does not count. Without this, the text said that the statement occurs when the method runs |
| **Basis** | R-6; [DD-49](#dd-49); [DD-18](#dd-18) |
| **Alternatives** | find the real body in the components scanner: this changes the facts of all layers, and needs its own change |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-51"></a>
## DD-51 — `depends on` does not say when the comparison runs

|     | Info |
| --- | --- |
| **Phase** | Implementation (retrospective repair 6) |
| **When** | 2026-12-25 06:04 UTC |
| **Question** | What does `depends on` say when the comparison is in a lambda or a local function? |
| **Interview question** | — (check of the gate) |
| **Decision** | Decided under delegation (factory): the text stays, and the reference says what it does not show: the code of the operation compares the property with these values, and the comparison can be in a lambda or a local function. The STE sentence says the same as before |
| **Basis** | R-6; [DD-18](#dd-18) |
| **Alternatives** | a gap for each comparison in a lambda: this removes a text that is true in the usual case, such as a lambda in `ForEach` |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-25, question R/4 (log.md 2026-12-25 08:12) |

<a id="dd-52"></a>
## DD-52 — Scope of the technical reference

|     | Info |
| --- | --- |
| **Phase** | Reference |
| **When** | 2026-12-25 06:28 UTC |
| **Question** | What does the reference cover, and is the code read directly? |
| **Interview question** | — (Step 2 of the phase) |
| **Decision** | Decided under delegation (factory): everything that this change touched: the rule model, the checker, the writer, the reader of C# statements, both rule layers with their views and pages, and the examples. The code is read directly. The page shows the known wrong forms of review 7. The data-store layer and the Ossie export are out of scope |
| **Basis** | factory rule for Step 2; brief |
| **Alternatives** | only the new modules: the page would not show how a rule gets its text |
| **Materiality** | not material |
| **Reach** | `local` |
| **ADR** | none — local |
| **Status** | DELEGATED |

<a id="fr-40"></a>
## FR-40 — format changes stay additive (repair 7)

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 7) |
| **When** | 2026-12-25 08:16 UTC |
| **Decision** | [repair 7](./phase-04-specification/phase.md#retrospective-repair-7) |
| **Fence** | `2026-12-14.format_changes_stay_additive` — Every change to `components.json` and to the taxonomy file stays additive: no key is removed or changes meaning. |
| **Why it stands** | "Extends `2026-12-13.additive_components_format` to the taxonomy file: an additive change keeps every reader and every existing taxonomy working." |
| **Crosses** | no — no record key changes. The branches of a route that the scanner read wrongly now hold the right calls |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-41"></a>
## FR-41 — code layer stdlib scanner (repair 7)

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 7) |
| **When** | 2026-12-25 08:16 UTC |
| **Decision** | [repair 7](./phase-04-specification/phase.md#retrospective-repair-7) |
| **Fence** | `2026-12-13.code_layer_stdlib_scanner` — `scan_csharp.py` reads the C# source as text, without a build. Each fact it finds is `declared` with `file:line`. The agent proposes roles only for what no taxonomy rule matches, in `classification.json`, recorded as `inferred`. Roslyn stays an option for later. |
| **Why it stands** | "No new dependency (stop condition 3; data-store rule 7); CI has no .NET SDK; the tests are deterministic and standard-library only." |
| **Crosses** | no — the standard library only |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-42"></a>
## FR-42 — conversion never guesses (repair 7)

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 7) |
| **When** | 2026-12-25 08:16 UTC |
| **Decision** | [repair 7](./phase-04-specification/phase.md#retrospective-repair-7) |
| **Fence** | `2026-12-24.conversion_never_guesses` — A closed list of forms is converted. Any other form gives `dsl_gap` with the form in the sentence. Names stay as the code writes them. A condition that ends an operation is written as `require !(…) else …`, and only `!x`, `==` and `!=` are turned around, because the inverse of `>` is not certain for every type. |
| **Why it stands** | "`_clock.Now()` can be a call to a component. `Contains` can be a text or a list operation. Reach: B-1 — later scanners must follow it. Decided by the Architect in the review round (questions R/2 and R/5, log.md 2026-12-25 08:12), accepting the delegate's proposal (DD-9)." |
| **Crosses** | no — it complies: the certain forms are listed, and each other form gives a gap |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-43"></a>
## FR-43 — facts that keep a text exact (repair 7)

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 7) |
| **When** | 2026-12-25 08:16 UTC |
| **Decision** | [repair 7](./phase-04-specification/phase.md#retrospective-repair-7) |
| **Fence** | `2026-12-24.facts_that_keep_a_text_exact` — Additive keys, written only where they apply: `earlier` on a gate (the conditions of the earlier branches), `chained` on a guard of a transition (an `else if`), `filter` on a catch sequence, `falls_through` on a branch of a route and `shared_with` on a gate. No id changes. Where the facts still do not hold the full condition, the rule has `dsl_gap`. A rule that the code holds at several places, while the record keeps the details of one, has `dsl_gap` too. |
| **Why it stands** | "An `else if` hides that the earlier branches were false. The scanner drops the filter of `catch (X) when (…)`. A `case` label without a body falls through to the next one. The STE sentence stays true without these facts, but a formal text does not. Reach: B-1 — later scanners must record these facts. Decided by the Architect in the review round (questions R/2 and R/5, log.md 2026-12-25 08:12), accepting the delegate's proposal (DD-13)." |
| **Crosses** | no — it complies: where the facts do not hold each call, the rule has a gap |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-44"></a>
## FR-44 — format changes stay additive (repair 8)

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 8) |
| **When** | 2026-12-25 09:17 UTC |
| **Decision** | [repair 8](./phase-04-specification/phase.md#retrospective-repair-8) |
| **Fence** | `2026-12-14.format_changes_stay_additive` — Every change to `components.json` and to the taxonomy file stays additive: no key is removed or changes meaning. |
| **Why it stands** | "Extends `2026-12-13.additive_components_format` to the taxonomy file: an additive change keeps every reader and every existing taxonomy working." |
| **Crosses** | no — no record key changes. A few rules get a text or a gap in the place of the other |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-45"></a>
## FR-45 — code layer stdlib scanner (repair 8)

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 8) |
| **When** | 2026-12-25 09:17 UTC |
| **Decision** | [repair 8](./phase-04-specification/phase.md#retrospective-repair-8) |
| **Fence** | `2026-12-13.code_layer_stdlib_scanner` — `scan_csharp.py` reads the C# source as text, without a build. Each fact it finds is `declared` with `file:line`. The agent proposes roles only for what no taxonomy rule matches, in `classification.json`, recorded as `inferred`. Roslyn stays an option for later. |
| **Why it stands** | "No new dependency (stop condition 3; data-store rule 7); CI has no .NET SDK; the tests are deterministic and standard-library only." |
| **Crosses** | no — the standard library only |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-46"></a>
## FR-46 — conversion never guesses (repair 8)

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 8) |
| **When** | 2026-12-25 09:17 UTC |
| **Decision** | [repair 8](./phase-04-specification/phase.md#retrospective-repair-8) |
| **Fence** | `2026-12-24.conversion_never_guesses` — A closed list of forms is converted. Any other form gives `dsl_gap` with the form in the sentence. Names stay as the code writes them. A condition that ends an operation is written as `require !(…) else …`, and only `!x`, `==` and `!=` are turned around, because the inverse of `>` is not certain for every type. |
| **Why it stands** | "`_clock.Now()` can be a call to a component. `Contains` can be a text or a list operation. Reach: B-1 — later scanners must follow it. Decided by the Architect in the review round (questions R/2 and R/5, log.md 2026-12-25 08:12), accepting the delegate's proposal (DD-9)." |
| **Crosses** | no — it complies: the certain forms are listed, and each other form gives a gap |
| **Outcome** | `does not cross` |
| **Chosen by** | — |

<a id="fr-47"></a>
## FR-47 — facts that keep a text exact (repair 8)

|     | Info |
| --- | --- |
| **Phase** | Specification (retrospective repair 8) |
| **When** | 2026-12-25 09:17 UTC |
| **Decision** | [repair 8](./phase-04-specification/phase.md#retrospective-repair-8) |
| **Fence** | `2026-12-24.facts_that_keep_a_text_exact` — Additive keys, written only where they apply: `earlier` on a gate (the conditions of the earlier branches), `chained` on a guard of a transition (an `else if`), `filter` on a catch sequence, `falls_through` on a branch of a route and `shared_with` on a gate. No id changes. Where the facts still do not hold the full condition, the rule has `dsl_gap`. A rule that the code holds at several places, while the record keeps the details of one, has `dsl_gap` too. |
| **Why it stands** | "An `else if` hides that the earlier branches were false. The scanner drops the filter of `catch (X) when (…)`. A `case` label without a body falls through to the next one. The STE sentence stays true without these facts, but a formal text does not. Reach: B-1 — later scanners must record these facts. Decided by the Architect in the review round (questions R/2 and R/5, log.md 2026-12-25 08:12), accepting the delegate's proposal (DD-13)." |
| **Crosses** | no — it complies: where the facts do not hold each call of a component, the rule has a gap |
| **Outcome** | `does not cross` |
| **Chosen by** | — |
