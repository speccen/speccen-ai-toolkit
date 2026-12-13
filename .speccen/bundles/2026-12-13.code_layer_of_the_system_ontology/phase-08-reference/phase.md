---
type: Phase
phase: "08 — Reference"
status: COMPLETE
description: Technical reference for the components layer of the system ontology — C4 descent, one run, formats, provenance, decisions, limits and tests
---

<a id="phase-top"></a>
# code layer of the system ontology — Reference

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
- Scope: "Skill + shared index" — `skills/arch/arch-ontology-components/` and `skills/arch/ontology_index.py` with its effect on the data-store skill; governing docs, CI and README mentioned only.
- Content: "C4 descent + runtime", "Data model + formats", "Decisions and why", "Limits, security, tests".
- Source: "Read the code" — the scripts and viewer, read-only.

<a id="outcome"></a>
## Outcome

- [reference.html](./reference.html) with six SVG diagrams: C4 L1 – L4, two argument diagrams (three entities, three provenances; which types are models). Every diagram parses as XML and was checked in headless Chrome; overlaps in L1 – L4 fixed after the first render.
- [reference.md](./reference.md) — reduced projection, extracted from the HTML.
- Service contracts: none (a CLI skill); the component API is listed.
- Copied to the feature node with the `reference` edge; specification ↔ reference cross-linked.
