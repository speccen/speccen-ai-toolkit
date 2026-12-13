---
type: Phase
phase: "06 — Close-out"
status: COMPLETE
description: Close-out under delegation — three outcome seeds, feature node with specification and test register, graduation proposal pending the Architect
---

<a id="phase-top"></a>
# service contract and navigation for the component ontology view — Close-out

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| none | — | `.speccen/extensions/` does not exist |

<a id="documentation"></a>
## Documentation

- Checklist: `phase-04-specification/phase.md` — 42 items `[x]`, none skipped.
- [doc-executive.md](./doc-executive.md), [doc-business.md](./doc-business.md), [doc-technical.md](./doc-technical.md) — written inline (the "may run as subagents" option not used).
- Test register regenerated with `--final`: `ok`.

## Binding check

Binding decisions: 7 · ADRs: 4 (decided 4, pending 0) — DD-3 and DD-7 share
`service_contract_for_every_component`; DD-4, DD-12 and DD-13 share `contract_method_record`; DD-8
has `additive_components_format`; DD-21 has `view_logic_tested_with_node`. Deviation 1 (DD-22) is
local.

## Review round 2026-12-13

The Architect answered "accept" to 06/7 – 06/31: the four binding ADRs DECIDED as proposed and
scribed with compliance responses; DD-1 – DD-22 ADOPTED; four decisions and one lesson graduated;
L-2 kept local.

## Store writes (mechanical)

- Feature node `features/2026-12-13.service_contract_and_navigation_for_the_component_ontology_view/node.md`
  (`work-kind: feature`, `touches`, `produced: []`, `builds-on` the code-layer feature), with
  `specification.html` / `.md` and `test-register.md` copied in.
- Store `index.md` (Features) and `timeline.md` updated. No override of a standing ADR exists, so
  path 1 writes nothing.

<a id="graduation-proposal"></a>
## Graduation Proposal

Decided by the Architect in the review round 2026-12-13 ("accept", 06/26 – 06/31): 06/1 – 06/5 promoted, 06/6 kept local.

| # | Candidate | Kind | Proposed | Evidence |
|---|---|---|---|---|
| 06/1 | `[ADR 2026-12-13.service_contract_for_every_component \| What is a component's service contract, and which components have one?]` | decision | promote, if the review decides it | binding (B-1): readers of `components.json` read the contract by this rule |
| 06/2 | `[ADR 2026-12-13.contract_method_record \| What does the layer record for a contract method, an operation and a call?]` | decision | promote, if the review decides it | binding (B-1): fixes the format later layers read |
| 06/3 | `[ADR 2026-12-13.additive_components_format \| Contract keys added under speccen.ontology.components/1?]` | decision | promote, if the review decides it | binding (B-6): extends standing ADR `code_layer_layout` |
| 06/4 | `[ADR 2026-12-13.view_logic_tested_with_node \| Do unit tests run the viewer's pure layout in Node?]` | decision | promote, if the review decides it | binding (B-4): first use of Node from `unittest` |
| 06/5 | `[L-1 \| Check a generated sample for empty collections]` | lesson | promote | the first components bundle shipped with all 14 sample interfaces empty (Phase 02, `scan_csharp.py:267-268`); the view showed only Manager operations, so nobody saw it |
| 06/6 | `[L-2 \| A seam in a rendered template stales the committed sample at once]` | lesson | keep local | Deviation 1; specific to repositories that commit a generated sample |

<a id="open-items"></a>
## Open Items

| # | Item | Awaits |
|---|---|---|
| — | none — the review round is done | — |

<a id="outcome"></a>
## Outcome

Core workflow complete under delegation. The implementation is on branch
`feat/component-contract-navigation`, not pushed.
