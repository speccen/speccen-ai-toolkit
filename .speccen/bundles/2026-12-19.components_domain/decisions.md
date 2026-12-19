---
type: Decisions
description: Delegated decisions and fence records — review, adopt or override
---

# Components domain — Decisions

[Index](./index.md) · [State](./STATE.md) · [Log](./log.md)

---

<a id="dd-1"></a>
## DD-1 — The state side of a rule goes to the domain skill, the component side to the behaviour skill

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-19 20:43 UTC |
| **Question** | Do state-dependent behaviour and reactions belong to the domain skill, with the behaviour skill recording only the component side? |
| **Interview question** | `01/1` |
| **Decision** | Decided under delegation (autonomous). The domain skill records the state side: which states change what a component does inside itself, and which event a transition raises. The behaviour skill records the component side: a state check that changes which component is called (a route or a gate), and the handler chain an event starts. |
| **Basis** | log.md 21:42 — "biz rules, as I see these, should drive the behaviour of component integration"; "next to the obvious (external) observable biz rules, there a many internal state handling biz rule that not really surface in the behaviour;" |
| **Alternatives** | (a) The domain skill records reactions end to end, handler chain included. (b) The behaviour skill records all state-dependent behaviour, even inside one component. |
| **Materiality** | MATERIAL — unconfirmed (changes the data model of both inventories) |
| **Reach** | binding (B-1) — it sets the boundary that the later `arch-ontology-components-behaviour` must follow |
| **ADR** | [2026-12-19.state_and_component_side_of_a_rule](./adrs/2026-12-19.state_and_component_side_of_a_rule.md) — binding placeholder, written at the start of Phase 03 |
| **Status** | ADOPTED — review round 2026-12-19 (log.md 22:55) |

<a id="dd-2"></a>
## DD-2 — The rule model has a fixed set of kinds, changed only additively

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-19 20:43 UTC |
| **Question** | Is the set of rule kinds in the shared model fixed, and extended only by additive versions of the model? |
| **Interview question** | `01/2` |
| **Decision** | Decided under delegation (autonomous). Fixed set. State family: lifecycle/transition, cross-field invariant, implicit side effect, hidden visibility, state-dependent behaviour, reaction. Integration family: gate, route, reject, sequence/compensate, derive. A new kind is added only by an additive version of the model. |
| **Basis** | log.md 21:42 — "yes, go ahead" (to the scope that named the two families and the six state kinds); standing decision `2026-12-14.format_changes_stay_additive` |
| **Alternatives** | A pluggable kind list in a configuration file, like the component taxonomy (`2026-12-13.taxonomy_pluggable`). |
| **Materiality** | MATERIAL — unconfirmed (the basis names the kinds but not whether they are pluggable) |
| **Reach** | binding (B-1, B-6) — later rule skills must use the set (B-1); it extends the additive-format rule to the rule model (B-6) |
| **ADR** | [2026-12-19.fixed_rule_kinds_additive](./adrs/2026-12-19.fixed_rule_kinds_additive.md) — binding placeholder, written at the start of Phase 03 |
| **Status** | ADOPTED — review round 2026-12-19 (log.md 22:55) |

<a id="dd-3"></a>
## DD-3 — The domain skill requires the components layer and records which one it read

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-19 20:43 UTC |
| **Question** | Does the domain skill require a components layer for the codebase, refuse to run without one, and record which `components.json` it read? |
| **Interview question** | `01/3` |
| **Decision** | Decided under delegation (autonomous). The skill stops with a message when `components/<codebase>/components.json` is missing, and records that file's generation stamp so that a reader can see when the components layer is newer. |
| **Basis** | log.md 21:42 — "i would keep with arch-ontology-components-domain and arch-ontology-components-behaviour; any objections?" (the skill is anchored on the components layer); lesson `2026-12-14.viewer_or_taxonomy_change_makes_the_sample_stale` |
| **Alternatives** | Run the components scan inside the domain skill when the layer is missing. |
| **Materiality** | not material |
| **Reach** | local — a precondition of this skill only |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-19 (log.md 22:55) |

<a id="dd-4"></a>
## DD-4 — The domain summary lists mechanical facts that need attention

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-19 20:43 UTC |
| **Question** | Does the domain summary have a "needs attention" section with mechanical facts only, for example a status value in a database check constraint that the enum does not have, or a state that no write reaches? |
| **Interview question** | `01/4` |
| **Decision** | Decided under delegation (autonomous). Yes, as the components summary already has: facts only, with no verdict and no severity. |
| **Basis** | log.md 21:42 — "all arch-ontolog-* skills will inventorize the system, useable for an AI agent, skill, etc ..."; the components summary convention ("what needs attention", `skills/sdd/sdd-governing-workflow/references/system-ontology.md`) |
| **Alternatives** | No such section, so consumers derive every mismatch themselves. |
| **Materiality** | not material |
| **Reach** | local — it follows the existing components-layer convention |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-19 (log.md 22:55) |

<a id="dd-5"></a>
## DD-5 — Each lifecycle transition links to the operations that perform it

|     | Info |
| --- | --- |
| **Phase** | FEATURE ANALYSIS PHASE |
| **When** | 2026-12-19 20:43 UTC |
| **Question** | Does each lifecycle transition link to the operations that perform it, through the component method that writes the state and the `method_chains` that reach it? |
| **Interview question** | `01/5` |
| **Decision** | Decided under delegation (autonomous). Yes. Each link has its `file:line` and provenance. The guard condition is recorded as written in the code. |
| **Basis** | DD-1; standing decision `2026-12-16.chain_for_every_contract_method` |
| **Alternatives** | Transitions without operation links; the behaviour skill adds the links later. |
| **Materiality** | MATERIAL — unconfirmed (part of the inventory's data model) |
| **Reach** | binding (B-1) — the behaviour skill references transitions by these links |
| **ADR** | [2026-12-19.transition_links_to_operations](./adrs/2026-12-19.transition_links_to_operations.md) — binding placeholder, written at the start of Phase 03 |
| **Status** | ADOPTED — review round 2026-12-19 (log.md 22:55) |

<a id="dd-6"></a>
## DD-6 — Staleness of the components layer is detected by a content hash, not a timestamp

|     | Info |
| --- | --- |
| **Phase** | CODE ANALYSIS PHASE |
| **When** | 2026-12-19 20:55 UTC |
| **Question** | How does the domain skill record which `components.json` it read (DD-3), when the components layer has no timestamp? |
| **Decision** | Decided under delegation (autonomous). The domain output records the SHA-256 of the `components.json` it read. A reader sees the components layer is newer when the hashes differ. This refines how DD-3 records the file, not what DD-3 decides. |
| **Basis** | `skills/arch/arch-ontology-components/SKILL.md` rule 7 ("No file has a timestamp, so unchanged code gives identical files"); [DD-3](#dd-3) |
| **Alternatives** | A timestamp (breaks deterministic output); no record. |
| **Materiality** | not material |
| **Reach** | local — it follows the deterministic-output rule of the existing layers |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-19 (log.md 22:55) |

<a id="dd-7"></a>
## DD-7 — The shared rule model is a module and a format note under skills/arch/

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 21:10 UTC |
| **Question** | Where does the shared rule model live, and in what form? |
| **Interview question** | `03/1` |
| **Decision** | Decided under delegation (autonomous). A shared module `skills/arch/rule_model.py` (format name, families, kinds, rule-id builder, validation), loaded by path like `ontology_index.py`, and its format described in `skills/arch/rule-model.md`, which both rule skills and `references/system-ontology.md` point to. |
| **Basis** | Standing decision `2026-12-13.layer_aware_ontology_index` (a shared module loaded by path); Phase 02 finding that `skills/arch/` shares code only that way ([phase 02](./phase-02-code-analysis/phase.md#code-analysis)); log.md 21:42 "yes, go ahead" (one shared rule model, owned by neither skill) |
| **Alternatives** | Inside the domain skill, copied later by the behaviour skill; one JSON Schema file only. |
| **Materiality** | MATERIAL — unconfirmed (the place and form of a format two skills share) |
| **Reach** | binding (B-1) — the later behaviour skill must use this module and format |
| **ADR** | [2026-12-19.shared_rule_model_module](./adrs/2026-12-19.shared_rule_model_module.md) — binding placeholder |
| **Status** | ADOPTED — review round 2026-12-19 (log.md 22:55) |

<a id="dd-8"></a>
## DD-8 — State properties are detected by built-in rules; the agent proposes the rest

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 21:10 UTC |
| **Question** | Is state detection configurable like the taxonomy? |
| **Interview question** | `03/2` |
| **Decision** | Decided under delegation (autonomous). No configuration file now. Built-in rules detect a state property: an enum-typed property of an entity, a string or enum property whose name ends in `Status`, `State`, `Stage` or `StatusCode`, and a `bool` flag named `IsDeleted`, `IsArchived`, `IsActive`, `IsCancelled` or `Deleted`. The agent proposes other properties in the layer's proposals file, recorded `inferred` with a reason. A configuration file can be added later as an additive change. |
| **Basis** | Phase 02: state in the sample is a `string StatusCode` (`examples/components-ontology/src/Data/Entities.cs:12`); standing decision `2026-12-13.code_layer_stdlib_scanner` (the agent classifies only the rest) |
| **Alternatives** | A pluggable detection file now, like the taxonomy. |
| **Materiality** | not material |
| **Reach** | local — a detection default inside this skill; no later code must follow it |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-19 (log.md 22:55) |

<a id="dd-9"></a>
## DD-9 — A state set held as data is recorded as such, never read

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 21:10 UTC |
| **Question** | How does a lifecycle represent a state set held as data? |
| **Interview question** | `03/3` |
| **Decision** | Decided under delegation (autonomous). A lifecycle lists the states known from enum members, literals written in code, and values that a database check constraint or index filter declares, each with its source. When a foreign key links the state column to a lookup table, the lifecycle also records that the full set of states is held as data in that table, which the ontology does not read. It never queries the table. |
| **Basis** | `arch-ontology-data-store` reads metadata only (its SKILL.md, "never reads table data"); Phase 02 findings `make_sample.py:101,125` (lookup tables) and `:103` (filter value) |
| **Alternatives** | Read the lookup rows (breaks the metadata-only rule); leave the set unmarked (hides the gap). |
| **Materiality** | MATERIAL — unconfirmed (data model of a lifecycle) |
| **Reach** | binding (B-5) — a lasting limit people and agents see: a lifecycle may be incomplete by design |
| **ADR** | [2026-12-19.state_set_held_as_data](./adrs/2026-12-19.state_set_held_as_data.md) — binding placeholder |
| **Status** | ADOPTED — review round 2026-12-19 (log.md 22:55) |

<a id="dd-10"></a>
## DD-10 — The domain scanner reuses scan_csharp.py's text helpers by path and leaves it unchanged

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 21:10 UTC |
| **Question** | Does the domain scanner extend `scan_csharp.py` additively or run its own pass? |
| **Interview question** | `03/4` |
| **Decision** | Decided under delegation (autonomous). Its own pass: a new `scan_domain.py` in the domain skill loads `scan_csharp.py` by path and calls its text helpers (`mask`, `match_brace`, `match_paren`, `_members`, `_properties`, `split_top`, `params`) to read statement facts. `scan_csharp.py` and `components.json` stay unchanged. |
| **Basis** | Standing decision `2026-12-13.code_layer_stdlib_scanner`; Phase 01 Scope (no change to what `arch-ontology-components` extracts); Phase 02 (`scan()` drops body spans, `scan_csharp.py:616-617`) |
| **Alternatives** | Add statement facts to `scan_csharp.py` (changes the components skill and its tests); copy the helpers (two copies drift). |
| **Materiality** | not material |
| **Reach** | binding (B-1) — those helpers become an interface the components skill must keep for the domain skill |
| **ADR** | [2026-12-19.domain_scanner_reuses_text_helpers](./adrs/2026-12-19.domain_scanner_reuses_text_helpers.md) — binding placeholder |
| **Status** | ADOPTED — review round 2026-12-19 (log.md 22:55) |

<a id="dd-11"></a>
## DD-11 — A transition value is traced one call level, and its provenance is the weaker link

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 21:10 UTC |
| **Question** | How far is a transition value traced across calls? |
| **Interview question** | `03/5` |
| **Decision** | Decided under delegation (autonomous). One call level. When a method writes a parameter to a state property and a caller passes a literal for that parameter, the transition to that literal is recorded with the caller's operation. Its provenance is the weaker of the call link (from `components.json`) and the binding of argument to parameter: `declared` only when both are declared. Values that come from further away are not traced; the write is recorded with the state value `unknown`. |
| **Basis** | Phase 02 (`EventManager.cs:26` → `EventAccess.cs:33`); standing decision `2026-12-13.provenance_on_every_link`; [DD-10](#dd-10) |
| **Alternatives** | No tracing (the sample's `Publish` → `published` transition is lost); full data-flow tracing (beyond a text scanner). |
| **Materiality** | not material |
| **Reach** | binding (B-1) — the behaviour skill traces values by the same rule |
| **ADR** | [2026-12-19.transition_value_one_call_level](./adrs/2026-12-19.transition_value_one_call_level.md) — binding placeholder |
| **Status** | ADOPTED — review round 2026-12-19 (log.md 22:55) |

<a id="dd-12"></a>
## DD-12 — Database triggers are out of scope and named as a gap

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 21:10 UTC |
| **Question** | Are database triggers in scope? |
| **Interview question** | `03/6` |
| **Decision** | Decided under delegation (autonomous). No. `schema.json` does not record triggers, and this bundle does not change `arch-ontology-data-store`. The domain skill lists triggers under "what it cannot see". |
| **Basis** | Phase 01 Scope (no change to `arch-ontology-data-store`); Phase 02 (`schema.json` records no triggers) |
| **Alternatives** | Extend the data-store skill to read triggers (out of scope). |
| **Materiality** | not material |
| **Reach** | binding (B-5) — a lasting limit people and agents see |
| **ADR** | [2026-12-19.triggers_out_of_scope](./adrs/2026-12-19.triggers_out_of_scope.md) — binding placeholder |
| **Status** | ADOPTED — review round 2026-12-19 (log.md 22:55) |

<a id="dd-13"></a>
## DD-13 — Certification and agent proposals follow the components-layer files

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 21:10 UTC |
| **Question** | Do certification and agent proposals use the components layer's pattern? |
| **Interview question** | `03/7` |
| **Decision** | Decided under delegation (autonomous). Yes: in the domain folder, the person's `certified.json` lists certified rule ids, and the agent's `proposals.json` holds proposed state properties and rule statements. The skill never writes either file, re-applies both on every run, and lists stale ids. |
| **Basis** | Standing decision `2026-12-13.certification_file` |
| **Alternatives** | Certify inside the generated file. |
| **Materiality** | not material |
| **Reach** | local — it follows a standing decision |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-19 (log.md 22:55) |

<a id="dd-14"></a>
## DD-14 — The domain output gets the same configuration-value leak check

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 21:10 UTC |
| **Question** | Does the domain skill apply the configuration-value leak check before it writes? |
| **Interview question** | `03/8` |
| **Decision** | Decided under delegation (autonomous). Yes. Literals read from code are recorded, so every output is checked for configuration values exactly as the components layer does, and nothing is written on a hit (exit 4). |
| **Basis** | Standing decision `2026-12-13.configuration_values_never_recorded` |
| **Alternatives** | No check (literals could carry a value). |
| **Materiality** | not material |
| **Reach** | local — it follows a standing decision |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-19 (log.md 22:55) |

<a id="dd-15"></a>
## DD-15 — The domain layer is written to ontology/domain/<codebase>/

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 21:10 UTC |
| **Question** | Where and in what files is the domain layer written? |
| **Interview question** | `03/9` |
| **Decision** | Decided under delegation (autonomous). `.speccen/architecture/ontology/domain/<codebase>/`: `domain.json` (format `speccen.ontology.domain/1`, rules in the shared rule model), `summary.md` (lifecycles, the rule catalogue by kind, needs attention), `entities/<Entity>.md` (one page per entity with its lifecycle and every state rule on it), `view.html`, and the person's `certified.json` and the agent's `proposals.json`. `ontology_index.py` gets a Domain section and counts it in the store line. |
| **Basis** | Standing decisions `2026-12-13.code_layer_layout` and `2026-12-13.layer_aware_ontology_index`; log.md 21:42 "all arch-ontolog-* skills will inventorize the system, useable for an AI agent, skill, etc ..."; [DD-7](#dd-7) |
| **Alternatives** | Inside `components/<codebase>/` (mixes two skills' outputs); one page per rule (too many small pages for an agent). |
| **Materiality** | MATERIAL — unconfirmed (persistence layout readers depend on) |
| **Reach** | binding (B-1) — readers and the later layers read these paths |
| **ADR** | [2026-12-19.domain_layer_layout](./adrs/2026-12-19.domain_layer_layout.md) — binding placeholder |
| **Status** | ADOPTED — review round 2026-12-19 (log.md 22:55) |

<a id="dd-16"></a>
## DD-16 — Rule ids come from what a rule governs; every rule is one record in speccen.ontology.rules/1

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-19 21:30 UTC |
| **Question** | How is a rule identified, and what is the shape of one rule record? |
| **Interview question** | `04/1` |
| **Decision** | Decided under delegation (autonomous). Id `<kind>:<subject>[@<where>][#<sha1 of the normalised condition text, 8 characters>]`, the hash only where a rule has no name. Record keys `id`, `family`, `kind`, `statement` (`{text, provenance}` or null), `governs` (`[{type, ref}]`), `enforced_at` (`[{source, file, line, table, constraint, text, provenance, reason}]`) and `provenance` (the strongest of its enforcement points, or `certified`). DD-2's "lifecycle/transition" kind is written as two record kinds, `lifecycle` (one per state property) and `transition` (one per write). |
| **Basis** | log.md 21:42 "all arch-ontolog-* skills will inventorize the system, useable for an AI agent, skill, etc ..."; standing decision `2026-12-13.certification_file` (stable ids); DD-2, DD-7 |
| **Alternatives** | Sequential ids (break on re-run); ids from file:line (break on any edit). |
| **Materiality** | MATERIAL — unconfirmed (the data model both rule skills write) |
| **Reach** | binding (B-1) — the behaviour skill, certifications and every reader use these ids and this record |
| **ADR** | [2026-12-19.rule_id_and_record_format](./adrs/2026-12-19.rule_id_and_record_format.md) — binding placeholder |
| **Status** | ADOPTED — review round 2026-12-19 (log.md 22:55) |

<a id="dd-17"></a>
## DD-17 — The domain view is a static page rendered in Python

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-19 21:30 UTC |
| **Question** | How is the domain layer's `view.html` built? |
| **Interview question** | `04/2` |
| **Decision** | Decided under delegation (autonomous). Python renders one self-contained HTML page: per entity an inline SVG state diagram and the rule tables. No JavaScript viewer folder. |
| **Basis** | log.md 21:42 "all arch-ontolog-* skills will inventorize the system, useable for an AI agent, skill, etc ..." (agents read the pages; the view is for people); Phase 02 (each viewer folder must be added to `arch-ontology.yml`) |
| **Alternatives** | A JavaScript viewer like the components layer (more code, a Node test per `2026-12-13.view_logic_tested_with_node`). |
| **Materiality** | not material |
| **Reach** | binding (B-4) — a way of building a view that the ontology did not use before |
| **ADR** | [2026-12-19.domain_view_rendered_in_python](./adrs/2026-12-19.domain_view_rendered_in_python.md) — binding placeholder |
| **Status** | ADOPTED — review round 2026-12-19 (log.md 22:55) |

<a id="dd-18"></a>
## DD-18 — Single-column constraints are not domain rules

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-19 21:30 UTC |
| **Question** | Are `IsRequired`, `HasMaxLength` and checks on one column recorded as rules? |
| **Interview question** | `04/3` |
| **Decision** | Decided under delegation (autonomous). No. They fit none of the six state kinds, and the components layer (attributes) and the data-store layer (checks) already record them. Phase 03's list of EF calls to read is narrowed by these two. |
| **Basis** | DD-2 (the six state kinds); Phase 02 ([data model](./phase-02-code-analysis/phase.md#code-analysis): attributes in `components.json`, checks in `schema.json`) |
| **Alternatives** | A seventh kind "validation" (outside DD-2's fixed set). |
| **Materiality** | not material |
| **Reach** | local — what this skill records; no later code must follow it |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-19 (log.md 22:55) |

<a id="dd-19"></a>
## DD-19 — Deviation 1 — a seam for the sample script

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-19 22:25 UTC |
| **Question** | Deviation 1: add a seam for `make_sample.py` that plan 1.2 does not list? |
| **Decision** | Decided under delegation (autonomous). APPROVED (delegated): add the seam so T-15 is red for the right reason. |
| **Basis** | governing skill → Tests ("never a build or setup error"); plan 6.4 |
| **Alternatives** | Stop and ask the Architect. |
| **Materiality** | not material |
| **Reach** | local — implementation detail; no later code must follow it |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-19 (log.md 22:55) |

<a id="dd-20"></a>
## DD-20 — Deviation 2 — the T-12 section extractor strips trailing newlines

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-19 22:25 UTC |
| **Question** | Deviation 2: correct the T-12 helper that compared a section with its separator? |
| **Decision** | Decided under delegation (autonomous). APPROVED (delegated): strip the trailing newlines of each extracted section; the byte comparison of the content stays. |
| **Basis** | T-12 row ("byte-identical" sections); the code builds identical section content |
| **Alternatives** | Stop and ask the Architect. |
| **Materiality** | not material |
| **Reach** | local — implementation detail; no later code must follow it |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-19 (log.md 22:55) |

<a id="dd-21"></a>
## DD-21 — Deviation 3 — regenerate the two existing samples

|     | Info |
| --- | --- |
| **Phase** | IMPLEMENTATION PHASE |
| **When** | 2026-12-19 22:25 UTC |
| **Question** | Deviation 3: regenerate `examples/data-store-ontology` and `examples/components-ontology` after the index intro changed? |
| **Decision** | Decided under delegation (autonomous). APPROVED (delegated): regenerate both with their own scripts; only `index.md` changed in each. |
| **Basis** | plan 5.4 (index intro); lesson `2026-12-14.viewer_or_taxonomy_change_makes_the_sample_stale` |
| **Alternatives** | Stop and ask the Architect. |
| **Materiality** | not material |
| **Reach** | local — implementation detail; no later code must follow it |
| **ADR** | none — local |
| **Status** | ADOPTED — review round 2026-12-19 (log.md 22:55) |

<a id="dd-22"></a>
## DD-22 — Repair 1 groups defaults in the view only, and renders code spans

|     | Info |
| --- | --- |
| **Phase** | REFERENCE PHASE (repair requested by the Architect) |
| **When** | 2026-12-19 23:42 UTC |
| **Question** | How are the two view flaws fixed? |
| **Decision** | Decided under delegation (autonomous). Code spans become `<code>` after escaping. Database-default side effects that share a property or column name on two or more entities become one group row with a `<details>` list; `domain.json`, `summary.md` and the entity pages keep one rule per default, because agents read those. |
| **Basis** | log.md 23:40 "fix the flaws, update the specs and repair"; the flaws as explained at 23:36; DD-17 (the view is for people) |
| **Alternatives** | Drop default side effects from the model (loses facts agents read); group in `summary.md` too (changes the agent page). |
| **Materiality** | not material |
| **Reach** | local — presentation of one view |
| **ADR** | none — local |
| **Status** | ADOPTED — the Architect, log.md 00:45 |

<a id="dd-23"></a>
## DD-23 — Every rule gets a generated STE explanation from its facts

|     | Info |
| --- | --- |
| **Phase** | REFERENCE PHASE (Repair 2, requested by the Architect) |
| **When** | 2026-12-20 00:06 UTC |
| **Question** | How are the domain rules explained in STE? |
| **Decision** | Decided under delegation (autonomous). A new optional rule key `explanation`: generated from the rule's facts by one fixed STE template per kind, at most 20 words per sentence outside code spans, no added meaning. Shown in `summary.md`, the entity pages and `view.html`. The agent's `statement` stays, now required in STE (`SKILL.md` Step 3). The sample keeps STE statements in `proposals.json`. |
| **Basis** | log.md 00:02 "the domain rules are not explained in STE english?"; log.md 00:05 "yes" (to the proposed fix); `skills/sdd/sdd-governing-workflow/references/ste-style.md`; ADR `rule_id_and_record_format` ("A layer may add keys" in `rule-model.md`) |
| **Alternatives** | Agent statements only, required in STE (an unrun agent step leaves rules unexplained, as in the sample). |
| **Materiality** | MATERIAL — unconfirmed (adds a key to the rule format) |
| **Reach** | binding (B-1) — the behaviour skill must explain its rules the same way |
| **ADR** | [2026-12-20.generated_ste_explanation](./adrs/2026-12-20.generated_ste_explanation.md) — binding placeholder |
| **Status** | ADOPTED — the Architect, log.md 00:45 |

## Fence records

<a id="fr-1"></a>
## FR-1 — DD-2 extends the additive-format rule to the rule model

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 21:12 UTC |
| **Decision** | [DD-2](#dd-2) (`01/2`) |
| **Fence** | `.speccen/decisions/2026-12-14.format_changes_stay_additive.md` — Every change to `components.json` and to the taxonomy file stays additive: no key is removed or changes meaning. |
| **Why it stands** | "Extends `2026-12-13.additive_components_format` to the taxonomy file: an additive change keeps every reader and every existing taxonomy working." |
| **Crosses** | no — DD-2 applies the same additive rule to a new format (the rule model); `components.json` and the taxonomy file are not changed |
| **Outcome** | `complies` |
| **Chosen by** | delegate: complies |

<a id="fr-2"></a>
## FR-2 — DD-7 follows the shared-module pattern

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 21:12 UTC |
| **Decision** | [DD-7](#dd-7) (`03/1`) |
| **Fence** | `.speccen/decisions/2026-12-13.layer_aware_ontology_index.md` — `skills/arch/ontology_index.py` builds `.speccen/architecture/ontology/index.md` from `data-stores/*/schema.json` and `components/*/components.json`, one section per layer; every `arch-ontology-*` skill loads it by path after it writes, so no write erases another layer. Its intro states the provenance model. |
| **Why it stands** | "The old `build_index` lived in the data-store skill and rebuilt the index with data stores only; a second layer would have been erased by the next data-store run." |
| **Crosses** | no — `rule_model.py` is a second shared module loaded by path, the same mechanism; the index stays the one module that builds `index.md` |
| **Outcome** | `complies` |
| **Chosen by** | delegate: complies |

<a id="fr-3"></a>
## FR-3 — DD-8 hard-wires no taxonomy role name

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 21:12 UTC |
| **Decision** | [DD-8](#dd-8) (`03/2`) |
| **Fence** | `.speccen/decisions/2026-12-13.taxonomy_pluggable.md` — A taxonomy file classifies components; `taxonomies/idesign.json` (Client, Manager, Engine, ResourceAccess, Utility) is the default example. No skill, layer or report hard-wires IDesign's role names. |
| **Why it stands** | "The Architect: "inspired by Löwy, but not the only taxonomy supported ofcourse, just mentioned as a line of thinking"." |
| **Crosses** | no — the detection rules use property names and types only, never a role name; the domain skill reads roles from `components.json` as the taxonomy named them |
| **Outcome** | `complies` |
| **Chosen by** | delegate: complies |

<a id="fr-4"></a>
## FR-4 — DD-10 keeps the standard-library text scanner

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 21:12 UTC |
| **Decision** | [DD-10](#dd-10) (`03/4`) |
| **Fence** | `.speccen/decisions/2026-12-13.code_layer_stdlib_scanner.md` — `scan_csharp.py` reads the C# source as text, without a build. Each fact it finds is `declared` with `file:line`. The agent proposes roles only for what no taxonomy rule matches, in `classification.json`, recorded as `inferred`. Roslyn stays an option for later. |
| **Why it stands** | "No new dependency (stop condition 3; data-store rule 7); CI has no .NET SDK; the tests are deterministic and standard-library only." |
| **Crosses** | no — `scan_domain.py` is a standard-library text reader on the same helpers; no build, no Roslyn, no new dependency |
| **Outcome** | `complies` |
| **Chosen by** | delegate: complies |

<a id="fr-5"></a>
## FR-5 — DD-11 keeps provenance on every link

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 21:12 UTC |
| **Decision** | [DD-11](#dd-11) (`03/5`) |
| **Fence** | `.speccen/decisions/2026-12-13.provenance_on_every_link.md` — In the components layer every component role, model role, call, data link, API link, model → entity link and property → column link has its `file:line` and a provenance: `declared` (read from the code), `inferred` (by a rule or convention, with its reason) or `certified` (in `certified.json`). Later layers keep the same model. |
| **Why it stands** | "The Architect chose "inferred and certified" for the business layer, which must tell facts from guesses; the data-store layer is facts only." |
| **Crosses** | no — every traced transition carries `file:line` and the weaker of its two provenances, so a guess is never shown as a fact |
| **Outcome** | `complies` |
| **Chosen by** | delegate: complies |

<a id="fr-6"></a>
## FR-6 — DD-13 uses the certification file pattern

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 21:12 UTC |
| **Decision** | [DD-13](#dd-13) (`03/7`) |
| **Fence** | `.speccen/decisions/2026-12-13.certification_file.md` — Each link has a stable id (`call:`, `data:`, `api:`, `model:`, `role:`). The person lists certified ids in `certified.json`; the agent writes role proposals in `classification.json`. The skill never writes either file, re-applies both on every run, and reports certified ids that no longer exist as stale. |
| **Why it stands** | "Generated files are never edited by hand (data-store rule 6), so a confirmation inside them would be lost on regeneration." |
| **Crosses** | no — the same two person/agent files, never written by the skill, re-applied each run, stale ids listed |
| **Outcome** | `complies` |
| **Chosen by** | delegate: complies |

<a id="fr-7"></a>
## FR-7 — DD-14 applies the configuration-value leak check

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 21:12 UTC |
| **Decision** | [DD-14](#dd-14) (`03/8`) |
| **Fence** | `.speccen/decisions/2026-12-13.configuration_values_never_recorded.md` — The components layer records `appsettings*.json` key names, never values; a base address is recorded only as the host of a literal in code. Before writing, every output is checked for configuration values (at least 8 characters, not a plain word, and each `key=value` part of a connection string except `Database` / `Initial Catalog`); a hit writes nothing (exit 4). |
| **Why it stands** | "`.github/SECURITY.md` puts secrets in scope; the data-store skill already has a leak check (rule 2)." |
| **Crosses** | no — the domain output gets the same check and exit code 4 |
| **Outcome** | `complies` |
| **Chosen by** | delegate: complies |

<a id="fr-8"></a>
## FR-8 — DD-15 follows the layer layout

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 21:12 UTC |
| **Decision** | [DD-15](#dd-15) (`03/9`) |
| **Fence** | `.speccen/decisions/2026-12-13.code_layer_layout.md` — `.speccen/architecture/ontology/components/<codebase_snake_case>/`: `components.json` (format `speccen.ontology.components/1`), `summary.md`, `components/<Name>.md`, `models/<Name>.md` (the full name when two models share a short name), `view.html`, and the person's `certified.json` and the agent's `classification.json`. |
| **Why it stands** | "The data-store layout (one source JSON, derived pages for selective loading, a view); the business layer reads these files. The Architect named the layer *components*." |
| **Crosses** | no — a new folder `domain/<codebase>/` with the same shape (source JSON, summary, pages, view, person/agent files); `components/<codebase>/` is unchanged |
| **Outcome** | `complies` |
| **Chosen by** | delegate: complies |

<a id="fr-9"></a>
## FR-9 — DD-5 reads method_chains as recorded

|     | Info |
| --- | --- |
| **Phase** | COMPLIANCE & REVIEW PHASE |
| **When** | 2026-12-19 21:12 UTC |
| **Decision** | [DD-5](#dd-5) (`01/5`), checked in Phase 03 |
| **Fence** | `.speccen/decisions/2026-12-16.chain_for_every_contract_method.md` — `components.json` records a trace chain (`reaches`, `cycle`, `tables`, `apis`) for every contract method and every operation of every component, as an additive change — not only for the operations of the role that owns operations. |
| **Why it stands** | "The Architect chose option B: the scanner writes the traces, so the view and every later reader (scripts, the business-capability layer) can trace any method from one file without walking the calls themselves." |
| **Crosses** | no — DD-5 only reads `method_chains`; it does not change how chains are built |
| **Outcome** | `complies` |
| **Chosen by** | delegate: complies |

<a id="fr-10"></a>
## FR-10 — DD-16 keeps ids stable for certification

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-19 21:31 UTC |
| **Decision** | [DD-16](#dd-16) (`04/1`) |
| **Fence** | `.speccen/decisions/2026-12-13.certification_file.md` — Each link has a stable id (`call:`, `data:`, `api:`, `model:`, `role:`). The person lists certified ids in `certified.json`; the agent writes role proposals in `classification.json`. The skill never writes either file, re-applies both on every run, and reports certified ids that no longer exist as stale. |
| **Why it stands** | "Generated files are never edited by hand (data-store rule 6), so a confirmation inside them would be lost on regeneration." |
| **Crosses** | no — rule ids are stable strings derived from what a rule governs, certified in `certified.json`, stale ids reported |
| **Outcome** | `complies` |
| **Chosen by** | delegate: complies |

<a id="fr-11"></a>
## FR-11 — DD-17 adds no JavaScript view logic

|     | Info |
| --- | --- |
| **Phase** | SPECIFICATION PHASE |
| **When** | 2026-12-19 21:31 UTC |
| **Decision** | [DD-17](#dd-17) (`04/2`) |
| **Fence** | `.speccen/decisions/2026-12-13.view_logic_tested_with_node.md` — The viewer's pure functions (box content and sizes per detail level, line cutting, trace marks, positions) live in `layout.js` with no DOM access; a Python unit test runs them with `node` and is skipped with the reason "node is not on PATH" when `node` is absent. No npm package. |
| **Why it stands** | "View behaviour had no unit test, only a headless render; CI already runs `node --check` on the viewers, so Node adds no dependency." |
| **Crosses** | no — the fence is about the components viewer's JavaScript; the domain view has no JavaScript and its content is tested in Python (T-14) |
| **Outcome** | `complies` |
| **Chosen by** | delegate: complies |

<a id="fr-12"></a>
## FR-12 — DD-23 adds a key; the formats stay additive

|     | Info |
| --- | --- |
| **Phase** | REFERENCE PHASE (Repair 2) |
| **When** | 2026-12-20 00:07 UTC |
| **Decision** | [DD-23](#dd-23) |
| **Fence** | `.speccen/decisions/2026-12-14.format_changes_stay_additive.md` — Every change to `components.json` and to the taxonomy file stays additive: no key is removed or changes meaning. |
| **Why it stands** | "Extends `2026-12-13.additive_components_format` to the taxonomy file: an additive change keeps every reader and every existing taxonomy working." |
| **Crosses** | no — `explanation` is a new key; no key of `domain.json` or `speccen.ontology.rules/1` is removed or changes meaning; `components.json` is not touched |
| **Outcome** | `complies` |
| **Chosen by** | delegate: complies |

