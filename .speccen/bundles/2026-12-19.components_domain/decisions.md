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
| **ADR** | to be written at the start of Phase 03 (listed under [Binding decisions for Phase 03](./phase-01-feature-analysis/phase.md#binding-decisions-for-phase-03)) |
| **Status** | DELEGATED |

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
| **ADR** | to be written at the start of Phase 03 (listed under [Binding decisions for Phase 03](./phase-01-feature-analysis/phase.md#binding-decisions-for-phase-03)) |
| **Status** | DELEGATED |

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
| **Status** | DELEGATED |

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
| **Status** | DELEGATED |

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
| **ADR** | to be written at the start of Phase 03 (listed under [Binding decisions for Phase 03](./phase-01-feature-analysis/phase.md#binding-decisions-for-phase-03)) |
| **Status** | DELEGATED |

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
| **Status** | DELEGATED |
