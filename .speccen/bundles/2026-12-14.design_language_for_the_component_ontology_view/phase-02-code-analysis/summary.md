---
type: Summary
phase: "02 — Code Analysis"
status: COMPLETE
phase_file: ./phase.md
description: Component boxes share one neutral fill and components.json carries only role names; nothing resists an additive taxonomy → components.json → view path
---

# Phase 02 Summary — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** taxonomy, scripts, renderer, viewer, tests, sample and CI read; durable store read (6 decisions relevant); conventions confirmed (`.github/SECURITY.md`; no `.claude/`); all dimensions analysed; 83 tests run, all pass.

**Outcome:** the view shows a role only through its column. Every component box has the same fill, and `components.json` carries only role names. `load_taxonomy` already accepts an extra key per role, and the view hard-wires no role name. Client API and Generic have no role today, and Schema corresponds to the Tables column → [full detail](./phase.md#outcome)

**Open items carried forward:** P02-1 – P02-7 (Client API recognition, Generic meaning, Schema as Tables column, where the encoding lives, safe colour values, dark theme and minimap, sample/fixture) → [detail](./phase.md#open-items)

**Evolution-gap doc:** not generated. No structural evolution-blocker was found: the encoding fits through an extra taxonomy key that `load_taxonomy` already accepts, and an additive `components.json` key (indicator 3 does not fire, because no existing contract has to change).

**Delegated decisions:** none in this phase (total 8, [DD-1 – DD-8](../delegated-decisions.md)).

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 1 correction (a citation for the low-zoom label rules corrected to `viewer.css` 69-71). Verifier run 1: 14 confirmed, 1 slip (K-8, citation corrected to `model.js:12-13`), 0 wrong.

| Item | Result | Evidence | Verified |
|---|---|---|---|
| Extensions in the table | pass | no `.speccen/extensions/`; [Extensions](./phase.md#extensions) single row | n/a — bundle-internal |
| Architecture overview with position | pass | [Orientation, Architecture Overview](./phase.md#code-analysis) | confirmed (run 1) |
| Behavioural analysis, all paths | pass | Behavioural Analysis: kind branches component / table / api, unclassified | confirmed (run 1) |
| ASCII flow diagram matches the real branches | pass | the diagram's three kind branches = `draw.js:28` class + `viewer.css:37-43` | confirmed (run 1) |
| Data model with types and cardinalities | pass | Data Model table; sample counts (17 components, 5 roles) | confirmed (run 1) |
| `.claude/`, `.github/` scanned | pass | Conventions: `.claude/` absent; `.github/SECURITY.md` read | n/a — bundle-internal |
| Conventions confirmation table | pass | [conventions](./phase.md#conventions) | n/a — bundle-internal |
| Coding patterns and test conventions | pass | Coding Patterns & Style; Test conventions | confirmed (run 1) |
| Performance with complexity | pass | Performance Characteristics | n/a — bundle-internal |
| Similar components | pass | data-store viewer schema palette | confirmed (run 1) |
| Code commentary verbatim | pass | Known Issues: none found | confirmed (run 1) |
| Executive summary under `outcome` | pass | [outcome](./phase.md#outcome) | n/a — bundle-internal |
| Evolution-gap determination recorded | pass | this summary, "Evolution-gap doc" | n/a — bundle-internal |
| Summary links back | pass | links to `#outcome`, `#open-items` | n/a — bundle-internal |
| index.md lists every file | pass | index.md regenerated after this file | n/a — bundle-internal |
| No blocking open question | pass | P02-1 – P02-7 all settle in Phases 03/04; none blocks Phase 03 | n/a — bundle-internal |
| Every DD has a reach; binding listed for Phase 03 | pass | no new DD; [Binding decisions for Phase 03](./phase.md#binding-decisions) carries DD-4, DD-7, DD-8 | n/a — bundle-internal |
| noticed-1 | K-11's command needs quoted `--include` globs under zsh | not relevant: the quoted rerun gave the same 0; the claim holds | verifier run 1 | — |
| noticed-2 | a second `test_documents_and_sample` at `test_components_ontology.py:642` (ContractTests) also runs `make_sample` | corrected: noted for Phase 04 — two tests rebuild the sample; K-15 cites the DocumentTests one | verifier run 1 | — |

Claims

- K-1 (rows 3, 4) · the viewer hard-wires no IDesign role name · `grep -rnwE "Client|Manager|Engine|ResourceAccess|Utility" C/viewer/ \| wc -l` · 0 → confirmed
- K-2 (rows 3, 4) · every component box gets one neutral fill · `viewer.css:37` · `.node rect { fill:var(--box)` → confirmed
- K-3 (rows 2, 5) · components.json carries only role names · `component_model.py:574-591` · `"roles": role_names`, no style key → confirmed
- K-4 (rows 2, 5) · load_taxonomy does not reject extra role keys · `component_model.py:36-71` · no unknown-key check → confirmed
- K-5 (row 5) · Client recognised by Controller, Function, Endpoint, folder Clients · `idesign.json:5-24` → confirmed
- K-6 (row 5) · sample controllers are Client · sample `components.json` · both Client → confirmed
- K-7 (row 5) · no Generic, Schema or Client API role · `grep -cE` on `idesign.json` · 0 → confirmed
- K-8 (rows 3, 5) · Tables column of kind table from data_links · `model.js:12-14` → slip — lines 12-13; citation corrected
- K-9 (row 10) · data-store viewer colours schemas `--s0` … `--s7` · its `viewer.css:7` → confirmed
- K-10 (row 3) · themes system, light, dark · `app.js:262` → confirmed
- K-11 (row 11) · no TODO/FIXME/HACK/XXX/NOTE · grep count · 0 → confirmed
- K-12 (row 3) · sidebar legend covers line styles only · `index.html:31-40` → confirmed
- K-13 (row 3) · minimap boxes one grey class · `viewer.css:64` → confirmed
- K-14 (row 8) · 83 tests pass · unittest discover · "Ran 83 tests", "OK" → confirmed
- K-15 (row 8) · committed sample compared byte for byte · `DocumentTests.test_documents_and_sample` → confirmed
