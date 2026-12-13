---
type: Phase
phase: "05 — Implementation"
status: COMPLETE
description: The components layer implemented — shared index, scanner, taxonomy, model, pages, view, skill, docs and sample; fifteen tests green; three deviations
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
| 6 Skill, documents, sample | done | T-14 green; commit `3f1932c` |
| 7 Validation | done | full suites green; headless Chrome render of the sample view and of `#o=BookingManager.Book` |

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

### Deviation 2 — the sample builds both layers

- **Plan said:** `examples/code-ontology/make_sample.py` → its own `ontology/` (plan 6.3).
- **Now:** `examples/components-ontology/make_sample.py` builds the `harbour_events` data store with
  the data-store sample's own builder, then the components layer, into one `ontology/`, so the table
  links from components resolve. `inspect_components.write_layer(onto, …)` writes into an ontology
  folder directly; `write_outputs(root, …)` calls it.
- **Why:** a components sample whose table links point at nothing would show the layer broken.
- **Decided by:** the delegate (implementation detail).

### Deviation 3 — fixes the sample exposed

- Calls on a `DbContext` (`SaveChangesAsync`) were recorded as ResourceAccess → ResourceAccess calls
  the taxonomy forbids. They are data access on the context and are no longer component calls.
- A method with an attribute on the line above (`[HttpPost]`) was not seen as public: the return-type
  pattern ran across the attribute and the line break. It now stays on one line.
- A data link whose table `schema.json` lacks (`unmatched`) linked to a page that does not exist; it is
  now plain text, in the pages and in the view.
- The leak check tripped on the connection string's `Database=harbour_events`, equal to the codebase
  name. A connection string's `Database` / `Initial Catalog` value is left out of the check: the
  data-store layer records the database name as a declared fact. Every other part is still checked.
- **Decided by:** the delegate (implementation detail; DD-10's rule — no configuration value is written — is unchanged).

<a id="test-runs"></a>
## Test runs

| ID | Check | Result | Commit | Evidence |
|---|---|---|---|---|
| T-1 | red-first | red | 2da1b58 | NotImplementedError |
| T-1 | green | pass | 3f1932c | `python -I -m unittest discover -s tests/arch-ontology` → 65 OK |
| T-2 | red-first | red | 2da1b58 | NotImplementedError |
| T-2 | green | pass | 3f1932c | `python -I -m unittest discover -s tests/arch-ontology` → 65 OK |
| T-3 | red-first | red | 2da1b58 | NotImplementedError |
| T-3 | green | pass | 3f1932c | `python -I -m unittest discover -s tests/arch-ontology` → 65 OK |
| T-4 | red-first | red | 2da1b58 | NotImplementedError |
| T-4 | green | pass | 3f1932c | `python -I -m unittest discover -s tests/arch-ontology` → 65 OK |
| T-5 | red-first | red | 2da1b58 | NotImplementedError |
| T-5 | green | pass | 3f1932c | `python -I -m unittest discover -s tests/arch-ontology` → 65 OK |
| T-6 | red-first | red | 2da1b58 | NotImplementedError |
| T-6 | green | pass | 3f1932c | `python -I -m unittest discover -s tests/arch-ontology` → 65 OK |
| T-7 | red-first | red | 2da1b58 | NotImplementedError |
| T-7 | green | pass | 3f1932c | `python -I -m unittest discover -s tests/arch-ontology` → 65 OK |
| T-8 | red-first | red | 2da1b58 | NotImplementedError |
| T-8 | green | pass | 3f1932c | `python -I -m unittest discover -s tests/arch-ontology` → 65 OK |
| T-9 | red-first | red | 2da1b58 | NotImplementedError |
| T-9 | green | pass | 3f1932c | `python -I -m unittest discover -s tests/arch-ontology` → 65 OK |
| T-10 | red-first | red | 2da1b58 | NotImplementedError |
| T-10 | green | pass | 3f1932c | `python -I -m unittest discover -s tests/arch-ontology` → 65 OK |
| T-11 | red-first | red | 2da1b58 | NotImplementedError |
| T-11 | green | pass | 3f1932c | `python -I -m unittest discover -s tests/arch-ontology` → 65 OK |
| T-12 | red-first | red | 2da1b58 | NotImplementedError |
| T-12 | green | pass | 3f1932c | `python -I -m unittest discover -s tests/arch-ontology` → 65 OK |
| T-13 | red-first | red | 2da1b58 | NotImplementedError |
| T-13 | green | pass | 3f1932c | `python -I -m unittest discover -s tests/arch-ontology` → 65 OK |
| T-14 | red-first | red | 2da1b58 | assertion: SKILL.md is missing |
| T-14 | green | pass | 3f1932c | `python -I -m unittest discover -s tests/arch-ontology` → 65 OK |
| T-15 | red-first | red | 2da1b58 | NotImplementedError |
| T-15 | green | pass | 3f1932c | `python -I -m unittest discover -s tests/arch-ontology` → 65 OK |
