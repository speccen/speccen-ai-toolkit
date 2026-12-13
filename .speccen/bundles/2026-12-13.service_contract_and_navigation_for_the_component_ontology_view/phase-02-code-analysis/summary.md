---
type: Summary
phase: "02 — Code Analysis"
status: COMPLETE
phase_file: ./phase.md
description: The contract is lost in the scanner (bodyless interface members skipped) and the model builder (signatures cut to model names); the components viewer lacks a shared view state, content-sized boxes and a minimap — additive gaps, no evolution blocker
---

# Phase 02 Summary — Code Analysis

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md)

---

**Work completed:** architecture, behaviour (with the ASCII flow of where the contract is lost),
data model, patterns, test conventions, performance, the benchmark viewer, template and code
commentary; conventions confirmed (`.github/SECURITY.md`, the arch-ontology CI workflow, four
standing decisions).

**Outcome:** all 14 interfaces of the sample scan with no methods (`scan_csharp.py:268`), the
builder reduces signatures to model names (`component_model.py:233`), and the parameter parser
loses `[]`, defaults and tuples; the components viewer needs the benchmark's state-and-sizes
pattern for detail levels and a minimap; only the skill reads operations and calls → [full detail](./phase.md#outcome)

**Delegated decisions:** none in this phase.

**Open items carried forward:** O-1 – O-8 (O-9 is a correction to Phase 01: 14 interfaces, not 15) → [detail](./phase.md#open-items)

**Evolution-gap doc:** not generated — no structural evolution-blocker found; the change is
additive to the scanner, the model and the viewer, and no reader outside the skill depends on the
parts that change (indicator 3 checked: `components.json` can take new keys without changing what
its readers read).

## Delegate gate check

Self-check: done — 3 corrections (cited lines `data-store/viewer/app.js:241`, components `app.js:164`, `app.js:171-173`)

fix attempt 1 of 5: run 1 failed rows Architecture overview (K-15), Evolution-gap determination (K-6) — citations corrected (`render_view.py:36-38`; `ontology_index.py:67`, `:92-99`)

| item | result | evidence | verified |
|---|---|---|---|
| Extensions | pass | [Extensions](./phase.md#extensions) — none exist | n/a — bundle-internal |
| Architecture overview | pass | [Architecture Overview](./phase.md#code-analysis): pipeline table, readers of `components.json`, benchmark modules | confirmed (run 2) |
| Behavioural analysis, all paths | pass | Behavioural Analysis: scanner member loop, builder, viewer, benchmark modes and minimap | confirmed (run 1) |
| ASCII flow matches real branches | pass | the flow diagram; branches at `scan_csharp.py:257-272`, `component_model.py:248-254` | confirmed (run 1) |
| Data model with types and cardinalities | pass | Data Model: 17 components, 9 operations, 14 interfaces of 1 – 5 methods | confirmed (run 1) |
| `.claude/` and `.github/` scanned | pass | no `.claude/`; `.github/SECURITY.md` the only `.md` | n/a — bundle-internal |
| Conventions table | pass | [Project Conventions Confirmation](./phase.md#conventions) | confirmed (run 1) |
| Coding patterns | pass | Coding Patterns & Style | confirmed (run 1) |
| Performance | pass | Performance Characteristics | confirmed (run 1) |
| Similar components | pass | Relationship to Similar Components — the data-store viewer | confirmed (run 1) |
| Known issues verbatim | pass | Known Issues & Code Commentary — none found | confirmed (run 1) |
| Executive Summary | pass | [Executive Summary](./phase.md#outcome) | confirmed (run 1) |
| Evolution-gap determination | pass | not generated — reason above | confirmed (run 2) |
| Summary and index | pass | this file; [index](../index.md) | n/a — bundle-internal |
| No blocking open question | pass | "No open item blocks Phase 03" | n/a — bundle-internal |
| noticed-1 | Under zsh, the K-7 and K-14 commands fail without quoted globs, and the K-11 grep is rejected by ugrep | not relevant to a conclusion, because the verifier settled K-7, K-11 and K-14 with quoted globs and a Python count; later claim commands quote their globs | run 1 report | — |

| noticed-2 | `_units` (`ontology_index.py:64-67`) loads both JSON files and checks `format` | corrected — the citation now names `:67` | run 2 report | — |

**Claims**

- K-1 (row Behavioural analysis) · `scan_csharp.py` skips a bodyless member with `else: continue` · `sed -n 255,270p` · lines 267-268 → confirmed (run 1)
- K-2 (row Executive Summary) · the sample's 14 interfaces scan with 0 methods · python scan count · `14 0` → confirmed (run 1)
- K-3 (row Behavioural analysis) · `sig()` = refs of parameter types and return type · `component_model.py:232-233` → slip — corrected (the return is on line 233)
- K-4 (row ASCII flow) · operations only for owning roles and public methods · `component_model.py:248-254` → slip — corrected (`owns` is at :248, cited as :252)
- K-5 (row Behavioural analysis) · `params()` records `params string[] xs` as `params string`, drops defaults · probe · as stated → confirmed (run 1)
- K-6 (row Evolution-gap) · `ontology_index.py` reads only format, codebase, taxonomy, data_store, counts of `components.json` · `sed -n 75,100p` · `:94-97` → wrong (run 1: the file also reads `schema.json` keys at :79-83; citation corrected) → slip (run 2) — corrected: `format` at :67, the rest at :92-99
- K-7 (row Evolution-gap) · no reader of takes / returns / operations outside the skill · quoted-glob grep · none → confirmed (run 1)
- K-8 (row Coding patterns) · components boxes `W = 210, H = 46` · `draw.js:5` → confirmed (run 1)
- K-9 (row Similar components) · no `localStorage`, `+` key or `dblclick` in the components viewer · grep count · 0 → confirmed (run 1)
- K-10 (row Performance) · benchmark theme store `app.js:241`, modes `:235-237`, `LOD_LOW` `render.js:4`, `:201` → confirmed (run 1)
- K-11 (row Data model) · 17 components, 9 operations on Managers, 14 with `I<Name>` → confirmed (run 1)
- K-12 (row Conventions) · CI runs `unittest discover` and `node --check` on both viewers → confirmed (run 1)
- K-13 (row Coding patterns) · fixture `Task Cancel(int bookingId);` → slip — corrected (line 9, cited as 10)
- K-14 (row Known issues) · no TODO / FIXME / HACK → confirmed (run 1)
- K-15 (row Architecture overview) · `render_view.py` MODULES at :22 and the marker check · `:36-38` → wrong (run 1: the check is at :36-38, cited as :31-33; corrected) → confirmed (run 2)
