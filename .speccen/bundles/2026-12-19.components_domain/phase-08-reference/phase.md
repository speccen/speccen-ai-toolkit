---
type: Phase
phase: "08 — Reference"
status: IN PROGRESS
description: Working notes for the technical reference of the shared rule model and arch-ontology-components-domain
---

<a id="phase-top"></a>
# Components domain — Reference

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| none — `.speccen/extensions/reference/` does not exist | — | — |

## Scope

Agreed with the Architect (log.md 23:07):
- **Scope:** the feature: rule model, domain skill and scripts, the index change, the readers, the worked example. The components and data-store skills appear as context only.
- **Content:** C4 L1–L4 with the change highlighted, one runtime sequence, the data model, the why (rejected alternatives, verdicts, ADRs, delegated decisions with status), limits, deviations and tests.
- **Source:** the code is read directly; citations are `file:line` at commit 79ca749 or later.

## Working notes

- Sources: phases 01–06, all 11 ADRs, `decisions.md` (DD-1–DD-21, FR-1–FR-11), the three intent and three outcome seeds, the durable store (standing ontology decisions, the 13 entries this feature produced), and the code at `9907e50` (line anchors from `grep -n`).
- Service contracts: none. The skill registers no service. Its contracts are the file format and the command line; the component APIs are `rule_model`, `scan_domain.scan`, `domain_model.build/render/pages`, `ontology_index.build_index/store_line`.
- Diagrams: 5 inline SVGs (L1, L2, L3, L4 sequence, one-level-trace argument). Checked: each parses as XML, and the page was rendered headless in Chrome at 1200 px wide. Fixed after the first render: L3 arrows crossed the `scan_domain` label; the sequence labels crossed the lifelines; the L1 arrow crossed the ontology title; the L2 label overlapped the new skill box.
- A fact corrected while writing: the sample has 23 rules, not 22 (`domain.json` counts).
- `reference.md` is extracted from the HTML by script: headings, prose, tables and captions.
- Updated after Repair 2 (log.md 00:36): L3 names `explain()`; L4 adds the explanation step; the kinds table has a column with the fixture's generated explanation per kind; the contract and verdict tables name `explanation`. Rendered again; the long L4 label was shortened.
