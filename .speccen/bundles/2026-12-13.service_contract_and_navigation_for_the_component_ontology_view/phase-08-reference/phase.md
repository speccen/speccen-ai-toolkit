---
type: Phase
phase: "08 — Reference"
status: COMPLETE
description: Working notes for the technical reference of the service contract and the components view
---

<a id="phase-top"></a>
# service contract and navigation for the component ontology view — Reference

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| none | — | `.speccen/extensions/` does not exist |

## Scope (agreed with the Architect)

- Scope: the `arch-ontology-components` skill only — scanner, model, pages, viewer, sample; the data-store view only as the benchmark.
- Content: C4 descent + runtime; data model + formats; decisions and why; limits, security, tests.
- Source: read the code at the feature commit `d3311c6`.

## Authoring

Gathering and authoring (Steps 3–7) run as a subagent unit.

Gathering and authoring ran as a subagent (balanced → sonnet). The main session checked: 7 `<svg>` blocks parse as XML; no external URL; a light-mode render of the page draws L1 and L2; the subagent rendered all seven in dark mode.
