---
type: Phase
phase: "03 — Compliance & Review"
status: COMPLETE
description: Two binding placeholders (a chain per contract method; the method_chains key); pure pane and consumer logic in layout.js; Markdown pages unchanged; Definition of Ready met
---

<a id="phase-top"></a>
# Service contract sidebar and consumer highlighting for the component ontology view — Compliance & Review

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="adrs"></a>
## ADRs in scope

| ADR | Tier | Status | Decision | Compliance |
|---|---|---|---|---|
| [2026-12-16.chain_for_every_contract_method](../adrs/2026-12-16.chain_for_every_contract_method.md#decision) | bundle | PENDING | Every contract method has a trace chain recorded in components.json (option B), as an additive change | pending decision |
| [2026-12-16.method_chains_key](../adrs/2026-12-16.method_chains_key.md#decision) | bundle | PENDING | Method chains go under a new key method_chains, keyed Component.Method; chains keeps its per-operation meaning | pending decision |
| `.speccen/decisions/2026-12-13.additive_components_format.md` | standing | DECIDED | Contract and signature keys are added under speccen.ontology.components/1; no existing key is removed or changes meaning | compliant |
| `.speccen/decisions/2026-12-13.contract_method_record.md` | standing | DECIDED | A contract method, an operation and a call carry one signature object; overloads are separate entries | compliant |
| `.speccen/decisions/2026-12-13.service_contract_for_every_component.md` | standing | DECIDED | Every component in the components layer has a service contract; operations stay with the roles that own them | compliant |
| `.speccen/decisions/2026-12-13.taxonomy_pluggable.md` | standing | DECIDED | No skill, layer or report hard-wires IDesign's role names | compliant |
| `.speccen/decisions/2026-12-13.view_logic_tested_with_node.md` | standing | DECIDED | The viewer's pure functions live in layout.js with no DOM access and are tested with node | compliant |
| `.speccen/decisions/2026-12-14.format_changes_stay_additive.md` | standing | DECIDED | Changes to components.json and the taxonomy file stay additive | compliant |

The two bundle ADRs are binding placeholders: they hold the delegate's proposed answers, wait
for the Architect in the review round, and do not block this gate.

<a id="extensions"></a>
## Extensions

| Extension | Status | Requirements | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="compliance"></a>
## Compliance Iterations

### Iteration 1 — 2026-12-16

**Binding decisions from Phases 01 and 02.** DD-4 (carried from Phase 01) got its binding
placeholder [2026-12-16.chain_for_every_contract_method](../adrs/2026-12-16.chain_for_every_contract_method.md).

**Standing (Tier-2) ADRs — checked against the analysis.**

| Standing ADR | What the analysis does | Result |
|---|---|---|
| `2026-12-13.additive_components_format`, `2026-12-14.format_changes_stay_additive` | Putting every method into `chains` would change what `chains` means (`SKILL.md:216` "per operation"). The analysis uses a new key, `method_chains` ([DD-9](../delegated-decisions.md#dd-9)); `chains`, `operations` and every other key keep their content and meaning. | compliant — no override needed |
| `2026-12-13.service_contract_for_every_component` | "Operations stay with the roles that own them": `operations` and `chains` are unchanged; only the pane stops listing them as a separate section ([DD-5](../delegated-decisions.md#dd-5)). | compliant |
| `2026-12-13.contract_method_record` | "Overloads are separate entries": the pane lists each contract entry, so two overloads are two rows; they share the one `method_chains` key, as they share calls today. | compliant |
| `2026-12-13.taxonomy_pluggable` | The pane groups by `data.roles`; the consumer highlight uses calls only; neither names a role ([DD-8](../delegated-decisions.md#dd-8)). | compliant |
| `2026-12-13.view_logic_tested_with_node` | The pane and consumer logic are DOM-free functions in `layout.js`, run with node ([DD-10](../delegated-decisions.md#dd-10)). | compliant |

No bundle ADR from the Architect exists, so no compliance response is appended in this
iteration; each binding placeholder gets its response when it is decided.

**Analysis updates.**

- **The view and an older `components.json`.** `render_view.py` can render any existing
  `components.json` (its `main` reads a folder). A file made before this change has no
  `method_chains`. The view must then still trace operations, through `chains`. This is a
  requirement for Phase 04 ([03-A1](#a1)).
- **What a chain is for a method that is not an operation.** The same depth-first walk over
  calls as for operations (`component_model.py:558–573`), started at that method: `reaches`,
  `cycle`, `tables`, `apis`. A method with no outgoing call and no data or API link still gets an
  entry (empty `reaches`), so every contract method is traceable — an empty chain marks only the
  method and its box.
- **Size.** `method_chains` holds 37 entries for the sample instead of 9; it duplicates the 9
  operation chains. Accepted, because readers need one lookup per method; the cost is in
  Phase 02's Performance section.

<a id="a1"></a>
**03-A1** — the view prefers `method_chains` and falls back to `chains` when a file has no
`method_chains`.

### Domain understanding

The consumer highlight needs no new data: `calls[].to_component` / `from_component` give the
direct consumers, and `Model.build` already aggregates edges per component pair
(`viewer/model.js:19–27`, key `from>to`). The visual mechanism exists: `svg.tracing` dims every
node and edge without `hi` / `sel` (`viewer/viewer.css:56–57`), and `showModel` already uses a node set
(`st.hiNodes`). What a click on a table or an API box does is out of scope
([DD-6](../delegated-decisions.md#dd-6) names components).

<a id="interview"></a>
## Interview

**Round 1** — the frontier: the open items Phase 02 assigned to Phase 03.

| # | Question | Depends on | Proposed | Answer |
|---|---|---|---|---|
| 03/1 | Do the chains of every contract method go under a new key `method_chains` (keyed `Component.Method`, same shape), with `chains` unchanged? | — | binding (B-1, B-6) — record as ADR: yes, a new key | delegate: yes — basis: `2026-12-13.additive_components_format`, `2026-12-14.format_changes_stay_additive`, `SKILL.md:216` — [DD-9](../delegated-decisions.md#dd-9) — ADR [2026-12-16.method_chains_key](../adrs/2026-12-16.method_chains_key.md) |
| 03/2 | Do the pane and consumer logic live as DOM-free functions in `layout.js`, tested with node? | — | yes | delegate: yes — basis: `2026-12-13.view_logic_tested_with_node` — [DD-10](../delegated-decisions.md#dd-10) |
| 03/3 | Do the Markdown pages stay as they are (no chain per contract method on a component page)? | — | yes | delegate: yes — basis: log.md 07:18 (the pane and the diagram); DD-5 — [DD-11](../delegated-decisions.md#dd-11) |

<a id="open-items"></a>
## Open Items

| # | Item | Settles in |
|---|---|---|
| O-4 | [O-4 \| What is the observable done-when for search, collapse, method and box clicks?] — from Phase 01, with H-4 and H-5 | Phase 04 |
| P02-3 | [P02-3 \| How do two overloads show in the pane, given they share one chain key?] — the rule is set (two rows, one chain); the acceptance scenario is Phase 04's | Phase 04 |
| 03-A1 | [03-A1 \| The view falls back to chains for a components.json without method_chains] | Phase 04 (requirement) |

Resolved here: O-3 and P02-1 (→ [DD-9](../delegated-decisions.md#dd-9)), P02-2 (→ [DD-10](../delegated-decisions.md#dd-10)), P02-4 (→ [DD-11](../delegated-decisions.md#dd-11)).

<a id="definition-of-ready"></a>
## Definition of Ready

| Criterion | Met | Evidence |
|---|---|---|
| Every ADR file has a compliance response — a binding placeholder gets its response when decided | yes | both bundle ADRs are binding placeholders (`reach: binding`, `status: PENDING`) |
| All open questions from Phases 01 and 02 resolved or escalated | yes | [Open Items](#open-items): O-3, P02-1, P02-2, P02-4 resolved; O-4, P02-3 carried to Phase 04 |
| Project Conventions Confirmation complete | yes | [Phase 02 conventions](../phase-02-code-analysis/phase.md#conventions) |
| Understanding sufficient for a phase-structured plan | yes | Phase 02 behaviour and data model; [Compliance Iterations](#compliance) |
| No unresolved ambiguity that could mislead the plan | yes | the two `MATERIAL — unconfirmed` choices (DD-6, DD-7) are recorded answers the plan follows; the review round confirms them |
| Phase 01 open items for Phases 02 and 03 resolved; kind confirmed | yes | O-1, O-2 closed in Phase 02; O-3 here; kind feature ([DD-1](../delegated-decisions.md#dd-1)) — confirmed: the pane and click gain new behaviour |
| Prototypes: choice recorded | not applicable | no prototype run (`prototypes: 0` by default; no material choice with two viable approaches left open) |
| Readiness signalled by the Architect or its delegate | yes | delegate's readiness decision: this table, basis the standing ADRs above |

Definition of Ready satisfied. All criteria met. Ready for Phase 04 upon approval by the Architect or its delegate.

<a id="outcome"></a>
## Outcome

The analysis complies with every standing decision in scope. The chains of every method go
under a new key, `method_chains` (binding placeholder), so `chains` keeps its meaning; the pane
and consumer logic become pure `layout.js` functions; the Markdown pages do not change; the view
falls back to `chains` for older files. Done-when and the overload scenario are for Phase 04.
