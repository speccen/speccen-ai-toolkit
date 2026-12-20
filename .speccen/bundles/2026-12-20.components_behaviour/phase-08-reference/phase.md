---
type: Phase
phase: "08 — Reference"
status: COMPLETE
description: Working notes for the technical reference of arch-ontology-components-behaviour
---

<a id="phase-top"></a>
# arch-ontology-components-behaviour — Reference

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| — | — | No extensions for this phase |

<a id="scope"></a>
## Scope (agreed)

- The skill as built: scanner, model, pages, view, entry script, rule-model additions and readers, as merged in PR #70 (`5629946`); the later navigation change (PR #73) is named, not described.
- Full descent: C4 L1–L4, the five kinds with ids, the operation page and rules in play, decisions with alternatives, deviations, tests, limits.
- Source: the code at `5629946`, the whole bundle, the durable store.

<a id="notes"></a>
## Working notes

- Six inline SVG diagrams: L1 context, L2 layers, L3 scanner → model → outputs, L4 run, two argument diagrams (call sites vs one call record; reject vs invariant). All parse as XML; rendered with `qlmanage` (dark); three were redrawn after the first render (label overlaps, an overflowing title).
- No business service contract: skill scripts behind one entry script; the internal API is listed.
- Reading column (1120px, 70ch), as the earlier references.
- Store copy in `features/2026-12-20.components_behaviour/`; node `reference` edge set; specification ↔ reference cross-linked.

<a id="outcome"></a>
## Outcome

The reference is written and copied into the durable store.

<a id="open-items"></a>
## Open Items

None.
