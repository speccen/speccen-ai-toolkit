---
type: Phase
phase: "05 — Implementation"
status: COMPLETE
description: The components layer implemented, with the models exchanged between components (amendment 1) — twenty-one tests green; four deviations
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
| 8 Models: fixture and failing tests (amendment 1) | done | commit `876b3f5`; T-16 – T-21 red (KeyError on `models`, `model_links`, `summary`, `takes`; T-21 assertion) |
| 9 Models: scanner and model builder | done | T-16 – T-20 green |
| 10 Models: pages, view, docs, sample | done | T-21, T-14 green at `4f135bf`; headless Chrome render of `#m=BookingDto` |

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

### Deviation 4 — a component is a class with behaviour

- **Plan said (DD-24 implied):** components are every class that is not an interface, entity,
  configuration or migration; models are the other exchanged types.
- **Found:** with models in scope, DTO classes became unclassified components, and a helper record in
  `Engines/` was classified as an Engine by its folder.
- **Now:** a component is a class with constructor dependencies or methods, or one whose base type a
  role names (a `DbContext`); AutoMapper `Profile`s are neither. Records, structs, enums and
  property-only classes are model candidates. The fixture's `Odd` gained a method so that it stays
  "a class no rule matches" (T-4).
- **Decided by:** the delegate (implementation detail within DD-24).

### Deviation 5 — models that share a short name (open item O-12)

- **Decided (DD-29, ADR `code_layer_layout`):** a model page is namespace-qualified when two models
  share a name.
- **Found** while recording the review round: models were keyed by short name, so the second of two
  same-named types was dropped.
- **Now:** when two candidates share a short name, both are keyed, named and paged by their full
  names (neither wins); a reference resolves by its qualified text, else by the mentioning type's
  namespace, else to every candidate of that name. Unique names stay short, so no page changed.
  T-22 (red `817ca02`, green `851c50e`).
- **Decided by:** the delegate (implementation of a decided ADR).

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
| T-16 | red-first | red | 876b3f5 | KeyError: the model is not built yet |
| T-16 | green | pass | 4f135bf | `python -I -m unittest discover -s tests/arch-ontology` → 71 OK |
| T-17 | red-first | red | 876b3f5 | KeyError: the model is not built yet |
| T-17 | green | pass | 4f135bf | `python -I -m unittest discover -s tests/arch-ontology` → 71 OK |
| T-18 | red-first | red | 876b3f5 | KeyError: the model is not built yet |
| T-18 | green | pass | 4f135bf | `python -I -m unittest discover -s tests/arch-ontology` → 71 OK |
| T-19 | red-first | red | 876b3f5 | KeyError: the model is not built yet |
| T-19 | green | pass | 4f135bf | `python -I -m unittest discover -s tests/arch-ontology` → 71 OK |
| T-20 | red-first | red | 876b3f5 | KeyError: the model is not built yet |
| T-20 | green | pass | 4f135bf | `python -I -m unittest discover -s tests/arch-ontology` → 71 OK |
| T-21 | red-first | red | 876b3f5 | assertion |
| T-21 | green | pass | 4f135bf | `python -I -m unittest discover -s tests/arch-ontology` → 71 OK |
| T-14 | green | pass | 4f135bf | sample regenerated with models; 71 OK |
| T-22 | red-first | red | 817ca02 | assertion: one `ReceiptDto` only |
| T-22 | green | pass | 851c50e | `python -I -m unittest discover -s tests/arch-ontology` → 72 OK |
