---
type: Phase
phase: "01 — Feature Analysis"
status: COMPLETE
description: A shared business-rule model for the system ontology and the arch-ontology-components-domain skill that inventories the internal state rules of a .NET / EF Core codebase for agents
---

<a id="phase-top"></a>
# Components domain — Feature Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| none — `.speccen/extensions/feature-analysis/` does not exist | — | — |

<a id="feature-description"></a>
## Request Description

### Request Summary

**Kind:** feature.

The system ontology (`.speccen/architecture/ontology/`) describes the structure of a system: the
data stores (`arch-ontology-data-store`) and the components of a .NET / EF Core codebase
(`arch-ontology-components`). It does not describe business rules. Rules show up only as side
effects: check constraints, unique indexes and foreign-key actions in the data-store layer, and
property attributes and defaults in the components layer. The Architect: "an ontology is not an
ontology if is not aware of biz rules".

Business rules come in two families:

- **Integration rules**: observable rules that "should drive the behaviour of component
  integration". They gate, route, reject, sequence or derive along an operation's call chain.
  They are the subject of a later bundle, `arch-ontology-components-behaviour`.
- **State rules**: "internal state handling biz rule that not really surface in the
  behaviour". They are the subject of this bundle.

This bundle delivers two things:

1. **A shared rule model** for both families. Every rule has a stable id derived from what it
   governs, a family, a kind, a plain-language statement (`inferred` until the person
   certifies it), its enforcement points (each with `file:line` and a provenance of `declared`,
   `inferred` or `certified`) and the elements it governs. These are entities and properties
   in the components layer and tables and columns in the data-store layer. Both rule skills
   write to this one model.
2. **The `arch-ontology-components-domain` skill.** It is anchored on the components layer
   (`components.json`) and uses data-store facts as extra enforcement points. It inventories:
   - entity lifecycles, rebuilt as state machines;
   - cross-field invariants;
   - implicit side effects, for example audit fields set on every save, soft delete and
     versioning;
   - hidden visibility rules, for example EF Core global query filters;
   - state-dependent behaviour;
   - reactions to state changes.

   Like the existing layers, it writes per-element pages for agents, a `.json` file for scripts
   and a `view.html` for people. It records facts, not verdicts. The Architect: "all
   arch-ontolog-* skills will inventorize the system, useable for an AI agent, skill, etc ...".
   It also wires the readers in: `references/system-ontology.md`, `ontology_index.py`, and at
   least `code-review` and `arch-data-probe`.

**Done when:** open, settled in Phase 04. Proposed: running `arch-ontology-components-domain`
on a .NET / EF Core codebase that already has a components layer writes a domain inventory. In
that inventory, every rule of the six state kinds that the codebase contains is recorded in the
shared model with its enforcement points and provenance. Agents and speccen skills can then
find and load it through the ontology index and `references/system-ontology.md`.

### Domain Context

The domain is speccen's system ontology, an inventory of a system under development that AI
agents, speccen skills and people read. The ontology grows in layers. Data store and components
exist today. Business rules come next: a state family (this bundle) and an integration family
(next bundle). A business capability layer is planned on top, built from operations and the
rules that drive them.

The capability this bundle serves: an agent or skill can answer questions about the internal
state handling of a system without reading the whole codebase. Examples: "which states can an
order be in and how does it move between them", "what does every save do implicitly" and "why
does a read never return these rows". Such rules are spread over entities, Engines, EF Core
configuration, save interceptors and the database, and they do not show in any single call chain.

### Scope

**In scope**, as confirmed by the Architect ("yes, go ahead") at session start:

- the shared rule model, which defines both families and is owned by neither skill;
- the `arch-ontology-components-domain` skill for the state family, with six kinds:
  - lifecycle / transition;
  - cross-field invariant;
  - implicit side effect;
  - hidden visibility;
  - state-dependent behaviour;
  - reaction;
- entity lifecycles rebuilt as state machines;
- facts, not verdicts: an inventory laid out like the existing layers (per-element pages,
  `.json`, `view.html`);
- the readers wired in: `references/system-ontology.md`, `ontology_index.py`, and at least
  `code-review` and `arch-data-probe`.

**Out of scope:**

- `arch-ontology-components-behaviour` and the integration family's extraction (the next
  bundle). This bundle only defines that family in the shared model.
- the business capability layer;
- languages other than .NET / EF Core, because the skill is anchored on the components layer,
  which reads .NET / EF Core only;
- any change to `arch-ontology-data-store` or to what `arch-ontology-components` extracts.

**Unclear:** see [Open Questions](#open-items).

### Key Concepts & Terminology

| Term | Meaning, as the Architect uses it |
|---|---|
| business rule ("biz rule") | A rule of the business that the system enforces. The Architect counts business rules as part of the system ontology. |
| integration rule | An observable business rule that drives the behaviour of component integration: it gates, routes, rejects, sequences or derives along an operation's call chain. In scope of `arch-ontology-components-behaviour`, not this bundle. |
| state rule | An "internal state handling biz rule that not really surface in the behaviour": it governs how state changes, but leaves the call chain the same. In scope here. |
| shared rule model | One format for rules of both families (id, family, kind, statement, enforcement points, governed elements, provenance), owned by neither skill. |
| lifecycle | The states an entity can be in and the transitions between them, rebuilt as a state machine. |
| enforcement point | One place where a rule is enforced: code (`file:line`) or the database (constraint, trigger, computed column, default). |
| inventory ("inventorize") | What every `arch-ontology-*` skill does: take stock of the system so that AI agents and skills can use it. Facts with provenance, no verdicts. |
| `arch-ontology-components-domain` | This bundle's skill. The name is the Architect's choice over `arch-ontology-domain`. |
| provenance | `declared` (read from the source, with `file:line`), `inferred` (by a rule or convention, with its reason), `certified` (confirmed by the person). Standing decision `2026-12-13.provenance_on_every_link`. |

<a id="hypotheses"></a>
## Working Hypotheses

| # | Hypothesis | Confirms or refutes it | Phase |
|---|---|---|---|
| H-1 | The domain skill extends the standard-library C# text scanner (`scan_csharp.py`), with no build and no Roslyn. The scanner declares the facts (status writes, entity setters, EF configuration, `SaveChanges` overrides, interceptors, `HasQueryFilter`, domain events), and the agent proposes only what no rule matches. | Standing decision `2026-12-13.code_layer_stdlib_scanner`. Phase 02 checks whether the text scanner can see assignments, guards and EF fluent configuration well enough. | 02 |
| H-2 | Certification and agent proposals follow the components layer's pattern: the person lists certified rule ids in a file the skill never writes, agent proposals go in their own file, and every run re-applies both. | Standing decision `2026-12-13.certification_file`. Phase 02 checks whether the components files can be reused or the domain layer needs its own. | 02 |
| H-3 | Which properties count as state is decided by detection rules, for example enum properties named Status, State or Stage, enums written in more than one operation, and flags such as `IsDeleted`. The agent proposes the rest for certification, just as roles are proposed in `classification.json`. | Phase 02 checks how state appears in the sample codebase. Phase 03 decides whether the rules are configurable, like the component taxonomy (`2026-12-13.taxonomy_pluggable`). | 02 / 03 |
| H-4 | The output sits next to the components layer, for example `.speccen/architecture/ontology/domain/<codebase>/`, and `ontology_index.py` gets one more layer section. | Standing decision `2026-12-13.layer_aware_ontology_index`. Phase 02 checks the index builder and the folder conventions. | 02 / 03 |
| H-5 | The shared rule model lives in one shared place under `skills/arch/` (a reference and a schema), which both rule skills and `references/system-ontology.md` point to. | Phase 02 checks how `skills/arch/` shares code today (`ontology_index.py`). Phase 03 decides. | 02 / 03 |
| H-6 | `code-review` uses the domain inventory to check whether a change keeps the state rules it touches. `arch-data-probe` uses hidden-visibility and soft-delete rules as hypotheses. | Phase 02 reads both skills' entry points. Phase 04 settles the depth of each change. | 02 / 04 |

<a id="open-items"></a>
## Open Questions

| # | Question | Phase |
|---|---|---|
| O-1 | [O-1 \| How does the text scanner see status assignments, guards and EF fluent configuration?] Its limits shape which rules can be `declared` and which only `inferred` (H-1). | 02 |
| O-2 | [O-2 \| Which sample codebase proves the skill?] Are the components layer's fixture and realistic sample rich enough in lifecycles, interceptors and query filters, or is a new fixture needed? (Lesson `2026-12-13.realistic_sample_finds_what_fixtures_miss`.) | 02 |
| O-3 | [O-3 \| Where does the shared rule model live, and in what form?] (H-5) | 03 |
| O-4 | [O-4 \| Is state detection configurable like the taxonomy?] (H-3) | 03 |
| O-5 | [O-5 \| What exactly does done mean?] The acceptance scenarios and the depth of the `code-review` and `arch-data-probe` changes (H-6). | 04 |

None of them blocks Phase 02.

<a id="binding-decisions-for-phase-03"></a>
## Binding decisions for Phase 03

| DD | Subject | Tests that hold |
|---|---|---|
| [DD-1](../decisions.md#dd-1) | [DD-1 \| State-dependent behaviour and reactions: the domain skill records the state side, the behaviour skill records the component side] | B-1 — sets the boundary that the later `arch-ontology-components-behaviour` must follow |
| [DD-2](../decisions.md#dd-2) | [DD-2 \| The shared rule model has a fixed set of rule kinds, extended only by additive versions] | B-1 — later rule skills must use the set; B-6 — extends the additive-format rule (`2026-12-14.format_changes_stay_additive`) to the rule model |
| [DD-5](../decisions.md#dd-5) | [DD-5 \| Each lifecycle transition links to the operations that perform it] | B-1 — the behaviour skill references transitions by these links |

<a id="interview"></a>
## Interview

The brief settled kind, problem, intended outcome and scope: the Architect confirmed the
proposed scope with "yes, go ahead". Done when stays open for Phase 04. Facts in the code are
recorded as hypotheses for Phase 02 and are not asked. The delegate answered these questions
under delegation (autonomous).

**Round 1**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 01/1 | Do state-dependent behaviour and reactions belong to the domain skill, with the behaviour skill recording only the component side? | — | binding (B-1) — record as ADR: the domain skill records the state side: which states change what a component does inside itself, and which event a transition raises. The behaviour skill records the component side: a state check that changes which component is called (a route or gate), and the handler chain an event starts. | delegate: as proposed — basis: log.md "biz rules … should drive the behaviour of component integration"; "internal state handling biz rule that not really surface in the behaviour" — [DD-1](../decisions.md#dd-1) |
| 01/2 | Is the set of rule kinds in the shared model fixed, and extended only by additive versions of the model? | — | binding (B-1, B-6) — record as ADR: fixed set (state family: lifecycle/transition, cross-field invariant, implicit side effect, hidden visibility, state-dependent behaviour, reaction; integration family: gate, route, reject, sequence/compensate, derive). It changes only additively. | delegate: as proposed — basis: log.md scope confirmation "yes, go ahead"; standing decision `2026-12-14.format_changes_stay_additive` — [DD-2](../decisions.md#dd-2) |
| 01/3 | Does the domain skill require a components layer for the codebase, refuse to run without one, and record which `components.json` it read? | — | the skill stops with a message when `components/<codebase>/components.json` is missing, and records that file's generation stamp so that a reader can see when the components layer is newer | delegate: as proposed — basis: log.md "i would keep with arch-ontology-components-domain …" (anchored on the components layer); lesson `2026-12-14.viewer_or_taxonomy_change_makes_the_sample_stale` — [DD-3](../decisions.md#dd-3) |
| 01/4 | Does the domain summary have a "needs attention" section with mechanical facts only, for example a status value in a database check constraint that the enum does not have, or a state that no write reaches? | — | yes, as the components summary already has; facts, no verdict or severity | delegate: as proposed — basis: log.md "all arch-ontolog-* skills will inventorize the system …"; components summary convention (`references/system-ontology.md`: "what needs attention") — [DD-4](../decisions.md#dd-4) |

**Round 2**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 01/5 | Does each lifecycle transition link to the operations that perform it, through the component method that writes the state and the `method_chains` that reach it? | 01/1 | binding (B-1) — record as ADR: yes. Each link has its `file:line` and provenance. The guard condition is recorded as written in the code. | delegate: as proposed — basis: 01/1 ([DD-1](../decisions.md#dd-1)); standing decision `2026-12-16.chain_for_every_contract_method` — [DD-5](../decisions.md#dd-5) |

<a id="outcome"></a>
## Outcome

The request is a feature in two parts. The first is a shared rule model for both business-rule
families. The second is the `arch-ontology-components-domain` skill, which inventories the six
kinds of internal state rule of a .NET / EF Core codebase, anchored on the components layer,
for agents and skills. Phase 02 starts from six working hypotheses about the scanner,
certification, state detection, layout, the shared model's location and the readers. Three
binding decisions (DD-1, DD-2, DD-5) are carried to Phase 03.
