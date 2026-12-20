---
type: Phase
phase: "08 — Reference"
status: COMPLETE
description: Working notes for the technical reference of behaviour-ontology-navigation
---

<a id="phase-top"></a>
# behaviour-ontology-navigation — Reference

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| — | — | No extensions for this phase |

<a id="scope"></a>
## Scope (agreed)

- The change: `ontology_links.py`, the behaviour and domain renderers and pages, `state_changes`, the samples; other layers as context.
- Full descent: C4 L1–L4, link scheme and anchor keys, the `state_changes` data model, what changed and why, deviations, tests, limits.
- Source: the merged code on `main` (`fe62341`), the whole bundle, the durable store.

<a id="notes"></a>
## Working notes

- Six inline SVG diagrams: L1 context, L2 views and links, L3 functions, L4 run, two argument diagrams (the join; link only to what exists). All parse as XML and were rendered with `qlmanage` (dark); three were redrawn after the first render (clipped arrow, label overlaps).
- No business service contract: skill scripts only; `ontology_links.py` is the component API.
- Store copy: `features/2026-12-20.behaviour_ontology_navigation/reference.html` and `.md`, with navigation to the node; the node's `reference` edge set; the store specification links forward to the reference.

<a id="outcome"></a>
## Outcome

The reference is written and copied into the durable store.

<a id="open-items"></a>
## Open Items

None.
