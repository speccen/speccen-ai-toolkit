---
type: Phase
phase: "08 — Reference"
status: COMPLETE
description: Technical reference for the Ossie export of the data-store ontology
---

<a id="phase-top"></a>
# ossie export for data store ontology — Reference

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="extensions"></a>
## Extensions

| Extension | Status | Applied |
|---|---|---|
| none | — | `.speccen/extensions/` does not exist |

<a id="scope"></a>
## Scope

The Architect chose (structured question):
- Scope: "Export + its wiring" — `ossie_export.py`, its calls from `inspect_datastore.write_outputs` and `ontology_files.regenerate`, the vendored schema and its stdlib checker; the rest of the data-store skill as context.
- Content: "C4 descent + runtime", "Mapping and format", "Decisions and why", "Limits, tests, retrospective".
- Source: "Read the code".

## Working notes

- Read: the whole bundle, the five decided ADRs, `delegated-decisions.md`, the Phase 07 retrospective, the durable store, and the code (`ossie_export.py`, `inspect_datastore.write_outputs`, `ontology_files.regenerate`, the tests, the sample `ossie.json`).
- Service contracts: none (a module of a CLI skill); the component API is `build`, `render`, `write_ossie`, `datatype` and the CLI.
- Six SVG diagrams (C4 L1 – L4, two argument diagrams), verified in headless Chrome. The first render showed two arrows through boxes (L1, L2); rerouted and re-verified.
- `reference.md` is projected from the HTML; both are copied to `.speccen/features/2026-12-13.ossie_export_for_data_store_ontology/` with the `reference` edge and the specification cross-link.
