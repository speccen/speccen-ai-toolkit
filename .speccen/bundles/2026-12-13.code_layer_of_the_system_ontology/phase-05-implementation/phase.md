---
type: Phase
phase: "05 — Implementation"
status: IN PROGRESS
description: Implementing the components layer — shared index, scanner, model, view done; skill, docs and sample next
---

<a id="phase-top"></a>
# code layer of the system ontology — Implementation

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

<a id="progress"></a>
## Progress

| Plan phase | Status | Evidence |
|---|---|---|
| 1 Seams, fixture, failing tests | done | commit `2da1b58`; 14 red on `NotImplementedError`, T-14 red on an assertion; 50 existing green |
| 2 Shared ontology index | done | T-1, T-2 green; data-store sample index regenerated |
| 3 Scanner and taxonomy | done | T-3 – T-6, T-15 green |
| 4 Model, provenance, pages | done | T-7 – T-12 green |
| 5 The view | done | T-13 green; `node --check` on every viewer module |
| 6 Skill, documents, sample | in progress | — |
| 7 Validation | pending | — |

<a id="deviations"></a>
## Deviations

### Deviation 1 — the layer is named *components*, not *code*

- **Decided by:** the Architect, 12:51: "shouldn't the name of the skill be arch-ontology-components?", then
  "rename to arch-ontology-components, better fits my way of looking at it".
- **Plan said:** skill `arch-ontology-code` (DD-11), layer `ontology/code/<codebase>/` with `code.json`,
  format `speccen.ontology.code/1` (DD-16); scripts `inspect_code.py`, `code_model.py`.
- **Now:** skill `skills/arch/arch-ontology-components/`; layer `ontology/components/<codebase>/` with
  `components.json`, format `speccen.ontology.components/1`; index section "## Components"; scripts
  `inspect_components.py`, `component_model.py`; tests `test_components_ontology.py`, fixture
  `tests/arch-ontology/fixtures/components/`; sample `examples/components-ontology/`.
- **Unchanged:** the bundle's name and the test markers (`2026-12-13.code_layer_of_the_system_ontology/T-n`);
  the frozen specification keeps the old names — this deviation supersedes them.
- **Also asked:** whether a separate `arch-ontology-components` skill should follow `arch-ontology-code`.
  Answer given: no — one skill; its language-specific reader (`scan_csharp.py`) and its taxonomy-based
  model (`component_model.py`) are already separate, so a second stack adds a reader, not a skill. The
  next layer is the business layer.
