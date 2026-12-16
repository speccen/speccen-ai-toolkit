---
type: Phase
phase: "08 — Reference"
status: COMPLETE
description: Depth-layered reference written (5 verified SVG diagrams); reduced Markdown extracted; copied into the feature folder and cross-linked with the specification
---

<a id="phase-top"></a>
# Service contract sidebar and consumer highlighting for the component ontology view — Reference

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Requirements | Note |
|---|---|---|---|
| — | — | — | No extensions for this phase |

## Working notes

- Scope (agreed with the Architect): the arch-ontology-components skill as this feature changed it; content: C4 descent L1–L4, the data format, decisions and why, testing and limits; source: the code read directly at `9801c9e`.
- Service contracts: none in scope — the skill is a CLI and a static page; the reference states this and lists the component API (section 3).
- Diagrams: L1, L2, an L4 sequence, two argument diagrams (`chains` vs `method_chains`; callers vs callees). All five SVGs parse as XML and were seen to render in headless Chrome (three page slices).
- Facts checked in the code: line anchors, sample roles and calls of `SeatingEngine`, the fixture's `AuditEngine.Record` cycle.
- Store: `reference.html` / `.md` copied to `features/2026-12-16.service_contract_sidebar_and_consumer_highlighting_for_the_component_ontology_view/`; the node's `reference` edge is set; the specification links forward to the reference; `timeline.md` has the ref link.
- The page's "Intent specification" link resolves in the feature folder, where both files sit; in the bundle the specification is in `phase-04-specification/`.

<a id="outcome"></a>
## Outcome

Reference written and graduated with the feature node.

<a id="open-items"></a>
## Open Items

none
