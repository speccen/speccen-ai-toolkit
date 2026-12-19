---
type: Phase
phase: "03 — Compliance & Review"
status: COMPLETE
description: Open items O-3, O-4 and O-6 to O-9 decided under delegation; 9 binding placeholder ADRs; 9 fence records, all compliant; Definition of Ready met
---

<a id="phase-top"></a>
# Components domain — Compliance & Review

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="adrs"></a>
## ADRs in scope

| ADR | Tier | Status | Decision | Compliance |
|---|---|---|---|---|
| [2026-12-19.domain_layer_layout](../adrs/2026-12-19.domain_layer_layout.md#decision) | bundle | PENDING | The domain layer is written to `ontology/domain/<codebase>/` | pending decision |
| [2026-12-19.domain_scanner_reuses_text_helpers](../adrs/2026-12-19.domain_scanner_reuses_text_helpers.md#decision) | bundle | PENDING | The domain scanner reuses `scan_csharp.py`'s text helpers by path and leaves it unchanged | pending decision |
| [2026-12-19.fixed_rule_kinds_additive](../adrs/2026-12-19.fixed_rule_kinds_additive.md#decision) | bundle | PENDING | Fixed rule kinds, changed only additively | pending decision |
| [2026-12-19.shared_rule_model_module](../adrs/2026-12-19.shared_rule_model_module.md#decision) | bundle | PENDING | The shared rule model is `skills/arch/rule_model.py` plus `skills/arch/rule-model.md` | pending decision |
| [2026-12-19.state_and_component_side_of_a_rule](../adrs/2026-12-19.state_and_component_side_of_a_rule.md#decision) | bundle | PENDING | State side to the domain skill, component side to the behaviour skill | pending decision |
| [2026-12-19.state_set_held_as_data](../adrs/2026-12-19.state_set_held_as_data.md#decision) | bundle | PENDING | A state set held as data is recorded as such, never read | pending decision |
| [2026-12-19.transition_links_to_operations](../adrs/2026-12-19.transition_links_to_operations.md#decision) | bundle | PENDING | Each transition links to the operations that perform it | pending decision |
| [2026-12-19.transition_value_one_call_level](../adrs/2026-12-19.transition_value_one_call_level.md#decision) | bundle | PENDING | A transition value is traced one call level; its provenance is the weaker link | pending decision |
| [2026-12-19.triggers_out_of_scope](../adrs/2026-12-19.triggers_out_of_scope.md#decision) | bundle | PENDING | Database triggers are out of scope and named as a gap | pending decision |
| `.speccen/decisions/2026-12-13.certification_file.md` | standing | DECIDED | Certification and agent proposals live in files a regeneration keeps | compliant ([FR-6](../decisions.md#fr-6)) |
| `.speccen/decisions/2026-12-13.code_layer_layout.md` | standing | DECIDED | The components layer is written to ontology/components/<codebase>/ | compliant ([FR-8](../decisions.md#fr-8)) |
| `.speccen/decisions/2026-12-13.code_layer_stdlib_scanner.md` | standing | DECIDED | C# facts come from a standard-library text scanner; the agent classifies only the rest | compliant ([FR-4](../decisions.md#fr-4)) |
| `.speccen/decisions/2026-12-13.configuration_values_never_recorded.md` | standing | DECIDED | Configuration values are never recorded — key names only, with a leak check | compliant ([FR-7](../decisions.md#fr-7)) |
| `.speccen/decisions/2026-12-13.layer_aware_ontology_index.md` | standing | DECIDED | One shared module builds the ontology index from every layer | compliant ([FR-2](../decisions.md#fr-2)) |
| `.speccen/decisions/2026-12-13.provenance_on_every_link.md` | standing | DECIDED | Every ontology role and link carries file:line and a provenance | compliant ([FR-5](../decisions.md#fr-5)) |
| `.speccen/decisions/2026-12-13.taxonomy_pluggable.md` | standing | DECIDED | The component taxonomy is an input; IDesign is only the default | compliant ([FR-3](../decisions.md#fr-3)) |
| `.speccen/decisions/2026-12-14.format_changes_stay_additive.md` | standing | DECIDED | Changes to components.json and the taxonomy file stay additive | compliant ([FR-1](../decisions.md#fr-1)) |
| `.speccen/decisions/2026-12-16.chain_for_every_contract_method.md` | standing | DECIDED | A trace chain for every contract method in components.json | compliant ([FR-9](../decisions.md#fr-9)) |

All nine bundle ADRs are **binding placeholders** (`reach: binding`). Each holds the delegate's
proposed answer and no decision. They do not block the gate, and they wait for the review round
(governing skill → Gate Enforcement → Binding decisions).

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| none — `.speccen/extensions/compliance-review/` does not exist | — | — |

<a id="compliance"></a>
## Compliance Iterations

### Iteration 1 — 2026-12-19

- **Bundle ADRs:** none decided by the Architect. The binding decisions DD-1, DD-2 and DD-5 from
  Phase 01 got their binding placeholders at the start of this phase. DD-7, DD-9, DD-10, DD-11,
  DD-12 and DD-15 from this phase got theirs in the step that recorded them. A binding
  placeholder gets its compliance response when it is decided, so there is none yet.
- **Standing ADRs:** nine fence records, all `complies` ([FR-1](../decisions.md#fr-1) to
  [FR-9](../decisions.md#fr-9)). No decision of this bundle crosses a standing decision, and no
  scoped override is needed.
- **Analysis changes:** none to Phases 01–02. The open items of Phase 02 are answered below and
  carried into the decisions.

### Domain understanding, deepened

These facts follow from the decisions. They are what Phase 04 plans from:

- **Inputs of the domain skill:**
  - the C# source folder, which is required because `components.json` records only the
    folder's name (Phase 02);
  - `components/<codebase>/components.json`, required (DD-3), with its SHA-256 recorded
    (DD-6);
  - optionally, `data-stores/<name>/schema.json`, the one `components.json` names, for check
    constraints, defaults, computed columns and filtered indexes.
- **Facts to read** (`scan_domain.py`, DD-10). All are `declared` at `file:line`:
  1. **State writes:** `x.Prop = <literal | parameter | enum member>` and object initializers
     `new E { Prop = … }` on a state property (DD-8).
  2. **Guards around a write:** the enclosing `if` / `switch` condition text and any
     `throw` on the same path.
  3. **EF fluent rules:** `HasQueryFilter`, `HasCheckConstraint` (both forms), `IsRequired`,
     `HasMaxLength`, `HasDefaultValue`/`HasDefaultValueSql`, `HasComputedColumnSql`,
     `HasConversion`, `IsConcurrencyToken`/`IsRowVersion`, `ValueGeneratedOn…`.
  4. **Save hooks:** `SaveChanges`/`SaveChangesAsync` overrides on a `DbContext` and classes
     deriving from `SaveChangesInterceptor` or implementing `ISaveChangesInterceptor`, with the
     properties they set.
  5. **Events:** types implementing `INotification`, handlers `INotificationHandler<T>`, and
     where an event is raised in the same method as a state write.
- **Rule kinds produced** (DD-2), state family only. Each kind's enforcement points:

  | Kind | Enforcement points |
  |---|---|
  | lifecycle/transition | status writes, with the operations that perform them (DD-5, DD-11) |
  | cross-field invariant | a guard that relates two properties; a database check over two columns |
  | implicit side effect | save hooks; defaults; computed columns; concurrency tokens |
  | hidden visibility | `HasQueryFilter`; filtered indexes |
  | state-dependent behaviour | a `switch` or `if` on a state property inside one component (DD-1) |
  | reaction | an event raised next to a transition (DD-1); its handler chain is the behaviour skill's |

- **States in a lifecycle** (DD-9) come from:
  - enum members;
  - literals written in code;
  - values in check constraints and index filters.

  When a foreign key points to a lookup table, the lifecycle records "the full set of states
  is held as data in `<schema>.<table>`".
- **Statements:** each rule's plain-language statement is written by the agent from the facts,
  `inferred`, and kept in `proposals.json` (DD-13). Certification makes it `certified`.
- **Layout** (DD-15): `.speccen/architecture/ontology/domain/<codebase>/`, with a Domain
  section added to `ontology_index.py`.
- **Not seen** (to be listed in the skill):
  - triggers (DD-12);
  - values traced further than one call (DD-11);
  - reflection;
  - state changed by raw SQL or stored procedures;
  - rules held only in configuration.

<a id="interview"></a>
## Interview

The delegate answered these questions under delegation (autonomous). Each answer is a
delegated decision, and binding ones have a binding placeholder ADR.

**Round 1**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 03/1 | Is the shared rule model a module `skills/arch/rule_model.py` plus a format note `skills/arch/rule-model.md`, loaded by path like `ontology_index.py`? | — | binding (B-1) — record as ADR: yes | delegate: as proposed — basis: `2026-12-13.layer_aware_ontology_index`; log.md "yes, go ahead" — [DD-7](../decisions.md#dd-7) — ADR 2026-12-19.shared_rule_model_module |
| 03/2 | Is a state property detected by built-in name and type rules, with the agent proposing the rest, and no configuration file now? | — | yes; a configuration file can come later as an additive change | delegate: as proposed — basis: Phase 02 (`Entities.cs:12`), `2026-12-13.code_layer_stdlib_scanner` — [DD-8](../decisions.md#dd-8) |
| 03/3 | Does a lifecycle record a state set held in a lookup table as "held as data in `<table>`", without reading it? | — | binding (B-5) — record as ADR: yes | delegate: as proposed — basis: data-store skill reads metadata only; `make_sample.py:101,103,125` — [DD-9](../decisions.md#dd-9) — ADR 2026-12-19.state_set_held_as_data |
| 03/4 | Does a new `scan_domain.py` reuse `scan_csharp.py`'s text helpers by path, leaving `scan_csharp.py` unchanged? | — | binding (B-1) — record as ADR: yes | delegate: as proposed — basis: `2026-12-13.code_layer_stdlib_scanner`; Phase 01 Scope — [DD-10](../decisions.md#dd-10) — ADR 2026-12-19.domain_scanner_reuses_text_helpers |
| 03/6 | Are database triggers out of scope and listed under "what it cannot see"? | — | binding (B-5) — record as ADR: yes | delegate: as proposed — basis: Phase 01 Scope; Phase 02 (no triggers in `schema.json`) — [DD-12](../decisions.md#dd-12) — ADR 2026-12-19.triggers_out_of_scope |
| 03/7 | Do certification and agent proposals use the components layer's two-file pattern (`certified.json`, `proposals.json`)? | — | yes | delegate: as proposed — basis: `2026-12-13.certification_file` — [DD-13](../decisions.md#dd-13) |
| 03/8 | Does the domain skill apply the configuration-value leak check before it writes? | — | yes, exit 4 on a hit | delegate: as proposed — basis: `2026-12-13.configuration_values_never_recorded` — [DD-14](../decisions.md#dd-14) |

**Round 2**

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 03/5 | Is a transition value traced one call level, with the weaker of the call's and the binding's provenance? | 03/4 | binding (B-1) — record as ADR: yes | delegate: as proposed — basis: `EventManager.cs:26` → `EventAccess.cs:33`; `2026-12-13.provenance_on_every_link`; DD-10 — [DD-11](../decisions.md#dd-11) — ADR 2026-12-19.transition_value_one_call_level |
| 03/9 | Is the layer written to `ontology/domain/<codebase>/` with `domain.json`, `summary.md`, `entities/<Entity>.md`, `view.html`, `certified.json` and `proposals.json`, and a Domain section in the index? | 03/1 | binding (B-1) — record as ADR: yes | delegate: as proposed — basis: `2026-12-13.code_layer_layout`, `2026-12-13.layer_aware_ontology_index`, log.md "all arch-ontolog-* skills will inventorize the system …"; DD-7 — [DD-15](../decisions.md#dd-15) — ADR 2026-12-19.domain_layer_layout |

<a id="open-items"></a>
## Open Items

| # | Item | Phase |
|---|---|---|
| O-5 | [O-5 \| What exactly does done mean?] The acceptance scenarios, the fixture and sample extension, and the depth of the `code-review` and `arch-data-probe` changes (H-6). Carried to Phase 04. | 04 |

O-3, O-4 and O-6 to O-9 are resolved: see the interview. The kind of request is confirmed as
**feature**.

**MATERIAL — unconfirmed** (for the review round): [DD-7](../decisions.md#dd-7),
[DD-9](../decisions.md#dd-9), [DD-15](../decisions.md#dd-15) from this phase, and DD-1, DD-2 and
DD-5 from Phase 01.

<a id="ready"></a>
## Definition of Ready

| Criterion | Met | Evidence |
|---|---|---|
| Every ADR file has a compliance response, a binding placeholder when it is decided | yes | all nine ADRs are binding placeholders, `reach: binding`, `status: PENDING` |
| All open questions from Phases 01–02 resolved or escalated | yes | O-1, O-2 (Phase 02); O-3, O-4, O-6 to O-9 (interview above); O-5 carried to Phase 04 |
| Project Conventions Confirmation complete | yes | [Phase 02 conventions](../phase-02-code-analysis/phase.md#conventions) |
| Domain understanding sufficient for a phase-structured plan | yes | [Domain understanding, deepened](#compliance): inputs, facts, kinds, states, layout, gaps |
| No unresolved ambiguities that could mislead the plan | yes | the decisions DD-7 to DD-15 fix the location, scanner, tracing, layout and limits |
| Phase 01 open items for Phases 02–03 resolved; kind confirmed | yes | kind: feature; O-1 to O-4 resolved |
| Prototypes: the choice recorded as an ADR | n/a | no prototypes run (`phases.compliance-review.prototypes` not set, so 0) |
| Every decision touching a fence has its `FR-<n>` | yes | FR-1 to FR-9 cover DD-2, DD-5, DD-7, DD-8, DD-10, DD-11, DD-13, DD-14, DD-15 |
| The delegate signalled readiness | yes | readiness decided under delegation (autonomous): every criterion above met, and no `status: PENDING` placeholder remains except binding ones |

Definition of Ready satisfied. All criteria met. Ready for Phase 04 upon approval by the
Architect or its delegate.

<a id="outcome"></a>
## Outcome

Every open design question that Phase 04 depends on is decided under delegation. The shared
rule model is a module plus a format note under `skills/arch/`. The domain scanner reuses the
components scanner's helpers without changing it. A transition value is traced one call level.
A state set held as data is marked, not read. Triggers are out of scope. The layer is written
to `ontology/domain/<codebase>/`. Nine binding placeholders wait for the review round, and
every standing decision is complied with.
