---
type: Phase
phase: "06 — Close-out"
status: COMPLETE
description: Three outcome seeds written; feature node, specification and test register graduated; 2 binding ADRs pending; graduation proposal pending
---

<a id="phase-top"></a>
# Service contract sidebar and consumer highlighting for the component ontology view — Close-out

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Requirements | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

<a id="documentation"></a>
## Documentation

- Checklist: every item of the Implementation Plan is done; the ticks are in [Phase 05 plan progress](../phase-05-implementation/phase.md#implementation-plan-progress) (Phase 04 is frozen). No item was skipped.
- Seeds: [doc-executive](./doc-executive.md), [doc-business](./doc-business.md), [doc-technical](./doc-technical.md). Each one links its Phase 04 intent seed where one exists.
- Record repair: the Phase 05 headless check counted 18 groups. The true count is 17: the first count also matched the template string in the inlined `layout.js`. Corrected in [Phase 05](../phase-05-implementation/phase.md#headless-check).

Binding decisions: 2 · ADRs: 2 (decided 0, pending 2)

| Binding decision | ADR | Status |
|---|---|---|
| [DD-4](../delegated-decisions.md#dd-4) (B-1, B-6) | [2026-12-16.chain_for_every_contract_method](../adrs/2026-12-16.chain_for_every_contract_method.md) | PENDING |
| [DD-9](../delegated-decisions.md#dd-9) | [2026-12-16.method_chains_key](../adrs/2026-12-16.method_chains_key.md) | PENDING |

Durable store (mechanical part, done): feature node `features/2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view/node.md` (spine; `produced: []` until the proposal is decided), `specification.html` / `.md` and `test-register.md` copied (`test_register.py sync --final` exit 0), the store `index.md` Features list and `timeline.md` updated. No override of a Tier-2 ADR → nothing graduates by necessity.

<a id="graduation-proposal"></a>
## Graduation Proposal

Pending: the Architect decides it. Nothing discretionary was written to `.speccen/`.

| # | Candidate | Proposed | Evidence |
|---|---|---|---|
| G-1 | [ADR 2026-12-16.chain_for_every_contract_method \| Every contract method has a trace chain in components.json] | promote, if the review decides the ADR | binding (B-1, B-6): later code that reads traces (the business capability layer) relies on a chain per method; it extends standing decision `2026-12-13.additive_components_format` |
| G-2 | [ADR 2026-12-16.method_chains_key \| The chains go under the new key method_chains; chains keeps its meaning] | promote, if the review decides the ADR | binding: it fixes the key that every reader of `components.json` uses; it applies `2026-12-14.format_changes_stay_additive` |
| G-3 | [Lesson \| Count page elements inside their container; the inlined viewer source holds the same markup] | keep local | one check script in one run; no repeat yet |

<a id="outcome"></a>
## Outcome

Close-out done in autonomous mode. The core workflow is complete. The Architect's review is pending: the binding ADRs, the delegated decisions and the graduation proposal.

<a id="open-items"></a>
## Open Items

| # | Item | Awaits |
|---|---|---|
| ADR | [2026-12-16.chain_for_every_contract_method \| chains for every contract method], [2026-12-16.method_chains_key \| new key method_chains] | the Architect's decision |
| DD-6, DD-7, DD-12 | MATERIAL — unconfirmed delegated decisions | the review round |
| G-1 – G-3 | the graduation proposal | the Architect's decision |
