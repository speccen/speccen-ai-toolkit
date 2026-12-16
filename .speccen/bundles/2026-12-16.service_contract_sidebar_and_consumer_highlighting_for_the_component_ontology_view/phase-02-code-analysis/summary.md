---
type: Summary
phase: "02 — Code Analysis"
status: COMPLETE
phase_file: ./phase.md
description: The data already supports the request; chains exist only for operations and are documented per operation; app.js has no test seam
---

# Phase 02 Summary — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** Architecture, behaviour (pane, trace, box click, chains — two ASCII flows), data model with sample and fixture counts, patterns and test conventions, performance, peers, commentary; conventions confirmed (`.github/SECURITY.md`, the CI workflow, five standing decisions, three lessons).

**Outcome:** The pane lists `operations` (Manager only in IDesign) and one line per other component; chains exist only for operations and `SKILL.md:216` documents them "per operation"; calls already give every consumer; the pane and click logic sit in `app.js`, which no test runs → [full detail](./phase.md#outcome)

**Open items carried forward:** → [detail](./phase.md#open-items)

| # | Item | Settles in |
|---|---|---|
| P02-1 | [P02-1 \| How are the chains of every contract method keyed, without changing the meaning of chains?] — binding | Phase 03 |
| P02-2 | [P02-2 \| Where does the pane and consumer logic live so a node test can reach it?] | Phase 03 |
| P02-3 | [P02-3 \| How do two overloads show in the pane, given they share one chain key?] | Phase 04 |
| P02-4 | [P02-4 \| Does a component's Markdown page get a chain per contract method?] | Phase 03 |
| O-4 | [O-4 \| What is the observable done-when for search, collapse, method and box clicks?] — from Phase 01 | Phase 04 |

**Evolution-gap doc:** not generated — no structural evolution-blocker found; the data is already per method and the feature slots into the existing pure-module / wiring split. The missing test seam in `app.js` is a design choice for Phase 03, not a blockage: `Model` and `Layout` show the pattern for one.

**Delegated decisions:** none new in this phase (8 in total) → [delegated-decisions.md](../delegated-decisions.md)

<a id="delegate-gate-check"></a>
## Delegate gate check

Self-check: done — 11 corrections (ten `app.js` / `core.js` line citations re-opened and corrected; the log's Phase 01 note and round count corrected).

| Item | Result | Evidence | Verified |
|---|---|---|---|
| 1 · Extensions table complete | pass | no `.speccen/extensions/`; [Extensions](./phase.md#extensions) | n/a — bundle-internal |
| 2 · Architecture overview with position | pass | [Architecture Overview](./phase.md#code-analysis) — two halves, module table, `chains` readers | confirmed (run 1) |
| 3 · Behavioural analysis with all paths | pass | pane `list(q)`, `trace(op)`, `select` → `showComponent`, chains `build()` | confirmed (run 1) |
| 4 · ASCII flow diagram matching real branches | pass | two diagrams: `trace` (guard on `data.chains[op]`), `select` (component vs table/API) | confirmed (run 1) |
| 5 · Data model with types and cardinalities | pass | [Data Model](./phase.md#code-analysis) — sample 17 / 37 / 9 / 29, fixture 10 / 17 / 2 / 7 | confirmed (run 1) |
| 6 · `.claude/` and `.github/` scanned | pass | [conventions](./phase.md#conventions) | confirmed (run 1) |
| 7 · Conventions confirmation table | pass | [conventions](./phase.md#conventions) — SECURITY.md, workflow, standing decisions, lessons | n/a — bundle-internal |
| 8 · Coding patterns and project practices | pass | [Coding Patterns & Style](./phase.md#code-analysis), incl. test conventions | confirmed (run 2) |
| 9 · Performance with complexity | pass | [Performance](./phase.md#code-analysis) — `list` O(C·M + K·P + T), chains ×(37/9) | n/a — bundle-internal |
| 10 · Comparison with similar components | pass | data-store viewer; `showModel` highlight mechanism | n/a — bundle-internal |
| 11 · Known issues and commentary verbatim | pass | [Known Issues](./phase.md#code-analysis) | confirmed (run 1) |
| 12 · Executive Summary under `outcome` | pass | [outcome](./phase.md#outcome) | n/a — bundle-internal |
| 13 · Evolution-gap determination | pass | not generated, reason above | n/a — bundle-internal |
| 14 · Summary links back | pass | this file | n/a — bundle-internal |
| 15 · `index.md` lists every file | pass | [index](../index.md) — Phase 02 phase and summary | n/a — bundle-internal |
| 16 · No blocking open question | pass | P02-1 – P02-4 and O-4 belong to Phases 03 – 04; none blocks Phase 03 | n/a — bundle-internal |
| 17 · Reach: binding DDs listed for Phase 03 | pass | [Binding decisions for Phase 03](./phase.md#binding-decisions) — DD-4 | n/a — bundle-internal |
| noticed-1 | adding a viewer module means updating `VIEW_MODULES` and `render_view.MODULES` | corrected — added to Test conventions | [phase.md](./phase.md#code-analysis) | — |
| noticed-2 | not all 9 `chains` lines are readers | corrected — Dependents now separates built/written from read | [phase.md](./phase.md#code-analysis) | — |
| noticed-3 | `test_arch_ontology.py:209` bans `innerHTML` in viewer files | not relevant, because its `SKILL` is `arch-ontology-data-store` (`test_arch_ontology.py:15`) | `test_arch_ontology.py:15` | — |

fix attempt 1 of 5: run 1 failed rows 8 (K-11 wrong)

Claims

- K-1 (rows 3, 5) · operations only for a role that owns operations · `grep -n` in `component_model.py` · lines 308 and 318 → slip — 318, not 315; citation corrected
- K-2 (rows 3, 5) · only Manager owns operations in `idesign.json` · `grep -n '"owns_operations": true'` · one match, in Manager → confirmed (run 1)
- K-3 (rows 3, 4) · trace guard · `sed -n 131p viewer/app.js` · `if (!data.chains[op]) return;` → confirmed (run 1)
- K-4 (row 3) · Operations section from operations · `sed -n 234,235p viewer/app.js` → confirmed (run 1)
- K-5 (rows 3, 4) · a selected box gets only `sel` · `sed -n 104,119p viewer/app.js` → confirmed (run 1)
- K-6 (row 2) · 9 code lines read `chains` · `grep -rn chains skills/arch --include=*.py --include=*.js | wc -l` · 9 → confirmed (run 1)
- K-7 (row 11) · `SKILL.md:216` "per operation" · `grep -n` · one match at 216 → confirmed (run 1)
- K-8 (row 5) · sample 17 / 37 / 9 / 29 · python count · `17 37 9 29` → confirmed (run 1)
- K-9 (row 5) · every call end is a contract method · python set difference · empty → confirmed (run 1)
- K-10 (row 5) · fixture `ShowcaseEngine` has two `Run` · fixture build · two `Run` → confirmed (run 1)
- K-11 (row 8) · no test loads `app.js` · `grep -n app.js tests/arch-ontology/*.py` · none → wrong — `test_components_ontology.py:418` lists it in `VIEW_MODULES`; `:579–580` read its text (not run). Row 8 corrected (fix attempt 1); re-claimed as K-11b
- K-12 (row 11) · no TODO / FIXME / HACK / XXX · `grep … | wc -l` · 0 → confirmed (run 1)
- K-13 (row 6) · no `.claude/`; only `.github/SECURITY.md` · `ls`, `find` → confirmed (run 1)
- K-14 (row 5) · `SeatingEngine` ← `BookingManager` only · python → confirmed (run 1)
- K-15 (row 11) · `index.html:42` legend text · `grep -n` → confirmed (run 1)
- K-11b (row 8) · no test runs `app.js`; the only test use is reading its text for the inlining check · `grep -n "app.js\|VIEW_MODULES" tests/arch-ontology/*.py` · only `:418` (`VIEW_MODULES`) and its use at `:578–580`, no `node` run of it → slip — also read as text by the `</script` check at `:261`; citation corrected
